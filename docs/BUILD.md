# Build details

## Local bundle

`prepare` checks the exact source APK and reference VPK, then creates `local-bundle`. Changed APK entries are stored as BSDIFF patches against the original files. Runtime, configuration, and artwork entries are stored as resources with SHA-256 hashes. Music, TSV, and options files that also exist in the patched APK are referenced there rather than duplicated in the bundle. Bundle format 2 implements these references; format 1 remains readable. The input archives are left unchanged.

`build` applies those patches to your APK, checks each result, and writes `game.apk` with uncompressed entries. The outer VPK uses ZIP Deflate. Entry order, timestamps, and permissions are fixed; repeated builds in the same environment produce identical files.

Every build uses a fresh temporary directory. The completed temporary VPK is verified before the destination is created. Existing output is not overwritten. The JSON report printed to the terminal records the output hash; runtime and hardware testing are marked `false`.

## GML changes

The `patches` directory contains the UndertaleModTool scripts and menu GML. They change the camera setup, CSV logging, controls, and settings menu. To run them, use a compatible UndertaleModCli with UndertaleModLib and Underanalyzer, from this repository's root:

```powershell
UndertaleModCli.exe load original-game.droid -s patches/patch_who_vita.csx -o game-vita.droid
UndertaleModCli.exe load game-vita.droid -s patches/patch_who_controls.csx -o game-controls.droid
```

Extract `original-game.droid` from `assets/game.droid` in your APK. These scripts cover the GML changes; they do not recreate the reference VPK's artwork or its three modified TSV tables. The standard builder uses the prepared local bundle to preserve the complete reference.

## Custom paths and logging

```powershell
python builder.py prepare --apk "game.apk" --template "WHO-IS-AWESOME-PSV.vpk" --bundle "D:/WHO-bundle"
python builder.py build --apk "game.apk" --bundle "D:/WHO-bundle" --output "dist/WHO-debug.vpk" --debug
```

APK filenames can differ; the file contents must match the required SHA-256. `--debug` changes only `debugMode=0` to `debugMode=1`. The runtime log is written to `ux0:data/gms/shared/yyl.log`.

## Checks

```powershell
python -m unittest discover -s tests -v
python tests/verify_local.py --apk "game.apk" --reference "WHO-IS-AWESOME-PSV.vpk"
python tests/verify_windows.py --public-exe "dist/public/WHO-VPK-Builder.exe" --apk "game.apk"
```

Unit tests use synthetic data. The integration check needs your own game files and a prepared bundle; it verifies reproducibility, reference contents, output protection, and debug configuration. A GitHub Actions example is provided in `github-checks.yml.example`; it is not enabled.

The local bundle, binary patches, APKs, VPKs, logs, and crash dumps are excluded from Git. The release EXE embeds the minimal port bundle. The runner's source and license are available from [YoYo Loader](https://github.com/Rinnegatamante/yoyoloader_vita).


## Packaging the Windows application

The window in `windows_app.py` runs `builder.py` on a worker thread. The release EXE contains a minimal port bundle: the runner, configuration, Vita artwork, and patches. Music and other original resources come from the supplied APK. The complete APK is not embedded.

Prepare `local-bundle` first, then package the application:

```powershell
python -m pip install -r requirements.txt pyinstaller==6.22.3
python package_windows.py
```

The result is `dist/public/WHO-VPK-Builder.exe`. It includes Python, Tk, the patch library, and the port bundle. No reference VPK or external bundle is required when running this EXE. `--without-port-bundle` produces a development-only executable under `dist/tool-only`.

The EXE has a headless test entry point that does not launch the game or create a desktop window:

```powershell
WHO-VPK-Builder.exe --headless --apk "game.apk" --output "test.vpk" --report "test.json"
python tests/verify_windows.py --public-exe "dist/public/WHO-VPK-Builder.exe" --apk "game.apk"
```

Use a process API that waits for GUI executables to exit, such as `subprocess.run`, when automating checks. See the [PyInstaller packaging documentation](https://pyinstaller.org/en/stable/usage.html) for the one-file and windowed options.
