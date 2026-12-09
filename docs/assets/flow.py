"""Draw the README flow picture (docs/assets/flow.png): the method's steps as the reader meets them.

Each box is one step of skill/SKILL.md (the number is the step's number there); the grey line under each box
names the file that does the step or the check that guards it. The README's mermaid block is the text version
of the same picture. Labels are zh-TW (the README caption says so).

usage:  python -X utf8 docs/assets/flow.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parent / "flow.png"
import sys  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import fonts  # noqa: E402

# Noto Sans TC (OFL), the kit's one text face; fonts.static_family cuts real 400/700 instances out of the variable
# file, which matplotlib would otherwise open at Thin
FONT = fonts.static_family("Noto Sans TC") or next(
    (c for c in ["Noto Sans CJK TC", "Source Han Sans TC"] if c in {f.name for f in font_manager.fontManager.ttflist}),
    "DejaVu Sans")
plt.rcParams["font.family"] = [FONT, "DejaVu Sans"]
# the page palette (tools/assets/notes.css :root), so the README picture and the demo page read as one look
C = {"paper": "#F3EEE2", "plate": "#FAF7EF", "ink": "#23211C", "ink2": "#47433A", "muted": "#6B6355",
     "accent": "#9B4332", "guard": "#3F5A78"}

STEPS = [  # (SKILL.md step, title, what, guarded by)
    ("1", "讀講義與手寫", "每處手寫都寫出指什麼\n錄音轉寫標出可能聽錯", "local-transcript-kit"),
    ("1", "錄影對頁（有錄影才做）", "哪段畫面是講義哪一頁\n只看有筆跡和黑板的段", "tools/lecture_video.py"),
    ("2", "對原文書", "只引用真的讀過的頁\n不一致寫成勘誤", "附錄：講義與原文書差異"),
    ("3", "寫筆記：每句標出處", "講義頁、原文頁、錄音時間\n原圖放在講到它的地方", "tools/trace_check.py"),
    ("4", "例題由程式重算", "和講義印的值逐列對照\n不一致就要寫勘誤", "_build/ch2_paper.py --check"),
    ("5", "章首章尾整理圖", "從本頁文字投影\n不新增任何說法", "tools/organizer.py"),
    ("7", "冷讀，修完才算好", "沒看過講義的讀者找跳步\n紀錄寫進 course.json", "tools/cold_read.py"),
]


def main():
    fig = plt.figure(figsize=(16, 4.0), dpi=110)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 16); ax.set_ylim(0.5, 4.6); ax.axis("off")
    n = len(STEPS)
    w, gap = 2.0, 0.26
    x0 = (16 - n * w - (n - 1) * gap) / 2
    for i, (step, title, what, guard) in enumerate(STEPS):
        x = x0 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, 1.15), w, 2.55, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=C["plate"], ec=C["accent"], lw=1.4))
        ax.text(x + 0.14, 3.43, f"步驟 {step}", fontsize=10, color=C["muted"])
        ax.text(x + 0.14, 3.0, title, fontsize=12.5, color=C["ink"], weight="bold", va="center")
        ax.text(x + 0.14, 2.2, what, fontsize=10.5, color=C["ink2"], va="center", linespacing=1.6)
        ax.text(x + w / 2, 0.82, guard, fontsize=9, color=C["guard"], ha="center", va="center")
        if i < n - 1:
            ax.annotate("", xy=(x + w + gap - 0.02, 2.4), xytext=(x + w + 0.02, 2.4),
                        arrowprops=dict(arrowstyle="-|>", color=C["accent"], lw=1.4))
    ax.text(0.3, 4.25, "上課錄音＋講義 → 對回講義頁的複習筆記：七步，每一步下面是負責它的檔案或檢查",
            fontsize=13, color=C["ink"], weight="bold")
    fig.savefig(OUT, dpi=110, facecolor=C["paper"])


if __name__ == "__main__":
    main()
