"""Test a lagged regional change prior with frozen neighbor histories."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from itertools import repeat

import numpy as np

from geography import neighborhoods, shuffled_neighbors
from model import DEFAULT_HAZARD, Detector
from panel import load_panel
from replay import DATA, read_series, warm_errors
from validation import paired_interval


def hazards(alerts, neighbors):
    n = len(alerts)
    shuffled = shuffled_neighbors(neighbors)
    previous = alerts[:, :-1]
    signals = np.stack([previous[neighbors].mean(axis=1),
                        previous[shuffled].mean(axis=1),
                        (previous.sum(axis=0) - previous) / (n - 1)], axis=1)
    return change_prior(signals)


def change_prior(signal):
    base = DEFAULT_HAZARD
    odds = (1 - base) / base
    centered = signal - (1 - (1 - base)**3)
    return 1 / (1 + odds * np.exp(-2 * centered))


def run_county(months, rates, z, priors):
    warm = Detector()
    for error in warm_errors(months, rates):
        warm.update(error)
    warm.update(z[0])
    results = []
    for sequence in priors:
        detector = deepcopy(warm)
        rows = []
        for value, prior in zip(z[1:], sequence, strict=True):
            detector.hazard = prior
            rows.append(detector.update(value))
        results.append(rows)
    return results


def report(panel, predictions):
    codes = panel["codes"]
    use = ~np.isin(codes, ["18053", "36081"])
    states = np.array([code[:2] for code in codes[use]])
    years = np.array([m[:4] for m in panel["month"][0, 1:]])
    sd = panel["sd"][:, 1:]
    actual = panel["rate"][:, 1:]
    scores = {"fixed": (panel["path_logp"][:, 1:], abs(panel["path"][:, 1:] - actual))}
    for j, name in enumerate(["local", "shuffled", "national"]):
        forecast = panel["kalman"][:, 1:] + sd * predictions[:, j, :, 0]
        scores[name] = (predictions[:, j, :, 1] - np.log(sd), abs(forecast - actual))
    for period, mask in [("all", years != ""), ("no2020", years != "2020")]:
        print(period, "model mean_log_density MAE")
        for name, metrics in scores.items():
            print(name, *(f"{x[use][:, mask].mean():.6f}" for x in metrics))
        for name in ("fixed", "shuffled", "national"):
            delta = (scores["local"][0] - scores[name][0])[use][:, mask]
            bounds = paired_interval(delta, states, years[mask])
            print("local minus", name, f"{delta.mean():.6f}", "95% interval", bounds.round(6))


if __name__ == "__main__":
    months, series = read_series(DATA)
    with load_panel() as panel:
        codes = panel["codes"]
        rates = np.array([series[c] for c in codes])
        nearest, _, _ = neighborhoods(["geoId/" + c for c in codes], DATA.parents[1] / "county.geojson")
        priors = hazards(panel["path_break"], nearest[:, :6])
        with ProcessPoolExecutor(max_workers=4) as pool:
            result = pool.map(run_county, repeat(months), rates, panel["z"], priors, chunksize=8)
            report(panel, np.array(list(result)))
