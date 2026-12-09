"""Cold-read record check for every reader-facing page of a course.

A cold reader is someone (a person, or an agent sub-session) who has NOT seen the handout, the recording or the
textbook. It reads only the finished page and lists every place where it needed one of those to follow. The
page's author fixes each finding (or answers it with a reason) and records the read in course.json:

  "cold_read": [{"date": "YYYY-MM-DD", "time": "HH:MM" (optional), "reader": "<who or which model>",
                 "lacked": "<what the reader did not have>", "findings": <int>, "fixed": <int>,
                 "answered": <int, optional>, "note": "<why an answered finding needed no edit>"}]
  an "updates" entry may carry "cold_read": "waived: <reason>" (a typo-level edit that needs no new read).

Finding (exit 1 / build WARN): the chapter's newest 內容 update (not waived) is newer than its newest cold read,
or that read left findings neither fixed nor answered. Same-day order: when the update and the read share a date
and BOTH carry "time", the times decide; otherwise the read counts as after the edit.

This is a clean kit rewrite of the origin's cold_read.py (reference-impl/_site/cold_read.py), without the origin's
start-date cutoff (it exempted pages written before the rule existed).

usage:  python -X utf8 tools/cold_read.py <course_dir>      python -X utf8 tools/cold_read.py --selftest
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def _stamp(e: dict) -> tuple[str, str]:
    return (e.get("date", ""), e.get("time", ""))


def _stale(read: dict, edit: dict) -> bool:
    if read.get("date", "") != edit["date"]:
        return read.get("date", "") < edit["date"]
    if read.get("time") and edit.get("time"):
        return read["time"] < edit["time"]
    return False


def findings(ch: dict, where: str) -> list[str]:
    edits = [u for u in ch.get("updates") or []
             if u.get("kind") == "內容" and not str(u.get("cold_read", "")).startswith("waived")]
    if not edits:
        return []
    edit = max(edits, key=_stamp)
    reads = sorted(ch.get("cold_read") or [], key=_stamp)
    if not reads:
        return [f"{where}: content changed {edit['date']} and the page has no cold read "
                f"(send a reader without the sources, fix what it finds, record it in course.json)"]
    last = reads[-1]
    out = []
    if _stale(last, edit):
        out.append(f"{where}: newest cold read {last['date']} is older than the content change {edit['date']}")
    settled = int(last.get("fixed", 0)) + int(last.get("answered", 0))
    if settled < int(last.get("findings", 0)):
        out.append(f"{where}: cold read {last['date']} found {last['findings']}, settled {settled}")
    return out


def check_course(cdir: Path) -> list[str]:
    course = json.loads((cdir / "course.json").read_text(encoding="utf-8"))
    out = []
    for ch in course["chapters"]:
        out += findings(ch, f"{cdir.name}/{ch['id']}")
    return out


def selftest() -> int:
    edit = {"date": "2026-12-10", "time": "10:00", "kind": "內容"}
    good = {"updates": [edit], "cold_read": [{"date": "2026-12-10", "time": "11:00", "findings": 5, "fixed": 4,
                                              "answered": 1}]}
    cases = {
        "no read": ({"updates": [edit]}, True),
        "read before edit": ({"updates": [edit], "cold_read": [{"date": "2026-12-09", "findings": 0, "fixed": 0}]}, True),
        "same day, earlier time": ({"updates": [edit], "cold_read": [{"date": "2026-12-10", "time": "09:00",
                                                                      "findings": 0, "fixed": 0}]}, True),
        "unsettled finding": ({"updates": [edit], "cold_read": [{"date": "2026-12-11", "findings": 3, "fixed": 2}]}, True),
        "good": (good, False),
        "waived edit": ({"updates": [dict(edit, cold_read="waived: typo")]}, False),
    }
    bad = [k for k, (ch, want) in cases.items() if bool(findings(ch, k)) != want]
    print(f"selftest: {len(cases)} cases (4 must fire, 2 must pass) -> {'ok' if not bad else 'FAIL ' + str(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a:
        sys.exit(selftest())
    if not a:
        sys.exit(__doc__)
    f = check_course(Path(a[0]))
    for x in f:
        print("FINDING", x)
    print(f"cold_read: {len(f)} finding(s)")
    sys.exit(1 if f else 0)
