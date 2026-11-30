"""Check packaged Windows executables without opening a desktop window."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-exe", type=Path, required=True)
    parser.add_argument("--apk", type=Path, required=True)
    args = parser.parse_args()
    expected = "23e978c6f52cf4988acdd05f712b2f6ffae87f18de66b1045432825d5b6ecee0"
    with tempfile.TemporaryDirectory(prefix="who-exe-check-") as temp:
        root = Path(temp)

        def run(binary, source, output, label, extra=(), success=True):
            report = root / (label + ".json")
            command = [
                str(binary.resolve()),
                "--headless",
                "--apk",
                str(source.resolve()),
                "--output",
                str(output),
                "--report",
                str(report),
                *map(str, extra),
            ]
            process = subprocess.run(command, cwd=root, capture_output=True, timeout=60)
            result = json.loads(report.read_text(encoding="utf-8"))
            assert result["success"] == success, result
            assert (process.returncode == 0) == success, result
            if success:
                assert result["vpk_sha256"] == expected, result

        first = root / "first.vpk"
        second = root / "second.vpk"
        run(args.public_exe, args.apk, first, "first")
        run(args.public_exe, args.apk, second, "second")
        assert first.read_bytes() == second.read_bytes()
        run(
            args.public_exe,
            args.apk,
            first,
            "overwrite",
            success=False,
        )
        assert hashlib.sha256(first.read_bytes()).hexdigest() == expected
        wrong = root / "wrong.apk"
        wrong.write_bytes(b"wrong Android version")
        run(
            args.public_exe,
            wrong,
            root / "wrong.vpk",
            "wrong",
            success=False,
        )
        assert not (root / "wrong.vpk").exists()

    print(
        "PASS: embedded EXE APK-only builds, reproducibility, output protection and APK validation"
    )


if __name__ == "__main__":
    main()
