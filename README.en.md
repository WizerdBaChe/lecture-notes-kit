<div align="center">

# lecture-notes-kit

**Turn a lecture's recording, handout and textbook into review notes where every sentence traces back to its source.**

A handout is written to be read with the lecture: the teacher's spoken definitions, board work and in-class corrections are not on it. This kit is a method plus small tools: every sentence names the handout page, textbook page or recording minute it rests on; worked-example numbers are recomputed by a script and compared with what the handout printed; a reader who has not seen the sources cold-reads the page for skipped steps. A complete demo course (invented) is included.

[繁體中文](README.md) · **English**

[![code: MIT](https://img.shields.io/badge/code-MIT-22863a?style=flat-square)](LICENSE)
[![docs: CC BY 4.0](https://img.shields.io/badge/docs-CC_BY_4.0-22863a?style=flat-square)](LICENSE-DOCS)
[![demo: invented course](https://img.shields.io/badge/demo-invented_course-1f2328?style=flat-square)](demo/osc-waves/CH2/CH2_notes.md)
[![Python 3.12](https://img.shields.io/badge/python-3.12_tested-1f2328?style=flat-square)](docs/DEVELOPER.md)

[Demo](#at-a-glance) · [Method](#the-method-in-seven-boxes) · [Use](#use) · [Limits](#limits) · [Developer docs (zh-TW)](docs/DEVELOPER.md) · [Method: SKILL.md](skill/SKILL.md) · [For agents](AGENTS.md) · [Changelog](CHANGELOG.md)

<img src="docs/assets/hero.png" alt="Two-column comparison. Left, three inputs: page 10 of an invented handout with worked example 2-2 printing A = F0/(mγω0) = 12.5 cm and a red handwritten note asking why it does not match page 8; two transcript lines, the one at 02:08 saying the handout is missing a factor 2 and the answer is 6.25 cm; page 43 of an invented textbook giving A = F0/(2 m gamma omega0). Right, the output notes page: a parameter card for example 2.2 with each value tagged with its handout page, a script-recomputed 6.25 cm marked as disagreeing with the printed value, and a red erratum box stating which three sources agree; small source tags follow every sentence." width="960">

<sub>Composed by <code>docs/assets/shoot.py</code> from this repository's demo page. The course (oscillations and waves), its handout, recording and textbook are invented (made by <code>demo/osc-waves/_build/make_sources.py</code>); the physics is the standard damped, driven oscillator. Labels in the picture are Chinese.</sub>

</div>

## What it solves

- **The handout is half of the lecture.** Notes that only restate it miss the spoken parts, the board and the corrections, which are exactly the steps a reviewer skips.
- **Notes without sources cannot be checked.** Every paragraph here carries a source tag; the build checks each one: untagged paragraphs, unknown tags, page numbers that do not exist and quotes not found on their page all fail.
- **A printed mistake gets copied.** Example numbers are recomputed from the given data and compared with the printed answer; a mismatch requires an erratum that says which sources support the correct value.
- **Clear to the author is not clear to a reader.** A reader without the sources (another person, or an agent given only the page) lists every place it needed them; the page is done when each finding is fixed or answered and the read is recorded.

## At a glance

| | |
|---|---|
| <img src="docs/assets/shots/sec_2_1.png" alt="Section 2.1 of the demo page: the invented handout's page 3 with a red handwritten correction, followed by sentences each ending in small coloured source tags for handout page, textbook page and recording time." width="100%"> | <img src="docs/assets/shots/example_2_1.png" alt="Worked example 2.1 of the demo page: a parameter card with sourced values, four computations with boxed answers, and a table comparing each recomputed value with the handout's printed value, all four agreeing." width="100%"> |
| **Source tags, original figure first** | **Examples recomputed and compared** |
| <img src="docs/assets/shots/video_board.png" alt="A keyframe found by the screen-recording tool: a dark green board with the derivation of example 2-2 ending in 6.25 cm, with a caption giving the recording time and transcribing the board." width="100%"> | <img src="docs/assets/shots/org_summary.png" alt="The chapter-end organizer: four section boxes with arcs labelled with equation numbers showing which later section uses which earlier equation, and a card with each section's core sentence and the most cited equations." width="100%"> |
| **Screen recording: only ink and board frames are kept** (`tools/lecture_video.py`: 2 min 46 s, 12 segments, 2 keyframes) | **Organizer figures drawn from the page's own text** |

The demo page: [`demo/osc-waves/CH2/CH2_notes.html`](demo/osc-waves/CH2/CH2_notes.html) (download and open in a browser; source [`CH2_notes.md`](demo/osc-waves/CH2/CH2_notes.md)). All screenshots: [`docs/assets/shots/`](docs/assets/shots/README.md).

## The method in seven boxes

<img src="docs/assets/flow.png" alt="Flow of the method: seven boxes left to right, read the handout and handwriting, align the screen recording (only if there is one), check the textbook, write the notes tagging every sentence, recompute examples by script, draw chapter organizer figures, cold-read and fix. Under each box the file or check that guards it, such as tools/trace_check.py and tools/cold_read.py." width="960">

<sub>Drawn by <code>docs/assets/flow.py</code>; boxes are steps 1-5 and 7 of <a href="skill/SKILL.md">SKILL.md</a> (step 0 set-up and step 6 build-and-check are not boxes; the checks are written under the boxes). Labels are Chinese. The text version:</sub>

```mermaid
flowchart LR
  A[Read handout and handwriting<br>step 1] --> B[Align screen recording<br>if there is one]
  B --> C[Check the textbook<br>step 2]
  C --> D[Write notes, tag every sentence<br>step 3]
  D --> E[Recompute examples by script<br>step 4]
  E --> F[Chapter organizer figures<br>step 5]
  F --> G[Cold read, fix everything<br>step 7]
```

## Use

**For an agent (paste into Claude Code or any agent that reads files):**

```text
Read AGENTS.md and skill/SKILL.md at https://github.com/WizerdBaChe/lecture-notes-kit/tree/v0.1.1 .
Following the shape of demo/osc-waves, turn my lecture (handout PDF, transcript, textbook chapter) into one
chapter of notes: tag every paragraph, write the recompute script for the examples, build and run the checks,
then send a reader who has not seen the sources to cold-read the page and record it.
```

**By hand:**

```powershell
git clone --branch v0.1.1 https://github.com/WizerdBaChe/lecture-notes-kit
cd lecture-notes-kit
python -X utf8 verify/run_controls.py
python -X utf8 tools/notes_build.py demo/osc-waves
```

**Needs:** Python 3.12 (tested) with `numpy` and `Pillow`; pandoc to build pages; ffmpeg for screen recordings; `matplotlib`, `fontTools` and the Noto Sans TC font to regenerate the demo sources; `playwright` for screenshots. No API key; nothing leaves your machine. Transcripts come from [local-transcript-kit](https://github.com/WizerdBaChe/local-transcript-kit).

## You want... read...

| you want | read |
|---|---|
| to apply the method to your own lecture | [`skill/SKILL.md`](skill/SKILL.md), then the demo page |
| to see a finished page | [`demo/osc-waves/CH2/CH2_notes.md`](demo/osc-waves/CH2/CH2_notes.md) |
| which rules are machine-checked and which are process only | the enforcement map in [`docs/EVIDENCE.md`](docs/EVIDENCE.md) |
| to change the tools | [`docs/DEVELOPER.md`](docs/DEVELOPER.md) (zh-TW) |
| an agent to follow it | [`AGENTS.md`](AGENTS.md), [`llms.txt`](llms.txt) |

## What's new

- **v0.1.1** (2027-01-02): the reference copy of the origin's figure script is updated: when a chapter is linked from several past-exam pages, each row of the exam card names its page. The six tools are unchanged.
- **v0.1.0** (2026-12-10): first version. Method steps 0-7, six tools plus a font helper (`fonts.py`), one invented demo chapter (one erratum, a recorded cold read with 17 findings). See [CHANGELOG](CHANGELOG.md).

## Limits

- **The checks test that sources are cited, not that the content is right**: a tag exists, is known, points to a page that exists, a quoted sentence is on that page, example numbers match the recompute. Whether a derivation is correct and whether a tag sits on the right sentence is read by a person. Rule by rule: the enforcement map in [`docs/EVIDENCE.md`](docs/EVIDENCE.md).
- **Threat model: a careless author or agent, not an evasive one.** A deliberately pasted page number that exists but is unrelated passes.
- **Screen-recording alignment assumes the slide fills the frame.** Recordings where the slide is a small window need feature matching, which this kit does not ship.
- **The simple organizer suits chapters of up to about eight sections**; for more, see [diagram-audience-fit](https://github.com/WizerdBaChe/diagram-audience-fit).
- **Lecture recordings, handouts and transcripts usually belong to the teacher or school**: keep them local; get permission before publishing notes that quote them at length.
- Tested on Windows 11 only.

## Author

巴哲 BaChe · [GitHub](https://github.com/WizerdBaChe) · [Website](https://wizerdbache.com/) · [YouTube](https://www.youtube.com/@wizerdbache) · [Threads](https://www.threads.com/@wizerd.bache)

## Licence

Code [MIT](LICENSE); documentation, the demo course (pages, figures, invented handout and textbook, invented transcript, synthetic recording) and images [CC BY 4.0](LICENSE-DOCS); third-party material in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
