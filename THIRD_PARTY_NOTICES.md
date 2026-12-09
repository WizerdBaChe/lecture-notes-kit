# Third-party notices

Nothing third-party is vendored as source code. Third-party material reaches this repository in two ways:
fonts embedded or rasterised into the demo files and images, and programs the tools call at run time.

## Fonts inside shipped files

| font | licence | where it appears | how |
|---|---|---|---|
| Noto Sans TC (Google, Adobe) | SIL Open Font License 1.1 | `demo/osc-waves/CH2/handout/CH2_handout.pdf`, `textbook/textbook_excerpt.pdf` (subset embedded); every demo PNG, the keyframes and `CH2_lecture.mp4` (rasterised); `docs/assets/hero.png` labels (rasterised) | drawn by matplotlib / Pillow from the font installed on the build machine |
| Computer Modern (cmr10, cmmi10, cmsy10, cmex10; BaKoMa TrueType versions shipped with matplotlib) | BaKoMa fonts licence (free redistribution, as distributed with matplotlib) | math in the demo PDFs and PNGs | matplotlib mathtext, `mathtext.fontset = "cm"` |
| DejaVu Serif, DejaVu Sans (shipped with matplotlib) | Bitstream Vera / DejaVu licence (free redistribution) | Latin text of the textbook excerpt PDF | matplotlib fallback |
| fonts of the browser that took the screenshots (the page's CSS asks for Noto Sans TC first) | as above | `docs/assets/shots/*.png` | Chromium (playwright) screenshot |

`docs/assets/flow.png` and the demo PDFs/PNGs use static 400/700 instances that `tools/fonts.py` cuts from the
installed Noto Sans TC variable font at build time (OFL 1.1 permits this; the instances are cached outside the
repository and not shipped).

The HTML pages reference fonts by name only; no font file is shipped.

## Programs called, not shipped

| program | licence | used by |
|---|---|---|
| pandoc | GPL-2.0-or-later | `tools/notes_build.py` (run as a separate process) |
| ffmpeg | LGPL-2.1-or-later / GPL (build-dependent) | `tools/lecture_video.py`, `demo/osc-waves/_build/make_sources.py` (separate process) |
| numpy | BSD-3-Clause | `tools/lecture_video.py`, demo build |
| Pillow | MIT-CMU (HPND) | `tools/lecture_video.py`, demo build, `docs/assets/shoot.py` |
| matplotlib | matplotlib licence (PSF-based) | demo build, `docs/assets/flow.py`, `docs/assets/shoot.py` |
| fontTools | MIT | `tools/fonts.py` (static instances of a variable font; it also uses matplotlib, above) |
| playwright (Python) | Apache-2.0 | `docs/assets/shoot.py` |

Versions used on the author machine (2026-12-10): Python 3.12.7, numpy 2.2.6, Pillow 12.3.0, matplotlib 3.11.1,
fontTools 4.63.0, playwright 1.62.0, pandoc 3.9, ffmpeg 8.1.

## Related project

Transcripts are produced with [local-transcript-kit](https://github.com/WizerdBaChe/local-transcript-kit) (same
author, MIT / CC BY 4.0). This repository does not copy its code; the demo's `CH2_lecture_review.json` is an
invented file in the shape that kit writes.
