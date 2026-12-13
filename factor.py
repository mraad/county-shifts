"""One-month-ahead regional factor estimated from six other counties."""
import numpy as np

from geography import neighborhoods, shuffled_neighbors
from panel import load_panel
from replay import DATA, read_series, warm_errors
from validation import paired_interval


def parameters(errors, regional):
    # Unit loading on the shared factor, independent residuals across counties.
    variance = np.mean(errors * regional)
    noise = np.mean(regional**2) - variance
    if variance <= 0 or noise <= 0:
        raise ValueError("Training moments do not support a shared factor")
    phi = np.mean(errors[:, 1:] * regional[:, :-1]) / variance
    if abs(phi) >= 1:
        raise ValueError("The regional factor is not stationary")
    return variance, noise, phi


def correction(regional, variance, noise, phi):
    prior = np.zeros(len(regional))
    uncertainty = variance
    predicted = np.empty_like(regional, dtype=float)
    for t, observation in enumerate(regional.T):
        predicted[:, t] = prior
        gain = uncertainty / (uncertainty + noise)
        prior = phi * (prior + gain * (observation - prior))
        uncertainty = phi**2 * gain * noise + (1 - phi**2) * variance
    return predicted


if __name__ == "__main__":
    months, series = read_series(DATA)
    with load_panel() as panel:
        codes, sd, z = panel["codes"], panel["sd"], panel["z"]
        years = np.array([m[:4] for m in panel["month"][0]])
    use = ~np.isin(codes, ["18053", "36081"])
    states = np.array([code[:2] for code in codes[use]])
    nearest, _, _ = neighborhoods(["geoId/" + c for c in codes], DATA.parents[1] / "county.geojson")
    near = nearest[:, :6]
    shuffled = shuffled_neighbors(near)
    warm = np.array([warm_errors(months, series[c]) for c in codes])
    params = parameters(warm[use], warm[near].mean(axis=1)[use])
    print("variance noise persistence", np.round(params, 5))
    errors = {"kalman": abs(z * sd)[use]}
    for name, graph in [("local", near), ("shuffled", shuffled)]:
        observations = np.column_stack((warm, z))[graph].mean(axis=1)
        shift = correction(observations, *params)[:, warm.shape[1]:]
        errors[name] = abs((z - shift) * sd)[use]
    for label, mask in [("all", years != ""), ("no2020", years != "2020")]:
        for name, mae in errors.items():
            delta = (errors["local"] - mae)[:, mask]
            print(label, name, f"MAE {mae[:, mask].mean():.6f}")
            if name != "local":
                print("local minus", name, f"{delta.mean():.6f}", "95% interval",
                      paired_interval(delta, states, years[mask]).round(6))
