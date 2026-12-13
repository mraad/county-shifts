"""Plot the recorded monthly holdout and matched false-alert comparison."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

docs = Path("docs")
rows = (docs / "holdout.txt").read_text().split("Month local_minus_national_log_density\n")[1]
months, changes = zip(*(line.split() for line in rows.splitlines()))
delta = np.array(changes, float)
matched = (docs / "confirmation.txt").read_text().split("Matched evaluation")[1].splitlines()
rates = {row[1]: float(row[2]) * 100 for line in matched if (row := line.split())[0] == "wave"}

ink, teal, orange = "#18334b", "#00786f", "#ba4b24"
fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 4.1), gridspec_kw={"width_ratios": [1.35, 1]})
fig.subplots_adjust(left=.085, right=.97, bottom=.25, top=.71, wspace=.33)
for ax in (a, b):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=5, colors=ink)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dce5ea")
a.bar(range(len(delta)), delta, color=np.where(delta > 0, teal, orange))
a.axhline(0, color=ink, lw=.8)
a.set_xticks([0, 4, 8, 12, 16], ["May ’24", "Sep", "Jan ’25", "May", "Sep"])
a.set_yticks([0, .002, .004, .006])
a.set_ylim(-.0009, .0065)
a.set_title("Local alerts scored higher in 16 of 17 months", color=ink, fontsize=12, loc="left", pad=30, weight="bold")
a.text(0, 1.07, "Mean log density · local minus national", transform=a.transAxes, color=ink)
bars = b.bar(["Fixed", "Local", "Confirmed"], list(rates.values()), color=[ink, teal, "#427aa0"], width=.65)
b.bar_label(bars, fmt="%.2f%%", padding=4, color=ink)
b.set_ylim(0, 69)
b.set_yticks([0, 20, 40, 60])
b.set_title("Detection rates were close", color=ink, fontsize=12, loc="left", pad=30, weight="bold")
b.text(0, 1.07, "Simulated waves detected within six months", transform=b.transAxes, color=ink)
fig.text(.085, .91, "County Shifts   /   Forecasts and alerts", color=ink, fontsize=16, weight="bold")
fig.text(.085, .09, "3,071 counties. Higher scores favor the local prior.", color=ink, fontsize=9)
fig.text(.625, .09, "Each method flagged 10% of stopped waves.", color=ink, fontsize=9)
fig.savefig(docs / "findings.png", dpi=160)
