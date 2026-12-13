"""Online local-level filter and exact Gaussian change-point recursion."""
from dataclasses import dataclass
from math import erfc, isfinite, log, pi, sqrt

import numpy as np

DEFAULT_HAZARD = 1 / 36


@dataclass
class Kalman:
    level: float
    variance: float
    process: float
    measurement: float

    def __post_init__(self):
        if not all(map(isfinite, vars(self).values())) or min(
            self.variance, self.process
        ) < 0 or self.measurement <= 0:
            raise ValueError("Invalid initial level or noise variance")

    def update(self, rate, seasonal=0.0):
        """Return the pre-update forecast, standard deviation and innovation."""
        if not (isfinite(rate) and isfinite(seasonal)):
            raise ValueError("Expected finite observation and seasonal offset")
        prediction = self.level + seasonal
        prior = self.variance + self.process
        sd = sqrt(prior + self.measurement)
        gain = prior / (prior + self.measurement)
        self.level += gain * (rate - prediction)
        self.variance = gain * self.measurement
        return prediction, sd, (rate - prediction) / sd


def fit(history):
    """Estimate monthly offsets and local-level noise from complete calendar years."""
    y = np.asarray(history, dtype=float)
    if y.ndim != 1 or y.size < 24 or y.size % 12 or not np.isfinite(y).all():
        raise ValueError("Supply at least two complete years starting in January")
    offsets = y.reshape(-1, 12).mean(axis=0) - y.mean()
    adjusted = y - np.resize(offsets, y.size)
    delta = np.diff(adjusted)
    # Under the local-level model, lag-one difference covariance equals -R.
    total = max(delta.var(), 0.01)
    covariance = np.cov(delta[:-1], delta[1:], ddof=0)[0, 1]
    r = np.clip(-covariance, 0.1 * total, 0.49 * total)
    kf = Kalman(adjusted[0], r, total - 2 * r, r)
    for value in adjusted[1:]:
        kf.update(value)
    return kf, offsets


def path_parameters(rho):
    """Return mean loading and noise variance for unit marginal variance."""
    rho = np.asarray(rho, dtype=float)
    if not np.all(np.abs(rho) < 1):
        raise ValueError("Each correlation must be strictly between -1 and 1")
    return 1 - rho, 1 - rho**2


def log_density(error, variance):
    return -0.5 * (np.log(2 * pi * variance) + error**2 / variance)


def cdf(z):
    return 0.5 * erfc(-z / sqrt(2))


class Detector:
    """One row per possible segment start and one column per correlation."""

    def __init__(self, correlations=(-0.5, 0, 0.5), hazard=DEFAULT_HAZARD):
        self.rho = np.array(correlations, dtype=float, copy=True)
        if self.rho.ndim != 1 or not self.rho.size or not 0 < hazard < 1:
            raise ValueError("Supply correlations and a hazard between zero and one")
        self.loading, self.noise = path_parameters(self.rho)
        self.hazard = hazard
        self.previous = 0.0
        self.log_weights = np.empty((0, self.rho.size))
        self.mean = self.log_weights.copy()
        self.var = self.log_weights.copy()

    def _predictive_parameters(self):
        predicted = self.rho * self.previous + self.loading * self.mean
        variance = self.noise + self.loading**2 * self.var
        return predicted, variance

    def predictive_cdf(self, z):
        """Probability below z under the mixture before the update."""
        if not len(self.mean):
            return cdf(z / sqrt(2))
        predicted, variance = self._predictive_parameters()
        sd = np.sqrt(variance)
        tails = np.fromiter(map(cdf, ((z - predicted) / sd).flat), float)
        return self.hazard * cdf(z / sqrt(2)) + (1 - self.hazard) * (
            np.exp(self.log_weights.ravel()) @ tails
        )

    def update(self, z):
        """Return prior predictive mean, log density and recent-break posterior."""
        if not isfinite(z):
            raise ValueError("Expected a finite innovation")
        h = self.hazard if len(self.mean) else 1.0
        predicted, variance = self._predictive_parameters()
        forecast = (1 - h) * np.sum(np.exp(self.log_weights) * predicted)
        error = z - predicted
        growth = self.log_weights + log(1 - self.hazard) + log_density(error, variance)
        # At a break draw a fresh mean from N(0,1) and a uniform correlation.
        reset = log(h / self.rho.size) + log_density(z, 2.0)
        joint = np.vstack((np.full(self.rho.size, reset), growth))
        score = np.logaddexp.reduce(joint.ravel())
        self.log_weights = joint - score
        gain = self.var * self.loading / variance
        self.mean = np.vstack((np.full(self.rho.size, z / 2), self.mean + gain * error))
        self.var = np.vstack((np.full(self.rho.size, 0.5), self.var * self.noise / variance))
        self.previous = z
        # The oldest row is the initial segment, never evidence of a break.
        recent = np.exp(self.log_weights[:-1][:3]).sum()
        return float(forecast), float(score), min(float(recent), 1.0)
