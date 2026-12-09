"""Generate the INVENTED source material of the demo course (an imaginary course "振動與波", lecture 2).

Nothing here comes from a real course: the handout, the textbook excerpt, the lecture transcript and the screen
recording are all written in this file, so every 〔講義 p.N〕 / 〔書 p.N〕 / 〔錄音 mm:ss〕 tag on the demo page can be
opened and checked inside this repository. The physics is the standard damped / driven oscillator.

Outputs (all under demo/osc-waves/CH2/ unless noted):
  handout/CH2_handout.pdf          10-slide handout; the student's red handwriting is on p.3 and p.10
  handout/CH2_handout.pages.json   per-page text (what a PDF text extractor would give), read by trace_check
  handout/pages/p01.png ...        clean slide images (no handwriting), used by the video and as figure crops
  textbook/textbook_excerpt.pdf    four printed pages (41-44) of an invented English textbook
  textbook/textbook_excerpt.pages.json
  recording/CH2_lecture.srt        invented transcript of the (synthetic) lecture, times match the video
  recording/CH2_lecture_review.json  the spans a transcriber would flag as possibly misheard (invented, in the
                                     shape local-transcript-kit reports them; see SKILL.md step 2)
  recording/CH2_lecture.mp4        synthetic screen recording: the slides, teacher ink on p.10, a board frame

The handout carries ONE deliberate printed error (example 2-2 drops a factor 2), so the demo can show the
recompute step catching it and the textbook / recording confirming the fix.

Run:  python -X utf8 demo/osc-waves/_build/make_sources.py   (needs matplotlib, numpy, Pillow; ffmpeg on PATH
      for the .mp4; a CJK font, see FONT_CANDIDATES). Re-running rewrites every output.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
CH = HERE.parent / "CH2"
W, H = 12.8, 7.2          # inches; 100 dpi -> 1280x720 slide images
DPI = 100

FONT_CANDIDATES = ["Noto Sans TC", "Noto Sans HK", "Noto Sans CJK TC", "Source Han Sans TC", "PingFang TC",
                   "Microsoft JhengHei"]
# The "handwriting" is drawn in an OFL-licensed serif (THIRD_PARTY_NOTICES.md) so every glyph in the shipped
# PDF, PNG and MP4 comes from a font whose licence allows it; a Kai (brush) face would look more hand-made but
# the common ones are licensed only with an operating system.
HAND_CANDIDATES = ["Noto Serif TC", "Noto Serif HK", "Noto Serif CJK TC", "Source Han Serif TC"]


def pick_font(cands):
    names = {f.name for f in font_manager.fontManager.ttflist}
    for c in cands:
        if c in names:
            return c
    return None


sys.path.insert(0, str(HERE.parents[2] / "tools"))
import fonts  # noqa: E402  (a variable Noto opens at Thin in matplotlib: cut static 400/700 instances first)

SANS = pick_font(FONT_CANDIDATES)
HAND = pick_font(HAND_CANDIDATES) or SANS
if SANS is None:
    sys.exit("make_sources: no CJK font found; install Noto Sans TC (OFL) or edit FONT_CANDIDATES")
fonts.static_family(SANS)
plt.rcParams["font.family"] = [SANS, "DejaVu Sans"]
plt.rcParams["mathtext.fontset"] = "cm"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["pdf.fonttype"] = 42

INK = "#1c2733"
ACCENT = "#2b5d8a"
RED = "#c0392b"

# --------------------------------------------------------------------------------------------- physics
M, K, B = 0.20, 80.0, 0.40          # kg, N/m, kg/s   (example 2-1)
F0 = 0.50                            # N               (example 2-2)
W0 = (K / M) ** 0.5                  # 20 rad/s
G = B / (2 * M)                      # 1.0 1/s
PRINTED_A_CM = F0 / (M * G * W0) * 100   # the handout's printed (wrong) value: 12.5 cm


# --------------------------------------------------------------------------------------------- handout
# Each slide: title, bullet lines (mathtext allowed), optional plot fn, handwriting (student) notes.
def plot_three_cases(ax):
    t = np.linspace(0, 3, 400)
    w0 = 6.0
    for g, lab, c in [(1.0, r"欠阻尼 $\gamma<\omega_0$", ACCENT), (6.0, r"臨界 $\gamma=\omega_0$", "#3a7d44"),
                      (14.0, r"過阻尼 $\gamma>\omega_0$", "#9a6a1f")]:
        if g < w0:
            wd = (w0**2 - g**2) ** 0.5
            x = np.exp(-g * t) * np.cos(wd * t)
        elif g == w0:
            x = (1 + w0 * t) * np.exp(-w0 * t)
        else:
            r1, r2 = -g + (g**2 - w0**2) ** 0.5, -g - (g**2 - w0**2) ** 0.5
            x = (r2 * np.exp(r1 * t) - r1 * np.exp(r2 * t)) / (r2 - r1)
        ax.plot(t, x, color=c, lw=2.2, label=lab)
    ax.axhline(0, color="#999", lw=0.8)
    ax.set_xlabel("t (s)"); ax.set_ylabel("x / x(0)")
    ax.legend(frameon=False, fontsize=13)


def plot_envelope(ax):
    t = np.linspace(0, 4, 800)
    g, w0 = 0.8, 12.0
    wd = (w0**2 - g**2) ** 0.5
    ax.plot(t, np.exp(-g * t) * np.cos(wd * t), color=ACCENT, lw=1.8)
    ax.plot(t, np.exp(-g * t), "--", color=RED, lw=1.4, label=r"包絡線 $e^{-\gamma t}$")
    ax.plot(t, -np.exp(-g * t), "--", color=RED, lw=1.4)
    ax.axhline(0, color="#999", lw=0.8)
    ax.set_xlabel("t (s)"); ax.set_ylabel("x / A")
    ax.legend(frameon=False, fontsize=13)


def plot_resonance(ax):
    w = np.linspace(0.2, 1.8, 600)          # omega / omega0
    for q, c in [(2, "#9a6a1f"), (5, "#3a7d44"), (10, ACCENT)]:
        g = 1 / (2 * q)                      # gamma / omega0
        a = 1 / np.sqrt((1 - w**2) ** 2 + (2 * g * w) ** 2)
        ax.plot(w, a, color=c, lw=2.0, label=f"Q = {q}")
    ax.set_xlabel(r"$\omega/\omega_0$"); ax.set_ylabel(r"$A\,k/F_0$")
    ax.set_ylim(0, 11)
    ax.legend(frameon=False, fontsize=13)


SLIDES = [
    {"title": "振動與波　第 2 講\n阻尼與受迫振盪",
     "lines": ["示範用虛構講義（不是任何真實課程）", "lecture-notes-kit demo course"], "cover": True},
    {"title": "本講大綱",
     "lines": ["2.1  阻尼振盪的運動方程", "2.2  欠阻尼、臨界阻尼、過阻尼", "2.3  能量衰減與品質因子 Q",
               "2.4  受迫振盪與共振"]},
    {"title": "2.1 阻尼振盪的運動方程",
     "lines": [r"彈簧振子加上與速度成正比的阻力 $-b\dot{x}$：",
               r"$m\ddot{x} + b\dot{x} + kx = 0$",
               r"定義  $\omega_0=\sqrt{k/m}$，  $\gamma = b/2m$",
               r"$\ddot{x} + 2\gamma\dot{x} + \omega_0^2 x = 0$"],
     "hand": [((0.60, 0.30), "γ = b/2m ！不是 b/m", -4)]},
    {"title": "2.2 三種阻尼", "lines": [r"試解 $x=e^{st}$，得 $s=-\gamma\pm\sqrt{\gamma^2-\omega_0^2}$"],
     "plot": plot_three_cases},
    {"title": "2.2 欠阻尼的解",
     "lines": [r"$x(t) = A e^{-\gamma t}\cos(\omega_d t + \phi)$",
               r"$\omega_d = \sqrt{\omega_0^2-\gamma^2}$  （比 $\omega_0$ 略小）"],
     "plot": plot_envelope},
    {"title": "2.3 能量衰減與品質因子",
     "lines": [r"弱阻尼 ($\gamma \ll \omega_0$)：  $E(t) \approx E_0\, e^{-2\gamma t}$",
               r"$Q \equiv 2\pi \times$ 儲存能量 / 每週期損失能量",
               r"$Q \approx \omega_0 / 2\gamma$"]},
    {"title": "例題 2-1",
     "lines": [r"$m = 0.20$ kg，$k = 80$ N/m，$b = 0.40$ kg/s",
               r"求 $\omega_0$、$\gamma$、$Q$、$\omega_d$",
               r"答：$\omega_0 = 20$ rad/s，$\gamma = 1.0$ s$^{-1}$，$Q = 10$，$\omega_d \approx 19.97$ rad/s"]},
    {"title": "2.4 受迫振盪",
     "lines": [r"$m\ddot{x} + b\dot{x} + kx = F_0\cos\omega t$",
               r"穩態解  $x = A\cos(\omega t - \delta)$",
               r"$A(\omega) = \dfrac{F_0/m}{\sqrt{(\omega_0^2-\omega^2)^2 + (2\gamma\omega)^2}}$",
               r"$\tan\delta = \dfrac{2\gamma\omega}{\omega_0^2-\omega^2}$"]},
    {"title": "2.4 共振曲線", "lines": [r"半高寬  $\Delta\omega \approx 2\gamma = \omega_0/Q$"],
     "plot": plot_resonance},
    {"title": "例題 2-2",
     "lines": [r"同例題 2-1 的振子，外力 $F_0 = 0.50$ N，$\omega = \omega_0$",
               r"求穩態振幅 $A$",
               r"答：$A = F_0 / (m\gamma\omega_0) = 12.5$ cm"],
     "hand": [((0.62, 0.20), "？跟 p.8 的式子對不起來", 3)]},
]

def plain(s: str) -> str:
    """Rough plain-text form of a mathtext line (what a PDF extractor returns): drop $ and TeX commands."""
    import re
    t = s.replace("$", "")
    t = re.sub(r"\\(?:dfrac|frac)\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", t)
    t = re.sub(r"\\(omega|gamma|delta|phi|pi|Delta)", lambda m: {"omega": "ω", "gamma": "γ", "delta": "δ",
                                                                 "phi": "φ", "pi": "π", "Delta": "Δ"}[m.group(1)], t)
    t = re.sub(r"\\(?:ddot|dot|sqrt|cos|times|approx|equiv|pm|ll|,|mathrm)", lambda m: {
        "\\times": "×", "\\approx": "≈", "\\equiv": "≡", "\\pm": "±", "\\ll": "≪", "\\cos": "cos",
        "\\sqrt": "√"}.get(m.group(0), ""), t)
    return t.replace("{", "").replace("}", "").replace("^", "").replace("_", "")


def draw_slide(i: int, s: dict, with_hand: bool):
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor("white")
    if s.get("cover"):
        fig.text(0.08, 0.58, s["title"], fontsize=40, color=INK, weight="bold", va="center")
        for k, ln in enumerate(s["lines"]):
            fig.text(0.08, 0.30 - k * 0.07, ln, fontsize=18, color="#5b6770")
    else:
        fig.add_artist(plt.Line2D([0.06, 0.94], [0.86, 0.86], color=ACCENT, lw=2))
        fig.text(0.06, 0.89, s["title"], fontsize=28, color=INK, weight="bold")
        has_plot = "plot" in s
        y = 0.76
        for ln in s["lines"]:
            fig.text(0.07, y, ln, fontsize=19 if not has_plot else 17, color=INK, va="top")
            y -= 0.105 if "dfrac" not in ln else 0.15
        if has_plot:
            ax = fig.add_axes([0.12, 0.10, 0.80, 0.55 if len(s["lines"]) == 1 else 0.45])
            s["plot"](ax)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
    fig.text(0.94, 0.03, f"p.{i}", fontsize=12, color="#8a949c", ha="right")
    fig.text(0.06, 0.03, "振動與波（示範用虛構講義）", fontsize=11, color="#8a949c")
    if with_hand:
        for (x, y), txt, rot in s.get("hand", []):
            fig.text(x, y, txt, fontsize=22, color=RED, rotation=rot, family=[HAND, SANS])
            fig.add_artist(plt.Line2D([x, x + 0.27], [y - 0.02, y - 0.025], color=RED, lw=1.6))
    return fig


def handout():
    out = CH / "handout"
    pages_dir = out / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    text = {}
    with PdfPages(out / "CH2_handout.pdf", metadata={"Title": "振動與波 第2講（示範用虛構講義）",
                                                     "Creator": "lecture-notes-kit make_sources.py",
                                                     "CreationDate": None, "ModDate": None}) as pdf:
        for i, s in enumerate(SLIDES, 1):
            fig = draw_slide(i, s, with_hand=True)
            pdf.savefig(fig)
            fig.savefig(pages_dir / f"p{i:02d}_annotated.png", dpi=DPI)
            plt.close(fig)
            fig = draw_slide(i, s, with_hand=False)
            fig.savefig(pages_dir / f"p{i:02d}.png", dpi=DPI)
            plt.close(fig)
            lines = [s["title"].replace("\n", " ")] + [plain(l) for l in s["lines"]]
            lines += [f"[手寫] {t}" for _, t, _ in s.get("hand", [])]
            text[str(i)] = "\n".join(lines)
    (out / "CH2_handout.pages.json").write_text(json.dumps(
        {"source": "CH2_handout.pdf", "printed_offset": 0, "pages": text}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")


# --------------------------------------------------------------------------------------------- textbook
BOOK = {
    41: ["3.2 The damped oscillator",
         "With a drag force -b dx/dt the equation of motion is m x'' + b x' + k x = 0.",
         "It is convenient to write gamma = b/2m and omega0 = sqrt(k/m), so that",
         "x'' + 2 gamma x' + omega0^2 x = 0.            (3.7)",
         "For gamma < omega0 (underdamped) the solution is",
         "x(t) = A exp(-gamma t) cos(omega_d t + phi),  omega_d = sqrt(omega0^2 - gamma^2).   (3.9)",
         "For gamma = omega0 the motion is critically damped; for gamma > omega0 it is overdamped."],
    42: ["3.3 Energy loss and the quality factor",
         "For light damping the energy decays as E(t) = E0 exp(-2 gamma t).            (3.12)",
         "The quality factor is Q = 2 pi (energy stored)/(energy lost per cycle).",
         "For light damping Q = omega0 / (2 gamma).            (3.13)",
         "A large Q means many oscillations before the energy is gone: the energy falls",
         "by 1/e in Q/(2 pi) cycles."],
    43: ["3.4 The driven oscillator",
         "Under a drive F0 cos(omega t) the steady state is x = A cos(omega t - delta) with",
         "A(omega) = (F0/m) / sqrt((omega0^2 - omega^2)^2 + (2 gamma omega)^2).            (3.18)",
         "At omega = omega0 this gives A = F0 / (2 m gamma omega0) = Q F0 / k.            (3.19)",
         "The phase lag is tan delta = 2 gamma omega / (omega0^2 - omega^2); delta = pi/2 at omega0."],
    44: ["Figure 3.6  Resonance curves for Q = 2, 5 and 10.",
         "The amplitude peak sits at omega_r = sqrt(omega0^2 - 2 gamma^2), slightly below omega0;",
         "for Q >= 5 the difference is about 1 percent or less.",
         "The full width of the power curve at half maximum is Delta omega = 2 gamma = omega0 / Q."],
}


def textbook():
    out = CH / "textbook"
    out.mkdir(parents=True, exist_ok=True)
    text = {}
    with PdfPages(out / "textbook_excerpt.pdf", metadata={
            "Title": "A Short Course on Oscillations (invented textbook, demo excerpt)",
            "Creator": "lecture-notes-kit make_sources.py", "CreationDate": None, "ModDate": None}) as pdf:
        for k, (pno, lines) in enumerate(sorted(BOOK.items()), 1):
            fig = plt.figure(figsize=(8.27, 11.69), dpi=DPI)
            fig.text(0.1, 0.95, "A Short Course on Oscillations  (invented textbook for the lecture-notes-kit demo)",
                     fontsize=9, color="#777")
            y = 0.88
            for ln in lines:
                fig.text(0.1, y, ln, fontsize=11.5 if not ln[:1].isdigit() else 14,
                         weight="bold" if ln[:3].strip()[:1].isdigit() and "." in ln[:4] and len(ln) < 50 else "normal",
                         family="DejaVu Serif", color=INK)
                y -= 0.045
            if pno == 44:
                ax = fig.add_axes([0.15, 0.30, 0.7, 0.35])
                plot_resonance(ax)
            fig.text(0.5, 0.04, str(pno), ha="center", fontsize=11, family="DejaVu Serif")
            pdf.savefig(fig)
            fig.savefig(out / f"book_p{pno}.png", dpi=DPI)
            plt.close(fig)
            text[str(k)] = "\n".join(lines)
    (out / "textbook_excerpt.pages.json").write_text(json.dumps(
        {"source": "textbook_excerpt.pdf", "printed_offset": 40, "pages": text}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")


# --------------------------------------------------------------------------------------------- recording
# The synthetic lecture: (seconds, what is on screen). Slides use the clean page images.
TIMELINE = [(8, ("slide", 1)), (8, ("slide", 2)), (16, ("slide", 3)), (14, ("slide", 4)), (12, ("slide", 5)),
            (16, ("slide", 6)), (14, ("slide", 7)), (16, ("slide", 8)), (12, ("slide", 9)),
            (24, ("ink", 10)), (18, ("board", None)), (8, ("slide", 10))]

# Invented transcript: (start s, end s, text). A few domain words are written as a speech engine would mishear
# them; REVIEW lists those spans (the engine cannot know; a glossary built from the handout flags them).
SRT = [
    (0, 8, "好，我們今天上第二講，阻尼跟受迫振盪。"),
    (8, 16, "今天四個部分：運動方程、三種阻尼、能量跟 Q，最後是共振。"),
    (16, 24, "彈簧振子加一個跟速度成正比的阻力，這個 b 就是阻尼係數。"),
    (24, 32, "注意這裡 gamma 我定義成 b 除以 2m，這樣後面式子比較乾淨。"),
    (32, 46, "試解 e 的 st 次方，根號裡面正負決定是哪一種，組泥小的時候會一邊振一邊衰減。"),
    (46, 58, "欠阻尼的頻率 omega d 比 omega 0 小一點點，包絡線是 e 的負 gamma t。"),
    (58, 74, "能量是振幅平方，所以衰減率是兩倍的 gamma，品質銀子 Q 就是 omega 0 除以 2 gamma。"),
    (74, 88, "例題 2-1 大家自己算一下，omega 0 是 20，Q 是 10。"),
    (88, 104, "受迫的時候，等很久之後只剩穩態，振幅 A 是這個式子，分母有兩項。"),
    (104, 116, "Q 越大公正峰越尖，半高寬大約是 omega 0 除以 Q。"),
    (116, 128, "好，例題 2-2，omega 等於 omega 0，代進去分母只剩 2 gamma omega 0。"),
    (128, 140, "所以講義這邊少了一個 2，答案應該是 6.25 公分，不是 12.5。"),
    (140, 158, "我在黑板上寫一次：A 等於 F0 除以 2 m gamma omega 0，也就是 Q 乘 F0 除以 k。"),
    (158, 166, "回到講義，這題大家把答案改掉。"),
]
REVIEW = [
    {"cue": 5, "heard": "組泥", "likely": "阻尼", "signal": "glossary-near-sound",
     "note": "handout glossary term 阻尼; near-sound spelling"},
    {"cue": 7, "heard": "品質銀子", "likely": "品質因子", "signal": "glossary-near-sound",
     "note": "handout glossary term 品質因子"},
    {"cue": 10, "heard": "公正峰", "likely": "共振峰", "signal": "glossary-near-sound",
     "note": "handout glossary term 共振"},
]


def ts(t: float) -> str:
    h, r = divmod(int(t), 3600)
    m, s = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{s:02d},000"


def recording():
    out = CH / "recording"
    out.mkdir(parents=True, exist_ok=True)
    srt = "".join(f"{k}\n{ts(a)} --> {ts(b)}\n{t}\n\n" for k, (a, b, t) in enumerate(SRT, 1))
    (out / "CH2_lecture.srt").write_text(srt, encoding="utf-8")
    (out / "CH2_lecture_review.json").write_text(json.dumps({
        "note": "INVENTED demo data in the shape of a transcript review: spans a transcriber flags as possibly "
                "misheard. Produce real ones with local-transcript-kit (glossary from the handout's terms).",
        "transcript": "CH2_lecture.srt", "flags": REVIEW}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    total = sum(d for d, _ in TIMELINE)
    assert total == SRT[-1][1], (total, SRT[-1][1])
    if not shutil.which("ffmpeg"):
        print("make_sources: ffmpeg not on PATH; the .mp4 is not rebuilt")
        return
    from PIL import Image, ImageDraw, ImageFont
    pages = CH / "handout" / "pages"
    fps = 2
    try:
        # findfont() with a bare string can fall back to DejaVu (no CJK glyphs: the first cut drew tofu boxes,
        # found by the cold read); a FontProperties family lookup returns the CJK face's own file
        hand_path = font_manager.findfont(font_manager.FontProperties(family=[HAND]), fallback_to_default=False)
        hand_font = ImageFont.truetype(hand_path, 44)
        board_font = ImageFont.truetype(hand_path, 40)
        for f in (hand_font, board_font):     # a variable font opens at its lightest weight: ask for 600
            try:
                f.set_variation_by_axes([600])
            except Exception:
                pass
    except Exception:
        hand_font = board_font = ImageFont.load_default()
    with tempfile.TemporaryDirectory() as d:
        n = 0
        for dur, (kind, p) in TIMELINE:
            frames = dur * fps
            for f in range(frames):
                if kind == "board":
                    img = Image.new("RGB", (1280, 720), (38, 62, 52))
                    dr = ImageDraw.Draw(img)
                    # plain "0", not the subscript glyph: the OFL serif has no U+2080 (the board drew tofu)
                    lines = ["例題 2-2  (ω = ω0)", "A = F0 / (2 m γ ω0)", "  = 0.50 / (2·0.20·1.0·20)",
                             "  = 0.0625 m = 6.25 cm", "  = Q F0 / k"]
                    shown = min(len(lines), 1 + f * len(lines) // max(1, frames - 4))
                    for k, ln in enumerate(lines[:shown]):
                        dr.text((120, 120 + k * 95), ln, fill=(235, 235, 225), font=board_font)
                else:
                    img = Image.open(pages / f"p{p:02d}.png").convert("RGB").resize((1280, 720))
                    if kind == "ink":
                        dr = ImageDraw.Draw(img)
                        prog = min(1.0, f / (frames * 0.6))
                        # circle the printed answer, then write the correction
                        box = (70, 300, 470, 375)          # around the printed answer line of p.10
                        if prog > 0.05:
                            dr.arc(box, 0, int(360 * min(1, prog * 1.6)), fill=(200, 30, 30), width=7)
                        if prog > 0.6:
                            dr.text((500, 312), "少一個 2 → 6.25 cm", fill=(200, 30, 30), font=hand_font)
                img.save(Path(d) / f"f{n:05d}.png")
                n += 1
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i",
                        str(Path(d) / "f%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "10",
                        "-bitexact", str(out / "CH2_lecture.mp4")], check=True)


if __name__ == "__main__":
    handout()
    textbook()
    recording()
    print(f"make_sources: font {SANS!r} (handwriting {HAND!r}); outputs under {CH}")
