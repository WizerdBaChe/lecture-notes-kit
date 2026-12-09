"""Two-sided controls for every check this kit ships. Each control runs the check on the shipped demo (must pass)
and on a planted defect in a scratch copy (must fire), and prints BOTH values, so a check that passes everything
is caught.

Run:  python -X utf8 verify/run_controls.py            (from the repo root; writes nothing inside the repo)
Exit: 0 every control behaved, 1 a control misbehaved. A control whose tool is missing (pandoc, ffmpeg) prints
SKIP with the reason and does not count as a pass; the summary line names every skip.

Optional tools: pandoc (PANDOC=<path> or on PATH) for the build control, ffmpeg (on PATH) for the video control.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]
results: list[tuple[str, str]] = []   # (name, ok | FAIL | SKIP reason)


def run(args: list, cwd: Path | None = None) -> tuple[int, str]:
    r = subprocess.run(PY + [str(a) for a in args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=cwd)
    return r.returncode, (r.stdout + r.stderr).strip()


def last(out: str) -> str:
    return out.splitlines()[-1] if out else "(no output)"


def record(name: str, ok: bool, detail: str):
    results.append((name, "ok" if ok else "FAIL"))
    print(f"[{'ok' if ok else 'FAIL'}] {name}: {detail}")


def skip(name: str, why: str):
    results.append((name, "SKIP " + why))
    print(f"[SKIP] {name}: {why}")


def scratch_copy() -> Path:
    """tools/ and demo/ copied to a scratch repo root, so a planted defect never touches the shipped files."""
    root = Path(tempfile.mkdtemp(prefix="lnk_controls_"))
    for d in ("tools", "demo"):
        shutil.copytree(REPO / d, root / d)
    return root


def edit(p: Path, old: str, new: str, count: int = 1):
    t = p.read_text(encoding="utf-8")
    if old not in t:
        raise SystemExit(f"control setup: {old!r} not in {p}")
    p.write_text(t.replace(old, new, count), encoding="utf-8", newline="\n")


def main() -> int:
    demo = REPO / "demo" / "osc-waves"
    md_rel = Path("demo/osc-waves/CH2/CH2_notes.md")

    # 1. tool selftests (each is itself two-sided: planted defects fire, clean input passes)
    for tool in ("trace_check", "cold_read", "organizer", "lecture_video", "fonts"):
        rc, out = run([REPO / "tools" / f"{tool}.py", "--selftest"])
        if "SKIP" in last(out):
            skip(f"selftest {tool}", last(out))
        else:
            record(f"selftest {tool}", rc == 0 and "FAIL" not in out, last(out))

    # 2. trace_check: shipped demo clean; a dangling page, an untagged paragraph and a wrong ledger quote fire
    rc0, out0 = run([REPO / "tools" / "trace_check.py", demo])
    s = scratch_copy()
    md = s / md_rel
    text = md.read_text(encoding="utf-8")
    m = re.search(r"〔講義 p\.3〕", text)
    edit(md, m.group(0), "〔講義 p.99〕")
    t = md.read_text(encoding="utf-8")
    para = re.compile(r"\n\n([^\n#|<$!:*>-][^\n]*〔[^〕]+〕)\n").search(t, t.index("\n## 2.2 "))
    edit(md, para.group(1), re.sub(r"〔[^〕]+〕", "", para.group(1)))
    led = s / "demo/osc-waves/_evidence/CH2.jsonl"
    rows = [json.loads(l) for l in led.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows[0]["quote"] = rows[0]["quote"] + " (planted words not on the page)"
    led.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    rc1, out1 = run([s / "tools" / "trace_check.py", s / "demo/osc-waves"])
    kinds = sorted({" ".join(l.split()[1:3]) for l in out1.splitlines() if l.startswith("ERROR")})
    record("trace_check demo vs planted", rc0 == 0 and rc1 == 1 and
           {"T1 untagged", "T2 dangling", "T3 quote"} <= set(kinds),
           f"demo -> exit {rc0}, {last(out0)} | planted -> exit {rc1}, kinds {kinds}")

    # 3. recompute: shipped page matches the script; a hand-typed number inside a generated block is caught
    rc0, out0 = run([demo / "_build" / "ch2_paper.py", "--check"])
    s = scratch_copy()
    md = s / md_rel
    t = md.read_text(encoding="utf-8")
    blk = re.search(r"<!-- gen:ex-2-2 -->(.*?)<!-- /gen:ex-2-2 -->", t, re.S)
    edit(md, blk.group(0), blk.group(0).replace("6.25", "12.5", 1))
    rc1, out1 = run([s / "demo/osc-waves/_build/ch2_paper.py", "--check"])
    record("recompute demo vs hand-edited block", rc0 == 0 and rc1 == 1,
           f"demo -> exit {rc0}, {last(out0)} | planted -> exit {rc1}, {last(out1)}")

    # 4. cold_read: shipped record settles the page; a content change after the read fires
    rc0, out0 = run([REPO / "tools" / "cold_read.py", demo])
    s = scratch_copy()
    cj = s / "demo/osc-waves/course.json"
    c = json.loads(cj.read_text(encoding="utf-8"))
    c["chapters"][0]["updates"].append({"date": "2026-12-11", "time": "09:00", "kind": "內容", "what": "planted"})
    cj.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")
    rc1, out1 = run([s / "tools" / "cold_read.py", s / "demo/osc-waves"])
    record("cold_read demo vs edit after read", rc0 == 0 and rc1 == 1,
           f"demo -> exit {rc0}, {last(out0)} | planted -> exit {rc1}, {last(out1)}")

    # 5. organizer: shipped figures match the page text; a changed 核心 line makes them stale
    rc0, out0 = run([REPO / "tools" / "organizer.py", REPO / md_rel, "--check"])
    s = scratch_copy()
    md = s / md_rel
    core = re.search(r"\*\*核心\*\*[:：]\s*([^\n〔]{6,})", md.read_text(encoding="utf-8"))
    edit(md, core.group(1), "改過的核心句（planted）" + core.group(1))
    rc1, out1 = run([s / "tools" / "organizer.py", md, "--check"])
    record("organizer demo vs changed core line", rc0 == 0 and rc1 == 1,
           f"demo -> exit {rc0}, {last(out0)} | planted -> exit {rc1}, {last(out1)}")

    # 6. build: shipped HTML is what the builder writes; a hand edit to the HTML is reported stale
    if os.environ.get("PANDOC") or shutil.which("pandoc"):
        rc0, out0 = run([REPO / "tools" / "notes_build.py", demo, "--check"])
        s = scratch_copy()
        html = s / "demo/osc-waves/CH2/CH2_notes.html"
        edit(html, "</main>", "<p>planted hand edit</p></main>")
        rc1, out1 = run([s / "tools" / "notes_build.py", s / "demo/osc-waves", "--check"])
        record("build demo vs hand-edited HTML", rc0 == 0 and rc1 == 1 and "STALE" in out1,
               f"demo -> exit {rc0}, {last(out0)} | planted -> exit {rc1}, {last(out1)}")
    else:
        skip("build demo vs hand-edited HTML", "pandoc not found (set PANDOC=<path> or put pandoc on PATH)")

    # 7. video: the shipped recording gives the shipped timeline (segments, pages, keyframes)
    if shutil.which("ffmpeg"):
        out_dir = Path(tempfile.mkdtemp(prefix="lnk_video_"))
        rec = demo / "CH2" / "recording"
        rc, out = run([REPO / "tools" / "lecture_video.py", rec / "CH2_lecture.mp4", "--pages",
                       demo / "CH2" / "handout" / "pages", "--srt", rec / "CH2_lecture.srt", "--out", out_dir])
        got = json.loads((out_dir / "timeline.json").read_text(encoding="utf-8")) if rc == 0 else {"segments": []}
        want = json.loads((rec / "timeline" / "timeline.json").read_text(encoding="utf-8"))
        sig = lambda r: [(x.get("start"), x.get("end"), x.get("page"), bool(x.get("key"))) for x in r["segments"]]
        n_key = sum(1 for x in got["segments"] if x.get("key"))
        record("video run vs shipped timeline", rc == 0 and sig(got) == sig(want),
               f"{len(got['segments'])} segments, {n_key} keyframes; same (start, end, page, key) as shipped "
               f"timeline.json -> {sig(got) == sig(want)}")
    else:
        skip("video run vs shipped timeline", "ffmpeg not on PATH")

    n_ok = sum(1 for _, v in results if v == "ok")
    fails = [n for n, v in results if v == "FAIL"]
    skips = [n for n, v in results if v.startswith("SKIP")]
    print(f"\nrun_controls: {n_ok} ok, {len(fails)} FAIL, {len(skips)} SKIP of {len(results)}"
          + (f"; FAIL: {fails}" if fails else "") + (f"; SKIP (not a pass): {skips}" if skips else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
