"""Replay county forecasts using only rates available through the origin month."""
import numpy as np

from geography import neighborhoods
from replay import DATA, SCORE_START, read_series

dates, series = read_series(DATA)
ids = ["geoId/" + code for code in series]
rates = np.array(list(series.values()))
nearest, _, _ = neighborhoods(ids, DATA.parents[1] / "county.geojson")


def lag(values, k=6):
    return values[nearest[:, :k]].mean(axis=1)


example = slice(dates.index("2020-03"), dates.index("2020-06") + 1)
for key in ["geoId/18053", "geoId/36081"]:
    i = ids.index(key)
    print(key, [ids[j] for j in nearest[i, :6]], "neighbor means Mar-Jun 2020",
          lag(rates[:, example])[i].round(2))

# Model annual differences to remove repeating calendar effects.
d = rates[:, 12:] - rates[:, :-12]
current = d[:, 2:-1]
target = d[:, 3:]
months = np.array(dates[-target.shape[1]:])
train = months < SCORE_START
test = ~train
states = np.array([code[:2] for code in series])
state = np.empty_like(current)
for code in set(states):
    mask = states == code
    state[mask] = current[mask].mean(axis=0)

features = [np.ones_like(current), current, d[:, 1:-2], d[:, :-3]]
for use_state, k in [(False, 0), (False, 4), (False, 6), (False, 8), (True, 0), (True, 6)]:
    inputs = features.copy()
    if use_state:
        inputs.append(state)
    if k:
        inputs.append(lag(current, k))
    x = np.stack(inputs, axis=-1)
    beta, _, rank, _ = np.linalg.lstsq(
        x[:, train].reshape(-1, len(inputs)), target[:, train].ravel(), rcond=None)
    assert rank == len(inputs)
    errors = target - x @ beta
    z = errors[:, test] - errors[:, test].mean(axis=0)
    moran = (z * lag(z)).sum(axis=0) / (z*z).sum(axis=0)
    print("state", use_state, "k", k, "median monthly Moran I", round(float(np.median(moran)), 3))
    for label, subset in [("all", test), ("2015-19", test & (months < "2020"))]:
        e = errors[:, subset]
        print(label, "MAE, RMSE", np.round([np.abs(e).mean(), np.sqrt((e*e).mean())], 5))
