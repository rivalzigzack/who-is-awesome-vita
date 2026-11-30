"""Windows front end for the WHO IS AWESOME VPK builder."""

from __future__ import annotations

import argparse
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import queue
import sys
import threading
import tkinter as tk
from tkinter import filedialog, ttk

import builder


def default_bundle() -> Path:
    executable = (
        Path(sys.executable).parent
        if getattr(sys, "frozen", False)
        else Path(__file__).parent
    )
    for path in (executable / "local-bundle", builder.DEFAULT_BUNDLE):
        if (path / "manifest.json").is_file():
            return path
    return (
        Path(os.environ.get("LOCALAPPDATA", Path.home()))
        / "WHO-IS-AWESOME-VPK-Builder"
        / "local-bundle"
    )


def create_vpk(apk: Path, output: Path, bundle: Path) -> str:
    builder.require(
        not output.exists(), "That output file already exists. Choose a new filename."
    )
    builder.require(
        (bundle / "manifest.json").is_file(),
        "Port files are missing. Download the complete Windows release.",
    )
    log = io.StringIO()
    with redirect_stdout(log), redirect_stderr(log):
        builder.build(
            argparse.Namespace(apk=apk, output=output, bundle=bundle, debug=False)
        )
    return log.getvalue()


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.bundle = default_bundle()
        self.busy = False
        self.events = queue.Queue()
        root.title("WHO IS AWESOME — VPK Builder")
        root.minsize(630, 300)
        root.protocol("WM_DELETE_WINDOW", self.close)
        frame = ttk.Frame(root, padding=20)
        frame.grid(sticky="nsew")
        root.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        ttk.Label(
            frame, text="WHO IS AWESOME for PS Vita", font=("Segoe UI", 14, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(
            frame, text="Create a VPK from your Android APK version 1.0.35."
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 16))
        self.apk = tk.StringVar()
        self.output = tk.StringVar()
        self.controls = []
        fields = [
            ("Android APK (1.0.35)", self.apk, self.pick_apk),
            ("Save VPK as", self.output, self.pick_output),
        ]
        for i, (label, value, command) in enumerate(fields):
            row = 2 + i * 2
            ttk.Label(frame, text=label).grid(
                row=row, column=0, columnspan=2, sticky="w", pady=(6, 2)
            )
            entry = ttk.Entry(frame, textvariable=value, width=67)
            entry.grid(row=row + 1, column=0, sticky="ew", padx=(0, 8))
            button = ttk.Button(frame, text="Browse…", command=command)
            button.grid(row=row + 1, column=1)
            self.controls.extend([entry, button])
        self.progress = ttk.Progressbar(frame, mode="indeterminate")
        self.progress.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(18, 8))
        self.status = tk.StringVar(value="Ready. Select your APK.")
        ttk.Label(frame, textvariable=self.status, wraplength=585).grid(
            row=7, column=0, columnspan=2, sticky="w"
        )
        self.create = ttk.Button(frame, text="Create VPK", command=self.start)
        self.create.grid(row=8, column=1, sticky="e", pady=(15, 0))
        self.controls.append(self.create)
        root.after(100, self.poll)

    def pick_apk(self):
        path = filedialog.askopenfilename(
            title="Select APK 1.0.35", filetypes=[("Android APK", "*.apk")]
        )
        if path:
            self.apk.set(path)
            if not self.output.get():
                self.output.set(
                    str(Path(path).with_name("WHO-IS-AWESOME-PSV-built.vpk"))
                )

    def pick_output(self):
        path = filedialog.asksaveasfilename(
            title="Save the new VPK",
            initialfile="WHO-IS-AWESOME-PSV.vpk",
            defaultextension=".vpk",
            filetypes=[("Vita package", "*.vpk")],
        )
        if path:
            self.output.set(path)

    def start(self):
        if not self.apk.get().strip() or not self.output.get().strip():
            self.status.set("Select an APK and an output filename.")
            return
        self.busy = True
        for widget in self.controls:
            widget.state(["disabled"])
        self.status.set("Checking files and creating the VPK…")
        self.progress.start(12)
        apk = Path(self.apk.get().strip())
        output = Path(self.output.get().strip())
        threading.Thread(target=self.worker, args=(apk, output), daemon=True).start()

    def worker(self, apk, output):
        try:
            create_vpk(apk, output, self.bundle)
            self.events.put((True, f"Created and verified: {output}"))
        except Exception as ex:
            self.events.put((False, str(ex)))

    def poll(self):
        try:
            success, message = self.events.get_nowait()
        except queue.Empty:
            pass
        else:
            self.progress.stop()
            self.busy = False
            for widget in self.controls:
                widget.state(["!disabled"])
            self.status.set(message if success else "Error: " + message)
        self.root.after(100, self.poll)

    def close(self):
        if self.busy:
            self.status.set(
                "Please wait for the current operation to finish before closing."
            )
        else:
            self.root.destroy()


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--headless":
        parser = argparse.ArgumentParser()
        parser.add_argument("--headless", action="store_true")
        parser.add_argument("--apk", type=Path, required=True)
        parser.add_argument("--output", type=Path, required=True)
        parser.add_argument("--bundle", type=Path, default=default_bundle())
        parser.add_argument("--report", type=Path, required=True)
        args = parser.parse_args()
        try:
            log = create_vpk(args.apk, args.output, args.bundle)
            report = {
                "success": True,
                "vpk_sha256": builder.sha(args.output.read_bytes()),
                "tcl_version": tk.Tcl().eval("info patchlevel"),
                "log": log,
            }
        except Exception as ex:
            report = {"success": False, "error": str(ex)}
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return 0 if report["success"] else 1
    root = tk.Tk()
    App(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
