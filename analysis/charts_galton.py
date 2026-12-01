"""Charts for 'Why is it called regression?'. Reads analysis/numbers.json and the CSV.

Run:  python analysis/charts_galton.py data/GaltonFamilies.csv
Writes charts/*.png
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#8a8984"
GRID = "#e6e5e1"
BLUE = "#2a78d6"
BLUE_LIGHT = "#86b6ef"  # ramp step 250
BLUE_DARK = "#1c5cab"  # ramp step 550

plt.rcParams.update({
    "text.parse_math": False,
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.facecolor": SURFACE,
    "figure.facecolor": SURFACE,
    "axes.edgecolor": GRID,
    "axes.labelcolor": INK2,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
})


def titles(fig, title, subtitle, source):
    fig.text(0.04, 0.955, title, fontsize=15, fontweight="bold", color=INK, va="top")
    fig.text(0.04, 0.895, subtitle, fontsize=10.5, color=INK2, va="top")
    fig.text(0.04, 0.025, source, fontsize=8.5, color=MUTED, va="bottom")


def chart1(df, n, out):
    x = df["midparentHeight"].to_numpy()
    y = np.where(df["gender"] == "female", df["childHeight"] * 1.08, df["childHeight"]).astype(float)
    rng = np.random.default_rng(0)
    jx = x + rng.uniform(-0.12, 0.12, len(x))  # small jitter: heights are rounded
    jy = y + rng.uniform(-0.12, 0.12, len(y))

    fig, ax = plt.subplots(figsize=(8, 6.2))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.82, bottom=0.14)
    ax.scatter(jx, jy, s=12, color=BLUE, alpha=0.35, linewidths=0)
    xs = np.array([63.5, 75.5])
    f = n["fit"]
    ax.plot(xs, xs, color=MUTED, lw=2, ls=(0, (4, 3)))
    ax.plot(xs, f["intercept"] + f["slope"] * xs, color=INK, lw=2)
    ax.axvline(f["mean_midparent"], color=GRID, lw=1.2, zorder=0)
    ax.axhline(f["mean_child"], color=GRID, lw=1.2, zorder=0)
    box = dict(boxstyle="round,pad=0.25", facecolor=SURFACE, edgecolor="none", alpha=0.9)
    ax.plot([64.0, 64.9], [79.4, 79.4], color=INK, lw=2)
    ax.text(65.1, 79.4, f"Least squares line (slope {f['slope']:.2f})", ha="left", va="center",
            fontsize=9.5, color=INK, fontweight="bold", bbox=box)
    ax.plot([64.0, 64.9], [78.2, 78.2], color=MUTED, lw=2, ls=(0, (4, 3)))
    ax.text(65.1, 78.2, "If children matched their parents exactly (slope 1)", ha="left", va="center",
            fontsize=9.5, color=INK2, bbox=box)
    ax.set_xlim(63.5, 75.8)
    ax.set_ylim(59.5, 80.5)
    ax.set_xlabel("Parents' average height (inches)")
    ax.set_ylabel("Adult child's height (inches)")
    titles(fig, "Tall parents have tall children, but not quite as tall",
           "934 adult children from 205 families, recorded by Francis Galton. "
           "Daughters' heights × 1.08,\nas Galton did, so sons and daughters share one scale.",
           "Data: Galton's notebook (HistData::GaltonFamilies). Points jittered slightly because heights were rounded.")
    fig.savefig(out / "chart1_galton_scatter.png", dpi=200)
    plt.close(fig)


def dumbbell(ax, rows, xlim, fmt):
    span = xlim[1] - xlim[0]
    pad = 0.025 * span
    for i, (label, a, b, la, lb) in enumerate(rows):
        yv = len(rows) - 1 - i
        ax.plot([a, b], [yv, yv], color=GRID, lw=4, solid_capstyle="round", zorder=1)
        ax.scatter([a], [yv], s=110, color=BLUE_LIGHT, edgecolors=SURFACE, linewidths=2, zorder=3)
        ax.scatter([b], [yv], s=110, color=BLUE_DARK, edgecolors=SURFACE, linewidths=2, zorder=3)
        # value labels sit beside the dots, on the outside of each pair
        if a > b:
            ax.text(a + pad, yv, f"{la} {fmt(a)}", ha="left", va="center", fontsize=9.5, color=INK2)
            ax.text(b - pad, yv, f"{lb} {fmt(b)}", ha="right", va="center", fontsize=9.5, color=INK,
                    fontweight="bold")
        else:
            ax.text(a - pad, yv, f"{la} {fmt(a)}", ha="right", va="center", fontsize=9.5, color=INK2)
            ax.text(b + pad, yv, f"{lb} {fmt(b)}", ha="left", va="center", fontsize=9.5, color=INK,
                    fontweight="bold")
        ax.text(xlim[0], yv + 0.42, label, ha="left", va="center", fontsize=10.5, color=INK, fontweight="bold")
    ax.set_yticks([])
    ax.set_xlim(*xlim)
    ax.set_ylim(-0.5, len(rows) - 0.3)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)


def chart2(n, out):
    g = n["groups"]
    rows = [
        ("Pick tall parents, look at their children", g["tall_parents_mean_above"], g["their_children_mean_above"],
         "Parents", "Their children"),
        ("Pick tall children, look at their parents", g["tall_children_mean_above"], g["their_parents_mean_above"],
         "Children", "Their parents"),
    ]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    fig.subplots_adjust(left=0.04, right=0.96, top=0.74, bottom=0.2)
    dumbbell(ax, rows, (0, 4.6), lambda v: f"+{v:.1f} in")
    ax.set_xlabel("Inches above the average")
    titles(fig, "It works backwards too",
           "Pick people 2+ inches above average, then look at their relatives. Both times the relatives\n"
           "are closer to average. Nothing is shrinking: this is what imperfect correlation looks like.",
           "Data: Galton's notebook (HistData::GaltonFamilies). Parents' average height vs child, daughters × 1.08.")
    fig.savefig(out / "chart2_both_directions.png", dpi=200)
    plt.close(fig)


def chart3(n, out):
    s = n["sim"]
    rows = [
        ("Bottom 10% in the mock", s["bottom10_mock"], s["bottom10_final"], "Mock", "Final"),
        ("Everyone", s["overall_mock"], s["overall_final"], "Mock", "Final"),
        ("Top 10% in the mock", s["top10_mock"], s["top10_final"], "Mock", "Final"),
    ]
    fig, ax = plt.subplots(figsize=(8, 5.2))
    fig.subplots_adjust(left=0.04, right=0.96, top=0.77, bottom=0.17)
    dumbbell(ax, rows, (30, 90), lambda v: f"{v:.1f}")
    ax.set_xlabel("Average mark (out of 100)")
    titles(fig, "No teaching, and the weakest students still 'improve'",
           "Simulated: 10,000 students whose true ability never changes. "
           "Each exam adds random luck.\nThe groups picked for an extreme mock result drift back towards the average.",
           "Simulation: ability ~ Normal(60, 10); each exam = ability + Normal(0, 7); seed 1886.")
    fig.savefig(out / "chart3_mock_exam.png", dpi=200)
    plt.close(fig)


def main(csv_path):
    df = pd.read_csv(csv_path)
    n = json.loads(Path("analysis/numbers.json").read_text())
    out = Path("charts")
    out.mkdir(exist_ok=True)
    chart1(df, n, out)
    chart2(n, out)
    chart3(n, out)
    sons = df.loc[df["gender"] == "male", "childHeight"].mean()
    daughters = df.loc[df["gender"] == "female", "childHeight"].mean()
    print(f"mean sons {sons:.2f}, daughters {daughters:.2f}, ratio {sons / daughters:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
