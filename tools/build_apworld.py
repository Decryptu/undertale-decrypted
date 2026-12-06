"""Package apworld/undertale_beta as an .apworld, or copy it into an Archipelago checkout.

    python tools/build_apworld.py                      # dist/undertale_beta.apworld
    python tools/build_apworld.py out/world.apworld    # another archive path
    python tools/build_apworld.py --dir <ap>/worlds/undertale_beta

The archive's archipelago.json gets the packaging fields Archipelago 0.6.8 writes
(`version`, `compatible_version`), so it matches what the Archipelago launcher would export.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "apworld" / "undertale_beta"
PACKAGE = WORLD.name
# Archipelago's APWorld container version (worlds/Files.py, APWorldContainer).
CONTAINER_VERSION = 7
SKIP_DIRS = {"__pycache__", ".pytest_cache"}


def world_files(*, include_tests: bool = False) -> list[Path]:
    skip = SKIP_DIRS if include_tests else (SKIP_DIRS | {"test"})
    files = []
    for path in sorted(WORLD.rglob("*"), key=lambda p: p.relative_to(WORLD).as_posix()):
        if path.is_dir() or any(part in skip for part in path.parts):
            continue
        if path.suffix in {".pyc", ".pyo"}:
            continue
        files.append(path)
    return files


def manifest() -> dict:
    data = json.loads((WORLD / "archipelago.json").read_text(encoding="utf-8"))
    data["compatible_version"] = CONTAINER_VERSION
    data["version"] = CONTAINER_VERSION
    return data


def build_archive(target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    # Stored entries with a fixed date, so the same sources give the same bytes on
    # any machine and site/world.json can name the checksum before CI builds it.
    with zipfile.ZipFile(target, "w", zipfile.ZIP_STORED) as archive:
        for path in world_files():
            name = f"{PACKAGE}/{path.relative_to(WORLD).as_posix()}"
            if path.name == "archipelago.json" and path.parent == WORLD:
                data = json.dumps(manifest()).encode("utf-8")
            else:
                data = path.read_bytes()
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.create_system = 3  # Unix on every OS, for identical bytes
            archive.writestr(info, data)
    print(f"Wrote {target} ({target.stat().st_size} bytes, world {manifest()['world_version']})")


def copy_dir(target: Path) -> None:
    if target.exists():
        shutil.rmtree(target)
    for path in world_files(include_tests=True):
        out = target / path.relative_to(WORLD)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, out)
    print(f"Copied the world into {target}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("archive", nargs="?", type=Path, default=ROOT / "dist" / f"{PACKAGE}.apworld")
    parser.add_argument("--dir", type=Path, help="copy the world folder here instead of building an archive")
    args = parser.parse_args()
    if args.dir:
        copy_dir(args.dir)
    else:
        build_archive(args.archive)
    return 0


if __name__ == "__main__":
    sys.exit(main())
