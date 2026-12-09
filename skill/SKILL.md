---
name: lecture-notes
description: Turn a lecture (handout PDF + recording + textbook) into explainer review notes where every sentence names the handout page, textbook page or recording time it rests on; worked-example numbers are recomputed by a script and compared with what the handout printed; a cold reader without the sources checks the page; chapter-start and chapter-end organizer figures are drawn from the page's own text. Use when someone wants a lecture turned into review notes they can trust ("把上課錄音和講義整理成筆記", "make study notes from this lecture", "check my notes against the handout"). Not for summarising a paper, a talk or a book; not for producing the transcript itself (use local-transcript-kit for that).
---

# Lecture -> review notes that trace back to their sources

A handout is written to be read WITH the lecture: the teacher's spoken definitions, board work and corrections
are not on it. Notes that only restate the handout skip exactly those steps, and notes written from memory
cannot be checked. This method makes every sentence of the notes point at the page, timestamp or derivation it
rests on, and has machines check what machines can check.

Inputs: the handout PDF (one version per chapter), the lecture recording or its transcript, optionally a screen
recording, your own handwritten notes on the handout, and the textbook the handout draws on.
Output: one Markdown page per chapter (built to HTML), its evidence ledger, a recompute script, a cold-read
record. The demo course in `demo/osc-waves/` is a complete worked instance; read its `CH2/CH2_notes.md` before
writing a first chapter.

## Step 0 — set up the chapter

1. One folder per chapter (`CH2/`) under a course folder with a `course.json` (copy `demo/osc-waves/course.json`).
2. Name the chapter's sources in its `course.json` row: `handout` (a `*.pages.json`: page number -> page text,
   made by any PDF text extractor; `printed_offset` maps PDF page index to printed page), `textbook` (same shape,
   printed page numbers), `transcript` (`.srt`), `recompute` (the chapter's script).
3. One chapter = one handout version. If the teacher issues a revised handout, switch the whole chapter to it in
   one go (re-map every page tag); never mix versions.

## Step 1 — read everything, including the handwriting

- Read the handout text AND look at every page image: formulas and figures are often images.
- Every handwritten mark on the handout gets written out: what it says, and which printed item it refers to.
  A mark you cannot read is quoted as seen and tagged 〔應注意〕, never dropped.
- Transcript: produce it with local-transcript-kit (https://github.com/WizerdBaChe/local-transcript-kit) and give
  it a glossary built from the handout's terms; it flags spans that may be misheard. A flagged span is corrected
  to the handout's spelling and the correction is said on the page (demo: 「組泥」→「阻尼」).
- Screen recording (if any): run `tools/lecture_video.py <video> --pages <page images> --srt <transcript> --out <dir>`.
  Read its `timeline.md`, not the video: it says which page was on screen when, what was said over it, and saves
  a keyframe only where ink was drawn or the screen showed no handout page (a board). Put those keyframes on the
  page where they are discussed. A course without a recording skips this; do not imply every course has one.

## Step 2 — check against the textbook

Find the textbook pages the handout draws on and read them. Cite only pages actually read. A textbook that
disagrees with the handout is not silently followed: the handout's wording stays, the difference is written as
〔勘誤〕 or 〔應注意〕 and listed in the appendix table of handout/textbook differences.

## Step 3 — write the page

Shape (the demo page is the reference):
- `# title` and a `>` lead; `## 怎麼讀這份筆記`; `## 章節地圖` table (節次 | 這節在回答什麼 | 講義頁 | 原文頁) with
  the `<!-- gen:org-map -->` marker pair after it; `## 來源與界線` (every source, and what is NOT used and why).
- Each section `## <n.m> <title> {#sec-...}`: a `**這節在回答什麼**：` line -> the content -> `### 本節例題` ->
  `### 一句話收斂` with four cells: **核心** (one causal sentence, no formula), **公式**, a 旋鈕 -> 結果 table
  (change what | result | by which equation), **讀圖** (what the section's figure shows and does not show).
- `## 本章總結` holding `<!-- gen:org-summary -->`, then appendices (parameters, formula list, handout/textbook
  differences), then `## 詞彙表`.
- First use of a technical term: `中文 (English)`. Display equations end `\qquad(n)$$`; refer to them as `式 (n)`.
  Key results go in `::: {.key label="中文 (English)"}`.
- **Original figure first**: a handout figure the text discusses is embedded where it is discussed (crop or page
  image), THEN described in words (axes, curves, marks), so a reader without the handout can follow.

### Source tags (every paragraph and list item carries at least one)

| tag | means |
|---|---|
| 〔講義 p.N〕 | handout page N |
| 〔手寫 p.N〕 | handwriting on handout page N |
| 〔書 p.N〕 | textbook printed page N |
| 〔錄音 mm:ss〕 | recording time |
| 〔推導〕 | this page's own derivation or summary |
| 〔勘誤〕 | the handout is wrong here (renders as a red box) |
| 〔應注意〕 | this page's own caution |
| 〔未核原文〕 | only a second-hand source was read |

For a sentence that quotes the exact words of a page, add a row to `_evidence/<chapter>.jsonl`
(`{"id", "claim", "src": "handout"|"textbook", "page", "quote"}`); `tools/trace_check.py` checks the quote is on
that page.

## Step 4 — recompute every worked example

Write `_build/ch<N>_paper.py` (copy `demo/osc-waves/_build/ch2_paper.py`): the given data with where each is
printed, the handout's printed answers in a separate table (compared, never used), the computation, and
`gen_blocks.fill()` writing params card -> formula -> substitution -> boxed answer -> a "recomputed vs printed"
row into `<!-- gen:ex-... -->` blocks. Never type a number into a generated block by hand. A disagreement is
printed by the script; the page then needs a 〔勘誤〕 box that says which sources agree on the correct value.

## Step 5 — organizer figures

`tools/organizer.py <page.md>` (also run by the builder) fills the two markers from the page's own text: a
chapter-start map (one card per section: question, pages, key formulas) and a chapter-end relation map (an arc
from section T to section S for every `式 (k)` in S defined in T) plus each section's 核心 line verbatim and the
most referenced equations. It adds no claim of its own; if a relation is missing from the figure, it is missing
from the text.

## Step 6 — build and check

`python -X utf8 tools/notes_build.py <course_dir>` (needs pandoc). It writes the HTML and runs:
`trace_check` (untagged paragraph, page number not in the source, timestamp past the end, ledger quote not on
its page: ERROR), the chapter's recompute script in `--check` mode (drift: ERROR), `cold_read` (WARN).

## Step 7 — cold read, then fix everything it finds

Send the finished page to a reader who has NOT seen the sources (another person, or an agent sub-session told to
open only the page and the images it embeds). It lists every place it needed the handout, recording or textbook
to follow, section by section. Fix each finding, or answer it with a reason; record the read in the chapter's
`course.json` row (`date`, `time`, `reader`, `lacked`, `findings`, `fixed`, `answered`, `note`).
`tools/cold_read.py` fails a chapter whose newest content change is newer than its newest read, or whose read
left findings unsettled. The demo's read found 17, including two defects no check could see (keyframes drawn
with missing glyphs, an ink circle in the wrong place).

## What this method does not do

- It does not make the notes correct: it makes every claim checkable and puts a check where a machine can run
  one. Whether a derivation is right is still read by a person.
- It does not decide what the teacher meant where no source says so: such a point is tagged 〔應注意〕 and left open.
- Lecture recordings, handouts and transcripts usually belong to the teacher or the school: keep them local,
  and do not publish notes that quote them at length without permission.
