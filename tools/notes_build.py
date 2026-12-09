"""Build a course's notes pages: Markdown -> HTML next to each .md, plus the course index. Runs the checks.

Order per chapter: organizer figures refreshed in the .md (organizer.py) -> pandoc to HTML (MathML, so pages
render offline in any current browser) -> source tags turned into labelled spans -> page shell (left: course and
section nav; centre: the notes; right rail: what this page rests on, counted from its tags).
Then the checks: trace_check (ERROR = exit 1), the chapter's recompute script in --check mode (drift = exit 1),
cold_read (WARN: shown, does not stop a build; a release gate treats it as a finding).

Needs pandoc (PATH, or PANDOC=<path to pandoc executable>). The built .html pages are committed, so reading the
demo needs nothing; only rebuilding does.

usage:  python -X utf8 tools/notes_build.py <course_dir> [--check]
        --check: build into memory and report pages whose committed HTML differs (exit 1), write nothing.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cold_read  # noqa: E402
import organizer  # noqa: E402
import trace_check  # noqa: E402

CSS = HERE / "assets" / "notes.css"
TAG_RE = re.compile(r"〔([^〕]+)〕")
KIND = {"講義": "handout", "手寫": "hand", "書": "book", "錄音": "rec", "推導": "own", "勘誤": "err",
        "應注意": "warn", "未核原文": "unchecked"}
LEGEND = [("handout", "講義頁"), ("hand", "講義上的手寫"), ("book", "原文書頁"), ("rec", "課堂錄音時間"),
          ("own", "本筆記推導"), ("err", "講義勘誤"), ("warn", "本筆記提醒"), ("unchecked", "未核原文")]


def find_pandoc() -> str:
    p = os.environ.get("PANDOC") or shutil.which("pandoc")
    if not p:
        sys.exit("notes_build: pandoc not found (install it, or set PANDOC=<path>)")
    return p


def pandoc(pd: str, md: str) -> str:
    r = subprocess.run([pd, "-f", "markdown+tex_math_dollars", "-t", "html5", "--mathml", "--section-divs",
                        "--wrap=none"], input=md.encode("utf-8"), capture_output=True)
    if r.returncode:
        raise SystemExit("pandoc: " + r.stderr.decode("utf-8", "replace"))
    return r.stdout.decode("utf-8").replace("\r\n", "\n")


def kind_of(tag: str) -> str:
    head = re.match(r"(講義|手寫|書|錄音|推導|勘誤|應注意|未核原文)", tag)
    return KIND[head.group(1)] if head else "other"


def tag_spans(h: str) -> str:
    def sub(m):
        t = m.group(1)
        return f'<span class="src src-{kind_of(t)}">{t}</span>'
    # only in text, never inside attribute values (alt text of figures keeps the plain bracket form)
    # and never inside <code> (a page may show the tag syntax itself)
    out, in_code = [], False
    for p in re.split(r"(<[^>]+>)", h):
        if p.startswith("<"):
            in_code = p.startswith("<code") or (in_code and not p.startswith("</code"))
            out.append(p)
        else:
            out.append(p if in_code else TAG_RE.sub(sub, p))
    return "".join(out)


def boxes(h: str) -> str:
    def sub(m):
        body = m.group(1)
        cls = "err" if "src-err" in body[:400] else ("warn" if "src-warn" in body[:400] else "")
        return f'<blockquote class="box {cls}">{body}</blockquote>' if cls else m.group(0)
    return re.sub(r"<blockquote>(.*?)</blockquote>", sub, h, flags=re.S)


def split_head(md: str) -> tuple[str, str, str]:
    """(title, lead markdown, body markdown) from a page that opens with `# title` and a `>` lead."""
    lines = md.split("\n")
    title = lines[0].removeprefix("# ").strip()
    i, lead = 1, []
    while i < len(lines) and not lines[i].strip():
        i += 1
    while i < len(lines) and lines[i].startswith(">"):
        lead.append(lines[i][1:].strip())
        i += 1
    return title, "\n".join(lead), "\n".join(lines[i:])


def toc(body_html: str) -> list[tuple[str, str]]:
    return [(m.group(1), re.sub(r"<[^>]+>", "", m.group(2)))
            for m in re.finditer(r'<section id="([^"]+)" class="level2">\s*<h2>(.*?)</h2>', body_html, re.S)]


def page(course: dict, ch: dict, title: str, lead_html: str, body: str, counts: Counter, css_rel: str,
         index_rel: str) -> str:
    nav = "\n".join(f'<a class="l2" href="#{i}">{html.escape(t)}</a>' for i, t in toc(body))
    rail = "\n".join(f'<li><span class="src src-{k}">{lab}</span><b>{counts.get(k, 0)}</b></li>'
                     for k, lab in LEGEND if counts.get(k, 0))
    srcs = []
    for key, lab in (("handout_pdf", "講義 PDF"), ("textbook", "原文書摘頁"), ("transcript", "課堂逐字稿")):
        if ch.get(key):
            p = Path(ch[key])
            rel = os.path.relpath(p, Path(ch["md"]).parent).replace("\\", "/")
            srcs.append(f'<li><a href="{html.escape(rel)}">{lab}</a></li>')
    reads = ch.get("cold_read") or []
    cr = (f'<p class="rs">冷讀 {reads[-1]["date"]}：找到 {reads[-1]["findings"]} 處、'
          f'已處理 {int(reads[-1].get("fixed", 0)) + int(reads[-1].get("answered", 0))} 處</p>') if reads else \
        '<p class="rs">尚未冷讀</p>'
    upd = content_update(ch)
    return f"""<!doctype html>
<html lang="zh-Hant" data-page-class="document-long">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}｜{html.escape(course['title'])}</title>
<link rel="stylesheet" href="{css_rel}">
</head>
<body>
<nav id="side" aria-label="章節導覽">
<h1>{html.escape(course['title'])}</h1>
<a class="l1" href="{index_rel}">← 課程首頁</a>
<a class="l1 cur" href="#top">{html.escape(ch['id'])}　{html.escape(ch['short'])}</a>
{nav}
</nav>
<main id="top">
<header class="pagehead">
<h1 class="title">{html.escape(title)}</h1>
<div class="lead">{lead_html}</div>
<p class="meta">{('更新 ' + upd['date'] + '：' + html.escape(upd['what'])) if upd else ''}</p>
</header>
{body}
</main>
<aside id="rail" aria-label="本頁的出處">
<h3>本頁每一句站在哪裡</h3>
<ul class="legend">
{rail}
</ul>
<p class="rs">共 {sum(counts.values())} 個出處標籤；建置時檢查每段都有標籤、每個頁碼都存在。</p>
<h3>來源檔</h3>
<ul class="srcfiles">
{''.join(srcs)}
</ul>
<h3>冷讀</h3>
{cr}
</aside>
</body>
</html>
"""


def build_chapter(pd: str, cdir: Path, course: dict, ch: dict, check: bool = False) -> tuple[Path, str]:
    md_path = cdir / ch["md"]
    if organizer.refresh(md_path, check=check):
        print(f"{'STALE organizer blocks in' if check else 'organizer refreshed'} {ch['md']}")
    md = md_path.read_text(encoding="utf-8")
    title, lead, body_md = split_head(md)
    counts = Counter(kind_of(t) for t in TAG_RE.findall(body_md))
    body = boxes(tag_spans(pandoc(pd, body_md)))
    lead_html = tag_spans(pandoc(pd, lead)) if lead else ""
    depth = len(Path(ch["md"]).parent.parts)
    up = "../" * depth
    out = md_path.with_suffix(".html")
    return out, page(course, ch, title, lead_html, body, counts, up + "_assets/notes.css", up + "index.html")


def content_update(ch: dict) -> dict | None:
    """The newest update a reader is told about: a content change (kind 內容). A look-only change (外觀) is kept
    in course.json for the record but is not news to the reader."""
    ups = [u for u in ch.get("updates") or [] if u.get("kind", "內容") == "內容"]
    return ups[-1] if ups else None


def build_index(cdir: Path, course: dict) -> str:
    rows = []
    for ch in course["chapters"]:
        href = Path(ch["md"]).with_suffix(".html").as_posix()
        upd = (content_update(ch) or {}).get("date", "")
        rows.append(f'<div class="card"><div class="cid">{html.escape(ch["id"])}</div><h2><a href="{href}">'
                    f'{html.escape(ch["short"])}</a></h2><p class="rs">{upd}</p></div>')
    return f"""<!doctype html>
<html lang="zh-Hant" data-page-class="document-short">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(course['title'])}</title><link rel="stylesheet" href="_assets/notes.css"></head>
<body class="hub"><main class="hub">
<h1 class="title">{html.escape(course['title'])}</h1>
<p class="lead">{html.escape(course.get('subtitle', ''))}</p>
<div class="cards">{''.join(rows)}</div>
</main></body></html>
"""


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    cdir = Path(argv[0]).resolve()
    check = "--check" in argv
    course = json.loads((cdir / "course.json").read_text(encoding="utf-8"))
    pd = find_pandoc()
    outs: dict[Path, str] = {cdir / "index.html": build_index(cdir, course)}
    for ch in course["chapters"]:
        p, h = build_chapter(pd, cdir, course, ch, check)
        outs[p] = h
    if check:
        stale = [p for p, h in outs.items() if not p.exists() or p.read_text(encoding="utf-8") != h]
        for p in stale:
            print(f"STALE {p.relative_to(cdir)}")
    else:
        (cdir / "_assets").mkdir(exist_ok=True)
        shutil.copyfile(CSS, cdir / "_assets" / "notes.css")
        for p, h in outs.items():
            p.write_text(h, encoding="utf-8", newline="\n")
        stale = []
    rc = 0
    errs, n = trace_check.check_course(cdir)
    for e in errs:
        print("ERROR", e)
    print(f"trace_check: {n} source tags, {len(errs)} error(s)")
    rc |= bool(errs)
    for ch in course["chapters"]:
        if ch.get("recompute"):
            r = subprocess.run([sys.executable, "-X", "utf8", str(cdir / ch["recompute"]), "--check"],
                               capture_output=True, text=True, encoding="utf-8")
            print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip())
            rc |= r.returncode != 0
    for f in cold_read.check_course(cdir):
        print("WARN cold-read", f)
    print(f"notes_build: {len(outs)} page(s) {'checked' if check else 'written'}"
          + (f", {len(stale)} stale" if check else ""))
    return 1 if (rc or stale) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
