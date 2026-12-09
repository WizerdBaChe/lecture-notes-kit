# AGENTS.md: lecture-notes-kit

## What this repository is (facts, for any reader)

- A method plus small tools for turning one lecture (handout PDF, recording or transcript, optional screen
  recording, the student's handwriting on the handout, the textbook) into a review-notes page in which every
  paragraph names the source it rests on. Version 0.1.0 (`CHANGELOG.md`).
- The method is `skill/SKILL.md` (English, steps 0-7). The tools are in `tools/` (Python 3.12, standard library
  plus numpy and Pillow; pandoc for building pages; ffmpeg for screen recordings).
- `demo/osc-waves/` is a complete, invented course (no real course, school, teacher or classmate material):
  one chapter on the damped and driven oscillator, with an invented handout that contains one printed error,
  invented handwriting, an invented textbook excerpt, an invented transcript with three misheard spans and a
  synthetic screen recording. `demo/osc-waves/CH2/CH2_notes.md` is the finished page.
- What is machine-checked and what is process only is listed per rule in `docs/EVIDENCE.md` (enforcement map).
  The checks confirm that sources are cited and that numbers match a recompute; they do not confirm that a
  derivation is right.
- `verify/controls_run.txt` is a recorded run of `verify/run_controls.py` (10 two-sided controls, all ok on the
  author machine); `verify/fresh_clone_run.txt` is the same from a fresh clone with an empty home folder.
- `reference-impl/_site/` holds byte copies of four files from the author's own notes project that this method
  came from; they are lineage, not the kit's code, and they cite paths that are not shipped.
- Builder documentation: `docs/DEVELOPER.md`. Machine index: `llms.txt`.

## Reading order (for an agent that will apply the method)

1. `skill/SKILL.md`.
2. `demo/osc-waves/CH2/CH2_notes.md` and `demo/osc-waves/course.json` (the shape to copy).
3. `demo/osc-waves/_build/ch2_paper.py` (the recompute pattern) and `demo/osc-waves/_evidence/CH2.jsonl`.
4. `docs/EVIDENCE.md` (what the checks do and do not stop).

## First command

```text
python -X utf8 verify/run_controls.py
```

It writes nothing inside the repository. A `SKIP` line (pandoc or ffmpeg missing) is not a pass.

## Install / use

| goal | do |
|---|---|
| use the method for one lecture | copy `demo/osc-waves/course.json` into a new course folder, follow `skill/SKILL.md` step 0 onward |
| build and check pages | `python -X utf8 tools/notes_build.py <course_dir>` (pandoc on PATH or `PANDOC=<path>`) |
| check only | `python -X utf8 tools/notes_build.py <course_dir> --check` |
| screen recording -> timeline | `python -X utf8 tools/lecture_video.py <video> --pages <page-image dir> --srt <srt> --out <dir>` |
| transcript | use [local-transcript-kit](https://github.com/WizerdBaChe/local-transcript-kit); this repo does not transcribe |
| as a Claude Code skill | copy `skill/` to `~/.claude/skills/lecture-notes/` and keep `tools/` where the skill can call it |

## Adaptation rules

- Keep the tag vocabulary (〔講義 p.N〕〔手寫 p.N〕〔書 p.N〕〔錄音 mm:ss〕〔推導〕〔勘誤〕〔應注意〕〔未核原文〕) or change it in
  `tools/trace_check.py` and `tools/notes_build.py` together; the checker rejects tags it does not know.
- A number inside a `<!-- gen:... -->` block is written by the chapter's recompute script, never by hand; the
  build fails when they differ.
- A cold read is a reader who has NOT seen the sources. Recording it in `course.json` without running one
  defeats the check, which only reads the record.
- Lecture recordings, handouts and transcripts usually belong to the teacher or the school: keep them local.

## Do not adopt

- The demo's numbers, text or figures as physics teaching material without reading them: they are a worked
  example of the method, checked by one cold read.
- `reference-impl/` as runnable code: it depends on files of the origin project that are not shipped
  (`verify/unshipped_paths.txt`).
