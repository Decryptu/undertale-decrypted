# Game patch source

`apworld/undertale_beta/data/patch.bsdiff` is built from this folder and the Steam `data.win` (build 4279148). Edit the files here, then rebuild:

```powershell
python tools/build_patch.py
```

| Path | Contents |
|---|---|
| `code/new/*.gml` | Code entries the patch adds, whole: scripts, object events, room instance code |
| `code/changed/*.gmlpatch` | Edits to vanilla code entries. Only the new lines are stored, never vanilla code |
| `manifest.json` | Everything else: game name, new scripts, objects (sprite, parent, flags, events), rooms (new rooms, instances and tiles added, changed or removed) and the pixel and audio assets taken from the donor |
| `donor.bsdiff` | Upstream's patch, used only as the source of the pixel and audio assets listed in the manifest |

## How a build works

`tools/build_patch.py` checks the `data.win` hash and decompiles it with the UndertaleModTool CLI. It applies each `.gmlpatch` to its vanilla entry and adds the new entries. It applies `donor.bsdiff` to get the asset donor, then runs `tools/patch/build.csx`, which appends assets, objects, scripts and rooms in manifest order, so asset indices compiled into code match upstream. It compiles all code and sets object events and instance code from the manifest. To verify, it decompiles the result and compares every code entry, then re-extracts the manifest from the result with `tools/patch/extract.csx` and compares it.

## Editing

- **Change a vanilla code entry:** build once with `--keep` to get the decompiled vanilla code in `local/build/vanilla/CodeEntries/` and the current patched code in `local/build/code/`. Edit the file in `local/build/code/`, then regenerate the patches with `python tools/patch/extract_code.py local/build/vanilla/CodeEntries local/build/code`. The tool rewrites `code/new/` and `code/changed/` from the two folders.
- **Add a code entry:** add `code/new/<name>.gml`. Object events and scripts also need an entry in `manifest.json`.
- **Objects and rooms:** edit `manifest.json`. Add new assets at the end of their list so the indices of existing ones do not move.

### `.gmlpatch` format

```
# vanilla <SHA-256 of the vanilla decompile>
@ <start line> <vanilla lines replaced>
+<new line>
```

Hunks are in order. A count of 0 inserts before the start line. If the vanilla decompile hash differs, the build stops: the patches were made with a specific UndertaleModTool version, given below.

## Requirements

- UndertaleModTool CLI 0.9.2.0 (`UTMT_CLI_v0.9.2.0-Windows.zip` from the [UnderminersTeam/UndertaleModTool](https://github.com/UnderminersTeam/UndertaleModTool/releases/tag/0.9.2.0) releases), unzipped to `local/tools/utmt-cli/`, or pass `--utmt` or set `UTMT_CLI`.
- Python with `bsdiff4`.

## Provenance

Imported from Undertale Beta by Mewlif ([jonloveslegos/Archipelago](https://github.com/jonloveslegos/Archipelago/tree/undertale-beta/worlds/undertale_beta), `worlds/undertale_beta/data/patch.bsdiff`, release `undertale-beta-2.0.0-3.2-fix`, commit `d761399d82480452e3c1c5a420079eef1e18d065`, MIT License, see `apworld/undertale_beta/LICENSE`). `donor.bsdiff` is that file unchanged. The code and manifest were extracted from it with `tools/patch/extract_code.py` and `tools/patch/extract.csx`.

Compared with upstream's patched game, the rebuilt game has identical assets and identical decompiled code. Two harmless differences remain: our compiler records fewer unused local variables, and upstream's game holds a duplicate, unused code entry, `gml_Object_obj_doorXmusicfade_Create_0`.
