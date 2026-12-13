"""Local Moran inference and descriptive hot spot trends for Kalman innovations."""
import csv

import numpy as np

from geography import neighborhoods
from panel import load_panel
from replay import DATA


def fdr(p, alpha=0.05):
    ranked = np.sort(p)
    passed = ranked <= alpha * np.arange(1, len(p) + 1) / len(p)
    return p <= ranked[passed][-1] if passed.any() else np.zeros_like(p, dtype=bool)


def local_moran(values, neighbors, rng, draws=9999):
    centered = values - values.mean()
    n, k = neighbors.shape
    lag = centered[neighbors].mean(axis=1)
    if not centered.any():
        return np.zeros(n), np.full(n, "--"), np.ones(n)
    statistic = centered * lag / centered.var(ddof=1)
    quadrant = np.char.add(np.where(centered > 0, "H", "L"), np.where(lag > 0, "H", "L"))
    quadrant[(centered == 0) | (lag == 0)] = "--"

    # Reuse random neighborhoods. Exclude draws containing the focal county.
    sample = rng.integers(n, size=(draws, k))
    sample = sample[np.all(np.diff(np.sort(sample, axis=1)) != 0, axis=1)]
    random_lag = centered[sample].mean(axis=1)
    sorted_lag = np.sort(random_lag)
    left = np.searchsorted(sorted_lag, lag, side="right")
    right = len(sample) - np.searchsorted(sorted_lag, lag, side="left")
    left -= np.bincount(sample[random_lag[:, None] <= lag[sample]], minlength=n)
    right -= np.bincount(sample[random_lag[:, None] >= lag[sample]], minlength=n)
    valid = len(sample) - np.bincount(sample.ravel(), minlength=n)
    p = np.minimum(1, 2 * (1 + np.minimum(left, right)) / (1 + valid))
    p[centered == 0] = 1
    return statistic, quadrant, p


def gi_star(values, neighbors):
    # Use the current and previous month as the reference population.
    n = values.size
    size = (neighbors.shape[1] + 1) * values.shape[1]
    totals = values.sum(axis=1)
    local = totals + totals[neighbors].sum(axis=1)
    scale = values.std() * np.sqrt(size * (n - size) / (n - 1))
    if scale == 0:
        return np.zeros(len(values))
    return (local - size * values.mean()) / scale


def trend(values):
    """Kendall tau-a over time. Ties contribute zero."""
    n = values.shape[1]
    pairs = sum(np.sign(values[:, j, None] - values[:, :j]).sum(axis=1) for j in range(1, n))
    return pairs / (n * (n - 1) / 2)


def main():
    with load_panel() as panel:
        codes, months, z = panel["codes"], panel["month"][0], panel["z"]
        alerts = panel["path_break"]
    nearest, lon, lat = neighborhoods(["geoId/" + c for c in codes], DATA.parents[1] / "county.geojson")
    neighbors = nearest[:, :6]
    rng = np.random.default_rng(137)
    gi = np.zeros_like(z)
    summary = []
    with open("output/diagnostics.csv", "w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["month", "code", "z", "path_break", "local_I", "quadrant",
                         "p", "fdr05", "gi_star", "tau36"])
        for t, month in enumerate(months):
            stat, quadrant, p = local_moran(z[:, t], neighbors, rng)
            passed = fdr(p)
            if t:
                gi[:, t] = gi_star(z[:, t-1:t+1], neighbors)
            tau = trend(gi[:, t-35:t+1]) if t >= 36 else [""] * len(codes)
            writer.writerows(zip([month] * len(codes), codes, z[:, t], alerts[:, t], stat,
                                 quadrant, p, passed, gi[:, t] if t else [""] * len(codes), tau))
            global_i = stat.sum() / (len(codes) - 1)
            summary.append(global_i)
            if month in ("2020-04", "2020-05", "2024-04"):
                print(month, "global I", round(float(global_i), 3),
                      {q: int(sum(passed & (quadrant == q))) for q in ("HH", "LL", "HL", "LH")})
                for code in ("18053", "36081"):
                    i = list(codes).index(code)
                    print(code, quadrant[i], "FDR", bool(passed[i]), "Gi*", round(float(gi[i, t]), 2),
                          "tau", round(float(tau[i]), 2))
    print("Median monthly global I", round(float(np.median(summary)), 3))
    plot(lon, lat, months, gi)


def plot(lon, lat, months, gi):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), layout="constrained")
    for ax, month in zip(axes, ["2020-04", "2020-05"]):
        values = gi[:, list(months).index(month)]
        dots = ax.scatter(np.degrees(lon), np.degrees(lat), c=values, s=6,
                          linewidths=0, cmap="RdBu_r", vmin=-4, vmax=4)
        ax.set_aspect(1.27)
        ax.set_title(month, loc="left")
        ax.axis("off")
    fig.colorbar(dots, ax=axes, shrink=0.78, extend="both", label="Gi* score")
    fig.savefig("docs/clusters.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
