"""Known event times for testing whether regional alerts help or mislead."""
from copy import deepcopy

import numpy as np

from model import DEFAULT_HAZARD, Detector
from regional import change_prior

CASES = ("quiet", "isolated", "simultaneous", "wave", "stopped")


def trace(detector, values, signals=None, confirm=False):
    detector = deepcopy(detector)
    scores = []
    for i, value in enumerate(values):
        if signals is not None:
            prior = change_prior(signals[i])
            if confirm and abs(detector.previous) < 1:
                prior = min(prior, DEFAULT_HAZARD)
            detector.hazard = prior
        scores.append(detector.update(value)[2])
    return np.array(scores)


def simulate(seed, count, cases=CASES, *, confirm=False):
    rng = np.random.default_rng(seed)
    scores = np.empty((count, len(cases), 9, 3 if confirm else 2))
    for trial in range(count):
        errors = rng.normal(size=(7, 45))
        histories = [Detector() for _ in errors]
        last = []
        for detector, noise in zip(histories, errors):
            for z in noise[:36]:
                recent = detector.update(z)[2]
            last.append(recent)
        fixed = {}
        signals = {}
        for j, case in enumerate(cases):
            shifted = case in ("isolated", "simultaneous", "wave")
            target = errors[0, 36:].copy()
            if shifted:
                target[3:] += 1.5
            if shifted not in fixed:
                fixed[shifted] = trace(histories[0], target)

            # A stopped wave and an arriving wave share the same neighbor history.
            pattern = {"isolated": "quiet", "stopped": "wave"}.get(case, case)
            if pattern not in signals:
                values = errors[1:, 36:-1].copy()
                if pattern == "simultaneous":
                    values[:, 3:] += 1.5
                if pattern == "wave":
                    for i, row in enumerate(values):
                        start = i // 2
                        row[start:start+6] += 1.5
                neighbors = [trace(d, v) for d, v in zip(histories[1:], values)]
                signals[pattern] = np.r_[np.mean(last[1:]), np.mean(neighbors, axis=0)]
            scores[trial, j, :, 0] = fixed[shifted]
            scores[trial, j, :, 1] = trace(histories[0], target, signals[pattern])
            if confirm:
                scores[trial, j, :, 2] = trace(histories[0], target, signals[pattern], confirm=True)
    return scores


if __name__ == "__main__":
    calibration = simulate(137, 250, ("quiet",))
    threshold = np.quantile(calibration[:, 0, 3:], 0.95, axis=(0, 1))
    alarms = simulate(138, 1000) > threshold
    print("Thresholds", threshold.round(4))
    print("case detector pre_event_any six_month_any monthly_rate delay_if_detected")
    for j, case in enumerate(CASES):
        for i, name in enumerate(("fixed", "local")):
            pre = alarms[:, j, :3, i].any(axis=1)
            window = alarms[:, j, 3:, i]
            hit = window.any(axis=1)
            delay = np.argmax(window[hit], axis=1).mean() if case not in ("quiet", "stopped") else None
            print(case, name, f"{pre.mean():.3f} {hit.mean():.3f} {window.mean():.4f}",
                  "-" if delay is None else f"{delay:.3f}")
