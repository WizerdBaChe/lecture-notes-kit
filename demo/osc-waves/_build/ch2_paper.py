"""Recompute every number of the CH2 worked examples and write them into the page's generated blocks.

The handout prints answers; this script never copies them. It recomputes from the given data, writes
formula -> substitution -> boxed answer, and ends each example with a row comparing against the value the handout
printed (〔講義 p.N〕). A disagreement is reported in the block and on stdout, so the page author must write the
〔勘誤〕 box (here: example 2-2, where the handout drops a factor 2).

Run:  python -X utf8 demo/osc-waves/_build/ch2_paper.py [--check]
      --check: write nothing; exit 1 when the page's blocks differ from what this script would write.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "tools"))
import gen_blocks  # noqa: E402

PAGE = HERE.parent / "CH2" / "CH2_notes.md"

# Given data, each with where it is printed.
DATA = {
    "m": (0.20, "kg", "講義 p.7"),
    "k": (80.0, "N/m", "講義 p.7"),
    "b": (0.40, "kg/s", "講義 p.7"),
    "F0": (0.50, "N", "講義 p.10"),
}
TEX = {"m": "m", "k": "k", "b": "b", "F0": "F_0"}
SHOWN = {"m": "0.20", "k": "80", "b": "0.40", "F0": "0.50"}   # as printed in the handout
# What the handout printed as the answer (compared, never used).
PRINTED = {
    "w0": (20.0, "講義 p.7"),
    "g": (1.0, "講義 p.7"),
    "Q": (10.0, "講義 p.7"),
    "wd": (19.97, "講義 p.7"),
    "A_cm": (12.5, "講義 p.10"),
}
REL_TOL = 0.005   # a printed value within 0.5 % of the recomputed one counts as agreeing (handout rounding)


def compute() -> dict[str, float]:
    m, k, b, F0 = (DATA[x][0] for x in ("m", "k", "b", "F0"))
    w0 = math.sqrt(k / m)
    g = b / (2 * m)
    Q = w0 / (2 * g)
    wd = math.sqrt(w0**2 - g**2)
    A = F0 / (2 * m * g * w0)
    return {"w0": w0, "g": g, "Q": Q, "wd": wd, "A": A, "A_cm": A * 100, "A_check": Q * F0 / k}


def fmt(x: float, nd: int = 4) -> str:
    s = f"{x:.{nd}g}"
    return s


def agree(key: str, v: float) -> tuple[bool, str]:
    p, where = PRINTED[key]
    ok = abs(v - p) <= REL_TOL * abs(v)
    return ok, f"{p:g}"


def params(names) -> str:
    rows = [f"- ${TEX[n]}$ = {SHOWN[n]} {DATA[n][1]}〔{DATA[n][2]}〕" for n in names]
    return "::: params\n**已知**\n\n" + "\n".join(rows) + "\n:::\n"


def compare(rows) -> str:
    out = ["| 量 | 重算 | 講義印的值 | 對照 |", "|---|---|---|---|"]
    bad = []
    for label, key, val, unit in rows:
        ok, printed = agree(key, val)
        out.append(f"| {label} | {fmt(val)} {unit} | {printed} {unit}〔{PRINTED[key][1]}〕 | "
                   f"{'一致' if ok else '**不一致**'} |")
        if not ok:
            bad.append(label)
    return "\n".join(out) + "\n", bad


def blocks() -> tuple[dict[str, str], list[str]]:
    v = compute()
    m, k, b, F0 = (DATA[x][0] for x in ("m", "k", "b", "F0"))
    ex1_tab, bad1 = compare([("$\\omega_0$", "w0", v["w0"], "rad/s"), ("$\\gamma$", "g", v["g"], "s$^{-1}$"),
                             ("$Q$", "Q", v["Q"], ""), ("$\\omega_d$", "wd", v["wd"], "rad/s")])
    ex1 = (params(["m", "k", "b"]) + "\n"
           f"$$\\omega_0=\\sqrt{{k/m}}=\\sqrt{{{fmt(k)}/{fmt(m)}}}=\\boxed{{{fmt(v['w0'])}\\ \\mathrm{{rad/s}}}}$$\n\n"
           f"$$\\gamma=\\frac{{b}}{{2m}}=\\frac{{{fmt(b)}}}{{2\\times{fmt(m)}}}=\\boxed{{{fmt(v['g'])}\\ \\mathrm{{s^{{-1}}}}}}$$\n\n"
           f"$$Q=\\frac{{\\omega_0}}{{2\\gamma}}=\\frac{{{fmt(v['w0'])}}}{{2\\times{fmt(v['g'])}}}=\\boxed{{{fmt(v['Q'])}}}$$\n\n"
           f"$$\\omega_d=\\sqrt{{\\omega_0^2-\\gamma^2}}=\\sqrt{{{fmt(v['w0'])}^2-{fmt(v['g'])}^2}}"
           f"=\\boxed{{{fmt(v['wd'])}\\ \\mathrm{{rad/s}}}}$$\n\n"
           "重算與講義印的值〔推導〕：\n\n" + ex1_tab)
    ex2_tab, bad2 = compare([("$A$", "A_cm", v["A_cm"], "cm")])
    ex2 = (params(["m", "k", "b", "F0"]) + "\n"
           f"由例 2.1：$\\gamma={fmt(v['g'])}\\ \\mathrm{{s^{{-1}}}}$，$\\omega_0={fmt(v['w0'])}\\ \\mathrm{{rad/s}}$，"
           f"$Q={fmt(v['Q'])}$。〔推導〕\n\n"
           f"$$A(\\omega_0)=\\frac{{F_0}}{{2m\\gamma\\omega_0}}=\\frac{{{fmt(F0)}}}{{2\\times{fmt(m)}\\times{fmt(v['g'])}"
           f"\\times{fmt(v['w0'])}}}={fmt(v['A'])}\\ \\mathrm{{m}}=\\boxed{{{fmt(v['A_cm'])}\\ \\mathrm{{cm}}}}$$\n\n"
           f"驗算（式 (10) 的另一種寫法）：$QF_0/k={fmt(v['Q'])}\\times{fmt(F0)}/{fmt(k)}={fmt(v['A_check'])}"
           f"\\ \\mathrm{{m}}$。〔推導〕\n\n"
           "重算與講義印的值〔推導〕：\n\n" + ex2_tab)
    values = ("| 量 | 值 | 來源 |\n|---|---|---|\n"
              + "".join(f"| ${TEX[n]}$ | {SHOWN[n]} {DATA[n][1]} | 〔{DATA[n][2]}〕 |\n" for n in DATA)
              + f"| $\\omega_0$ | {fmt(v['w0'])} rad/s | [例 2.1](#ex-2-1) |\n"
              + f"| $\\gamma$ | {fmt(v['g'])} s$^{{-1}}$ | [例 2.1](#ex-2-1) |\n"
              + f"| $Q$ | {fmt(v['Q'])} | [例 2.1](#ex-2-1) |\n"
              + f"| $\\omega_d$ | {fmt(v['wd'])} rad/s | [例 2.1](#ex-2-1) |\n"
              + f"| $A(\\omega_0)$ | {fmt(v['A_cm'])} cm | [例 2.2](#ex-2-2)（講義印 12.5 cm，見勘誤） |\n")
    return {"ex-2-1": ex1, "ex-2-2": ex2, "values": values}, bad1 + bad2


if __name__ == "__main__":
    check = "--check" in sys.argv
    b, bad = blocks()
    changed = gen_blocks.fill(PAGE, b, check=check)
    for label in bad:
        print(f"ch2_paper: recomputed {label} disagrees with the handout's printed value -> the page needs a 〔勘誤〕")
    if check:
        print(f"ch2_paper --check: {len(changed)} block(s) differ from the recompute: {changed}")
        sys.exit(1 if changed else 0)
    print(f"ch2_paper: wrote {len(b)} blocks ({len(changed)} changed) into {PAGE.name}")
