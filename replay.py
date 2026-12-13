"""Replay one or more county series and export monthly predictions."""
import argparse
import csv
from math import log
from pathlib import Path

import numpy as np

from model import Detector, cdf, fit, log_density

DATA = Path(__file__).resolve().parents[1] / "population-dynamics/data/benchmarks/county_unemployment.csv"
WARM_START = "2007-01"
SCORE_START = "2015-01"
MODELS = ("kalman", "independent", "path")


def warm_errors(months, rates):
    """Return standardized Kalman errors for January 2007 through December 2014."""
    start = months.index(WARM_START)
    stop = months.index(SCORE_START)
    kf, offsets = fit(rates[:start])
    return [kf.update(rates[t], offsets[t % 12])[2] for t in range(start, stop)]


def replay(months, rates):
    start = months.index(WARM_START)
    kf, offsets = fit(rates[:start])
    independent = Detector((0,))
    path = Detector()
    for i in range(start, len(months)):
        value = rates[i]
        forecast, sd, z = kf.update(value, offsets[i % 12])
        row = dict(month=months[i], rate=value, kalman=forecast, sd=sd, z=z,
                   kalman_cdf=cdf(z), kalman_logp=log_density(z, 1) - log(sd))
        for name, detector in zip(MODELS[1:], (independent, path)):
            row[name + "_cdf"] = detector.predictive_cdf(z)
            correction, score, probability = detector.update(z)
            row[name] = forecast + sd * correction
            row[name + "_logp"] = score - log(sd)
            row[name + "_break"] = probability
        yield row


def read_series(path, codes=None):
    with path.open() as stream:
        reader = csv.reader(stream)
        _, *months = next(reader)
        if months != [f"{1990+i//12}-{1+i%12:02}" for i in range(len(months))] or SCORE_START not in months:
            raise ValueError(f"Expected consecutive months from 1990-01 through at least {SCORE_START}")
        selected = {}
        for key, *values in reader:
            code = key.removeprefix("geoId/")
            if codes is not None and code not in codes:
                continue
            rates = np.array(values, dtype=float)
            if code in selected or len(rates) != len(months) or not np.all((0 <= rates) & (rates <= 100)):
                raise ValueError(f"Invalid or duplicate rate series for {code}")
            selected[code] = rates
    if missing := set(codes or ()) - selected.keys():
        raise ValueError(f"Missing county IDs: {sorted(missing)}")
    return months, selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codes", nargs="*", default=["18053", "36081"])
    parser.add_argument("--data", type=Path, default=DATA)
    args = parser.parse_args()
    if any(len(c) != 5 or not c.isascii() or not c.isdigit() for c in args.codes):
        parser.error("Use five-digit county IDs")
    months, series = read_series(args.data, args.codes)
    out = Path("output")
    out.mkdir(exist_ok=True)
    print("county period model MAE mean_log_density coverage90")
    for code, rates in series.items():
        rows = list(replay(months, rates))
        with (out / f"{code}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        for exclude in (False, True):
            test = [r for r in rows if r["month"] >= SCORE_START
                    and not (exclude and r["month"].startswith("2020"))]
            for name in MODELS:
                mae = np.mean([abs(r[name] - r["rate"]) for r in test])
                score = np.mean([r[name + "_logp"] for r in test])
                coverage = np.mean([0.05 <= r[name + "_cdf"] <= 0.95 for r in test])
                print(code, "no2020" if exclude else "all", name, f"{mae:.4f} {score:.4f} {coverage:.3f}")


if __name__ == "__main__":
    main()
