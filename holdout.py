"""Score the frozen county models on the next 17 months of BLS observations."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import file_digest
from itertools import repeat
from pathlib import Path

import numpy as np

from geography import neighborhoods
from panel import build_panel
from regional import hazards, run_county
from replay import DATA, MODELS, read_series

BLS = Path("output/la.data.64.County")
MONTHS = [f"{2024+i//12}-{1+i%12:02}" for i in range(4, 21)]


def extension(lines, codes):
    rates = {code: {} for code in codes}
    for line in lines:
        if not line.startswith("LAUCN") or line[10:20] != "0000000003":
            continue
        sid, year, period, value, *_ = line.split()
        code = sid[5:10]
        month = year + "-" + period[1:]
        if code not in rates or month not in MONTHS or value == "-":
            continue
        if month in rates[code] or not 0 <= float(value) <= 100:
            raise ValueError(f"Invalid or duplicate rate for {code} {month}")
        rates[code][month] = float(value)
    return {c: [row[m] for m in MONTHS] for c, row in rates.items() if len(row) == len(MONTHS)}


def report(codes, observations, adjusted):
    n = len(MONTHS)
    use = ~np.isin(codes, ["18053", "36081"])
    data = observations[use, -n:]
    actual = data["rate"]
    sd = data["sd"]
    scores = {name: (data[name + "_logp"], abs(data[name] - actual))
              for name in MODELS}
    for j, name in enumerate(("local", "shuffled", "national")):
        result = adjusted[use, j, -n:]
        prediction = data["kalman"] + sd * result[:, :, 0]
        scores[name] = (result[:, :, 1] - np.log(sd), abs(prediction - actual))
    print("Scored counties", use.sum(), "months", n)
    for start in (0, 3):
        print(MONTHS[start], "through", MONTHS[-1], "mean_log_density MAE")
        for name, metrics in scores.items():
            print(name, *(f"{x[:, start:].mean():.7f}" for x in metrics))
        for name in ("path", "shuffled", "national"):
            delta = (scores["local"][0] - scores[name][0])[:, start:].mean(axis=0)
            print("local minus", name, f"{delta.mean():.7f}", "months ahead", sum(delta > 0))
    print("Month local_minus_national_log_density")
    for month, delta in zip(MONTHS, (scores["local"][0] - scores["national"][0]).mean(axis=0)):
        print(month, f"{delta:.7f}")


if __name__ == "__main__":
    months, series = read_series(DATA)
    if months[-1] != "2024-04":
        raise ValueError("Use the original panel ending in April 2024")
    with BLS.open("rb") as stream:
        print("BLS SHA256", file_digest(stream, "sha256").hexdigest())
    with BLS.open() as stream:
        extra = extension(stream, series)
    print("Excluded", sorted(series.keys() - extra.keys()))
    codes = np.array(list(extra))
    combined = {c: np.r_[series[c], extra[c]] for c in codes}
    months += MONTHS
    nearest, _, _ = neighborhoods(["geoId/" + c for c in codes], DATA.parents[1] / "county.geojson")
    with ProcessPoolExecutor(max_workers=4) as pool:
        observations = build_panel(months, combined, pool)
        priors = hazards(observations["path_break"], nearest[:, :6])
        result = pool.map(run_county, repeat(months), combined.values(), observations["z"], priors, chunksize=8)
        report(codes, observations, np.array(list(result)))
