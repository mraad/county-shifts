"""Paired state and calendar-year block bootstrap for the county replay."""
import numpy as np

from panel import load_panel
from replay import MODELS


def paired_interval(delta, states, years):
    # Resample whole states and years independently. Retain county-month weights.
    rng = np.random.default_rng(137)
    state_ids, si = np.unique(states, return_inverse=True)
    year_ids, yi = np.unique(years, return_inverse=True)
    shape = (len(state_ids), len(year_ids))
    totals = np.zeros(shape)
    np.add.at(totals, (si[:, None], yi), delta)
    counts = np.outer(np.bincount(si), np.bincount(yi))
    a, b = [rng.multinomial(n, np.full(n, 1/n), size=2000) for n in shape]
    values = ((a @ totals) * b).sum(axis=1) / ((a @ counts) * b).sum(axis=1)
    return np.quantile(values, [0.025, 0.975])


def report(panel):
    use = ~np.isin(panel["codes"], ["18053", "36081"])
    codes = panel["codes"][use]
    states = np.array([code[:2] for code in codes])
    years = np.array([date[:4] for date in panel["month"][0]])
    print(len(codes), "additional counties,", len(set(states)), "state codes,", len(years), "months")
    noise = panel["sd"][use, 0]
    low, high = np.quantile(noise, [1/3, 2/3])
    print("Forecast SD cuts", round(float(low), 4), round(float(high), 4))
    print("group model MAE log_density coverage90")
    scores = {}
    for model in MODELS:
        prob = panel[model + "_cdf"][use]
        scores[model] = [abs(panel[model][use] - panel["rate"][use]),
                         panel[model + "_logp"][use], (prob >= 0.05) & (prob <= 0.95)]
    for group, mask in [("all", noise > 0), ("low", noise <= low),
                        ("middle", (noise > low) & (noise <= high)), ("high", noise > high)]:
        for model, metrics in scores.items():
            print(group, model, *(f"{x[mask].mean():.5f}" for x in metrics))
    for model, metrics in scores.items():
        print("no2020", model, *(f"{x[:, years != '2020'].mean():.5f}" for x in metrics))
    for reference in ("independent", "kalman"):
        for i, metric in enumerate(("MAE", "log_density")):
            delta = scores["path"][i] - scores[reference][i]
            interval = paired_interval(delta, states, years)
            wins = sum((delta[states == s].mean() < 0 if i == 0 else
                        delta[states == s].mean() > 0) for s in set(states))
            print("path minus", reference, metric, f"{delta.mean():.6f}",
                  "95% block interval", interval.round(6), "states improved", wins)


if __name__ == "__main__":
    with load_panel() as panel:
        report(panel)
