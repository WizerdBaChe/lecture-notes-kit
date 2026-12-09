"""Screenshot the demo pages: the README images and the shots a post about this method can use.

Every image is taken from the committed demo pages (demo/osc-waves/...) in a headless Chromium, so it is
regenerated, never hand-made. Writes PNGs into docs/assets/ (README images) and docs/assets/shots/ (a full set
of named crops of the demo, listed in docs/assets/shots/README.md).

usage:  python -X utf8 docs/assets/shoot.py            (needs: pip install playwright; playwright install chromium)
        python -X utf8 docs/assets/shoot.py --only hero
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PAGE = REPO / "demo" / "osc-waves" / "CH2" / "CH2_notes.html"
OUT = REPO / "docs" / "assets"
SHOTS = OUT / "shots"

# name -> (viewport width, viewport height, element selector or anchor to scroll to, mode, what it shows)
# mode "element": screenshot of that element; "view": the viewport after scrolling the anchor to the top.
PLAN = {
    "hero": (1600, 1000, "#sec-2-4", "view", "整頁：左欄章節、中間筆記、右欄出處統計"),
    "org_map": (1440, 900, "figure.org", "element", "章首整理圖"),
    "sec_2_1": (1440, 1100, "#sec-2-1", "view", "一節的開頭：講義原頁、每句出處標籤"),
    "handwriting": (1440, 900, "#sec-2-1 figure", "element", "講義 p.3 原頁與頁邊手寫"),
    "key_formula": (1440, 900, "#sec-2-3 .key", "element", "重點公式框"),
    "example_2_1": (1440, 900, "#ex-2-1", "element", "例 2.1：參數卡、重算、和講義印的值對照"),
    "example_2_2": (1440, 900, "#ex-2-2", "element", "例 2.2：重算不一致、勘誤紅框、老師在錄影裡的更正"),
    "erratum": (1440, 900, "#ex-2-2 blockquote.box.err", "element", "勘誤紅框"),
    "video_board": (1440, 900, "#sec-2-4 figure:nth-of-type(2)", "element", "錄影對頁抓出的黑板畫面"),
    "section_close": (1440, 900, "#sec-2-4 > section:last-of-type", "element", "一句話收斂四格"),
    "org_summary": (1440, 900, "#summary", "element", "章尾整理圖：各節關係與核心"),
    "rail": (1600, 1000, "#rail", "element", "右欄：本頁出處統計與冷讀紀錄"),
}


def main(only: str | None = None) -> None:
    from playwright.sync_api import sync_playwright
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, (w, h, sel, mode, _) in PLAN.items():
            if only and name != only:
                continue
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            pg.goto(PAGE.as_uri())
            pg.add_style_tag(content="main > section.level2{content-visibility:visible !important}"
                                     "html{scroll-behavior:auto !important}")
            pg.wait_for_timeout(300)
            if mode == "element":
                # the element's box plus a margin, in page coordinates, so a block that starts at the column edge
                # is not cut and a strip of the page ground shows around it
                r = pg.evaluate("s => {const b = document.querySelector(s).getBoundingClientRect();"
                                " return [b.x + scrollX, b.y + scrollY, b.width, b.height]}", sel)
                pad = 16
                pg.screenshot(path=str(SHOTS / f"{name}.png"), full_page=True,
                              clip={"x": max(0, r[0] - pad), "y": max(0, r[1] - pad),
                                    "width": r[2] + 2 * pad, "height": r[3] + 2 * pad})
            else:
                pg.evaluate("s => document.querySelector(s).scrollIntoView({block: 'start'})", sel)
                pg.wait_for_timeout(200)
                pg.screenshot(path=str(SHOTS / f"{name}.png"))
            pg.close()
        b.close()
    if not only or only in ("hero", "example_2_2"):
        compose_hero()
    lines = ["# 示範頁截圖", "", "由 `docs/assets/shoot.py` 從 `demo/osc-waves/CH2/CH2_notes.html` 擷取；課程與內容皆為虛構。", "",
             "| 檔名 | 內容 |", "|---|---|"]
    lines += [f"| `{n}.png` | {d[4]} |" for n, d in PLAN.items()]
    (SHOTS / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def compose_hero() -> None:
    """README hero, input -> output: the three sources of example 2.2 on the left (handout p.10 with its printed
    answer, the transcript lines where the teacher corrects it, textbook p.43), the finished notes block on the
    right (shots/example_2_2.png). Labels are zh-TW; the README caption says so."""
    from matplotlib import font_manager
    from PIL import Image, ImageDraw, ImageFont
    ch = REPO / "demo" / "osc-waves" / "CH2"
    fp = font_manager.findfont(font_manager.FontProperties(family=["Noto Sans TC", "Noto Sans CJK TC",
                                                                   "Microsoft JhengHei"]))

    def font(size, weight=500):
        f = ImageFont.truetype(fp, size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        return f
    W, H = 1800, 1100
    # the page look (tools/assets/notes.css): warm paper with the 24 px manuscript grid at the page's opacity
    # (--line over --bg at .55), rust accent for the output, slate for the inputs
    img = Image.new("RGB", (W, H), (243, 238, 226))
    d = ImageDraw.Draw(img)
    for g in range(0, max(W, H), 24):
        d.line((g, 0, g, H), fill=(226, 219, 202))
        d.line((0, g, W, g), fill=(226, 219, 202))
    ink, mute, accent, red = (35, 33, 28), (107, 99, 85), (63, 90, 120), (155, 67, 50)
    frame = (191, 179, 155)
    d.text((60, 40), "講義、錄音、原文書  →  每一句都對回來源的複習筆記", fill=ink, font=font(40, 700))
    d.text((60, 100), "lecture-notes-kit 示範課（虛構）：例題 2-2 講義印錯，三個來源在筆記裡對齊成一個勘誤",
           fill=mute, font=font(24, 400))
    lx, top, lw = 60, 170, 700

    def panel(y, label, im, h):
        d.text((lx, y), label, fill=accent, font=font(22, 600))
        im = im.copy()
        im.thumbnail((lw, h))
        img.paste(im, (lx, y + 36))
        d.rectangle((lx, y + 36, lx + im.width, y + 36 + im.height), outline=frame, width=1)
        return y + 36 + im.height + 26
    y = panel(top, "輸入 1　講義 p.10（印的答案 12.5 cm，頁邊有課後手寫）",
              Image.open(ch / "handout" / "pages" / "p10_annotated.png").convert("RGB"), 300)
    # transcript excerpt, rendered as text
    d.text((lx, y), "輸入 2　課堂逐字稿（機器轉寫）", fill=accent, font=font(22, 600))
    srt = (ch / "recording" / "CH2_lecture.srt").read_text(encoding="utf-8").strip().split("\n\n")
    yy = y + 40
    for blk in srt[10:12]:
        _, tline, text = blk.split("\n", 2)
        d.text((lx, yy), tline[3:8], fill=(107, 63, 134), font=font(20, 600))
        f20 = font(20, 400)
        while d.textlength(text, font=f20) > lw - 90:      # keep the line inside the left column
            text = text[:-2] + "…"
        d.text((lx + 80, yy), text, fill=ink, font=f20)
        yy += 34
    y = yy + 22
    book = Image.open(ch / "textbook" / "book_p43.png").convert("RGB")
    book = book.crop((60, 80, book.width - 40, 420))
    panel(y, "輸入 3　原文書 p.43（式 3.19 有 2）", book, 190)
    # arrow
    ax = lx + lw + 30
    d.polygon([(ax, 560), (ax + 46, 590), (ax, 620)], fill=red)
    # output
    out = Image.open(SHOTS / "example_2_2.png").convert("RGB")
    ox = ax + 80
    label, f22 = "輸出　筆記頁：重算、錄影畫面、勘誤框，每句帶出處標籤", font(22, 600)
    d.text((ox, top), label, fill=red, font=f22)
    out.thumbnail((W - ox - 50, H - top - 70))
    img.paste(out, (ox, top + 36))
    d.rectangle((ox, top + 36, ox + out.width, top + 36 + out.height), outline=frame, width=1)
    right = max(1240, ox + out.width + 60, ox + int(d.textlength(label, font=f22)) + 40)   # the label never cut
    img.crop((0, 0, min(W, right), H)).save(OUT / "hero.png")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[a.index("--only") + 1] if "--only" in a else None)
