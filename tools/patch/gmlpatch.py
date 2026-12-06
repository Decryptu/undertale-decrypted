"""Line edits on decompiled GML that never store vanilla text.

A `.gmlpatch` file holds the edits to one vanilla code entry as zero-context
hunks. A hunk names the vanilla lines it replaces by position only and carries
the new lines; removed vanilla lines are not written down. The first line pins
the SHA-256 of the vanilla decompile the positions refer to, so a different
decompiler or game build fails loudly instead of corrupting code.

    # vanilla <sha256>
    @ <start> <count>
    +<new line>
    ...

`start` is 1-based. `count` vanilla lines starting there are replaced by the
`+` lines that follow (count 0 inserts before `start`).
"""

from __future__ import annotations

import difflib
import hashlib


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split(text: str) -> list[str]:
    return text.split("\n")


def make(vanilla: str, patched: str) -> str:
    a, b = split(vanilla), split(patched)
    out = [f"# vanilla {sha256(vanilla)}"]
    matcher = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        out.append(f"@ {i1 + 1} {i2 - i1}")
        out.extend("+" + line for line in b[j1:j2])
    return "\n".join(out) + "\n"


def apply(vanilla: str, patch: str, name: str = "?") -> str:
    lines = patch.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    header = lines[0].split()
    if header[:2] != ["#", "vanilla"] or len(header) != 3:
        raise ValueError(f"{name}: missing '# vanilla <sha256>' header")
    if sha256(vanilla) != header[2]:
        raise ValueError(f"{name}: vanilla decompile differs from the one this patch was made against")
    a = split(vanilla)
    hunks: list[tuple[int, int, list[str]]] = []
    for line in lines[1:]:
        if line.startswith("@ "):
            _, start, count = line.split()
            hunks.append((int(start) - 1, int(count), []))
        elif line.startswith("+") and hunks:
            hunks[-1][2].append(line[1:])
        else:
            raise ValueError(f"{name}: bad line {line!r}")
    out: list[str] = []
    pos = 0
    for start, count, new in hunks:
        if start < pos or start + count > len(a):
            raise ValueError(f"{name}: hunk at line {start + 1} out of order or range")
        out.extend(a[pos:start])
        out.extend(new)
        pos = start + count
    out.extend(a[pos:])
    return "\n".join(out)
