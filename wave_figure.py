"""Plot the recorded wave trial results."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

rows = [line.split() for line in Path("docs/waves.txt").read_text().splitlines()[2:]]
scores = {(r[0], r[1]): float(r[3]) * 100 for r in rows}
fig, axes = plt.subplots(1, 2, figsize=(8, 3.1), layout="constrained",
                         gridspec_kw={"width_ratios": [3, 2]})
for ax, title, cases in [
    (axes[0], "Target changed", ["isolated", "simultaneous", "wave"]),
    (axes[1], "Target stayed stable", ["quiet", "stopped"]),
]:
    x = np.arange(len(cases))
    for offset, name, color in [(-0.18, "fixed", "#243d5c"), (0.18, "local", "#087b73")]:
        bars = ax.bar(x + offset, [scores[c, name] for c in cases], 0.35,
                      color=color, label=name.capitalize())
        ax.bar_label(bars, fmt="%.1f", fontsize=9, padding=3)
    ax.set_xticks(x, [c.capitalize() for c in cases])
    ax.set_ylim(0, 90)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.spines[["right", "top"]].set_visible(False)
axes[0].set_ylabel("Trials with an alert (%)")
axes[1].legend(frameon=False, loc="upper left")
fig.savefig("docs/waves.png", dpi=155)
