"""Rebuild apworld/undertale_beta/data/patch.bsdiff from patch/ and the Steam data.win.

    python tools/build_patch.py [--data-win PATH] [--utmt PATH] [--out PATH] [--no-verify]

Steps, all in local/build/ (deleted afterwards unless --keep):
1. Check the Steam data.win against the build this patch targets.
2. Decompile it with the UndertaleModTool CLI and apply patch/code/changed/*.gmlpatch;
   add patch/code/new/*.gml.
   `@@DECRYPTED_VERSION@@` in code becomes the version in VERSION.
3. Run tools/patch/build.csx on the Steam data.win (assets from patch/assets).
4. Verify: decompile the result and compare every code entry with step 2,
   re-extract the manifest and compare it with patch/manifest.json, and compare
   the rebuilt pixels and audio with patch/assets.
5. Write patch.bsdiff and data/patch.json (version and the SHA-256 of the
   vanilla and patched data.win, which the client checks).
"""

from __future__ import annotations

import argparse
import filecmp
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import bsdiff4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "patch"))
import gmlpatch  # noqa: E402

STEAM = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Undertale\data.win")
VANILLA_SHA256 = "b718f8223a5bb31979ffeed10be6140c857b882fc0d0462b89d6287ae38c81c7"
UTMT = ROOT / "local" / "tools" / "utmt-cli" / "UndertaleModCli.exe"
PATCH = ROOT / "patch"
OUT = ROOT / "apworld" / "undertale_beta" / "data" / "patch.bsdiff"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def utmt(cli: Path, *args: str, env: dict[str, str] | None = None) -> None:
    run = subprocess.run([str(cli), *args], env={**os.environ, **(env or {})}, stdin=subprocess.DEVNULL,
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = run.stdout + run.stderr
    if run.returncode != 0 or "Script execution failed" in out or "Exception" in out:
        raise SystemExit(f"UndertaleModCli {args[0]} failed:\n{out[-4000:]}")


def dump_code(cli: Path, data: Path, dest: Path) -> Path:
    utmt(cli, "dump", str(data), "-o", str(dest), "-c", "UMT_DUMP_ALL")
    return dest / "CodeEntries"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-win", type=Path, default=STEAM)
    ap.add_argument("--utmt", type=Path, default=Path(os.environ.get("UTMT_CLI", UTMT)))
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--no-verify", action="store_true")
    ap.add_argument("--keep", action="store_true", help="keep local/build/")
    a = ap.parse_args()

    if not a.utmt.exists():
        raise SystemExit(f"UndertaleModTool CLI not found at {a.utmt} (set --utmt or UTMT_CLI)")
    if sha256(a.data_win) != VANILLA_SHA256:
        raise SystemExit(f"{a.data_win} is not the Steam data.win this patch targets (build 4279148, SHA-256 {VANILLA_SHA256[:12]}...)")

    work = ROOT / "local" / "build"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    try:
        vanilla = work / "vanilla.win"
        shutil.copyfile(a.data_win, vanilla)

        print("decompiling vanilla code")
        vcode = dump_code(a.utmt, vanilla, work / "vanilla")
        code = work / "code"
        code.mkdir()
        for p in sorted((PATCH / "code" / "changed").glob("*.gmlpatch")):
            src = vcode / (p.stem + ".gml")
            if not src.exists():
                raise SystemExit(f"{p.name}: no vanilla code entry {src.name}")
            text = gmlpatch.apply(src.read_text(encoding="utf-8"), p.read_text(encoding="utf-8"), p.name)
            (code / src.name).write_text(text, encoding="utf-8", newline="\n")
        for p in sorted((PATCH / "code" / "new").glob("*.gml")):
            if (vcode / p.name).exists():
                raise SystemExit(f"{p.name}: is a vanilla entry, make it a .gmlpatch")
            shutil.copyfile(p, code / p.name)
        for p in code.iterdir():
            text = p.read_text(encoding="utf-8")
            if "@@DECRYPTED_VERSION@@" in text:
                p.write_text(text.replace("@@DECRYPTED_VERSION@@", VERSION), encoding="utf-8", newline="\n")

        print("building")
        built = work / "built.win"
        utmt(a.utmt, "load", str(vanilla), "-s", str(ROOT / "tools" / "patch" / "build.csx"), "-o", str(built), "-f",
             env={"UT_MANIFEST": str(PATCH / "manifest.json"), "UT_CODE": str(code), "UT_ASSETS": str(PATCH / "assets")})

        if not a.no_verify:
            print("verifying code")
            bcode = dump_code(a.utmt, built, work / "built")
            expected = sorted(p.name for p in code.iterdir()) + []
            vnames = {p.name for p in vcode.iterdir()}
            bad = [n for n in expected if not filecmp.cmp(code / n, bcode / n, shallow=False)] if all((bcode / n).exists() for n in expected) else ["missing entries"]
            bad += [p.name for p in vcode.iterdir() if p.name not in {*expected} and not filecmp.cmp(p, bcode / p.name, shallow=False)]
            extra = sorted({p.name for p in bcode.iterdir()} - vnames - set(expected))
            if bad or extra:
                raise SystemExit(f"code differs after compiling: {bad[:10]} extra: {extra[:10]}")
            print("verifying assets")
            manifest = work / "manifest.json"
            utmt(a.utmt, "load", str(vanilla), "-s", str(ROOT / "tools" / "patch" / "extract.csx"),
                 env={"UT_PATCHED": str(built), "UT_MANIFEST_OUT": str(manifest), "UT_ASSETS": str(PATCH / "assets"), "UT_ASSETS_CHECK": "1"})
            if json.loads(manifest.read_text(encoding="utf-8")) != json.loads((PATCH / "manifest.json").read_text(encoding="utf-8")):
                raise SystemExit(f"rebuilt game differs from patch/manifest.json (compare {manifest} with --keep)")

        bsdiff4.file_diff(str(vanilla), str(built), str(a.out))
        info = {"version": VERSION, "vanilla_sha256": VANILLA_SHA256, "patched_sha256": sha256(built)}
        (a.out.parent / "patch.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {a.out} ({a.out.stat().st_size} bytes) and patch.json, version {VERSION}, patched data.win SHA-256 {info['patched_sha256']}")
    finally:
        if not a.keep:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
