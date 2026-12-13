"""Compare alerts with a common six-month false-alarm budget on stopped waves."""
import numpy as np

from waves import CASES, simulate


def thresholds(stopped):
    return np.quantile(stopped.max(axis=1), 0.9, axis=0)


def report(scores, limits):
    print("thresholds", limits.round(5))
    print("scenario detector six_month_alert miss mean_delay_if_hit")
    for case, series in zip(CASES, scores.transpose(1, 0, 2, 3)):
        for name, alerts in zip(("fixed", "local", "confirmed"), (series > limits).transpose(2, 0, 1)):
            hit = alerts.any(axis=1)
            event = case not in ("quiet", "stopped")
            miss = f"{1-hit.mean():.4f}" if event else "-"
            delay = f"{alerts[hit].argmax(axis=1).mean():.3f}" if event and hit.any() else "-"
            print(case, name, f"{hit.mean():.4f}", miss, delay)


if __name__ == "__main__":
    calibration = simulate(271, 1000, ("stopped",), confirm=True)[:, 0, 3:]
    scores = simulate(272, 2000, confirm=True)[:, :, 3:]
    print("Independent calibration")
    report(scores, thresholds(calibration))
    print("Matched evaluation false alerts (descriptive only)")
    report(scores, thresholds(scores[:, CASES.index("stopped")]))
