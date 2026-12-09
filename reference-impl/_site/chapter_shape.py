"""Chapter-note structure contract: the one form every tool that reads a chapter page relies on.

Why (user 2026-12-08, quote: 「怎麼會有一個工具出的項目多個格式? 難道每個科目各自獨立? 這不應該 要先修」):
chapter notes are hand-written Markdown, and each format rule (equation numbering, section ids, the four-slot
一句話收斂) was added in prose with "older pages are not retrofitted" and no check across pages. Three forms of
equation numbering, two of section ids and three of the closing slot coexisted, and organizer_figs.py read only
the forms of the page it was written against. This module states the form once; organizer_figs reads only it.

Contract (human description: _site/README.md 章節結構規格):
  S1  every numbered section heading `## n.m <title>` carries an explicit `{#id}`
  S2  a numbered display equation ends `\\qquad(label)$$` (label `k` or `n.m`), the form of ~600 equations on 22
      pages and of both reference instances (count 2026-12-08); `\\tag{label}` (5 pages, 148 equations) is the
      other form and is converted when a page is brought under the contract
  S3  a reference in prose to an equation of this page is written `式 (label)` (a chain `式 (a)、(b)` or
      `式 (a)–(b)` counts); a bare `(label)` of a defined equation outside math and 〔〕 locators is invisible to
      the relation map
  S4  every numbered section has `### 一句話收斂` whose first slot is a line-start `**核心**：` sentence

Binding: build_notes.py runs check() on every chapter page that carries the organizer markers (ERROR); the other
chapter pages are listed by `stats` only (the 2026-11-20 and 2026-11-03 no-retrofit rulings still hold for them).

usage:
  python -X utf8 _site/chapter_shape.py stats        conformity of every chapter note, one line each
  python -X utf8 _site/chapter_shape.py check <md>   findings for one page; exit 1 if any
  python -X utf8 _site/chapter_shape.py selftest     known-good / known-bad controls
"""
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

SEC_RE = re.compile(r"^## (\d+\.\d+)\s+(.+?)\s*$")
ID_RE = re.compile(r"\{#[\w.-]+\}\s*$")   # pandoc ids may carry '.', e.g. `{#led-的兩大材料系統p.17-後黑板頁}`
LABEL = r"\d+(?:\.\d+)?"
NUM_RE = re.compile(r"\\qquad\s*\((" + LABEL + r")\)\s*\$\$")
OLD_NUM_RE = re.compile(r"\\tag\{(" + LABEL + r")\}")
# a reference chain: 式 (a), 式 (a)(b), 式 (a)、(b) 與 (c), 式 (a)–(b)
REF_CHAIN_RE = re.compile(r"式\s*\(" + LABEL + r"\)(?:\s*(?:[–-]|、|，|,|與|和|及|或)?\s*\(" + LABEL + r"\))*")
BARE_RE = re.compile(r"\((" + LABEL + r")\)")
# `式 6.19` / `式 6.31–6.33` without parentheses (SiPh CH6, cold read 2026-12-08): read by no tool
NOPAREN_RE = re.compile(r"式\s*(\d+\.\d+)(?:\s*([–-])\s*(\d+\.\d+))?(?![\d.])")
CORE_LINE_RE = re.compile(r"^\*\*核心\*\*[：:]", re.M)
GEN_RE = re.compile(r"<!-- gen:([\w-]+) -->\n.*?<!-- /gen:\1 -->", re.S)


def mask(text, pattern, flags=0):
    """Blank out matches with spaces of equal length, so offsets and line numbers survive."""
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=flags)


def prose_only(text):
    t = GEN_RE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    t = mask(t, r"```.*?```", re.S)
    t = mask(t, r"\$\$.*?\$\$", re.S)
    t = mask(t, r"\$[^$\n]+\$")
    t = mask(t, r"〔[^〕\n]*〕")
    t = mask(t, r"\]\([^)\n]*\)")          # link targets
    return t


def sections(text):
    """[(num, heading line, start line index, body text)] for numbered `##` sections."""
    lines = text.split("\n")
    out, cur = [], None
    for i, ln in enumerate(lines):
        m = SEC_RE.match(ln)
        if m:
            cur = [m.group(1), ln, i, []]
            out.append(cur)
            continue
        if ln.startswith("## "):
            cur = None
        elif cur is not None:
            cur[3].append(ln)
    return [(n, h, i, "\n".join(b)) for n, h, i, b in out]


def defined_labels(text):
    return set(NUM_RE.findall(text))


def section_numbers(text):
    return set(re.findall(r"^#{2,3} (\d+\.\d+(?:\.\d+)?)\s", text, re.M))


def check(text, where="page"):
    text = text.replace("\r\n", "\n")
    out = []
    secs = sections(text)
    for num, head, i, body in secs:
        if not ID_RE.search(head):
            out.append(f"{where}:{i + 1}: S1 section {num} has no explicit {{#id}}")
        if "### 一句話收斂" not in body:
            out.append(f"{where}:{i + 1}: S4 section {num} has no `### 一句話收斂`")
        else:
            tail = body.split("### 一句話收斂", 1)[1]
            if not CORE_LINE_RE.search(tail.split("\n### ", 1)[0]):
                out.append(f"{where}:{i + 1}: S4 section {num}: 一句話收斂 has no line-start `**核心**：`")
    for m in OLD_NUM_RE.finditer(text):
        out.append(f"{where}:{text.count(chr(10), 0, m.start()) + 1}: S2 equation ({m.group(1)}) numbered "
                   f"`\\tag{{{m.group(1)}}}`; write `\\qquad({m.group(1)})$$`")
    labels = defined_labels(text)
    prose = prose_only(text)
    prose = REF_CHAIN_RE.sub(lambda m: " " * len(m.group(0)), prose)
    secs = section_numbers(text)
    for m in BARE_RE.finditer(prose):
        if m.group(1) in labels and "." in m.group(1):
            ln = prose.count("\n", 0, m.start()) + 1
            if m.group(1) in secs:
                out.append(f"{where}:{ln}: S3 bare `({m.group(1)})` is both a section and an equation number; "
                           f"write `式 ({m.group(1)})` or `{m.group(1)} 節`")
            else:
                out.append(f"{where}:{ln}: S3 bare `({m.group(1)})` refers to this page's equation; write `式 ({m.group(1)})`")
    for m in NOPAREN_RE.finditer(prose):
        if m.group(1) in labels:
            ln = prose.count("\n", 0, m.start()) + 1
            out.append(f"{where}:{ln}: S3 `{m.group(0)}` without parentheses; write `式 ({m.group(1)})`")
    return out


def chapter_pages():
    import json
    for cdir in sorted(p for p in ROOT.iterdir() if (p / "course.json").exists()):
        cfg = json.loads((cdir / "course.json").read_text(encoding="utf-8"))
        for c in cfg.get("chapters", []):
            md = c.get("md")
            if md and re.match(r"CH\d+$", c.get("id", "")) and (cdir / md).exists():
                yield cdir, cdir / md


def stats():
    for cdir, md in chapter_pages():
        f = check(md.read_text(encoding="utf-8"))
        by = {k: sum(1 for x in f if f" {k} " in x) for k in ("S1", "S2", "S3", "S4")}
        opted = "<!-- gen:org-map -->" in md.read_text(encoding="utf-8")
        print(f"{'OPTED ' if opted else '      '}{cdir.name}/{md.parent.name}: "
              + " ".join(f"{k}={v}" for k, v in by.items()) + ("  OK" if not f else ""))


def built_section_ids(html_text):
    """Section number -> the id the built page gives that `##` heading today (side-nav entries), so an explicit
    id written by migrate keeps every existing link."""
    out = {}
    for href, label in re.findall(r'<a class="l2" href="#([^"]+)" data-sec>([^<]*)</a>', html_text):
        m = re.match(r"(\d+\.\d+)\s", html.unescape(label))
        if m:
            out.setdefault(m.group(1), html.unescape(href))
    return out


def migrate(text, ids):
    """Mechanical changes only (S1, S2, S3, S4 list form); a section with no 核心 at all is left for a writer.
    Returns (new text, notes)."""
    eol = "\r\n" if "\r\n" in text else "\n"
    t = text.replace("\r\n", "\n")
    notes = []
    # S2: \tag{L} right before the closing $$ -> \qquad(L)$$
    t, n2 = re.subn(r"\s*\\tag\{(" + LABEL + r")\}(\s*)\$\$", r"\\qquad(\1)$$", t)
    notes.append(f"S2 converted {n2}")
    left = OLD_NUM_RE.findall(t)
    if left:
        notes.append(f"S2 left {len(left)} \\tag not before $$: {left[:5]}")
    # S1: explicit id = the id the built page uses today
    lines, n1 = t.split("\n"), 0
    for i, ln in enumerate(lines):
        m = SEC_RE.match(ln)
        if m and not ID_RE.search(ln):
            sid = ids.get(m.group(1))
            if sid:
                lines[i] = ln.rstrip() + f" {{#{sid}}}"
                n1 += 1
            else:
                notes.append(f"S1 no built id for {m.group(1)}")
    t = "\n".join(lines)
    notes.append(f"S1 ids added {n1}")
    # S4 list form: `- **核心**：x` as the first slot -> a line-start paragraph, blank line before the next item
    t, n4 = re.subn(r"^- (\*\*核心\*\*[：:][^\n]*)\n(?=- )", r"\1\n\n", t, flags=re.M)
    t, n4b = re.subn(r"^- (\*\*核心\*\*[：:][^\n]*)$", r"\1", t, flags=re.M)
    notes.append(f"S4 list cores unwrapped {n4 + n4b}")
    # S3a: `式 6.19` / `式 6.31–6.33` of a defined equation -> `式 (6.19)` / `式 (6.31)–(6.33)`
    labels = defined_labels(t)
    masked = prose_only(t)
    n3a, pieces, last = 0, [], 0
    for m in NOPAREN_RE.finditer(masked):
        if m.group(1) in labels:
            pieces += [t[last:m.start()], f"式 ({m.group(1)})" + (f"{m.group(2)}({m.group(3)})" if m.group(3) else "")]
            last = m.end()
            n3a += 1
    t = "".join(pieces) + t[last:]
    notes.append(f"S3 unparenthesised references fixed {n3a}")
    # S3: bare (L) of a defined equation -> 式 (L); `(L) 式` -> `式 (L)`; one at a time, chains re-read each pass
    # a bare `(6.2)` that is also a section number is left for a person: it may name the section
    # (2026-12-08: SiPh CH6's 主線 line `干涉儀 (6.2) →` became `干涉儀式 (6.2)`)
    n3, secs = 0, section_numbers(t)
    while True:
        labels = defined_labels(t)
        prose = REF_CHAIN_RE.sub(lambda m: " " * len(m.group(0)), prose_only(t))
        m = next((m for m in BARE_RE.finditer(prose)
                  if m.group(1) in labels and "." in m.group(1)
                  and (m.group(1) not in secs or re.match(r"\s*式", t[m.end():])
                       or t[:m.start()].rstrip().endswith("式子"))), None)
        if m is None:
            break
        a, b = m.start(), m.end()
        after = re.match(r"\s*式", t[b:])
        head = t[:a]
        if head.rstrip().endswith("式子"):          # `式子 (4.16)` -> `式 (4.16)`, never `式子式 (4.16)`
            head = head.rstrip()[:-2]
        if head.endswith(" ") and len(head) > 1 and ord(head[-2]) > 0x2E7F:   # `由 (4.1)` -> `由式 (4.1)`
            head = head[:-1]
        rest = t[b + after.end():] if after else t[b:]
        gap = " " if rest[:1] and ord(rest[0]) > 0x2E7F and rest[0] not in "，。、；：）」』〕" else ""
        t = head + f"式 ({m.group(1)})" + gap + rest
        n3 += 1
    notes.append(f"S3 references marked {n3}")
    return t.replace("\n", eol), notes


GOOD = """## 4.1 甲 (A) {#sec-a}
$$x=1\\qquad(4.1)$$
### 一句話收斂
**核心**：甲因為乙。
## 4.2 乙 (B) {#sec-b}
由式 (4.1)、(4.1) 得到；〔Schubert (4.1)〕不算；$f(4.1)$ 不算。
### 一句話收斂
**核心**：乙用甲。
"""


def selftest_quiet():
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        return selftest() == 0


def selftest():
    ok = not check(GOOD)
    bad = {
        "S1": GOOD.replace(" {#sec-a}", ""),
        "S2": GOOD.replace("\\qquad(4.1)$$", "\\tag{4.1}$$"),
        "S3": GOOD.replace("由式 (4.1)", "由 (4.1)"),
        "S3-noparen": GOOD.replace("由式 (4.1)、(4.1)", "由式 4.1"),
        "S4": GOOD.replace("**核心**：乙用甲。", "- **核心**：乙用甲。"),
    }
    for k, t in bad.items():
        f = check(t)
        hit = any(f" {k.split('-')[0]} " in x for x in f)
        print(("PASS " if hit else "FAIL ") + f"negative {k} fires")
        ok &= hit
    print(("PASS " if not check(GOOD) else "FAIL ") + "positive: a conforming page has no findings")
    legacy = (GOOD.replace(" {#sec-a}", "").replace("\\qquad(4.1)$$", "\\tag{4.1}$$")
              .replace("由式 (4.1)、(4.1)", "由 (4.1) 式與 (4.1)").replace("**核心**：乙用甲。", "- **核心**：乙用甲。")
              .replace("得到；", "得到，又見式 4.1；"))
    mig, _ = migrate(legacy, {"4.1": "sec-a"})
    good_mig = not check(mig) and "由式 (4.1) 與 (4.1)" in mig and "#sec-a" in mig
    print(("PASS " if good_mig else "FAIL ") + "migrate: a legacy page (no id, \\tag, bare refs, list core) conforms")
    ok &= good_mig
    # a bare number that is both a section and an equation is not guessed: migrate leaves it, check names both readings
    amb = GOOD.replace("由式 (4.1)、(4.1) 得到", "主線：甲 (4.1) → 乙")
    amig, _ = migrate(amb, {})
    good_amb = "甲 (4.1) →" in amig and any("both a section" in x for x in check(amig))
    print(("PASS " if good_amb else "FAIL ") + "migrate leaves a section-or-equation number; check names both readings")
    ok &= good_amb
    return 0 if ok else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["selftest"]:
        sys.exit(selftest())
    if a[:1] == ["migrate"] and len(a) == 2:
        md = Path(a[1])
        page = md.with_suffix(".html")
        ids = built_section_ids(page.read_text(encoding="utf-8")) if page.exists() else {}
        raw = md.read_bytes().decode("utf-8")
        new, notes = migrate(raw, ids)
        md.write_bytes(new.encode("utf-8"))
        print(f"{md}: " + "; ".join(notes))
        rest = check(new, str(md))
        print("\n".join(rest) or "OK")
        sys.exit(0)
    if a[:1] == ["check"] and len(a) == 2:
        f = check(Path(a[1]).read_text(encoding="utf-8"), a[1])
        print("\n".join(f) or "OK")
        sys.exit(1 if f else 0)
    stats()
