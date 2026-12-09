"""Generated blocks in a notes page: `<!-- gen:KEY -->` ... `<!-- /gen:KEY -->`, filled by a program, never by hand.

A worked example's numbers are computed by the course's own script (e.g. demo/osc-waves/_build/ch2_paper.py),
which calls fill(); a hand edit inside a block is overwritten on the next run. `--check` mode reports blocks
whose text differs from what the script would write (drift), so a page cannot silently disagree with its
recompute.

Library:
    fill(md_path, {"ex-2-1": markdown, ...}, check=False) -> list of keys that changed (or would change)
    blank(text, keys) -> text with those blocks emptied (used by organizer.py to read a page without its own output)
    keys(text) -> block keys present in a page
"""
from __future__ import annotations

import re
from pathlib import Path

BLOCK_RE = re.compile(r"(<!-- gen:([\w-]+) -->\n)(.*?)(<!-- /gen:\2 -->)", re.S)


def keys(text: str) -> list[str]:
    return [m.group(2) for m in BLOCK_RE.finditer(text)]


def replace(text: str, blocks: dict[str, str]) -> tuple[str, list[str]]:
    changed: list[str] = []
    missing = set(blocks) - set(keys(text))
    if missing:
        raise SystemExit(f"gen_blocks: page has no block for {sorted(missing)} (add the marker pair first)")

    def sub(m: re.Match) -> str:
        k = m.group(2)
        if k not in blocks:
            return m.group(0)
        body = blocks[k].rstrip("\n") + "\n"
        if body != m.group(3):
            changed.append(k)
        return m.group(1) + body + m.group(4)
    return BLOCK_RE.sub(sub, text), changed


def blank(text: str, which: tuple[str, ...]) -> str:
    return BLOCK_RE.sub(lambda m: m.group(1) + m.group(4) if m.group(2) in which else m.group(0), text)


def fill(md_path: Path, blocks: dict[str, str], check: bool = False) -> list[str]:
    raw = md_path.read_text(encoding="utf-8")
    new, changed = replace(raw, blocks)
    if not check and new != raw:
        md_path.write_text(new, encoding="utf-8", newline="\n")
    return changed
