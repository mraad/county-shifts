"""Experimental empirical Bayes simple kriging of same-month Kalman errors."""
import numpy as np

from geography import centroids, unit_sphere
from model import cdf
from panel import load_panel
from replay import DATA


def estimate(distances, observations, truth):
    """Condition on neighbors only. Use truth solely to score the mixture CDF."""
    k = len(observations)
    # Estimate the local second moment about the assumed zero mean.
    scale = np.maximum(np.mean(observations**2, axis=0), 1e-8)
    ranges = np.array([25., 100., 400.])[:, None, None]
    cov = 0.7 * np.exp(-distances / ranges) + 0.3 * np.eye(k + 1)
    block = cov[:, 1:, 1:]
    cross = cov[:, 1:, :1]
    weights = np.linalg.solve(block, cross)
    means = weights[:, :, 0] @ observations
    variances = (1 - (cross * weights).sum(axis=1)) * scale
    solutions = np.linalg.solve(block, observations[None, :, :])
    loglik = -0.5 * (np.linalg.slogdet(block)[1][:, None]
                     + (solutions * observations).sum(axis=1) / scale)
    posterior = np.exp(loglik - loglik.max(axis=0))
    posterior /= posterior.sum(axis=0)
    prediction = (posterior * means).sum(axis=0)
    residual = (truth - means) / np.sqrt(variances)
    probabilities = np.fromiter(map(cdf, residual.flat), float).reshape(means.shape)
    return prediction, (posterior * probabilities).sum(axis=0)


def compare(z, xyz, states, block):
    prediction = np.empty_like(z)
    probability = np.empty_like(z)
    baseline = np.empty_like(z)
    for i, point in enumerate(xyz):
        distance = np.linalg.norm(xyz - point, axis=1)
        if block:
            distance[states == states[i]] = np.inf
        distance[i] = np.inf
        near = distance.argsort()[:12]
        assert np.isfinite(distance[near]).all()
        points = xyz[np.r_[i, near]]
        km = 6371 * np.linalg.norm(points[:, None] - points[None, :], axis=2)
        prediction[i], probability[i] = estimate(km, z[near], z[i])
        baseline[i] = z[near[:6]].mean(axis=0)
    return baseline, prediction, probability


if __name__ == "__main__":
    with load_panel() as panel:
        codes, z = panel["codes"], panel["z"]
    lon, lat = centroids(["geoId/" + c for c in codes], DATA.parents[1] / "county.geojson")
    states = np.array([c[:2] for c in codes])
    xyz = unit_sphere(lon, lat)
    for block in (False, True):
        baseline, prediction, probability = compare(z, xyz, states, block)
        print("Withhold", "state" if block else "county")
        for label, values in [("zero", 0), ("six neighbors", baseline), ("kriging", prediction)]:
            errors = z - values
            print(label, "MAE", round(float(np.abs(errors).mean()), 4),
                  "RMSE", round(float(np.sqrt(np.mean(errors**2))), 4))
        covered = (probability >= 0.05) & (probability <= 0.95)
        print("Kriging 90% coverage", round(float(covered.mean()), 4))
