"""Organizer figures (整理圖) for a chapter notes page: projections of the page's own text, never new claims.

A page opts in by carrying two marker pairs:
    <!-- gen:org-map --> ... <!-- /gen:org-map -->          after the 章節地圖 table: one card per section
    <!-- gen:org-summary --> ... <!-- /gen:org-summary -->  inside `## 本章總結`: relation map + takeaway card

Everything drawn is read from the page itself (the two blocks are blanked first, so the output is a fixed point
of its own input):
  sections     `## <n.m> <title> {#id}`                     (a section without an explicit id is reported)
  question     the section's `**這節在回答什麼**：` line
  pages        the 章節地圖 table row whose first cell links to the section (講義頁, 原文頁 columns)
  key formulas `::: {.key label="..."}` labels inside the section
  equations    a display formula ending `\\qquad(k)$$` defines equation k in the section it sits in
  relations    `式 (k)` (also `式 (a)、式 (b)`, `式 (a)–(b)`) in section S where k is defined in section T != S
               -> edge T -> S labelled with the equation numbers
  takeaway     each section's `**核心**：` line, verbatim; the most referenced equations, verbatim
This kit version draws a plain SVG (sections left to right, relations as arcs). The origin tool routes the
relation map with archdiag (public in the diagram-audience-fit repo) and splits it into views when one view
would cross too many edges; a chapter of more than about eight sections wants that version (docs/DEVELOPER.md).

Commands:
    python -X utf8 tools/organizer.py <page.md> [--check]   refresh the blocks (--check: exit 1 if stale)
    python -X utf8 tools/organizer.py --selftest            positive and negative controls
Library: refresh(md_path, check=False) -> bool (changed); edges(text) -> {(T, S): [k, ...]}
"""
from __future__ import annotations

import html
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_blocks  # noqa: E402

KEYS = ("org-map", "org-summary")
TOP_EQS = 4
SEC_RE = re.compile(r"^## (\d+\.\d+)\s+(.+?)(?:\s*\{#([\w.-]+)\})?\s*$", re.M)
H2_RE = re.compile(r"^## ", re.M)
EQDEF_RE = re.compile(r"\$\$((?:(?!\$\$).)*?)\\qquad\s*\((\d+)\)\s*\$\$", re.S)
REF_RE = re.compile(r"式\s*\((\d+)\)(?:\s*[–-]\s*\((\d+)\))?")
CORE_RE = re.compile(r"^\*\*核心\*\*[：:]\s*(.+)$", re.M)
ASK_RE = re.compile(r"^\*\*這節在回答什麼\*\*[：:]\s*(.+)$", re.M)
KEYLAB_RE = re.compile(r'^:::\s*\{\.key\s+label="([^"]+)"\}', re.M)
MAPROW_RE = re.compile(r"^\|\s*\[(\d+\.\d+)\]\(#([\w.-]+)\)\s*\|(.+)$", re.M)
TAG_RE = re.compile(r"〔[^〕]*〕")


def sections(text: str) -> list[dict]:
    """Each `## n.m` section with its body (up to the next `## `)."""
    out = []
    heads = list(SEC_RE.finditer(text))
    for m in heads:
        nxt = H2_RE.search(text, m.end())
        body = text[m.end(): nxt.start() if nxt else len(text)]
        out.append({"n": m.group(1), "title": m.group(2).strip(), "id": m.group(3), "body": body})
    return out


def eq_home(secs: list[dict]) -> dict[str, str]:
    home = {}
    for s in secs:
        for m in EQDEF_RE.finditer(s["body"]):
            home[m.group(2)] = s["n"]
    return home


def eq_tex(text: str) -> dict[str, str]:
    return {m.group(2): m.group(1).strip() for m in EQDEF_RE.finditer(text)}


def refs(body: str) -> list[str]:
    out = []
    for m in REF_RE.finditer(body):
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        out += [str(k) for k in range(a, b + 1)]
    return out


def edges(text: str) -> dict[tuple[str, str], list[str]]:
    text = gen_blocks.blank(text, KEYS)
    secs = sections(text)
    home = eq_home(secs)
    e: dict[tuple[str, str], list[str]] = {}
    for s in secs:
        for k in refs(s["body"]):
            t = home.get(k)
            if t and t != s["n"]:
                lst = e.setdefault((t, s["n"]), [])
                if k not in lst:
                    lst.append(k)
    return e


def map_rows(text: str) -> dict[str, list[str]]:
    rows = {}
    for m in MAPROW_RE.finditer(text):
        cells = [c.strip() for c in m.group(3).strip().strip("|").split("|")]
        rows[m.group(1)] = cells
    return rows


def esc(s: str) -> str:
    return html.escape(s, quote=True)


TEX_WORDS = {"omega": "ω", "gamma": "γ", "delta": "δ", "phi": "φ", "pi": "π", "cos": "cos", "sin": "sin"}


def clean(s: str) -> str:
    """Visible text of a markdown line for an SVG label: drop tags and ** markers; inline TeX to plain text
    (an SVG <text> cannot render math: the first cut printed `F_0\\cos\\omega t`)."""
    s = TAG_RE.sub("", s)

    def tex(m):
        t = re.sub(r"\\([A-Za-z]+)", lambda w: TEX_WORDS.get(w.group(1), "") + " ", m.group(1))
        t = re.sub(r"_\{?(\w)\}?", r"\1", t).replace("{", "").replace("}", "")
        return re.sub(r"\s+", " ", t).strip()
    s = re.sub(r"\$([^$]+)\$", tex, s)
    return re.sub(r"\*\*", "", s).strip()


def wrap(s: str, width: int) -> list[str]:
    """Wrap by display width (CJK = 2, other = 1)."""
    lines, cur, w = [], "", 0
    for ch in s:
        cw = 2 if ord(ch) > 0x2E80 else 1
        if w + cw > width and cur and ch not in "，。、；：）」』！？,.;:)":   # no punctuation at a line start
            lines.append(cur)
            cur, w = "", 0
        elif w + cw > width + 2 and cur:
            lines.append(cur)
            cur, w = "", 0
        cur += ch
        w += cw
    if cur:
        lines.append(cur)
    return lines


NODE_W, GAP, PAD = 230, 34, 18


def svg_map(secs: list[dict], rows: dict[str, list[str]]) -> str:
    """Chapter-start organizer: one card per section (number, title, question, pages, key formulas)."""
    cards, heights = [], []
    for s in secs:
        lines = [("h", f"{s['n']}  {s['title']}")]
        ask = ASK_RE.search(s["body"])
        if ask:
            lines += [("q", l) for l in wrap(clean(ask.group(1)), 26)]
        r = rows.get(s["n"])
        if r and len(r) >= 3:
            lines.append(("p", f"講義 {r[1]}　{r[2]}"))
        labs = [re.sub(r"\s*\(.*\)$", "", l) for l in KEYLAB_RE.findall(s["body"])]
        for lab in labs:
            lines.append(("k", "▸ " + lab))
        cards.append(lines)
        heights.append(PAD * 2 + sum(30 if k == "h" else 22 for k, _ in lines) + 6)
    h = max(heights) if heights else 60
    w = len(secs) * NODE_W + (len(secs) - 1) * GAP
    parts = [f'<svg class="org-svg" viewBox="0 0 {w} {h + 40}" role="img" '
             f'aria-label="本章各節：節名、這節在回答什麼、講義頁與重點公式">']
    for i, (s, lines) in enumerate(zip(secs, cards)):
        x = i * (NODE_W + GAP)
        href = f"#{s['id']}" if s["id"] else ""
        parts.append(f'<a href="{href}"><rect class="org-node" x="{x}" y="0" width="{NODE_W}" height="{h}" rx="8"/>')
        y = PAD + 18
        for kind, t in lines:
            parts.append(f'<text class="org-{kind}" x="{x + 14}" y="{y}">{esc(t)}</text>')
            y += 30 if kind == "h" else 22
        parts.append("</a>")
        if i < len(secs) - 1:
            ax = x + NODE_W + 6
            parts.append(f'<path class="org-flow" d="M{ax},{h / 2} L{ax + GAP - 12},{h / 2}" marker-end="url(#org-arr)"/>')
    parts.append(f'<text class="org-cap" x="0" y="{h + 28}">整理圖：本章四節的順序、各節的問題與重點公式（點方塊跳到該節）。'
                 f'由 tools/organizer.py 從本頁文字產生。</text>')
    parts.insert(1, '<defs><marker id="org-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
                    'markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="org-arrhead"/></marker></defs>')
    parts.append("</svg>")
    return "".join(parts)


def svg_rel(secs: list[dict], e: dict[tuple[str, str], list[str]]) -> str:
    """Chapter-end relation map: sections in a row, each sourced equation reference as an arc T -> S."""
    order = {s["n"]: i for i, s in enumerate(secs)}
    nh = 64
    top = 40 + 34 * max([abs(order[s] - order[t]) for t, s in e] or [1])
    w = len(secs) * NODE_W + (len(secs) - 1) * GAP
    parts = [f'<svg class="org-svg" viewBox="0 0 {w} {top + nh + 40}" role="img" '
             f'aria-label="本章各節之間的公式引用關係">',
             '<defs><marker id="org-arr2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
             'orient="auto"><path d="M0,0 L10,5 L0,10 z" class="org-arrhead"/></marker></defs>']
    cx = {s["n"]: order[s["n"]] * (NODE_W + GAP) + NODE_W / 2 for s in secs}
    # spread the ends: each node's outgoing arcs leave right of centre, incoming arcs land left of centre, the
    # longest arc outermost, so no two arcs share an end point (the first cut ran three arrows into one point)
    outs: dict[str, list] = {}
    ins: dict[str, list] = {}
    for (t, s) in e:
        outs.setdefault(t, []).append((t, s))
        ins.setdefault(s, []).append((t, s))
    off: dict[tuple[str, str], tuple[float, float]] = {}
    for (t, s) in e:
        o = sorted(outs[t], key=lambda ts: order[ts[1]])
        i = sorted(ins[s], key=lambda ts: -order[ts[0]])
        off[(t, s)] = (16 + 26 * o.index((t, s)), 16 + 26 * i.index((t, s)))
    for (t, s), ks in sorted(e.items(), key=lambda kv: (abs(order[kv[0][1]] - order[kv[0][0]]), kv[0])):
        span = abs(order[s] - order[t])
        x1, x2 = cx[t] + off[(t, s)][0], cx[s] - off[(t, s)][1]
        peak = top - 34 * span
        mid = (x1 + x2) / 2
        lab = "式 " + "".join(f"({k})" for k in ks)
        parts.append(f'<path class="org-rel" d="M{x1},{top} C{x1},{peak} {x2},{peak} {x2},{top}" '
                     f'marker-end="url(#org-arr2)"/>')
        parts.append(f'<text class="org-rl" x="{mid}" y="{peak + 0.25 * (top - peak) - 4}" '
                     f'text-anchor="middle">{esc(lab)}</text>')
    for s in secs:
        x = order[s["n"]] * (NODE_W + GAP)
        href = f"#{s['id']}" if s["id"] else ""
        parts.append(f'<a href="{href}"><rect class="org-node" x="{x}" y="{top}" width="{NODE_W}" height="{nh}" rx="8"/>'
                     f'<text class="org-h" x="{x + NODE_W / 2}" y="{top + 38}" text-anchor="middle">'
                     f'{esc(s["n"] + "  " + s["title"])}</text></a>')
    parts.append(f'<text class="org-cap" x="0" y="{top + nh + 30}">整理圖：箭頭表示後一節用到前一節的式子'
                 f'（線上標式號）；只畫本頁正文裡寫出的「式 (n)」引用。</text></svg>')
    return "".join(parts)


def blocks(text: str) -> dict[str, str]:
    base = gen_blocks.blank(text, KEYS)
    secs = sections(base)
    missing = [s["n"] for s in secs if not s["id"]]
    if missing:
        raise SystemExit(f"organizer: section(s) {missing} carry no explicit {{#id}}; add one so the figure can link")
    e = edges(base)
    rows = map_rows(base)
    tex = eq_tex(base)
    count = Counter(k for s in secs for k in refs(s["body"]))
    top = [k for k, _ in sorted(count.items(), key=lambda kv: (-kv[1], int(kv[0]))) if k in tex][:TOP_EQS]
    m = ('<figure class="org">\n' + svg_map(secs, rows) + "\n</figure>\n")
    core = []
    for s in secs:
        c = CORE_RE.search(s["body"])
        if c:
            core.append(f"- **[{s['n']}](#{s['id']})**　{c.group(1).strip()}")
    eqs = [f"- 式 ({k})（{count[k]} 處）：$${tex[k]}\\qquad({k})$$".replace("$$", "$") for k in top]
    summary = ('<figure class="org">\n' + svg_rel(secs, e) + "\n</figure>\n\n"
               "::: takeaway\n**各節核心**（逐字取自各節的「核心」）\n\n" + "\n".join(core) + "\n\n"
               "**最常被引用的式子**（計數：本頁各節的正文、表格與例題裡寫到「式 (n)」的次數）\n\n"
               + "\n".join(eqs) + "\n:::\n")
    return {"org-map": m, "org-summary": summary}


def refresh(md_path: Path, check: bool = False) -> bool:
    text = md_path.read_text(encoding="utf-8")
    present = set(gen_blocks.keys(text))
    if not present & set(KEYS):
        return False
    b = {k: v for k, v in blocks(text).items() if k in present}
    return bool(gen_blocks.fill(md_path, b, check=check))


GOOD = """## 1.1 甲 {#sec-a}
$$x=1\\qquad(1)$$
## 1.2 乙 {#sec-b}
由式 (1) 得 $$y=2\\qquad(2)$$
## 1.3 丙 {#sec-c}
用式 (2) 與 CH9 的式子。
"""


def selftest() -> int:
    e = edges(GOOD)
    pos = e == {("1.1", "1.2"): ["1"], ("1.2", "1.3"): ["2"]}
    # negative: a reference to an equation the page never defines draws nothing; a self-reference draws nothing
    neg_text = GOOD.replace("用式 (2)", "用式 (7)").replace("由式 (1)", "由式 (2)")
    neg = edges(neg_text) == {}
    print(f"selftest: sourced edges drawn -> {e} {'ok' if pos else 'FAIL'}; "
          f"undefined and same-section references draw nothing -> {'ok' if neg else 'FAIL'}")
    return 0 if pos and neg else 1


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selftest" in args:
        sys.exit(selftest())
    if not args:
        sys.exit(__doc__)
    page = Path(args[0])
    changed = refresh(page, check="--check" in args)
    if "--check" in args:
        print(f"organizer --check: {'STALE' if changed else 'fresh'} {page.name}")
        sys.exit(1 if changed else 0)
    print(f"organizer: {'refreshed' if changed else 'unchanged'} {page.name}")
