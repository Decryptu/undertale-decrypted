# Game patch source

`apworld/undertale_beta/data/patch.bsdiff` is built from this folder and the Steam `data.win` (build 4279148). Edit the files here, then rebuild:

```powershell
python tools/build_patch.py
```

| Path | Contents |
|---|---|
| `code/new/*.gml` | Code entries the patch adds, whole: scripts, object events, room instance code |
| `code/changed/*.gmlpatch` | Edits to vanilla code entries. Only the new lines are stored, never vanilla code |
| `assets/` | Pixel and audio assets the patch adds or replaces: `sprites/<name>_<frame>.png`, `masks/<name>_<frame>.png` (collision masks), `backgrounds/<name>.png`, `sounds/<file>` |
| `manifest.json` | Everything else: game name, sprite, background and sound properties, new scripts, objects (sprite, parent, flags, events), rooms (new rooms, instances and tiles added, changed or removed) |

The version shown on the title menu comes from `VERSION` at the repository root: `@@DECRYPTED_VERSION@@` in code is replaced at build time. The build also writes `apworld/undertale_beta/data/patch.json` with the version and the SHA-256 of the vanilla and patched `data.win`, which the client checks.

## How a build works

`tools/build_patch.py` checks the `data.win` hash and decompiles it with the UndertaleModTool CLI. It applies each `.gmlpatch` to its vanilla entry and adds the new entries. It then runs `tools/patch/build.csx`, which packs the images from `assets/` onto new texture pages and appends sprites, backgrounds, sounds, objects, scripts and rooms in manifest order, so asset indices compiled into code match upstream. It compiles all code and sets object events and instance code from the manifest. To verify, it decompiles the result and compares every code entry. It then re-extracts the manifest with `tools/patch/extract.csx`, compares it, and compares every rebuilt image and sound with `assets/`.

## Editing

- **Change a vanilla code entry:** build once with `--keep` to get the decompiled vanilla code in `local/build/vanilla/CodeEntries/` and the current patched code in `local/build/code/`. Edit the file in `local/build/code/`, then regenerate the patches with `python tools/patch/extract_code.py local/build/vanilla/CodeEntries local/build/code`. The tool rewrites `code/new/` and `code/changed/` from the two folders.
- **Add a code entry:** add `code/new/<name>.gml`. Object events and scripts also need an entry in `manifest.json`.
- **Objects and rooms:** edit `manifest.json`. Add new assets at the end of their list so the indices of existing ones do not move.
- **Sprites, backgrounds and sounds:** edit or add the files in `assets/` and their entries in `manifest.json`. A frame image is the whole sprite frame (sprite width by height); a mask is black and white at the same size.

### Door locks

Every door trigger creates an `obj_lockbox_wall`, which blocks the way while its lock is in `doorlock.locked`. `scr_ap_lock_layout` groups the walls of one exit, so only one lock is drawn per exit, and picks its look:

- **Barrier** (`spr_ap_barrier`) with a chain and padlock. Frames 0 to 6 are Ruins, Snowdin, Waterfall, Hotland, CORE, New Home and wooden interiors; frame 7 is the second CORE frame. Each frame holds a wide wall (40x28 at 0,0, its middle 20 pixels repeat) and a tall wall (20x48 at 40,0, same).
- **Padlock only** (`spr_ap_lock`) on doors drawn in the wall. The script lists these exits.

`spr_lockbox` is only the collision mask now. New code entries cannot have comments: the build compares them with their decompiled form.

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

Imported from Undertale Beta by Mewlif ([jonloveslegos/Archipelago](https://github.com/jonloveslegos/Archipelago/tree/undertale-beta/worlds/undertale_beta), `worlds/undertale_beta/data/patch.bsdiff`, release `undertale-beta-2.0.0-3.2-fix`, commit `d761399d82480452e3c1c5a420079eef1e18d065`, MIT License, see `apworld/undertale_beta/LICENSE`). The code, manifest and assets were extracted from it with `tools/patch/extract_code.py` and `tools/patch/extract.csx`.

Compared with upstream's patched game, the import rebuilt identical assets (pixels, masks, audio, objects, rooms) and identical decompiled code. Our changes since then are in the Git history of this folder. Two harmless differences remain: our compiler records fewer unused local variables, and upstream's game holds a duplicate, unused code entry, `gml_Object_obj_doorXmusicfade_Create_0`. Images are packed whole, so texture pages differ from upstream's layout.
