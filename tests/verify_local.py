"""Check reproducibility and package contents against a reference VPK."""

import argparse
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    command = [
        sys.executable,
        str(root / "builder.py"),
        "build",
        "--apk",
        str(args.apk),
    ]
    with tempfile.TemporaryDirectory() as temp:
        first, second, debug = [
            Path(temp) / n for n in ("first.vpk", "second.vpk", "debug.vpk")
        ]
        for out in (first, second):
            subprocess.run(
                command + ["--output", str(out)], check=True, capture_output=True
            )
        assert first.read_bytes() == second.read_bytes(), "Non-reproducible build"
        digest = hashlib.sha256(first.read_bytes()).hexdigest()
        refused = subprocess.run(
            command + ["--output", str(first)], capture_output=True
        )
        assert (
            refused.returncode != 0
            and hashlib.sha256(first.read_bytes()).hexdigest() == digest
        )
        subprocess.run(
            command + ["--output", str(debug), "--debug"],
            check=True,
            capture_output=True,
        )
        with zipfile.ZipFile(args.reference) as ref, zipfile.ZipFile(
            first
        ) as result, zipfile.ZipFile(debug) as dbg:
            assert set(ref.namelist()) == set(result.namelist()) == set(dbg.namelist())
            for name in ref.namelist():
                if name != "game.apk":
                    assert ref.read(name) == result.read(name), name
                expected = result.read(name)
                if name == "yyl.cfg":
                    expected = expected.replace(b"debugMode=0", b"debugMode=1")
                assert dbg.read(name) == expected, (
                    "Debug changed unexpected entry: " + name
                )
            with zipfile.ZipFile(
                io.BytesIO(ref.read("game.apk"))
            ) as a, zipfile.ZipFile(io.BytesIO(result.read("game.apk"))) as b:
                assert set(a.namelist()) == set(b.namelist())
                for name in a.namelist():
                    assert a.read(name) == b.read(name), name
        print(
            "PASS: deterministic rebuild; exclusive output; exact reference resources; debug-only change"
        )
        print("Release SHA-256:", digest)


if __name__ == "__main__":
    main()
