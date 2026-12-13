"""Compare alerts for paired simulated spikes and steps at a fixed alarm budget."""
from copy import deepcopy

import numpy as np

from model import Detector, Kalman, fit
from replay import DATA, WARM_START, read_series


def simulate(template, offsets, seed, count):
    rng = np.random.default_rng(seed)
    q, r = template.process, template.measurement
    scores = np.empty((count, 3, 6, 2))
    for trial in range(count):
        level = 8 + rng.normal(0, np.sqrt(q), 66).cumsum()
        y = level + np.resize(offsets, 66) + rng.normal(0, np.sqrt(r), 66)
        kf = Kalman(8, 0, q, r)
        detectors = [Detector((0,)), Detector()]
        for t in range(60):
            _, sd, z = kf.update(y[t], offsets[t % 12])
            for detector in detectors:
                detector.update(z)
        for case, duration in enumerate((0, 1, 6)):
            local, pair = deepcopy((kf, detectors))
            for j in range(6):
                rate = y[60+j] + (3 * sd if j < duration else 0)
                z = local.update(rate, offsets[j])[2]
                scores[trial, case, j] = [d.update(z)[2] for d in pair]
    return scores


if __name__ == "__main__":
    months, series = read_series(DATA, ["18053"])
    template, offsets = fit(series["18053"][:months.index(WARM_START)])
    calibration = simulate(template, offsets, 123, 200)
    threshold = np.quantile(calibration[:, 0], 0.95, axis=(0, 1))
    alarms = simulate(template, offsets, 456, 500) > threshold
    print("model threshold false_alarm spike_month_plus_3 step_detected mean_delay_if_detected")
    for i, name in enumerate(("independent", "path")):
        step = alarms[:, 2, :, i]
        hit = step.any(axis=1)
        delay = np.argmax(step[hit], axis=1)
        print(name, *[round(float(v), 4) for v in (
            threshold[i], alarms[:, 0, :, i].mean(), alarms[:, 1, 3, i].mean(),
            hit.mean(), delay.mean())])
