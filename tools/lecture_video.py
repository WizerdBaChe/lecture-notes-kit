"""Lecture screen recording -> which handout page is on screen when, what was said over it, and where ink was drawn.

Reading a whole lecture video frame by frame is expensive, and most of the time the picture IS the handout.
This tool lets a reader (person or agent) look only at what the handout does not already say:

  1. sample the video at 1 fps as small greyscale frames (one ffmpeg pipe, no files written);
  2. cut it into segments where the picture jumps (a page change); segments shorter than MIN_SEG merge forward;
  3. match each segment's settled frame to the handout page images (normalised correlation of thumbnails);
  4. measure ink drawn during the segment (first vs last frame of the segment, changed-pixel fraction);
     a segment with ink, or matching no page (a board, another window), exports ONE full-size keyframe;
  5. cut the transcript (.srt) by segment, so each page gets the words said over it.

Outputs in --out: timeline.json, timeline.md (page index, then one row per segment), key_<mmss>.png.

Page images: --pages DIR (p01.png, p02.png, ... one per handout page; render them with any PDF tool, e.g.
`pdftoppm -png -r 50 handout.pdf DIR/p`; names are read for the trailing page number). This kit version is
a clean rewrite of the origin tool, which also matches by ORB features for recordings where the slide fills
only part of the frame (an edit-view or meeting layout); that path is not carried here (docs/DEVELOPER.md).

usage:
  python -X utf8 tools/lecture_video.py <video.mp4> --pages <dir> [--srt <file.srt>] --out <dir>
  python -X utf8 tools/lecture_video.py --selftest
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

SW, SH = 160, 90       # sampling size (greyscale)
CUT = 9.0              # mean |diff| (0-255) between consecutive samples that starts a new segment
CUT_FRAC = 0.02        # share of sampled pixels changed by more than SAMPLE_PIX that also cuts
SAMPLE_PIX = 18        # per-pixel |diff| at sampling size that counts as changed
MIN_SEG = 3           # seconds; shorter segments are transitions, merged forward
MATCH_MIN = 0.55       # thumbnail correlation that counts as a page match ...
MARGIN_MIN = 0.15      # ... or a clear lead over the runner-up page
INK_MIN = 0.004        # changed-pixel fraction between a segment's first and last frame that counts as ink
PIX_DIFF = 40          # per-pixel |diff| (0-255) that counts as changed (codec noise stays well below)


def need_ffmpeg():
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("lecture_video: ffmpeg and ffprobe must be on PATH")


def duration(video: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video)],
                       capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


def sample(video: Path) -> np.ndarray:
    """1 fps greyscale frames, shape (n, SH, SW), uint8."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps=1,scale={SW}:{SH},format=gray",
                        "-f", "rawvideo", "-"], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, np.uint8)
    return a[: a.size // (SW * SH) * SW * SH].reshape(-1, SH, SW)


def grab(video: Path, t: float) -> np.ndarray:
    """One full-size RGB frame at time t (seconds)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "json", str(video)], capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"][0]
    w, h = s["width"], s["height"]
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8)[: w * h * 3].reshape(h, w, 3)


def thumb(a: np.ndarray) -> np.ndarray:
    """Zero-mean, unit-norm thumbnail vector of a greyscale image (any size), for correlation."""
    from PIL import Image
    im = Image.fromarray(a).resize((64, 36))
    v = np.asarray(im, np.float64).ravel()
    v = v - v.mean()
    n = np.linalg.norm(v)
    return v / n if n else v


def page_thumbs(pages_dir: Path) -> dict[int, np.ndarray]:
    from PIL import Image
    out = {}
    for f in sorted(pages_dir.glob("*.png")):
        m = re.search(r"(\d+)$", f.stem)
        if m and "annotated" not in f.stem:
            out[int(m.group(1))] = thumb(np.asarray(Image.open(f).convert("L")))
    if not out:
        sys.exit(f"lecture_video: no page images (p01.png ...) in {pages_dir}")
    return out


def segments(frames: np.ndarray) -> list[tuple[int, int]]:
    """[start, end) second ranges split where consecutive samples differ by more than CUT on average, or where
    more than CUT_FRAC of the pixels changed (a white slide replaced by another white slide moves the mean
    by only 1.5-4 levels; measured once on the first demo recording while building this, not kept as a record;
    the recorded basis is the changed-pixel share in docs/EVIDENCE.md)."""
    dd = np.abs(np.diff(frames.astype(np.int16), axis=0))
    mean, frac = dd.mean(axis=(1, 2)), (dd > SAMPLE_PIX).mean(axis=(1, 2))
    cuts = [0] + [i + 1 for i in range(len(dd)) if mean[i] > CUT or frac[i] > CUT_FRAC] + [len(frames)]
    segs = [(a, b) for a, b in zip(cuts, cuts[1:]) if b > a]
    merged: list[list[int]] = []
    for a, b in segs:
        if merged and (b - a) < MIN_SEG:
            merged[-1][1] = b          # a transition: give it to the previous segment
        else:
            merged.append([a, b])
    return [tuple(s) for s in merged]


def match(frame: np.ndarray, pages: dict[int, np.ndarray]) -> tuple[int | None, float, float]:
    v = thumb(frame)
    scores = sorted(((float(v @ p), k) for k, p in pages.items()), reverse=True)
    best, page = scores[0]
    second = scores[1][0] if len(scores) > 1 else -1.0
    ok = best >= MATCH_MIN or (best - second) >= MARGIN_MIN
    return (page if ok else None), best, best - second


def ink_fraction(video: Path, a: int, b: int) -> float:
    first = grab(video, a + 0.5).astype(np.int16)
    last = grab(video, max(a + 0.5, b - 0.5)).astype(np.int16)
    return float((np.abs(last - first).max(axis=2) > PIX_DIFF).mean())


def srt_cues(path: Path | None) -> list[tuple[float, float, str]]:
    if not path:
        return []
    def sec(s):
        h, m, rest = s.split(":")
        return int(h) * 3600 + int(m) * 60 + float(rest.replace(",", "."))
    out = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8").strip()):
        lines = block.strip().splitlines()
        if len(lines) >= 3 and "-->" in lines[1]:
            a, b = [x.strip() for x in lines[1].split("-->")]
            out.append((sec(a), sec(b), " ".join(lines[2:])))
    return out


def mmss(t: float) -> str:
    return f"{int(t) // 60:02d}:{int(t) % 60:02d}"


def run(video: Path, pages_dir: Path, srt: Path | None, out: Path) -> dict:
    need_ffmpeg()
    out.mkdir(parents=True, exist_ok=True)
    frames = sample(video)
    pages = page_thumbs(pages_dir)
    cues = srt_cues(srt)
    rows = []
    for a, b in segments(frames):
        settled = frames[max(a, b - 2)]
        page, score, lead = match(settled, pages)
        ink = ink_fraction(video, a, b) if page is not None else 0.0
        said = [t for (s, e, t) in cues if s < b and e > a and (min(e, b) - max(s, a)) >= 0.5 * min(e - s, b - a)]
        row = {"start": a, "end": b, "page": page, "score": round(score, 3), "lead": round(lead, 3),
               "ink": round(ink, 4), "ink_drawn": ink >= INK_MIN, "said": said, "key": None}
        if page is None or ink >= INK_MIN:
            from PIL import Image
            key = out / f"key_{mmss(b - 1).replace(':', '')}.png"
            Image.fromarray(grab(video, b - 0.5)).save(key)
            row["key"] = key.name
        rows.append(row)
    # consecutive segments on the same page with no keyframe merge (a page left on screen while ink appears
    # and disappears is NOT merged: the key segment keeps its own row)
    merged: list[dict] = []
    for r in rows:
        p = merged[-1] if merged else None
        if p and p["page"] == r["page"] and r["page"] is not None and not p["key"] and not r["key"]:
            p["end"], p["said"] = r["end"], p["said"] + r["said"]
        else:
            merged.append(r)
    result = {"video": video.name, "duration": round(duration(video), 1), "pages_dir": pages_dir.name,
              "segments": merged}
    (out / "timeline.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "timeline.md").write_text(timeline_md(result), encoding="utf-8")
    return result


def timeline_md(res: dict) -> str:
    idx: dict = {}
    for s in res["segments"]:
        idx.setdefault(s["page"], []).append(f"{mmss(s['start'])}–{mmss(s['end'])}")
    lines = [f"# 錄影對頁：{res['video']}（{mmss(res['duration'])}）", "",
             "## 頁碼索引", "", "| 講義頁 | 出現時段 |", "|---|---|"]
    for p in sorted(idx, key=lambda x: (x is None, x or 0)):
        lines.append(f"| {'p.' + str(p) if p else '對不到講義（黑板或其他畫面）'} | {'、'.join(idx[p])} |")
    lines += ["", "## 逐段", "", "| 時段 | 畫面 | 筆跡 | 關鍵畫面 | 這段說了什麼 |", "|---|---|---|---|---|"]
    for s in res["segments"]:
        lines.append(f"| {mmss(s['start'])}–{mmss(s['end'])} | {'p.' + str(s['page']) if s['page'] else '—'}"
                     f" ({s['score']:.2f}) | {'有' if s['ink_drawn'] else ''} | {s['key'] or ''} | "
                     f"{' '.join(s['said']).replace('|', '／')} |")
    return "\n".join(lines) + "\n"


def selftest() -> int:
    """Two-sided controls on synthetic frames: a page change cuts, codec-level noise does not; a page image
    matches itself and a blank board matches nothing."""
    rng = np.random.default_rng(0)
    a = rng.integers(0, 255, (SH, SW), dtype=np.uint8)
    b = rng.integers(0, 255, (SH, SW), dtype=np.uint8)
    noisy = np.clip(a.astype(np.int16) + rng.integers(-3, 4, a.shape), 0, 255).astype(np.uint8)
    w1 = np.full((SH, SW), 250, np.uint8)
    w1[10:20, 10:150] = 30                      # a white slide with one text line ...
    w2 = w1.copy()
    w2[40:48, 10:120] = 30                      # ... and the next slide: same frame, one more line (~6 %)
    frames = np.stack([a] * 5 + [noisy] * 5 + [b] * 5 + [w1] * 5 + [w2] * 5)
    segs = segments(frames)
    ok_cut = segs == [(0, 10), (10, 15), (15, 20), (20, 25)]
    pages = {1: thumb(a), 2: thumb(b)}
    p_self, *_ = match(noisy, pages)
    board = np.full((SH, SW), 60, np.uint8)
    board[30:40, 20:140] = 230
    p_board, *_ = match(board, pages)
    print(f"selftest: cut at page changes (incl. white->white) and not at noise -> {segs} {'ok' if ok_cut else 'FAIL'}; "
          f"noisy page 1 matches {p_self} {'ok' if p_self == 1 else 'FAIL'}; "
          f"board matches {p_board} {'ok' if p_board is None else 'FAIL'}")
    return 0 if ok_cut and p_self == 1 and p_board is None else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video", nargs="?", type=Path)
    ap.add_argument("--pages", type=Path)
    ap.add_argument("--srt", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not (a.video and a.pages and a.out):
        ap.error("video, --pages and --out are required")
    res = run(a.video, a.pages, a.srt, a.out)
    n_key = sum(1 for s in res["segments"] if s["key"])
    print(f"lecture_video: {len(res['segments'])} segments, {n_key} keyframes -> {a.out / 'timeline.md'}")
