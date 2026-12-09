"""Cold-read record check for every reader-facing page of the notes site.

Property (user ruling 2026-11-12, after classmates could not learn from exam pages that had never been cold-read):
every page a course lists -- chapter note, homework, past-exam, drill, guess page, A4 cheat sheet, prebuilt page --
is read by a cold reader (a subagent that has NOT seen the lecture slides, exam papers or other source files)
after its content changes, and every finding is fixed before the page ships.

course.json, per chapter entry:
  "cold_read": [{"date": "YYYY-MM-DD", "reader": "<model>", "lacked": "<what the reader did not see>",
                 "findings": <int>, "fixed": <int>, "answered": <int, optional>}]
  "answered" counts findings settled by a reasoned reply instead of an edit (the reason goes in "note").
  an "updates" entry may carry "cold_read": "waived: <reason>" (a typo-level content edit that needs no new read).

Same-day order: an "updates" entry and a "cold_read" entry may carry an optional "time": "HH:MM" (24 h, local).
When the newest 內容 update and the newest read fall on the same date and BOTH carry a time, the times decide; when
either lacks one, the date alone decides (a same-day read then counts as after the edit). So an edit made after a
same-day read must carry a time (and so must the read), or it is invisible to this check.

Finding (cold_read_findings): the page's newest 內容 update dated on/after START that is not waived is newer than its
newest cold read, or the newest read left findings unfixed. Pages whose newest 內容 date is before START are not
retrofitted. build_notes.py prints findings as WARN; build_deploy.py treats them as gate findings (exit 1).
"""
START = "2026-11-12"


def _content_dates(ch):
    return [u["date"] for u in ch.get("updates") or []
            if u.get("kind") == "內容" and not str(u.get("cold_read", "")).startswith("waived")]


def _stamp(entry):
    """(date, time) sort key; a missing time sorts first within its date."""
    return (entry.get("date", ""), entry.get("time", ""))


def _newest_content(ch):
    ups = [u for u in ch.get("updates") or []
           if u.get("kind") == "內容" and not str(u.get("cold_read", "")).startswith("waived")]
    return max(ups, key=_stamp)


def _read_is_stale(read, edit):
    """True when the read precedes the edit: by date, or by time when both carry one on the same date."""
    if read.get("date", "") != edit["date"]:
        return read.get("date", "") < edit["date"]
    if read.get("time") and edit.get("time"):
        return read["time"] < edit["time"]
    return False


def cold_read_findings(ch, where):
    dates = _content_dates(ch)
    if not dates or max(dates) < START:
        return []
    last = max(dates)
    edit = _newest_content(ch)
    reads = sorted(ch.get("cold_read") or [], key=_stamp)
    if not reads:
        return [f"{where}: content changed {last} and the page has no cold_read record "
                f"(send a cold reader without the sources, fix what it finds, record it in course.json)"]
    r = reads[-1]
    out = []
    if _read_is_stale(r, edit):
        when = " ".join(x for x in (edit["date"], edit.get("time", "")) if x)
        rwhen = " ".join(x for x in (r.get("date", ""), r.get("time", "")) if x)
        out.append(f"{where}: content changed {when} after the last cold read ({rwhen}); read it again")
    if isinstance(r.get("findings"), int) and isinstance(r.get("fixed"), int):
        left = r["findings"] - r["fixed"] - int(r.get("answered") or 0)
        if left > 0:
            out.append(f"{where}: cold read {r.get('date')} left {left} finding(s) neither fixed nor answered")
    return out


def selftest():
    """Known-bad pages must fire, known-good and grandfathered pages must not."""
    upd = lambda d, **k: {"date": d, "kind": "內容", "what": "x", **k}
    read = lambda d, f=3, x=3: {"date": d, "reader": "sonnet", "lacked": "slides", "findings": f, "fixed": x}
    bad_none = {"updates": [upd("2026-11-12")]}
    bad_stale = {"updates": [upd("2026-11-14")], "cold_read": [read("2026-11-12")]}
    bad_unfixed = {"updates": [upd("2026-11-12")], "cold_read": [read("2026-11-12", 5, 3)]}
    good = {"updates": [upd("2026-11-12")], "cold_read": [read("2026-11-12")]}
    answered = {"updates": [upd("2026-11-12")], "cold_read": [{**read("2026-11-12", 5, 3), "answered": 2}]}
    bad_short = {"updates": [upd("2026-11-12")], "cold_read": [{**read("2026-11-12", 5, 3), "answered": 1}]}
    waived = {"updates": [upd("2026-11-12"), upd("2026-11-14", cold_read="waived: typo")],
              "cold_read": [read("2026-11-12")]}
    old = {"updates": [upd("2026-10-01")]}
    # same-day order: an edit at 15:00 after a read at 10:00 fires; a read after the edit, or no times, does not
    bad_sameday = {"updates": [upd("2026-12-06", time="15:00")],
                   "cold_read": [{**read("2026-12-06"), "time": "10:00"}]}
    good_sameday = {"updates": [upd("2026-12-06", time="09:00")],
                    "cold_read": [{**read("2026-12-06"), "time": "10:00"}]}
    # two reads the same day: the later one (by time) is the one judged
    good_reread = {"updates": [upd("2026-12-06", time="15:00")],
                   "cold_read": [{**read("2026-12-06", 2, 2), "time": "16:00"},
                                 {**read("2026-12-06", 5, 3), "time": "10:00"}]}
    untimed = {"updates": [upd("2026-12-06", time="15:00")], "cold_read": [read("2026-12-06")]}
    return (all(len(cold_read_findings(c, "t")) == 1
                for c in (bad_none, bad_stale, bad_unfixed, bad_short, bad_sameday))
            and not any(cold_read_findings(c, "t")
                        for c in (good, answered, waived, old, good_sameday, good_reread, untimed)))


if __name__ == "__main__":
    print("self-test", "fired" if selftest() else "DID NOT FIRE")
