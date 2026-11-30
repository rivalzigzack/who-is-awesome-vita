import io
from pathlib import Path
import tempfile
import unittest
import warnings
import zipfile

import bsdiff4
import builder


class BuilderChecks(unittest.TestCase):
    def test_rejects_unsafe_zip_paths(self):
        for name in [
            "../game.droid",
            "/game.droid",
            "C:/game.droid",
            "assets\\game.droid",
        ]:
            with self.subTest(name=name):
                data = io.BytesIO()
                with zipfile.ZipFile(data, "w") as z:
                    entry = zipfile.ZipInfo("placeholder")
                    # Windows ZipInfo normalizes backslashes in its constructor.
                    entry.filename = name
                    z.writestr(entry, b"content")
                data.seek(0)
                with self.assertRaises(ValueError):
                    builder.archive(data)

    def test_rejects_duplicate_zip_entries(self):
        data = io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(data, "w") as z:
                z.writestr("game.droid", b"first")
                z.writestr("game.droid", b"second")
        data.seek(0)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            builder.archive(data)

    def test_bundle_hash_and_containment(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "patch").write_bytes(b"valid")
            self.assertEqual(
                builder.bundle_file(root, "patch", builder.sha(b"valid")), b"valid"
            )
            with self.assertRaisesRegex(ValueError, "checksum"):
                builder.bundle_file(root, "patch", builder.sha(b"corrupted"))
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                builder.bundle_file(root, "../outside", builder.sha(b""))

    def test_wrong_apk_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fake.apk"
            path.write_bytes(b"not the correct Android version")
            with self.assertRaisesRegex(ValueError, "Wrong APK"):
                builder.source(path)

    def test_binary_delta_roundtrip(self):
        source = b"FORM" + bytes(range(256)) * 100
        target = source[:3000] + b"console input" + source[3010:]
        self.assertEqual(bsdiff4.patch(source, bsdiff4.diff(source, target)), target)


if __name__ == "__main__":
    unittest.main()
