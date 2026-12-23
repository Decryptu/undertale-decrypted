# Development

Local setup, tools and conventions. [ROADMAP.md](ROADMAP.md) has what is planned.

## Layout

| Path | Contents |
|---|---|
| `apworld/undertale_beta/` | The Archipelago world and its client, packaged as `undertale_beta.apworld` |
| `apworld/undertale_beta/data/patch.bsdiff` | Binary patch from the Steam `data.win` to the randomizer game, built from `patch/` |
| `patch/` | Game patch source: new GML, edits to vanilla code as `.gmlpatch` (no vanilla code), sprites and sound in `assets/`, objects and rooms in `manifest.json` |
| `VERSION` | The Undertale Decrypted version, shown in game and used for releases |
| `release-notes/` | One Markdown file per release, used as its GitHub release text |
| `site/` | GitHub Pages player hub (static, no build step) |
| `tracker/` | PopTracker pack with Archipelago auto-tracking (`tools/build_tracker.py`) |
| `tests/yamls/` | Player YAMLs that CI and `tools/apworld-test.ps1` generate |
| `tools/` | Packaging, generation tests, schema export, publication checker, save backup, reference fetcher |
| `local/` | Ignored: reference checkouts, save backups, decompiled data |

## How it works

The world (`__init__.py`, `Items.py`, `Locations.py`, `Rules.py`, `er_*.py`) generates the seed. The client (`UndertaleClient.py`, started as **Undertale Beta Client** from the Launcher) does two jobs:

- `/auto_patch [Steam folder]` finds UNDERTALE across Steam libraries (including Windows builds under Proton on Linux/Steam Deck), copies the game into `Utils.user_path("Undertale")`, removes `steam_api.dll`, replaces `UNDERTALE.exe` with `UNDERTALEAP.exe` and applies `patch.bsdiff` to `data.win` with `bsdiff4`. `/launch` starts the patched copy directly (using Proton or Wine on Linux).
- While connected, it exchanges lowercase files with the patched game in `%LOCALAPPDATA%\UNDERTALEAP` (or the detected Steam Proton compatdata prefix on Linux, overridable with `/savepath`): the client writes received items (`items.itsem`), the route (`<route>.route`) and option files from slot data (`*.flag`, `doorlock.locked`, `hub_shop_cost`, ...) atomically; the game writes checked locations to `check.spot` (one number per line, location ID minus 12000) and `doorcheck.doorspot`, goals as `*victory` files, and the optional SAVE point, mini-boss, monster and visit checks to `ap_events.txt` (one event such as `Save room_ruins1` per line; `EVENT_LOCATIONS` in `Locations.py` maps them to locations, and the client ignores those the seed does not have). `ap_modifiers.txt` holds the encounter, gold, enemy damage, walking speed and enemy HP percentages, `ap_music.map` the shuffled songs, and an `ap_*.traplink` file the item ID of a linked trap. The F6 tracker reads `ap_tracker.txt`; `tracker_logic.py` rebuilds the slot's world from its slot data to tell which checks are in logic. The F7 chat reads `ap_chat.txt` and appends what the player types to `ap_say.txt`. The client deletes its exchange files when it connects or loses the connection, and first keeps the checks and goals in them to send after reconnecting to the same slot. `/resync` re-syncs items and checked locations.
- The route helper (`scr_ap_route_*` in `patch/code/new/`) runs in the game alone, without the client. `scr_ap_route_build(area)` lists one area from save flags; the ROUTE menu page and the corner popup both draw that list. It keeps its state in the save's `global.custom_savedata`: 800 to 899 for checks 67000 to 67099, 900 for the chosen route, 911 to 918 for beaten mini-bosses. The popup setting is in `config.ini`, section `RouteHelper`.
- Per-seed save isolation stores each `(seed, team, slot)` profile under `%LOCALAPPDATA%\UNDERTALEAP\_ap_profiles\` and automatically swaps active player save files when switching rooms (backing up pre-existing untracked saves into `_ap_profiles\_backups\`; if the slot already has checks, those saves also become its profile). Manage profiles with `/profiles`, `/backup_save [label]`, and `/save_isolation`.

The old core world (`game: Undertale`, still in Archipelago 0.6.8) patches `Utils.user_path("Undertale")` and uses `%LOCALAPPDATA%\UNDERTALE`, the vanilla save folder.

## Requirements

- Windows 10/11 and UNDERTALE on Steam (`C:\Program Files (x86)\Steam\steamapps\common\Undertale`, app 391540).
- Python 3.12 from the `py` launcher (the test checkout) and Python 3.12+ for the tools, with `bsdiff4` to test the patch.
- Archipelago 0.6.8 or newer installed for manual play tests.

## First-time setup

```powershell
git config core.hooksPath .githooks
pwsh tools/fetch-references.ps1
pwsh tools/backup-saves.ps1
```

`fetch-references.ps1` clones upstream's `undertale-beta` branch and Archipelago 0.6.8's `worlds/undertale` into `local/reference/`.

## Build and test

```powershell
python tools/build_apworld.py                      # dist/undertale_beta.apworld
pwsh tools/apworld-test.ps1                        # each tests/yamls file solo, then all in one multiworld
pwsh tools/apworld-test.ps1 -Only genocide         # a subset
pwsh tools/apworld-test.ps1 -Yaml <file.yaml>      # an extra YAML, for example a site export
pwsh tools/apworld-test.ps1 -Tests                 # also Archipelago's generic world tests
```

The first `apworld-test.ps1` run clones Archipelago 0.6.8 into `%LOCALAPPDATA%\undertale-decrypted\archipelago` with a Python 3.12 virtualenv. Each run copies the world into its `worlds/`, removes every other game, generates with seed `12345` and deletes the output. CI (`.github/workflows/apworld.yml`) does the same on Linux and uploads the `.apworld`.

To test in game, install `dist/undertale_beta.apworld` in your Archipelago, run `/auto_patch` in the Undertale Beta Client, and play the patched copy. Back up saves first with `tools/backup-saves.ps1` (copies `%LOCALAPPDATA%\UNDERTALE` and `UNDERTALEAP` into `local/saves/<timestamp>/`).

## Game patch

```powershell
python tools/build_patch.py               # rebuild and verify apworld/undertale_beta/data/patch.bsdiff
python tools/build_patch.py --keep        # keep local/build/ (decompiled vanilla and patched code)
```

Needs the UndertaleModTool CLI 0.9.2.0 in `local/tools/utmt-cli/` and the Steam `data.win`. [patch/README.md](patch/README.md) covers the format and how to edit it. The build verifies its result and stops on any drift. Commit `patch/`, the rebuilt `patch.bsdiff` and `patch.json` together. The client checks the hashes in `patch.json` before and after patching, and warns on connect when the game in its `Undertale` folder is another build.

## Player hub

```powershell
python -m http.server 8767 --directory site
```

Open <http://localhost:8767/>. Pushing to `main` deploys `site/` through `.github/workflows/pages.yml`.

- `index.html` and `setup.js`: the setup decision tree (solo, host or join; archipelago.gg, this PC or own server; Windows or Linux; first time or returning) and the checklist it builds. Answers and ticks are stored in `localStorage`.
- `yaml.html` and `yaml.js`: the YAML generator. It reads `yaml-schema.json`, offers presets, dims options that have no effect with the current route, checks conflicts, imports YAMLs (weighted values, old core `Undertale` YAMLs) and exports changes only or every option.
- `locations.html`, `locations.js` and `tracker.js`: interactive Underground room atlas and live Archipelago tracker (read-only WebSocket connection + spoiler log parser), reading `locations-data.json` (from `python tools/export_locations.py`) and `assets/maps/maps_meta.json` + `underground.png` (from `python tools/extract_map_geometry.py` and `python tools/render_maps.py`).
- `world.json`: the release the site links to, its Archipelago version and checksum.

The YAML generator uses `world.json` to show options supported by the published release. Open `yaml.html?preview=1` to configure a development build with options slated for a later release.

Re-export the schema whenever `Options.py` changes. It loads the option classes with Archipelago's own `Options` module, so run it with the test checkout's Python. Groups and presets live in the world's `option_groups.py`, which Archipelago's own option pages use too. Route conditions and preset descriptions live in the exporter. A new option fails the export until it is placed in a group.

```powershell
$py = "$env:LOCALAPPDATA\undertale-decrypted\archipelago\.venv\Scripts\python.exe"
& $py tools/export_yaml_schema.py
& $py tools/export_yaml_schema.py --check
python tools/export_locations.py --check
python tools/build_tracker.py --check
```

The site is a game UI: black screen, white dialogue boxes, orange battle-menu buttons, the red SOUL as cursor and checkbox mark, an HP bar for progress. Reuse the components and tokens in `site/style.css`. No game art is used: the SOUL is drawn in the page.

## Game files and saves

- Never commit or publish `data.win`, other game files, decompiled game code or saves. They stay in `local/`.
- The patched copy lives in the Archipelago folder, never in the Steam install. Steam's **Verify integrity of game files** restores a modified Steam copy.
- Save folders: `%LOCALAPPDATA%\UNDERTALE` (vanilla and the old core world) and `%LOCALAPPDATA%\UNDERTALEAP` (Undertale Beta).

## Releases

1. Set the version in `VERSION`, run `python tools/build_patch.py` (the version is in the game and `patch.json`), run `python tools/build_tracker.py --sync` (the version is in the pack manifest) and write `release-notes/<version>.md`.
2. Run `python tools/build_apworld.py` and put the version, download URL (`https://github.com/Decryptu/undertale-decrypted/releases/download/v<version>/undertale_beta.apworld`) and SHA-256 of `dist/undertale_beta.apworld` in `site/world.json`. The archive is reproducible, so CI builds the same bytes.
3. Merge to `main`, then push the tag `v<version>` on that commit. `.github/workflows/release.yml` checks that the tag, `VERSION`, `patch.json` and `site/world.json` agree, rebuilds the world, checks its checksum and publishes the release with the `.apworld` and a `.sha256` file.

## Conventions

- Branches: `feature/<task>`. Commit messages are plain, imperative and human-written; the hooks reject tool or vendor names and co-author trailers. Check PR and release text with `python tools/check_public_metadata.py --text "<text>"`.
- Release titles are `Undertale Decrypted <version>`, the tag without its leading `v`. Check with `python tools/check_public_metadata.py --release v1.0.0 "Undertale Decrypted 1.0.0"`.
- Ported files start with a comment naming the upstream repository, path, commit and license.
- Start with the smallest test that exercises a change and say what was verified.
- Update docs when commands, interfaces or behavior change; update `ROADMAP.md` when a roadmap item changes.
