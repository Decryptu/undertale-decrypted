"""Remove every game but Undertale Beta from an Archipelago checkout used for testing.

Archipelago's generic tests run against every installed world, so another game's random
fill failure would fail our checks. Kept: `generic` (Archipelago's own world), `apquest`
(test/general/test_options.py uses it by name), `undertale_beta`, and the shared libraries
whose folder starts with `_`.

    python tools/prune_worlds.py <archipelago checkout>
"""
import shutil
import sys
from pathlib import Path

KEEP = {"generic", "apquest", "undertale_beta"}

worlds = Path(sys.argv[1]) / "worlds"
if not (worlds / "undertale_beta").is_dir():
    sys.exit(f"{worlds / 'undertale_beta'} is missing: copy the world in first")
for entry in worlds.iterdir():
    if entry.name in KEEP or entry.name.startswith(("_", ".")):
        continue
    if entry.is_dir():
        shutil.rmtree(entry)
    elif entry.suffix == ".apworld":
        entry.unlink()
