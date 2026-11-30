"""Package the Windows application with an optional embedded port bundle."""

import argparse
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--without-port-bundle", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    kind = "tool-only" if args.without_port_bundle else "public"
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--noupx",
        "--icon",
        "NONE",
        "--name",
        "WHO-VPK-Builder",
        "--distpath",
        str(root / "dist" / kind),
        "--workpath",
        str(root / "build" / kind),
        "--specpath",
        str(root / "build" / kind),
        "--hidden-import",
        "bsdiff4.core",
    ]
    if not args.without_port_bundle:
        bundle = root / "local-bundle"
        if not (bundle / "manifest.json").is_file():
            raise SystemExit("Prepare local-bundle before embedding it.")
        command.extend(["--add-data", f"{bundle}:local-bundle"])
    command.append(str(root / "windows_app.py"))
    subprocess.run(command, cwd=root, check=True)


if __name__ == "__main__":
    main()
