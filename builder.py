"""Create a WHO IS AWESOME Vita package from APK 1.0.35 and a port bundle."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile
import zipfile

APK_SHA256 = "4a1ccd6249dc31caf4ef6dba81c9cf809e427528dfdef8aab5f7b594ba2253ea"
REFERENCE_SHA256 = "6a36af646fe18b6bb2785181717359347bc7018e12866750c06eb4cd65e538d7"
LOADER_SHA256 = "bc7d582eea633a5b99c7cf512820bb25db562f609630b5e56563d6eef59101c9"
DEFAULT_BUNDLE = Path(__file__).resolve().parent / "local-bundle"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def archive(path) -> zipfile.ZipFile:
    z = zipfile.ZipFile(path)
    try:
        names = z.namelist()
        require(len(names) == len(set(names)), "Duplicate ZIP paths")
        for entry in z.infolist():
            name = entry.orig_filename
            p = PurePosixPath(name)
            require(
                not p.is_absolute()
                and ".." not in p.parts
                and "\\" not in name
                and ":" not in name
                and "\x00" not in name,
                "Unsafe ZIP path: " + name,
            )
        require(z.testzip() is None, "ZIP checksum failure")
    except Exception:
        z.close()
        raise
    return z


def source(path: Path) -> zipfile.ZipFile:
    require(
        sha(path.read_bytes()) == APK_SHA256,
        "Wrong APK. Required: WHO.IS.AWESOME.ver.1.0.35.apk (see README SHA-256).",
    )
    return archive(path)


def bsdiff():
    try:
        import bsdiff4

        return bsdiff4
    except ImportError as ex:
        raise ValueError(
            "Install dependencies: python -m pip install -r requirements.txt"
        ) from ex


def prepare(args) -> None:
    require(
        not args.bundle.exists(),
        "Bundle already exists; choose another --bundle directory.",
    )
    require(
        sha(args.template.read_bytes()) == REFERENCE_SHA256,
        "Unsupported reference VPK. See docs/PROJECT.md for the required SHA-256.",
    )
    delta = bsdiff()
    args.bundle.parent.mkdir(parents=True, exist_ok=True)
    with source(args.apk) as apk, archive(args.template) as vpk:
        require(sha(vpk.read("eboot.bin")) == LOADER_SHA256, "Unexpected loader")
        with archive(io.BytesIO(vpk.read("game.apk"))) as payload:
            with tempfile.TemporaryDirectory(
                dir=args.bundle.parent, prefix=".prepare-"
            ) as scratch:
                stage = Path(scratch) / "bundle"
                stage.mkdir()
                manifest = {
                    "format": 2,
                    "apk_sha256": APK_SHA256,
                    "reference_vpk_sha256": REFERENCE_SHA256,
                    "payload": [],
                    "resources": [],
                }
                for i, name in enumerate(payload.namelist()):
                    data = payload.read(name)
                    item = {"name": name, "sha256": sha(data)}
                    require(
                        name in apk.namelist(),
                        "Payload entry absent in source APK: " + name,
                    )
                    original = apk.read(name)
                    if original != data:
                        patch_name = f"patches/{i:04d}.bsdiff"
                        patch = delta.diff(original, data)
                        dest = stage / patch_name
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(patch)
                        item.update(patch=patch_name, patch_sha256=sha(patch))
                    manifest["payload"].append(item)
                for i, name in enumerate(vpk.namelist()):
                    if name == "game.apk":
                        continue
                    data = vpk.read(name)
                    item = {"name": name, "sha256": sha(data)}
                    if name in payload.namelist() and payload.read(name) == data:
                        item["payload"] = name
                    else:
                        filename = f"resources/{i:04d}.bin"
                        dest = stage / filename
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(data)
                        item["file"] = filename
                    manifest["resources"].append(item)
                (stage / "manifest.json").write_text(
                    json.dumps(manifest, indent=2), encoding="utf-8"
                )
                stage.rename(args.bundle)
    print("Prepared local bundle:", args.bundle)


def bundle_file(bundle: Path, name: str, expected: str) -> bytes:
    root = bundle.resolve()
    path = (root / name).resolve()
    require(path.is_relative_to(root), "Unsafe bundle path")
    data = path.read_bytes()
    require(sha(data) == expected, "Bundle checksum mismatch: " + name)
    return data


def write_entry(z: zipfile.ZipFile, name: str, data: bytes, compression: int) -> None:
    entry = zipfile.ZipInfo(name, (2022, 1, 1, 0, 0, 0))
    entry.compress_type = compression
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    z.writestr(entry, data)


def build(args) -> None:
    require(not args.output.exists(), "Output already exists; choose a new filename.")
    manifest = json.loads((args.bundle / "manifest.json").read_text(encoding="utf-8"))
    require(
        manifest["format"] in (1, 2)
        and manifest["apk_sha256"] == APK_SHA256
        and manifest["reference_vpk_sha256"] == REFERENCE_SHA256,
        "Unsupported bundle",
    )
    delta = bsdiff()
    expected = {}
    external_names = {
        item["payload"] for item in manifest["resources"] if "payload" in item
    }
    external_data = {}
    with source(args.apk) as apk:
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as z:
            for item in manifest["payload"]:
                data = apk.read(item["name"])
                if "patch" in item:
                    patch = bundle_file(
                        args.bundle, item["patch"], item["patch_sha256"]
                    )
                    data = delta.patch(data, patch)
                require(
                    sha(data) == item["sha256"],
                    "Patched entry mismatch: " + item["name"],
                )
                if item["name"] in external_names:
                    external_data[item["name"]] = data
                write_entry(z, item["name"], data, zipfile.ZIP_STORED)
        resources = {}
        for item in manifest["resources"]:
            if "payload" in item:
                require(
                    item["payload"] in external_data,
                    "Missing APK resource: " + item["payload"],
                )
                data = external_data[item["payload"]]
            else:
                data = bundle_file(args.bundle, item["file"], item["sha256"])
            require(sha(data) == item["sha256"], "Resource mismatch: " + item["name"])
            resources[item["name"]] = data
    require(sha(resources["eboot.bin"]) == LOADER_SHA256, "Loader changed")
    require(b"debugMode=0" in resources["yyl.cfg"], "Unexpected release configuration")
    if args.debug:
        resources["yyl.cfg"] = resources["yyl.cfg"].replace(
            b"debugMode=0", b"debugMode=1"
        )
    resources["game.apk"] = payload.getvalue()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        dir=args.output.parent, prefix=".build-"
    ) as scratch:
        temporary = Path(scratch) / "result.vpk"
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for name in sorted(resources):
                write_entry(z, name, resources[name], zipfile.ZIP_DEFLATED)
                expected[name] = sha(resources[name])
        with archive(temporary) as result:
            for name, digest in expected.items():
                require(
                    sha(result.read(name)) == digest,
                    "Output verification failed: " + name,
                )
            with archive(io.BytesIO(result.read("game.apk"))) as inner:
                for item in manifest["payload"]:
                    require(
                        sha(inner.read(item["name"])) == item["sha256"],
                        "APK verification failed",
                    )
        with args.output.open("xb") as out, temporary.open("rb") as inp:
            shutil.copyfileobj(inp, out)
    report = {
        "apk_sha256": APK_SHA256,
        "reference_vpk_sha256": REFERENCE_SHA256,
        "vpk_sha256": sha(args.output.read_bytes()),
        "debug": args.debug,
        "all_resource_hashes_verified": True,
        "runtime_tested": False,
        "hardware_tested": False,
    }
    print(json.dumps(report, indent=2))
    print("Built:", args.output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="Import port resources from the reference VPK")
    p.add_argument("--apk", type=Path, required=True)
    p.add_argument("--template", type=Path, required=True)
    p.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    p.set_defaults(run=prepare)
    p = sub.add_parser(
        "build", help="Build a VPK from the exact source APK and local bundle"
    )
    p.add_argument("--apk", type=Path, required=True)
    p.add_argument("--output", type=Path, default=Path("dist/WHO-IS-AWESOME-PSV.vpk"))
    p.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    p.add_argument("--debug", action="store_true")
    p.set_defaults(run=build)
    args = parser.parse_args()
    try:
        args.run(args)
        return 0
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as ex:
        print("ERROR:", ex, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
