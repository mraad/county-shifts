"""Generate the guide figures from the two example replays."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from model import Detector

ink, teal, red = "#172f49", "#00786f", "#b34a25"
plt.rcParams.update({"font.size": 10, "text.color": ink, "axes.labelcolor": ink,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.spines.bottom": False,
                     "xtick.color": ink, "ytick.color": ink, "axes.titleweight": "bold"})


def save(fig, name):
    for ax in fig.axes:
        ax.grid(axis="y", color="#dce5ea")
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=6)
    fig.savefig(Path("docs") / name, dpi=170, facecolor="white")
    plt.close(fig)


fig, axes = plt.subplots(2, 2, figsize=(8, 4.5), layout="constrained", sharex=True,
                         sharey="row", height_ratios=[2, 1])
for col, code in enumerate(("18053", "36081")):
    with open(f"output/{code}.csv") as stream:
        rows = [r for r in csv.DictReader(stream) if r["month"].startswith("2020-")]
    x = np.arange(12)
    top, bottom = axes[:, col]
    top.set_title(f"County {code}", loc="left")
    for key, label, color in [("rate", "Observed", ink), ("kalman", "Kalman", teal),
                              ("path", "Path", red)]:
        top.plot(x, [float(r[key]) for r in rows], color=color, label=label,
                 marker="o" if key == "rate" else None, ms=4, lw=2)
    bottom.bar(x, [float(r["path_break"]) for r in rows], color=red, width=0.7)
    bottom.set_xticks([0, 3, 6, 9, 11], ["Jan", "Apr", "Jul", "Oct", "Dec"])
    bottom.set_xlabel("2020")
    bottom.set_yticks([0, 0.5, 1])
axes[0, 0].legend(frameon=False, ncol=3, fontsize=9, loc="upper left", columnspacing=1)
axes[0, 0].set_ylabel("Rate (%)")
axes[1, 0].set_ylabel("Break\nprobability")
save(fig, "replay.png")

fig, axes = plt.subplots(1, 2, figsize=(8, 2.7), layout="constrained", sharey=True)
for ax, title, values in zip(axes, ["Grouped errors", "Alternating errors"],
                             [[2] * 6 + [-2] * 6, [2, -2] * 6]):
    detector = Detector()
    for z in values:
        detector.update(z)
    weights = np.exp(detector.log_weights).sum(axis=0)
    ax.plot(range(1, 13), values, marker="o", color=teal, lw=2)
    ax.set_title(title, loc="left")
    ax.set_xticks([1, 3, 6, 9, 12])
    ax.set_yticks([-2, 0, 2])
    ax.set_ylim(-2.6, 2.6)
    ax.set_xlabel(f"Month   ·   P(ρ = −0.5) after month 12 = {weights[0]:.1%}")
axes[0].set_ylabel("Standardized error")
save(fig, "order.png")
