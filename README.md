![WHO IS AWESOME](docs/images/menu-banner.png)

# WHO IS AWESOME for PS Vita

An unofficial port of **WHO IS AWESOME** by **AZAMATIKA**, running on [YoYo Loader](https://github.com/Rinnegatamante/yoyoloader_vita).


The Vita version adds button navigation to the menus, keeps touch controls, and uses the game's artwork for LiveArea and the launch screen. This repository contains the VPK builder and the GML changes used for the port.

## Vita changes

- L/R switch menu tabs and characters. The D-pad or left stick moves the selection.
- Cross confirms, Circle goes back, and Start opens settings or pauses.
- Settings keep sound, music, language, and exit. The fullscreen toggle is removed.
- The game uses a 960 × 540 viewport inside the Vita's 960 × 544 display, with its original 384 × 216 camera.
- Per-cell CSV debug logging is removed. Runner logging is off in release builds.

## Windows tool

[Download WHO-VPK-Builder.exe](https://github.com/rivalzigzack/who-is-awesome-vita/releases/latest/download/WHO-VPK-Builder.exe)

1. Open the EXE. Python and command-line tools are not required.
2. Select your **WHO IS AWESOME APK version 1.0.35**.
3. Choose where to save the VPK and click **Create VPK**.

The port template is built into the EXE. You do not need an existing VPK or a separate bundle folder. The tool gets the game's music and other original resources from your APK, applies the port patches, and adds the runner, configuration, and Vita artwork. Existing output files are not overwritten.

## Install

1. Set up **kubridge** and **`libshacccg.suprx`** using the [YoYo Loader setup instructions](https://github.com/Rinnegatamante/yoyoloader_vita#setup-instructions-for-end-users).
2. Copy the built VPK to your Vita and install it with **VitaShell**.
3. Launch **WHO IS AWESOME** from LiveArea.

The title ID is **`WHOA01035`**. A separate YoYo Loader app installation is not required. Updates with the same title ID install over the existing app; back up your saves first.

## Controls

| Input | Action |
| :--- | :--- |
| L / R | Switch menu tabs or characters |
| D-pad / left stick | Move the selection |
| Cross | Confirm / game input during a round |
| Circle | Back / close settings |
| Start | Settings / pause |
| Right stick | Move the cursor |
| Square | Left mouse click |
| Touchscreen | Original touch input |

In the room and table menus, press Up to select a decoration, Left/Right to browse, Cross to confirm, and Down to return to the tabs. Locked items stay locked.

## Status

Local checks cover reproducible output, reference resource matching, invalid APK rejection, output protection, and debug configuration. The packaged EXE creates the same VPK using only the source APK, including when run from a separate directory without external port files.

The reference package has not been launch-tested. Performance and a full playthrough on physical Vita hardware remain unverified.

For a diagnostic build, add `--debug`. The runner writes its log to `ux0:data/gms/shared/yyl.log`.

## Credits

- **AZAMATIKA** — WHO IS AWESOME and all game artwork shown here.
- **Rinnegatamante and contributors** — YoYo Loader.
- **rivalzigzack** — Vita port project and packaging.

Developer notes and source packaging instructions are in [Build details](docs/BUILD.md).

The builder and original patch scripts are available under the [MIT license](LICENSE). The game, its artwork, the runner, and SDK components retain their own licenses. The original APK and system modules are not included. The EXE includes the port runtime and its license.
