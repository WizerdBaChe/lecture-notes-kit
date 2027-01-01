# Evidence

What was measured, where the method comes from, and which rule is enforced by which line of code. Line numbers
refer to the files as of v0.1.1 and are refreshed at each release.

## Measured (author machine, 2026-12-10)

The controls were run again on 2027-01-02 for v0.1.1, on a fresh clone under an empty home, with the same result; the
other rows are the 2026-12-10 measurements.

Windows 11, Python 3.12.7, pandoc 3.9, ffmpeg 8.1. Transcript: [`verify/controls_run.txt`](../verify/controls_run.txt).

| what | result |
|---|---|
| `verify/run_controls.py` | 11 ok, 0 FAIL, 0 SKIP of 11 (each control prints the shipped-demo value and the planted-defect value) |
| `tools/fonts.py --selftest` | share of dark pixels in one glyph pair: variable file at its default 0.0681, static 400 instance 0.1221, static 700 instance 0.1741 |
| `tools/trace_check.py` on the demo | 122 source tags, 0 errors; planted defects give `T1 untagged`, `T2 dangling`, `T3 quote` |
| `demo/osc-waves/_build/ch2_paper.py --check` | 0 blocks differ; a hand-typed `12.5` inside block `ex-2-2` -> 1 block differs, exit 1 |
| recompute vs handout | example 2.1: ω0 = 20 rad/s, γ = 1 s⁻¹, Q = 10, ωd = 19.97 rad/s, all agree with the handout (tolerance 0.5 %); example 2.2: A = 0.0625 m = 6.25 cm vs printed 12.5 cm -> disagree (the planted printed error) |
| `tools/cold_read.py` on the demo | 0 findings; a content change dated after the read -> 1 finding |
| `tools/organizer.py --check` | fresh; a changed 核心 line -> STALE |
| `tools/notes_build.py --check` | 2 pages, 0 stale; a hand edit in the HTML -> 1 stale |
| `tools/lecture_video.py` on the 2 min 46 s demo recording | 12 segments, pages p.1-p.10 identified, 2 keyframes (02:19 ink on p.10, 02:37 board); identical to the shipped `timeline.json`. After the slides were redrawn at real font weights (2026-12-10) the 01:56-02:20 segment, p.10 with ink, matches p.10 at 0.77; drawn thin it scored 0.55, at the threshold, and was listed as matching no page |
| cold read of the demo page | 17 findings by a reader given only the page and its images (an agent sub-session): 16 fixed, 1 answered (recorded in `demo/osc-waves/course.json`) |
| fresh clone under an empty home | see [`verify/fresh_clone_run.txt`](../verify/fresh_clone_run.txt) |

Two of the 17 cold-read findings were defects no check could see: the keyframes drew Chinese glyphs as empty
boxes (the font lookup fell back to a Latin font) and the ink circle on p.10 missed the printed answer. Both
were fixed in `demo/osc-waves/_build/make_sources.py`. This is why step 7 exists: the checks below test
citations and numbers, not pictures.

## Origin records

- The method comes from the author's own review notes for university courses (2026), built as a Markdown ->
  HTML site with these checks grown one incident at a time. No course material from that project is in this
  repository; the demo course is invented (`demo/osc-waves/_build/make_sources.py` generates every source).
- `reference-impl/_site/` holds byte copies of four origin files at origin commit `a4b2ddc` (v0.1.0: `3f700d8`): `cold_read.py`,
  `chapter_shape.py`, `organizer_figs.py`, `orgrel_route.mjs`. The kit's tools are rewrites for a standalone
  course folder (no site-wide index, no cut-off date, no archdiag dependency).

## Enforcement map

| rule (from `skill/SKILL.md`) | enforced by | what is checked |
|---|---|---|
| every paragraph and list item in a numbered section carries a source tag | `tools/trace_check.py:99` | T1: a block of 8+ non-math characters with no 〔…〕 tag |
| tags come from the fixed vocabulary | `tools/trace_check.py:105` | T2 unknown-tag |
| a handout or handwriting page exists in that handout | `tools/trace_check.py:110` | T2 dangling against `*.pages.json` |
| a textbook page is inside the excerpt that was read | `tools/trace_check.py:114` | T2 dangling against the textbook `*.pages.json` (only pages present in the file count) |
| a recording time is within the transcript | `tools/trace_check.py:119` | T2 dangling against the last `.srt` cue |
| a quoted sentence is on the page it cites | `tools/trace_check.py:125` | T3: ledger quote (whitespace-normalised) is a substring of that page's text |
| numbers in worked examples come from the recompute script | `tools/gen_blocks.py:46`, `demo/osc-waves/_build/ch2_paper.py:121`, called by `tools/notes_build.py:231` | the page's `<!-- gen:... -->` blocks equal what the script writes; exit 1 otherwise |
| recomputed values are compared with the printed answers | `demo/osc-waves/_build/ch2_paper.py:61` | per-value comparison at 0.5 %, marked 一致 / 不一致 in the page |
| a disagreement gets a 〔勘誤〕 box saying which sources agree | process only | nothing checks that the box exists or what it says |
| organizer figures match the page text | `tools/organizer.py:254`, called by `tools/notes_build.py:162`; `--check` exit at `tools/organizer.py:293` | figures regenerated from the text; stale blocks reported |
| built HTML is what the builder writes (no hand edits) | `tools/notes_build.py:214` | `--check` compares every page with a fresh build |
| a cold read is newer than the last content change | `tools/cold_read.py:52` | record dates and times in `course.json` |
| every cold-read finding is fixed or answered | `tools/cold_read.py:54` | `fixed + answered >= findings` |
| the cold reader had not seen the sources | process only | the tool reads the record; it cannot tell whether a read happened or what the reader saw |
| screen-recording keyframes only where ink was drawn or no handout page was shown | `tools/lecture_video.py:165` | ink fraction >= `INK_MIN` or no page match |
| handwriting is transcribed, unreadable marks quoted and tagged | process only | |
| one handout version per chapter | process only | |
| original figure first, then described in words | process only | |
| each section closes with the four cells (核心 / 公式 / 旋鈕→結果 / 讀圖) | process only | the origin project checks this (`reference-impl/_site/chapter_shape.py`); the kit does not ship that check |
| display equations numbered `\qquad(n)`, referred to as `式 (n)` | process only | `tools/organizer.py` relies on the form but does not report a missing number |
| misheard transcript spans corrected to the handout's spelling and said on the page | process only | |

## Not claimed

- That the demo's physics is free of error beyond one cold read and the recompute of its two examples.
- That the screen-recording thresholds work on other recordings: they were set on the synthetic demo recording
  and on the measured gap between page changes (changed-pixel share 0.033-0.086) and codec noise; a real
  recording should be checked against its `timeline.md` by eye.
- Any platform other than Windows 11.
