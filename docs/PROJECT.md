# Project details

Reference checked on November 30, 2026.

| File | SHA-256 |
| :--- | :--- |
| `WHO.IS.AWESOME.ver.1.0.35.apk` | `4a1ccd6249dc31caf4ef6dba81c9cf809e427528dfdef8aab5f7b594ba2253ea` |
| `WHO-IS-AWESOME-PSV.vpk` | `6a36af646fe18b6bb2785181717359347bc7018e12866750c06eb4cd65e538d7` |
| Patched `game.droid` | `0fe63e449b1426a512efcf00a711235900e36da07fe044fc412441e3afd9bef2` |
| `eboot.bin` | `bc7d582eea633a5b99c7cf512820bb25db562f609630b5e56563d6eef59101c9` |

The reference VPK is 44,119,211 bytes and contains 21 entries. Its title ID is `WHOA01035`.

## Package contents

Four entries in the packaged APK differ from the Android original: `assets/game.droid` and the three `tsv_tr_text_*.tsv` tables. All other packaged APK entries match the source. The builder preserves all four changes.

The outer package contains the runner, configuration, icon, pic0, LiveArea assets, and external copies of streaming OGG files, TSV tables, and `options.ini`. Each is copied unchanged from the reference, except `yyl.cfg` when building with `--debug`.

The standalone runner is the project's existing build based on YoYo Loader revision `9a90f4`, including its app0 path fix. Its exact binary is identified by the hash above.

## Display and configuration

Window: 960 × 544. Viewport: 960 × 540. Original game camera: 384 × 216.

```ini
winMode=1
noSplash=1
doubleBuffering=1
debugMode=0
```

The menu fullscreen setting and per-cell CSV debug logging were removed by the GML patches.

## Verification

Local builder tests and reference resource comparisons passed. A rebuilt release has SHA-256 `23e978c6f52cf4988acdd05f712b2f6ffae87f18de66b1045432825d5b6ecee0` in the tested environment. The ZIP container differs from the reference, while its game and resource contents match.

Vita3K checks on the preceding build covered menu navigation and round transitions. The reference package listed above has not been launch-tested. Physical Vita performance, long sessions, and a full playthrough have not been verified.

## Embedded Windows template

The release executable includes 2,713,199 bytes of port template data (manifest, patches, runtime, configuration, and artwork). Ten outer VPK resources are taken from the reconstructed APK, including the music files. The resulting VPK matches the reference resources and retains the verified release hash. No reference VPK is required by the Windows application.
