"""Scorecard image for the breath chain filters, in the AngostaOne media style.

Run:  python scorecard.py     (from this folder; needs out/results.md from breath_chain.py)
Out:  out/scorecard.png
"""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent / "out"
GREY, RED, BAND = "#9e9e9e", "#c62828", "#ebebeb"

rows = []
for line in (OUT / "results.md").read_text().splitlines():
    m = re.match(r"\| (.+?) \| (-?[\d.]+) \| ([\d.]+) \| ([\d.]+) \| (\d+) \| ([\d.]+) \| ([\d.]+) \| (yes|no) \|", line)
    if m:
        rows.append(m.groups())

LABELS = ["1-pole 30 Hz (NuEVI)", "1-pole 80 Hz", "Butter-2 80 Hz", "Bessel-2 80 Hz", "MA 8 taps"]  # shown on the first panel only
PICK = "MA 8 taps"
lat = [float(r[6]) for r in rows]   # USB total, ms, lower better
f50 = [float(r[1]) for r in rows]   # dB at 50 Hz, higher better
vib = [float(r[4]) for r in rows]   # % of depth, lower better
n, y = len(rows), list(range(len(rows)))[::-1]

fig, axes = plt.subplots(1, 3, figsize=(13.0, 4.6))
fig.subplots_adjust(left=0.175, right=0.985, top=0.87, bottom=0.22, wspace=0.28)


def pill(ax, yi, v, color):
    ax.hlines(yi, 0, v, color=color, lw=9, capstyle="round", zorder=3)
    ax.scatter([0, v], [yi, yi], s=52, color=color, zorder=4)


def label(ax, yi, v, dx, red, ha="left"):
    ax.text(v + dx, yi, f"{v:.2f}" if abs(v) < 10 else f"{v:.0f}",
            va="center", ha=ha, fontsize=10.5,
            color=RED if red else "#555555", fontweight="bold" if red else "normal")


def style(ax, title, xlabel, xlim, ticks, labels=True):
    ax.set_title(title, fontsize=13.5, loc="left", pad=14)
    ax.set_yticks(y, LABELS if labels else ["" for _ in y], fontsize=11.5)
    for lab in ax.get_yticklabels():
        if lab.get_text() == PICK:
            lab.set_color(RED)
            lab.set_fontweight("bold")
    ax.set_xlim(*xlim)
    ax.set_xticks(ticks)
    ax.set_xlabel(xlabel, fontsize=11.5, color="#555555", labelpad=10)
    ax.set_ylim(-0.7, n - 0.3)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(left=False, color="#bbbbbb")


# 1: USB latency vs the 10 ms budget
ax = axes[0]
ax.axvspan(10, 11.2, color=BAND, zorder=1)
for yi, v, name in zip(y, lat, LABELS):
    red = name == PICK
    pill(ax, yi, v, RED if red else GREY)
    label(ax, yi, v, 0.18, red)
ax.axvline(10, color="#888888", lw=1, ls=(0, (3, 3)), zorder=2)
ax.text(10.1, -0.45, "budget", fontsize=10, color="#777777", ha="left", va="center")
style(ax, "Breath-to-sound latency, USB ↓", "ms (budget 10, SPEC R6)", (0, 11.2), range(0, 11, 2))

# 2: flatness at 50 Hz, pass zone >= -3 dB
ax = axes[1]
ax.axvspan(-3.0, 0.4, color=BAND, zorder=1)
for yi, v, name in zip(y, f50, LABELS):
    red = name == PICK
    pill(ax, yi, v, RED if red else GREY)
    label(ax, yi, v, -0.18, red, ha="right")
style(ax, "Flatness at 50 Hz ↑", "dB, shaded = pass (−3 dB, SPEC R5)", (-7.2, 0.4), range(-7, 1, 1), labels=False)

# 3: vibrato tracking error
ax = axes[2]
for yi, v, name in zip(y, vib, LABELS):
    red = name == PICK
    pill(ax, yi, v, RED if red else GREY)
    label(ax, yi, v, 0.25, red)
style(ax, "Vibrato RMS error ↓", "% of vibrato depth", (0, 16.5), range(0, 16, 3), labels=False)

fig.text(0.175, 0.055,
         "Red: best overall filter (moving average). Data: sim/out/results.md, from breath_chain.py.",
         fontsize=9.5, color="#666666")
fig.text(0.175, 0.015,
         "Trade-off: noise gain runs 0.21 (1-pole 30 Hz) to 0.35 (MA); lower means a quieter breath CC.",
         fontsize=9.5, color="#666666")
fig.savefig(OUT / "scorecard.png", dpi=150)
print("wrote", OUT / "scorecard.png")
