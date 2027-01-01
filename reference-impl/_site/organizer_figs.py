"""Organizer figures (整理圖) for chapter notes: projections of a chapter page's own text, never new claims.

Role (rules/illustrative-figures.md, organizer bullets; project line `- Organizer figures:` in CLAUDE.md):
a figure a tool generates from the host page's own text, every node and edge resolving to an anchor or a
row on that page. A page opts in by carrying the markers; nothing is drawn on a page without them.

    <!-- gen:org-map -->       head of the chapter, beside 章節地圖: the heading tree (## section -> ### subsection)
    <!-- gen:org-summary -->   inside `## 本章總結`, before 附錄 A: relation map + takeaway card + exam card

Sources, all read from the page itself (the two generated blocks are blanked first, so the output is a fixed
point of its own input):
  - sections: `## <n.m> <title> {#sec-...}` (explicit ids only; a section without one is reported, not linked)
  - subsections: `### <n.m.k> <title>` under each section
  - equations: a display formula ending `(k)$$` defines equation k in the section it sits in
  - relations inside the chapter: `式 (k)` / `式 (a)(b)` / `式 (a)–(b)` in section S, k defined in another
    section T  ->  edge T -> S labelled with the equation numbers (a reference preceded by `CHn` within the
    same clause is another chapter's equation and is skipped)
  - relations to other chapters: the `## 附錄 C` table rows (本章 | 對照 | 關係), first `n.m` of 本章 and the
    `CHk` named in 對照
  - takeaway: each section's `**核心**：` line under `### 一句話收斂`, verbatim; the four most referenced
    equations, verbatim from their definitions
  - exam: each section's `往年考過：` clause, verbatim; and every link from the course's 考古 pages into this
    chapter page, with the 考古 heading it sits under

Commands (run from anywhere):
    python -X utf8 _site/organizer_figs.py              refresh the blocks of every opted-in chapter
    python -X utf8 _site/organizer_figs.py --check      report pages whose blocks are stale; exit 1 if any
    python -X utf8 _site/organizer_figs.py --verify     check every built page: anchors exist, edges sourced
    python -X utf8 _site/organizer_figs.py --selftest   positive and negative controls
    python -X utf8 _site/organizer_figs.py --opt-in <md>  add the markers to a page that meets chapter_shape

build_notes.py calls refresh() before pages are built (like the lexicon tables), so the blocks are never stale
on a built page; the keys are build-owned (course_tools.BUILD_OWNED_BLOCKS).
"""
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
KEYS = ("org-map", "org-summary")
TOP_EQS = 4
CAPTION_WORD = "整理圖"

sys.path.insert(0, str(HERE))
import chapter_shape  # noqa: E402  the one page form this module reads (S1-S4); a page outside it is a build ERROR

SEC_RE = re.compile(r"^## (\d+\.\d+)\s+(.+?)(?:\s*\{#([\w.-]+)\})?\s*$")
SUB_RE = re.compile(r"^### (\d+\.\d+\.\d+)\s+(.+?)(?:\s*\{#([\w.-]+)\})?\s*$")
H2_RE = re.compile(r"^## ")
EQDEF_RE = re.compile(r"\$\$(?:(?!\$\$).)*?\\qquad\s*\((" + chapter_shape.LABEL + r")\)\s*\$\$", re.S)
EQREF_RE = chapter_shape.REF_CHAIN_RE
CORE_RE = re.compile(r"^\*\*核心\*\*[：:]\s*(.+)$", re.M)
EXAM_RE = re.compile(r"往年考過[：:]\s*([^\n]+)")
BLOCK_RE = {k: re.compile(rf"(<!-- gen:{k} -->\n)(.*?)(<!-- /gen:{k} -->)", re.S) for k in KEYS}


# ---------------------------------------------------------------- parsing

def blank_blocks(text):
    for k in KEYS:
        text = BLOCK_RE[k].sub(lambda m: m.group(1) + m.group(3), text)
    return text


def split_title(title):
    """`長通道的電流–電壓特性 (Long-Channel I–V)` -> ('長通道的電流–電壓特性', 'Long-Channel I–V')."""
    m = re.match(r"^(.*?)\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)\s*$", title)
    return (m.group(1).strip(), m.group(2).strip()) if m else (title.strip(), "")


def eq_key(label):
    """Sort key of an equation label: '12' -> (12,), '4.13' -> (4, 13)."""
    return tuple(int(x) for x in str(label).split("."))


def eq_numbers(group):
    """Labels in a reference chain; `(a)–(b)` expands when both share a prefix (`(4.1)–(4.3)` -> 4.1, 4.2, 4.3)."""
    out = []
    for a, dash, b in re.findall(r"\((" + chapter_shape.LABEL + r")\)(?:\s*([–-])\s*\((" + chapter_shape.LABEL + r")\))?",
                                 group):
        if b and eq_key(a)[:-1] == eq_key(b)[:-1]:
            pre = ".".join(a.split(".")[:-1])
            out += [f"{pre}.{i}" if pre else str(i) for i in range(eq_key(a)[-1], eq_key(b)[-1] + 1)]
        else:
            out += [a] + ([b] if b else [])
    return out


def parse_chapter(text):
    """Sections with their own text, equations, references, takeaway and exam clauses; appendix C rows."""
    text = blank_blocks(text.replace("\r\n", "\n"))
    lines = text.split("\n")
    title = next((ln[2:].strip() for ln in lines if ln.startswith("# ")), "")
    secs, cur, tail = [], None, []
    for ln in lines:
        m = SEC_RE.match(ln)
        if m:
            zh, en = split_title(m.group(2))
            cur = {"num": m.group(1), "zh": zh, "en": en, "id": m.group(3), "subs": [], "lines": []}
            secs.append(cur)
            continue
        if H2_RE.match(ln):
            cur = None
            tail.append(ln)
            continue
        if cur is not None:
            s = SUB_RE.match(ln)
            if s:
                cur["subs"].append({"num": s.group(1), "title": s.group(2).strip(), "id": s.group(3)})
            cur["lines"].append(ln)
        else:
            tail.append(ln)
    eq_home, eq_tex = {}, {}
    for s in secs:
        body = "\n".join(s["lines"])
        s["body"] = body
        for m in EQDEF_RE.finditer(body):
            k = m.group(1)
            eq_home.setdefault(k, s["num"])
            eq_tex.setdefault(k, m.group(0).strip())
        cm = CORE_RE.search(body)
        s["core"] = cm.group(1).strip() if cm else None
        s["exams"] = [m.group(1).strip() for m in EXAM_RE.finditer(body)]
        refs = Counter()
        for m in EQREF_RE.finditer(body):
            before = body[max(0, m.start() - 14):m.start()]
            if re.search(r"CH\d", before):
                continue
            for k in eq_numbers(m.group(0)):
                refs[k] += 1
        s["refs"] = refs
    appc = []
    tail_text = "\n".join(tail)
    am = re.search(r"^## 附錄 C[^\n]*\n(.*?)(?=^## |\Z)", tail_text, re.M | re.S)
    if am:
        for row in am.group(1).split("\n"):
            cells = [c.strip() for c in row.strip().strip("|").split("|")] if row.strip().startswith("|") else []
            if len(cells) >= 3 and not set(cells[0]) <= set("-: "):
                sec = re.match(r"(\d+\.\d+)", cells[0])
                ch = re.search(r"CH\d+", cells[1])
                if sec and ch:
                    appc.append({"sec": sec.group(1), "ch": ch.group(0), "this": cells[0], "other": cells[1],
                                 "rel": cells[2]})
    return {"title": title, "secs": secs, "eq_home": eq_home, "eq_tex": eq_tex, "appc": appc}


def relation_edges(ch):
    """(from_sec, to_sec) -> sorted equation numbers: section to_sec cites an equation defined in from_sec."""
    edges = defaultdict(set)
    for s in ch["secs"]:
        for k in s["refs"]:
            home = ch["eq_home"].get(k)
            if home and home != s["num"]:
                edges[(home, s["num"])].add(k)
    return {e: sorted(v, key=eq_key) for e, v in sorted(edges.items(), key=lambda kv: (sec_key(kv[0][0]), sec_key(kv[0][1])))}


def sec_key(num):
    return tuple(int(x) for x in num.split("."))


def top_equations(ch, n=TOP_EQS):
    """The n equations most cited from OTHER places in the chapter (ties: lower number first)."""
    cnt = Counter()
    for s in ch["secs"]:
        for k, c in s["refs"].items():
            if k in ch["eq_home"]:
                cnt[k] += c
    # an equation cited once is not "most cited" (cold read 2026-12-08, DICE CH3 listed one equation cited once)
    ranked = sorted(((k, c) for k, c in cnt.items() if c >= 2), key=lambda kv: (-kv[1], eq_key(kv[0])))
    return [k for k, _ in ranked[:n]]


def exam_backlinks(course_dir, page_md):
    """Links from the course's 考古 pages into this chapter page: (考古 file, heading, target anchor, link text)."""
    out = []
    kdir = course_dir / "考古"
    if not kdir.is_dir():
        return out
    rel_name = page_md.name
    for md in sorted(kdir.glob("*.md")):
        heading = ""
        for ln in md.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n"):
            if ln.startswith("#"):
                heading = re.sub(r"\s*\{#[^}]*\}\s*$", "", ln.lstrip("#").strip())
                hid = re.search(r"\{#([^}]+)\}", ln)
                heading_id = hid.group(1) if hid else None
            for m in re.finditer(r"\[([^\]]+)\]\(\.\./" + re.escape(page_md.parent.name) + "/" + re.escape(rel_name)
                                 + r"#([\w-]+)\)", ln):
                out.append({"file": md.name, "heading": heading, "heading_id": heading_id,
                            "anchor": m.group(2), "text": m.group(1)})
    return out


# ---------------------------------------------------------------- rendering

def plain(s):
    """Tooltip text: math delimiters and markdown emphasis removed, words kept."""
    s = re.sub(r"\$([^$]*)\$", lambda m: re.sub(r"\\[a-zA-Z]+\s*|[{}]", "", m.group(1)), s)
    return re.sub(r"\*\*|\[|\]\([^)]*\)", "", s)


def render_map(ch):
    secs = ch["secs"]
    out = ["::: {.orgmap}", f"[{CAPTION_WORD}・內容組織]{{.orgcap}} 本章各節與小節（由本頁標題產生；"
           "比上面的章節地圖多列出小節；有底線的項目可點，跳到該節或該小節，小節標題沒有設錨點的只列名稱）", ""]
    for s in secs:
        head = f"[{s['num']}　{s['zh']}](#{s['id']})" if s["id"] else f"{s['num']}　{s['zh']}"
        out.append(f"- {head}")
        for sub in s["subs"]:
            t = f"[{sub['num']}　{sub['title']}](#{sub['id']})" if sub["id"] else f"{sub['num']}　{sub['title']}"
            out.append(f"    - {t}")
    out.append(":::")
    return "\n".join(out)


# Relation map: drawn with archdiag (~/.claude/tools/archdiag; route.mjs routes, emit.mjs draws) through
# orgrel_route.mjs. Node positions are chosen here from the page's own order; edges are routed there.
# User ruling 2026-12-04: the Graphviz map was ugly; archdiag, split into views when one view is too dense.
BRIDGE = HERE / "orgrel_route.mjs"
GRID, NODE_W, GAP_X, GAP_Y, COLS = 8, 176, 136, 64, 3
MAX_CROSSINGS = 3      # archdiag's per-view budget: over it, the view is split, never declared
SPLIT_AT = 10          # a chapter with more relation edges than this is drawn as two views
ROUTE_TRIES = 24       # placements routed per view, best first by a straight-line pre-score


def split_edges(edges, views=None):
    """ceil(edges / SPLIT_AT) views, split by source section in reading order at the cuts nearest equal shares
    (a view holds every edge of its source sections). LES CH6 (31 edges) in two views crossed 7 > 3 (2026-12-08)."""
    n = views or -(-len(edges) // SPLIT_AT)
    srcs = sorted({a for a, _ in edges}, key=sec_key)
    n = max(1, min(n, len(srcs)))
    if n == 1:
        return [dict(edges)]
    per = Counter(a for a, _ in edges)
    groups, cur, cum = [], [], 0
    for i, s in enumerate(srcs):
        cur.append(s)
        cum += per[s]
        left_srcs, left_views = len(srcs) - i - 1, n - len(groups) - 1
        if left_views and (cum >= len(edges) * (len(groups) + 1) / n or left_srcs == left_views):
            groups.append(cur)
            cur = []
    groups.append(cur)
    return [{k: v for k, v in edges.items() if k[0] in set(g)} for g in groups if g]


def node_lines(sec, ext_chs):
    # SVG text cannot render TeX: a heading with $...$ is reduced to plain symbols before wrapping
    lines = wrap_label(plain(sec["zh"]), 12).split("\\n")
    if ext_chs:
        lines.append("對照 " + "、".join(ext_chs))
    return lines


def candidate_rows(nums, edges):
    """Rows top to bottom: a section sits one row below the deepest section it takes an equation from
    (reading-order edges only); a row wider than COLS wraps."""
    layer = {n: 0 for n in nums}
    for _ in nums:
        for a, b in edges:
            if sec_key(a) < sec_key(b):
                layer[b] = max(layer[b], layer[a] + 1)
    rows = defaultdict(list)
    for n in sorted(nums, key=sec_key):
        rows[layer[n]].append(n)
    return [rows[k] for k in sorted(rows)]


def _ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def prescore(pos, edges):
    """Straight-line crossings (×10) plus upward edges (×3) plus length in cells: a cheap filter before routing."""
    segs = [(pos[a], pos[b], a, b) for a, b in edges]
    cross = 0
    for i, (p1, p2, a, b) in enumerate(segs):
        for p3, p4, c, d in segs[i + 1:]:
            if len({a, b, c, d}) == 4 and _ccw(p3, p4, p1) * _ccw(p3, p4, p2) < 0 and _ccw(p1, p2, p3) * _ccw(p1, p2, p4) < 0:
                cross += 1
    up = sum(1 for a, b in edges if pos[b][1] < pos[a][1])
    length = sum(abs(pos[a][0] - pos[b][0]) + abs(pos[a][1] - pos[b][1]) for a, b in edges)
    return cross * 10 + up * 3 + length


def placements(rows, edges):
    """Every assignment of each row's sections to COLS slots (rows wider than COLS wrap in that order), best
    pre-score first. Deterministic: itertools order, ties broken by the order generated."""
    import itertools
    per_row = []
    for r in rows:
        # a row wider than COLS wraps in reading order; only slot positions within a chunk vary
        chunks = [r[i:i + COLS] for i in range(0, len(r), COLS)]
        slot_sets = [list(itertools.permutations(range(COLS), len(c))) for c in chunks]
        per_row.append([[[(n, s) for n, s in zip(c, sl)] for c, sl in zip(chunks, slots)]
                        for slots in itertools.product(*slot_sets)])
    scored = []
    for combo in itertools.islice(itertools.product(*per_row), 200000):
        grid_rows = [sub for row in combo for sub in row]
        pos = {n: (c, y) for y, sub in enumerate(grid_rows) for n, c in sub}
        scored.append((prescore(pos, edges), len(scored), grid_rows))
    scored.sort()
    return [g for _, _, g in scored]


def build_view(vid, title, grid_rows, edges, secs, ext):
    colx = [16 + i * (NODE_W + GAP_X) for i in range(COLS)]
    nodes, y = [], 16
    for sub in grid_rows:
        hmax = 0
        for n, c in sub:
            s = secs[n]
            lines = node_lines(s, ext.get(n))
            h = -(-(26 + 15 * len(lines) + 10) // GRID) * GRID
            hmax = max(hmax, h)
            node = {"id": "s" + n.replace(".", "-"), "kind": "block", "x": colx[c], "y": y, "w": NODE_W, "h": h,
                    "t": n, "l": lines, "ev": f"{s['id'] or n}",
                    # a core line with math loses its symbols as plain text; the title is shown instead
                    "tip": plain(s["core"]) if s["core"] and "$" not in s["core"] else f"{n} {plain(s['zh'])}"}
            if s["id"]:
                node["href"] = "#" + s["id"]
            nodes.append(node)
        y += hmax + GAP_Y
    es = [{"id": f"e{a}-{b}", "from": "s" + a.replace(".", "-"), "to": "s" + b.replace(".", "-"), "type": "data",
           "pill": "式 " + "、".join(f"({k})" for k in ks), "ev": f"式 refs {a}->{b}"} for (a, b), ks in edges.items()]
    spoken = title + "：" + "；".join(f"{a} 的式 {'、'.join(f'({k})' for k in ks)} 被 {b} 用到" for (a, b), ks in edges.items())
    return {"id": vid, "title": title, "subtitle": spoken, "declared": ["equation references on this page"],
            "declaredCrossings": MAX_CROSSINGS, "vb": [colx[-1] + NODE_W + 16, y - GAP_Y + 16],
            "nodes": nodes, "edges": es, "grid": GRID}


def route_views(views):
    p = subprocess.run(["node", str(BRIDGE)], input=json.dumps({"views": views}).encode("utf-8"), capture_output=True)
    if p.returncode:
        raise SystemExit(f"organizer_figs: archdiag bridge failed: {p.stderr.decode('utf-8', 'replace')[:400]}")
    return json.loads(p.stdout.decode("utf-8"))["results"]


def relation_svgs(ch, edges):
    """[(title, svg)] for the relation map: per view, the routed placement inside the crossing budget with the
    fewest ambiguous label pills (archdiag L15), then the fewest crossings plus junction dots, then the fewest
    layout warnings. A view whose best routing exceeds MAX_CROSSINGS is still drawn and reported."""
    secs = {s["num"]: s for s in ch["secs"]}
    ext = defaultdict(list)
    for r in ch["appc"]:
        if r["ch"] not in ext[r["sec"]]:
            ext[r["sec"]].append(r["ch"])
    parts = split_edges(edges)
    out = []
    for i, part in enumerate(parts, 1):
        srcs = sorted({a for a, _ in part}, key=sec_key)
        title = f"{'、'.join(srcs)} 裡的式子，被哪些節引用"
        nums = {a for a, _ in part} | {b for _, b in part}
        rows = candidate_rows(nums, part)
        cands = placements(rows, part)[:ROUTE_TRIES]
        views = [build_view(f"rel{i}", title, g, part, secs, ext) for g in cands]
        res = route_views(views)
        ok = [j for j, r in enumerate(res) if not r.get("failed")]
        if not ok:
            raise SystemExit(f"organizer_figs: no placement of view {title} routes every edge "
                             f"(failed: {res[0].get('failed')})")
        def rank(j):
            r = res[j]
            l15 = sum(1 for w in r["warnings"] if w.get("code") == "L15")
            return (r["crossings"] > MAX_CROSSINGS, l15, r["crossings"] + r["svg"].count('class="junction"'),
                    len(r["warnings"]), j)
        k = min(ok, key=rank)
        if res[k]["crossings"] > MAX_CROSSINGS:
            print(f"organizer_figs: WARN view {title}: {res[k]['crossings']} crossings > {MAX_CROSSINGS}", file=sys.stderr)
        out.append((title, res[k]["svg"]))
    return out


def wrap_label(s, width=9):
    """Graphviz label lines of about `width` CJK characters: a Latin word or number is never split (it counts
    half a character per letter), and a line prefers to end after 、：，; punctuation."""
    toks = re.findall(r"[A-Za-z0-9–\-]+|\s+|.", s)
    lines, cur, w = [], "", 0.0
    for t in toks:
        tw = 0.55 * len(t) if re.match(r"[A-Za-z0-9–\-]", t) else (0.3 if t.isspace() else 1.0)
        if cur and w + tw > width and not t.isspace():
            cut = max(cur.rfind(p) for p in "、：，；")
            if cut >= len(cur) // 2:
                lines.append(cur[:cut + 1].strip())
                cur = cur[cut + 1:].lstrip()
            else:
                lines.append(cur.strip())
                cur = ""
            w = sum(0.55 if re.match(r"[A-Za-z0-9–\-]", c) else 1.0 for c in cur)
        cur += t
        w += tw
    if cur.strip():
        lines.append(cur.strip())
    if len(lines) > 1 and len(lines[-1]) <= 2:  # no one- or two-character orphan line
        lines[-2:] = [lines[-2] + lines[-1]]
    return "\\n".join(lines)


def render_summary(ch, edges, backlinks, exam_page):
    secs = ch["secs"]
    out = []
    if edges:
        used = {a for a, _ in edges} | {b for _, b in edges}
        left = [s["num"] for s in secs if s["num"] not in used]
        ext_left = defaultdict(list)
        for r in ch["appc"]:
            if r["sec"] in left and r["ch"] not in ext_left[r["sec"]]:
                ext_left[r["sec"]].append(r["ch"])
        (a0, b0), k0 = next(iter(edges.items()))
        figs = relation_svgs(ch, edges)
        svg_all = "".join(s for _, s in figs)
        # each bullet is written only when this page's map has the feature it explains (cold read 2026-12-08:
        # DICE CH4's list described junction dots and two-way pairs its map did not have)
        upward = any(sec_key(b) < sec_key(a) for a, b in edges)
        twoway = any((b, a) in edges for a, b in edges)
        multi = any(len(ks) > 1 for ks in edges.values())
        labels = Counter(k for ks in edges.values() for k in ks)
        drawn = {a for a, _ in edges} | {b for _, b in edges}
        has_ext = any(r["sec"] in drawn for r in ch["appc"])
        lines = [
            f"箭頭從「式子所在的節」指向「正文寫到這條式子的節」，例如 {a0} → {b0} 標「式 ({k0[0]})」：{b0} 的正文寫到 {a0} 裡的式 ({k0[0]})。"
            "只要正文寫了「式 (n)」就算，只是提到也算；沒寫式號的關聯不會出現。",
            "箭頭只表示式子被誰引用，不代表學習順序" + ("，也可以從後面的節指向前面的節。" if upward else "。")
            + ("兩節之間有來回兩條線，是兩節各自引用對方不同的式子。" if twoway else ""),
            "式號標籤只屬於它貼著的那一條線"
            + ("；「式 " + "、".join(f"({k})" for k in next(ks for ks in edges.values() if len(ks) > 1)[:2])
               + "」這種寫法列的是各條式子，不是範圍" if multi else "") + "。"
            + ("同一個式號出現兩次，是同一條式子被兩個不同的節用到。" if any(c > 1 for c in labels.values()) else ""),
            ("圓點是幾條線共用同一段走線，過了圓點各走各的。" if 'class="junction"' in svg_all else "")
            + "線從框的哪一邊進出沒有意義。",
        ]
        if has_ext:
            lines.append("框裡「對照 CHn」是本頁〈附錄 C〉把這一節和本課程第 n 章列為可對照的內容（不是本頁的節），和箭頭無關。")
        if len(figs) > 1:
            lines.append(f"引用較多，分成 {len(figs)} 張：每條線只畫在它的來源節那一張。同一節可能兩張都出現，"
                         "在一張是被引用的一方、在另一張是引用別人的一方；要看某一節的完整進出，兩張都要看。")
        if left:
            lines.append(f"既沒引用別節、也沒被別節引用的節不畫（{'、'.join(left)}），這不代表那節不重要"
                         + "".join(f"；{n} 在附錄 C 與 {'、'.join(c)} 對照" for n, c in ext_left.items()) + "。")
        # the hover tip is the core only where the core is plain text (build_view); say which, not "always"
        # (cold read 2026-12-08: most boxes showed only the heading)
        by_num = {s["num"]: s for s in secs}
        tipcore = [n for n in drawn if by_num[n]["core"] and "$" not in by_num[n]["core"]]
        if len(tipcore) == len(drawn):
            hover = "桌機滑過框可看該節的核心句"
        elif tipcore:
            hover = "桌機滑過框：核心句是純文字的節顯示核心句，其餘（含公式或沒有核心句）只顯示節名，核心句全文在下方〈本章收斂〉卡"
        else:
            hover = "桌機滑過框只顯示節名"
        lines.append(f"點框跳到該節；{hover}。手機上圖比畫面寬，請左右滑動圖。")
        out += ['::: {.orgrel}', f"[{CAPTION_WORD}・式子引用關係]{{.orgcap}} **怎麼讀**", ""]
        out += [f"- {t}" for t in lines] + [""]
        for i, (title, svg) in enumerate(figs, 1):
            head = f"**圖 {i}　{title}**" if len(figs) > 1 else f"**{title}**"
            out += [head, "", "```{=html}", svg, "```", ""]
        out += [":::", ""]
    cores = [s for s in secs if s["core"]]
    if cores:
        # one meaning per tag: the page's own legend defines 〔推導〕 as "added by this note" (cold read
        # 2026-12-08 found the card and the legend giving two different meanings)
        tagnote = ("；句尾〔推導〕和全頁同義：本筆記自己補上的，這裡是把該節整理成一句，不是講義原句"
                   if any("〔推導〕" in s["core"] for s in cores) else "")
        out += ["::: {.orgcard .takeaway}", f"[{CAPTION_WORD}・本章收斂]{{.orgcap}} 各節「一句話收斂」的核心句，照本頁各節原句抄錄"
                f"（句中符號的定義在點節號連到的那一節{tagnote}）", ""]
        for s in cores:
            link = f"[{s['num']}](#{s['id']})" if s["id"] else s["num"]
            out.append(f"- **{link}**　{s['core']}")
        tops = top_equations(ch)
        if tops:
            cnt = Counter()
            for s in secs:
                for k, c in s["refs"].items():
                    cnt[k] += c
            out += ["", "**本章最常被引用的式子**（依本頁正文寫「式 (n)」的次數排序，至少兩次才列；"
                    "這只是引用次數，不代表考試重點；式中符號的定義在連到的那一節）", ""]
            for k in tops:
                home = ch["eq_home"][k]
                sid = next(s["id"] for s in secs if s["num"] == home)
                nsec = sum(1 for s in secs if s["refs"].get(k))
                # mentions vs sections stated apart (cold read 2026-12-08: 次 read as map edges)
                ref = f"式 ({k})，在 {home}，全頁正文寫到 {cnt[k]} 次，分布在 {nsec} 節（含 {home} 自己）"
                out += [ch["eq_tex"][k], "", f"[{ref}](#{sid})" if sid else ref, ""]
        out += [":::", ""]
    # a clause saying 無 ("none") is not a past question (cold read 2026-12-08: LES CH6's lone 「無」 row)
    exq = {s["num"]: [e for e in s["exams"] if not re.match(r"^\s*無", e)] for s in secs}
    exams = [s for s in secs if exq[s["num"]]]
    if exams or backlinks:
        clauses = " ".join(e for s in exams for e in exq[s["num"]])
        legend, many = [], False
        if exams:
            legend.append("各節「往年考過」的句子照本頁原句抄錄")
            if re.search(r"\b1\d\d\b", clauses):
                legend.append("年份是民國學年（109＝2020 學年）")
            if re.search(r"MC|TF", clauses):
                legend.append("MC＝選擇題、TF＝是非題")
            if "期末是非" in clauses:
                legend.append("「期末是非」是期末考的是非題")
            if re.search(r"考古 Q", clauses):
                legend.append("「考古 Qn」是本課程考古頁的第 n 題")
            if re.search(r"考古 §", clauses):
                legend.append("「考古 §n」是本課程考古頁的第 n 小節")
        if backlinks:
            # a course with several 考古 pages repeats headings (three pages have a 〈是非題〉), so the row names the page
            many = len({b["file"] for b in backlinks}) > 1
            legend.append(("「考古 ○○〈…〉」的○○是哪一份考古頁，〈〉裡" if many else "「考古〈…〉」") +
                          "是本課程考古頁上的小節標題（題號照考古頁），箭頭後是那一題的答案連回本章的地方")
        out += ["::: {.orgcard .examcard}", f"[{CAPTION_WORD}・本章考古]{{.orgcap}} " + "；".join(legend) + "。", ""]
        for s in exams:
            link = f"[{s['num']} {s['zh']}](#{s['id']})" if s["id"] else f"{s['num']} {s['zh']}"
            for e in exq[s["num"]]:
                out.append(f"- **{link}**：{e}")
        if exams and len(exams) < len(secs):
            out.append("- 沒列出的節：本頁沒有記到它的往年題（不等於不會考）。")
        # one line per 考古 heading; link text is this page's own heading number for the anchor, so labels are
        # uniform (cold read 2026-12-08: mixed `CH4 4.3` / `4.9` and repeated rows)
        names = {s["id"]: s["num"] for s in secs if s["id"]}
        names.update({sub["id"]: sub["num"] for s in secs for sub in s["subs"] if sub["id"]})
        grouped = {}
        for b in backlinks:
            key = (b["file"], b["heading"])
            label = names.get(b["anchor"]) or re.sub(r"^CH\d+\s*", "", b["text"])
            item = f"[{label}](#{b['anchor']})"
            if item not in grouped.setdefault(key, []):
                grouped[key].append(item)
        for (file, heading), items in grouped.items():
            which = " " + re.sub(r"^考古(?:分析)?_|\.md$", "", file) if many else ""
            out.append(f"- 考古{which}〈{heading}〉→ " + "、".join(items))
        out += [":::"]
    have = [name for name, cls in (("式子引用關係圖", "{.orgrel}"), ("本章收斂卡", ".takeaway}"), ("本章考古卡", ".examcard}"))
            if any(ln.startswith("::: ") and ln.endswith(cls) for ln in out)]
    lead = f"本段有：{'、'.join(have)}。" if have else "本章正文沒有可整理成圖或卡的內容（沒有核心句、跨節式子引用或往年考題）。"
    return "\n".join([lead, ""] + out).rstrip()


def blocks_for(page_md, course_dir):
    text = page_md.read_text(encoding="utf-8")
    ch = parse_chapter(text)
    edges = relation_edges(ch)
    back = exam_backlinks(course_dir, page_md)
    return {"org-map": render_map(ch), "org-summary": render_summary(ch, edges, back, None)}


# ---------------------------------------------------------------- pages

def opted_in_pages():
    for cdir in sorted(p for p in ROOT.iterdir() if (p / "course.json").exists()):
        cfg = json.loads((cdir / "course.json").read_text(encoding="utf-8"))
        for c in cfg.get("chapters", []):
            if not c.get("md"):
                continue
            md = cdir / c["md"]
            if md.exists():
                t = md.read_text(encoding="utf-8")
                if any(f"<!-- gen:{k} -->" in t for k in KEYS):
                    yield cdir, md


# the list of what follows is generated inside the block (render_summary), so it never promises an absent block
SUMMARY_INTRO = ("讀完全章後的回收。"
                 "這一段的圖和卡都是從上面正文整理出來的摘要，沒有加入新內容；虛線底的詞一樣可以滑過看定義。")


def opt_in(text):
    """Insert the two marker pairs the way the reference instance (Semicon CH8) carries them: the map after the
    章節地圖 table, `## 本章總結 {#summary}` with its intro before `## 附錄 A`. Returns (text, problems)."""
    eol = "\r\n" if "\r\n" in text else "\n"
    lines = text.replace("\r\n", "\n").split("\n")
    probs = []
    if any(f"<!-- gen:{k} -->" in ln for ln in lines for k in KEYS):
        return text, ["already opted in"]
    try:
        i = next(k for k, ln in enumerate(lines) if re.match(r"^## 章節地圖", ln))
        j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith("|"))
        while j < len(lines) and lines[j].startswith("|"):
            j += 1
        lines[j:j] = ["", "<!-- gen:org-map -->", "<!-- /gen:org-map -->"]
    except StopIteration:
        probs.append("no 章節地圖 table")
    try:
        a = next(k for k, ln in enumerate(lines) if ln.startswith("## 附錄 A"))
        while a > 0 and lines[a - 1].strip() in ("", "---"):
            a -= 1
        lines[a:a] = ["", "## 本章總結 {#summary}", "", SUMMARY_INTRO, "", "<!-- gen:org-summary -->",
                      "<!-- /gen:org-summary -->"]
    except StopIteration:
        probs.append("no `## 附錄 A` heading")
    return "\n".join(lines).replace("\n", eol), probs


def apply_blocks(text, G):
    eol = "\r\n" if "\r\n" in text else "\n"
    t = text.replace("\r\n", "\n")
    for k, body in G.items():
        if f"<!-- gen:{k} -->" in t:
            t = BLOCK_RE[k].sub(lambda m: m.group(1) + body + "\n" + m.group(3), t)
    return t.replace("\n", eol)


def refresh(check=False, quiet=False):
    """Rewrite (or, with check, compare) the organizer blocks of every opted-in page. Returns changed pages."""
    changed = []
    for cdir, md in opted_in_pages():
        raw = md.read_bytes().decode("utf-8")
        new = apply_blocks(raw, blocks_for(md, cdir))
        if new != raw:
            changed.append(f"{cdir.name}/{md.parent.name}")
            if not check:
                md.write_bytes(new.encode("utf-8"))
    if not quiet:
        print(f"organizer_figs: {'stale' if check else 'refreshed'} {len(changed)} page(s): {', '.join(changed)}")
    return changed


def verify_page(md, html_text):
    """Problems on a built page: an organizer link to a missing id; an edge whose equation is not defined in its
    source section or not cited in its target section; a block without its caption word."""
    probs = []
    ids = set(re.findall(r"""(?<![\w-])id\s*=\s*['"]?([^'"\s>]+)""", html_text))
    ch = parse_chapter(md.read_text(encoding="utf-8"))
    for cls in ("orgmap", "orgrel", "orgcard"):
        for m in re.finditer(rf'<div class="{cls}[^"]*">(.*?)</div>\s*(?=<div class="org|<h2|<!--|\Z)', html_text, re.S):
            seg = m.group(1)
            if CAPTION_WORD not in seg[:400]:
                probs.append(f"{cls}: caption word {CAPTION_WORD} missing")
            for href in re.findall(r'(?:href|xlink:href)="#([^"]+)"', seg):
                if href not in ids:
                    probs.append(f"{cls}: link #{href} has no element with that id")
    secs = {s["num"]: s for s in ch["secs"]}
    model = {(a, b) for a, b in relation_edges(ch)}
    drawn = Counter((f.replace("s", "", 1).replace("-", "."), t.replace("s", "", 1).replace("-", "."))
                    for f, t in re.findall(r'class="edge"[^>]*?data-from="([^"]+)" data-to="([^"]+)"', html_text))
    if model or drawn:
        for e in sorted(model - set(drawn)):
            probs.append(f"orgrel: edge {e[0]}->{e[1]} in the model is not drawn")
        for e in sorted(set(drawn) - model):
            probs.append(f"orgrel: drawn edge {e[0]}->{e[1]} has no source on the page")
        for e, n in drawn.items():
            if n > 1:
                probs.append(f"orgrel: edge {e[0]}->{e[1]} drawn {n} times")
    for (a, b), ks in relation_edges(ch).items():
        for k in ks:
            if ch["eq_home"].get(k) != a:
                probs.append(f"edge {a}->{b}: ({k}) not defined in {a}")
            if k not in secs[b]["refs"]:
                probs.append(f"edge {a}->{b}: ({k}) not cited in {b}")
    return probs


def verify():
    bad = 0
    for cdir, md in opted_in_pages():
        page = md.with_suffix(".html")
        if not page.exists():
            print(f"VERIFY-MISSING {page} (build first)")
            bad += 1
            continue
        probs = verify_page(md, page.read_text(encoding="utf-8"))
        for p in probs:
            print(f"VERIFY-FAIL {cdir.name}/{md.parent.name}: {p}")
        bad += bool(probs)
        if not probs:
            print(f"VERIFY-OK {cdir.name}/{md.parent.name}")
    return 1 if bad else 0


# ---------------------------------------------------------------- selftest

SAMPLE = """# 第 9 章　樣本
## 章節地圖
<!-- gen:org-map -->
<!-- /gen:org-map -->
## 9.1 第一節 (First) {#sec-9-1}
### 9.1.1 小節甲
$$a=b\\qquad(1)$$
### 一句話收斂
**核心**：甲靠乙。
## 9.2 第二節 (Second) {#sec-9-2}
用式 (1) 與 CH6 式 (2) 和式 (7)。
$$c=d\\qquad(2)$$
### 一句話收斂
**核心**：丙用甲。
往年考過：某題（110 期中，[考古 §1](../考古/k.md#a)）。
## 本章總結
<!-- gen:org-summary -->
<!-- /gen:org-summary -->
## 附錄 C｜對照
| 本章 | 對照 | 關係 |
| --- | --- | --- |
| 9.2 式 (2) | CH6 6.1 | 相同 |
"""


def selftest():
    ch = parse_chapter(SAMPLE)
    edges = relation_edges(ch)
    ok = True

    def expect(cond, what):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + what)
        ok &= bool(cond)

    expect(edges == {("9.1", "9.2"): ["1"]}, "positive: 9.2 cites (1) defined in 9.1 -> one edge")
    expect(("9.2", "9.2") not in edges, "negative: a section citing its own equation draws no edge")
    expect(all("7" not in v for v in edges.values()), "negative: (7) is defined nowhere -> no edge")
    expect(ch["secs"][1]["refs"].get("2") is None, "negative: 'CH6 式 (2)' is another chapter's equation -> skipped")
    dotted = parse_chapter(SAMPLE.replace("qquad(1)$$", "qquad(9.1)$$").replace("用式 (1) 與", "用式 (9.1)、(9.1) 與"))
    expect(relation_edges(dotted) == {("9.1", "9.2"): ["9.1"]}, "positive: dotted label and a 、 chain are read")
    expect(eq_numbers("式 (4.1)–(4.3)") == ["4.1", "4.2", "4.3"], "range: (4.1)–(4.3) expands within its prefix")
    tagged = parse_chapter(SAMPLE.replace("\\qquad(1)$$", "\\tag{1}$$"))
    expect(relation_edges(tagged) == {}, "negative: a \\tag number is outside the contract and is not read")
    expect([s["core"] for s in ch["secs"]] == ["甲靠乙。", "丙用甲。"], "takeaway: core lines verbatim")
    expect(ch["appc"] and ch["appc"][0]["ch"] == "CH6", "appendix C row parsed")
    many = {(f"1.{i}", f"1.{i + 1}"): ["1"] for i in range(1, 26)}
    parts = split_edges(many)
    expect(len(parts) == 3 and sum(len(p) for p in parts) == 25 and all(len(p) <= SPLIT_AT for p in parts),
           "split: 25 edges -> 3 views of at most SPLIT_AT, none lost")
    lines = wrap_label("絕緣層上的 MOSFET 與三維 MOSFET").split("\\n")
    expect(all(("MOS" not in ln) or ("MOSFET" in ln) for ln in lines), "wrap: a Latin word is never split")
    raw = "絕緣層上的 MOSFET 與三維 MOSFET"
    sliced = [raw[i:i + 9] for i in range(0, len(raw), 9)]
    expect(not all(("MOS" not in ln) or ("MOSFET" in ln) for ln in sliced),
           "wrap negative control: fixed-width slicing does split MOSFET (the check can fail)")
    t2 = apply_blocks(SAMPLE, {"org-map": render_map(ch), "org-summary": "X"})
    expect(parse_chapter(t2)["secs"][0]["core"] == "甲靠乙。" and blank_blocks(t2) == blank_blocks(SAMPLE),
           "fixed point: generated blocks do not feed back into the parse")
    html_ok = ('<h2 id="sec-9-1">x</h2><h2 id="sec-9-2">y</h2>'
               f'<div class="orgmap"><p>{CAPTION_WORD}・內容組織</p><a href="#sec-9-1">a</a></div>'
               f'<div class="orgrel"><p>{CAPTION_WORD}・概念關聯</p>'
               '<path class="edge" data-edge="e" data-from="s9-1" data-to="s9-2"/></div><h2>z</h2>')
    html_bad = html_ok.replace('href="#sec-9-1"', 'href="#sec-9-9"')
    svgs = relation_svgs(parse_chapter(SAMPLE), edges)
    drawn = re.findall(r'class="edge"[^>]*?data-from="([^"]+)" data-to="([^"]+)"', svgs[0][1]) if svgs else []
    expect(drawn == [("s9-1", "s9-2")] and 'href="#sec-9-1"' in svgs[0][1],
           "archdiag: the routed view draws exactly the model's edge, nodes linked")
    tmp = Path(tempfile.mkdtemp(prefix="orgfigs_"))
    try:
        md = tmp / "s.md"
        md.write_text(SAMPLE, encoding="utf-8")
        expect(verify_page(md, html_ok) == [], "verify positive: every link resolves")
        expect(any("#sec-9-9" in p for p in verify_page(md, html_bad)), "verify negative: a dead link is reported")
        expect(any("not drawn" in p for p in verify_page(md, html_ok.replace('data-to="s9-2"', 'data-to="s9-1"'))),
               "verify negative: a model edge missing from the drawing is reported")
        expect(any("no source" in p for p in verify_page(md, html_ok.replace(
            "</div><h2>z", '<path class="edge" data-from="s9-2" data-to="s9-1"/></div><h2>z'))),
               "verify negative: a drawn edge with no source on the page is reported")
        expect(any("caption" in p for p in verify_page(md, html_ok.replace(CAPTION_WORD, "圖"))),
               "verify negative: a block without the caption word is reported")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if ok else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        sys.exit(selftest())
    if "--verify" in a:
        sys.exit(verify())
    if a[:1] == ["--opt-in"] and len(a) == 2:   # add the markers to one chapter page (it must meet chapter_shape)
        md = Path(a[1])
        raw = md.read_bytes().decode("utf-8")
        shape = chapter_shape.check(raw, str(md))
        if shape:
            sys.exit("organizer_figs: page is outside the chapter contract; fix first:\n" + "\n".join(shape))
        new, probs = opt_in(raw)
        if probs:
            sys.exit(f"organizer_figs: {md}: " + "; ".join(probs))
        md.write_bytes(new.encode("utf-8"))
        print(f"organizer_figs: opted in {md}")
        sys.exit(0)
    ch_ = refresh(check="--check" in a)
    sys.exit(1 if ("--check" in a and ch_) else 0)
