"""Source-tag check: every sentence block of a notes page names what it rests on, and every tag resolves.

Tags (one vocabulary for every page; SKILL.md "Source tags"):
  〔講義 p.N〕 handout page N        〔手寫 p.N〕 handwriting on handout page N
  〔書 p.N〕   textbook printed page N 〔錄音 mm:ss〕 lecture recording time
  〔推導〕     this page's own derivation or summary   〔勘誤〕 the handout is wrong here (shown as a red box)
  〔應注意〕   this page's own caution                  〔未核原文〕 only a second-hand source was read

Checks (ERROR = exit 1):
  T1 untagged   a paragraph or list item inside a numbered `## n.m` section, or in 來源與界線, with no tag.
                Exempt: headings, tables, figures, generated blocks, `**這節在回答什麼**` lines, an example's
                bold title line (`**例 2.1　...**`), a line that is only a display formula, fenced-div markers.
                Tag syntax inside `inline code` is not a citation and is ignored.
  T2 dangling   〔講義 p.N〕/〔手寫 p.N〕 beyond the handout's page count, 〔書 p.N〕 outside the textbook's printed
                range, 〔錄音 mm:ss〕 past the transcript's end.
  T3 quote      each row of the chapter's evidence ledger (`_evidence/<chapter>.jsonl`: {"id", "src":
                "handout"|"textbook", "page": printed page, "quote"}) must find its quote on that page's text
                (`*.pages.json`, whitespace-normalised). A ledger row is how a sentence is pinned to the exact
                words on the page, not just to a page number.
Sources are named per chapter in course.json: "handout", "textbook" (paths to *.pages.json), "transcript" (.srt).

usage:  python -X utf8 tools/trace_check.py <course_dir> [--chapter CH2]
        python -X utf8 tools/trace_check.py --selftest
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_blocks  # noqa: E402

TAG_RE = re.compile(r"〔([^〕]+)〕")
KIND_RE = re.compile(r"^(講義|手寫|書)\s*p\.(\d+)(?:[–-](\d+))?$|^錄音\s*(\d+):(\d\d)$|^(推導|勘誤|應注意|未核原文)$")
SEC_RE = re.compile(r"^## (\d+\.\d+)\s|^## 來源與界線", re.M)
H2_RE = re.compile(r"^## ", re.M)


def pages_of(p: Path) -> tuple[dict[int, str], int]:
    d = json.loads(p.read_text(encoding="utf-8"))
    off = int(d.get("printed_offset", 0))
    return {int(k) + off: v for k, v in d["pages"].items()}, off


def srt_end(p: Path) -> float:
    ends = re.findall(r"--> (\d\d):(\d\d):(\d\d)", p.read_text(encoding="utf-8"))
    return max((int(h) * 3600 + int(m) * 60 + int(s) for h, m, s in ends), default=0)


def blocks_in(body: str) -> list[tuple[int, str]]:
    """(line number offset, text) of each paragraph or list item that needs a tag."""
    out, cur, start, in_fence = [], [], 0, 0
    lines = body.split("\n")

    def flush():
        if cur:
            out.append((start, " ".join(cur)))
        cur.clear()
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith(":::"):
            flush()
            continue
        if (not s or s.startswith(("#", "|", "![", "<", "$$")) or s.startswith("**這節在回答什麼**")
                or re.fullmatch(r"\*\*例 [\d.]+\s.*\*\*", s)
                or re.fullmatch(r"\$\$.*\$\$", s)):
            flush()
            continue
        if re.match(r"^(- |\d+\. |> )", s):
            flush()
            start = i
            cur.append(s)
            continue
        if not cur:
            start = i
        cur.append(s)
    flush()
    return out


def check_text(text: str, handout: dict[int, str], book: dict[int, str], rec_end: float,
               ledger: list[dict], where: str) -> list[str]:
    errs = []
    text = gen_blocks.blank(text, tuple(gen_blocks.keys(text)))
    # inline code shows tag syntax, it is not a citation: mask it (same length, so line numbers hold)
    text = re.sub(r"`[^`\n]*`", lambda m: "`" + "x" * (len(m.group(0)) - 2) + "`", text)
    line0 = {m.start(): text.count("\n", 0, m.start()) + 1 for m in H2_RE.finditer(text)}
    for m in SEC_RE.finditer(text):
        nxt = H2_RE.search(text, m.end())
        body = text[m.end(): nxt.start() if nxt else len(text)]
        body = body.split("\n", 1)[1] if "\n" in body else ""
        base = line0.get(m.start(), 0) + 1
        for off, para in blocks_in(body):
            if len(re.sub(r"\$[^$]*\$|\s", "", para)) < 8:
                continue
            if not TAG_RE.search(para):
                errs.append(f"T1 untagged {where}:{base + off}: {para[:50]}")
    for m in TAG_RE.finditer(text):
        for tag in re.split(r"[；;]\s*", m.group(1)):
            k = KIND_RE.match(tag.strip())
            ln = text.count("\n", 0, m.start()) + 1
            if not k:
                errs.append(f"T2 unknown-tag {where}:{ln}: 〔{tag}〕")
                continue
            if k.group(1) in ("講義", "手寫"):
                for n in filter(None, (k.group(2), k.group(3))):
                    if int(n) not in handout:
                        errs.append(f"T2 dangling {where}:{ln}: 〔{tag}〕 (handout has p.{min(handout)}–{max(handout)})")
            elif k.group(1) == "書":
                for n in filter(None, (k.group(2), k.group(3))):
                    if int(n) not in book:
                        errs.append(f"T2 dangling {where}:{ln}: 〔{tag}〕 (textbook excerpt has p."
                                    f"{min(book) if book else '-'}–{max(book) if book else '-'})")
            elif k.group(4):
                t = int(k.group(4)) * 60 + int(k.group(5))
                if t > rec_end:
                    errs.append(f"T2 dangling {where}:{ln}: 〔{tag}〕 (transcript ends at {int(rec_end)} s)")
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    for row in ledger:
        src = handout if row["src"] == "handout" else book
        page = src.get(int(row["page"]), "")
        if norm(row["quote"]) not in norm(page):
            errs.append(f"T3 quote {where} ledger {row['id']}: not found on {row['src']} p.{row['page']}: "
                        f"{row['quote'][:40]!r}")
    return errs


def check_course(cdir: Path, only: str | None = None) -> tuple[list[str], int]:
    course = json.loads((cdir / "course.json").read_text(encoding="utf-8"))
    errs, n_tags = [], 0
    for ch in course["chapters"]:
        if only and ch["id"] != only:
            continue
        md = cdir / ch["md"]
        handout = pages_of(cdir / ch["handout"])[0] if ch.get("handout") else {}
        book = pages_of(cdir / ch["textbook"])[0] if ch.get("textbook") else {}
        rec = srt_end(cdir / ch["transcript"]) if ch.get("transcript") else 0
        lp = cdir / "_evidence" / f"{ch['id']}.jsonl"
        ledger = [json.loads(l) for l in lp.read_text(encoding="utf-8").splitlines() if l.strip()] if lp.exists() else []
        text = md.read_text(encoding="utf-8")
        n_tags += len(TAG_RE.findall(text))
        errs += check_text(text, handout, book, rec, ledger, ch["md"])
    return errs, n_tags


def selftest() -> int:
    handout = {1: "title", 2: "γ = b/2m"}
    book = {41: "x'' + 2 gamma x' + omega0^2 x = 0."}
    good = ("## 1.1 甲 {#a}\n\n阻尼率定義成 b/2m。〔講義 p.2〕\n\n- 原文書同樣寫法。〔書 p.41〕\n\n"
            "老師口頭強調這點。〔錄音 00:10〕\n")
    ledger = [{"id": "L1", "src": "handout", "page": 2, "quote": "γ = b/2m"}]
    ok_good = check_text(good, handout, book, 30, ledger, "good") == []
    bad = good.replace("〔書 p.41〕", "").replace("〔講義 p.2〕", "〔講義 p.9〕").replace("00:10", "05:00")
    bad_ledger = [{"id": "L2", "src": "textbook", "page": 41, "quote": "gamma = b/m"}]
    got = check_text(bad, handout, book, 30, bad_ledger, "bad")
    kinds = sorted({g.split()[0] + " " + g.split()[1] for g in got})
    want = ["T1 untagged", "T2 dangling", "T3 quote"]
    ok_bad = kinds == want
    print(f"selftest: clean page passes -> {'ok' if ok_good else 'FAIL'}; planted untagged, dangling page, "
          f"late timestamp and wrong quote all fire -> {kinds} {'ok' if ok_bad else 'FAIL'}")
    return 0 if ok_good and ok_bad else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        sys.exit(selftest())
    if not a:
        sys.exit(__doc__)
    only = a[a.index("--chapter") + 1] if "--chapter" in a else None
    errs, n = check_course(Path(a[0]), only)
    for e in errs:
        print("ERROR", e)
    print(f"trace_check: {n} source tags, {len(errs)} error(s)")
    sys.exit(1 if errs else 0)
