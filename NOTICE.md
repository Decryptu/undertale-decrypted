# Third-party notices

Undertale Decrypted is an unofficial fan project. It is not affiliated with or endorsed by Toby Fox. *UNDERTALE* and its assets belong to its creator. The repository contains no files from the game itself; `patch/` holds the patch's own code and assets, made or gathered by the Undertale Beta authors.

Code is ported file by file from these projects. Each ported Python file names its source in a header.

| Project | License | Used for |
|---|---|---|
| [Undertale Beta](https://github.com/jonloveslegos/Archipelago/tree/undertale-beta/worlds/undertale_beta) by Mewlif (jonloveslegos), release `undertale-beta-2.0.0-3.2-fix`, commit `d761399d82480452e3c1c5a420079eef1e18d065` | MIT | `apworld/undertale_beta/`: world, rules, client and docs. `patch/`: the game patch source (code, objects, rooms, sprites and sound), extracted from the release's `patch.bsdiff` |
| [Archipelago](https://github.com/ArchipelagoMW/Archipelago) | MIT | The world runs inside Archipelago. The tools load its option classes and generator. |
| [UndertaleModTool](https://github.com/UnderminersTeam/UndertaleModTool) 0.9.2.0 CLI | GPL-3.0 | Decompiling and rebuilding the game patch (`tools/build_patch.py`). Used locally, not redistributed |
| [js-yaml](https://github.com/nodeca/js-yaml) 4.1.0 | MIT | Reading imported YAML on the site, loaded from cdnjs |

The upstream world code is covered by Archipelago's MIT License, kept with the world in [`apworld/undertale_beta/LICENSE`](apworld/undertale_beta/LICENSE) and shipped inside the `.apworld`.
