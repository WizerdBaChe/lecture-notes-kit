"""Register static weights of a variable CJK font with matplotlib.

Noto Sans TC / Noto Serif TC are often installed only as variable fonts (one file, a weight axis). matplotlib
cannot choose a variation instance: it opens the file at its default instance, which for these fonts is Thin
(weight 100), and `weight="bold"` changes nothing. This module cuts static instances (default 400 and 700) out
of the installed variable file with fontTools, caches them under the system temp folder, and registers them, so
`font.family = "Noto Sans TC"` then gets a real regular and a real bold. Pillow does not need this: it sets the
axis directly (`ImageFont.FreeTypeFont.set_variation_by_axes`).

    import fonts
    fam = fonts.static_family("Noto Sans TC")   # "Noto Sans TC", or None when the font is not installed

`python -X utf8 tools/fonts.py --selftest` checks that the registered regular is NOT the thin default (it compares
the ink of one glyph drawn from the variable file and from the instance).
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

CACHE = Path(tempfile.gettempdir()) / "lecture-notes-kit-fonts"


def _path(family: str) -> Path | None:
    import logging
    from matplotlib import font_manager
    # findfont logs "Failed to find font weight normal, now using 100" for a variable file: expected here
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    try:
        return Path(font_manager.findfont(font_manager.FontProperties(family=[family]), fallback_to_default=False))
    except ValueError:
        return None


def static_family(family: str, weights: tuple[int, ...] = (400, 700)) -> str | None:
    """Make `family` usable at `weights` in matplotlib; return the family name, or None if it is not installed."""
    from matplotlib import font_manager
    src = _path(family)
    if src is None:
        return None
    from fontTools.ttLib import TTFont
    if "fvar" not in TTFont(src, lazy=True):
        return family                         # already static: nothing to cut
    from fontTools.varLib import instancer
    CACHE.mkdir(parents=True, exist_ok=True)
    for w in weights:
        out = CACHE / f"{src.stem}-w{w}.ttf"
        if not out.exists():
            f = TTFont(src)
            try:
                f = instancer.instantiateVariableFont(f, {"wght": w}, updateFontNames=True)
            except Exception:                 # no STAT table: names stay, the weight class below still says w
                f = instancer.instantiateVariableFont(TTFont(src), {"wght": w})
            f["OS/2"].usWeightClass = w
            tmp = out.with_suffix(".part")
            f.save(tmp)
            tmp.replace(out)
        font_manager.fontManager.addfont(str(out))
    return family


def selftest() -> int:
    try:                                      # optional: needed only to regenerate the demo sources
        import matplotlib
        import fontTools  # noqa: F401
    except ImportError as e:
        print(f"selftest: SKIP {e.name} not installed (needed only to regenerate the demo sources)")
        return 0
    matplotlib.use("Agg")
    import numpy as np
    from matplotlib import font_manager
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fam = "Noto Sans TC"
    src = _path(fam)
    if src is None:
        print("selftest: SKIP Noto Sans TC not installed")
        return 0

    def ink(path: Path | None, weight: str) -> float:
        fig = Figure(figsize=(2, 1), dpi=100)
        FigureCanvasAgg(fig)
        kw = {"fontproperties": font_manager.FontProperties(fname=str(path))} if path else \
             {"family": fam, "weight": weight}
        fig.text(0.1, 0.2, "講義", fontsize=40, **kw)
        fig.canvas.draw()
        a = np.asarray(fig.canvas.buffer_rgba())[..., 0]
        return float((a < 128).mean())

    thin = ink(src, "normal")                 # the variable file at its default instance
    static_family(fam)
    reg, bold = ink(None, "normal"), ink(None, "bold")
    ok = reg > thin * 1.5 and bold > reg * 1.2
    print(f"selftest: ink share thin(default)={thin:.4f}, regular={reg:.4f}, bold={bold:.4f} "
          f"-> {'ok' if ok else 'FAIL'} (regular > 1.5x thin, bold > 1.2x regular)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else (print(__doc__) or 0))
