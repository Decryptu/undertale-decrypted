"""Turn two code dumps (vanilla, patched) into patch/code.

New code entries are copied whole to patch/code/new/. Changed vanilla entries
become .gmlpatch files in patch/code/changed/ that hold only the new lines.

    python tools/patch/extract_code.py <vanilla CodeEntries> <patched CodeEntries> [patch dir]
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import gmlpatch  # noqa: E402


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> None:
    vanilla, patched = Path(sys.argv[1]), Path(sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).resolve().parents[2] / "patch"
    new_dir, changed_dir = out / "code" / "new", out / "code" / "changed"
    for d in (new_dir, changed_dir):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    missing = sorted(p.name for p in vanilla.glob("*.gml") if not (patched / p.name).exists())
    if missing:
        raise SystemExit(f"patched dump lacks vanilla entries: {missing[:5]}")
    added = changed = 0
    for p in sorted(patched.glob("*.gml")):
        text = read(p)
        v = vanilla / p.name
        if not v.exists():
            (new_dir / p.name).write_text(text, encoding="utf-8", newline="\n")
            added += 1
            continue
        base = read(v)
        if base == text:
            continue
        patch = gmlpatch.make(base, text)
        assert gmlpatch.apply(base, patch, p.name) == text, p.name
        (changed_dir / (p.stem + ".gmlpatch")).write_text(patch, encoding="utf-8", newline="\n")
        changed += 1
    print(f"{added} new, {changed} changed")


if __name__ == "__main__":
    main()
