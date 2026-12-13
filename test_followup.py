import unittest
from unittest.mock import patch

import numpy as np

from confirmation import thresholds
from geography import shuffled_neighbors
from holdout import MONTHS, extension
from model import Detector
from waves import simulate, trace


class FollowupTests(unittest.TestCase):
    def test_control_preserves_original_permutation(self):
        graph = np.array([[1, 2], [2, 3], [3, 0], [0, 1]])
        order = np.random.default_rng(137).permutation(len(graph))
        shuffled = shuffled_neighbors(graph)
        np.testing.assert_array_equal(shuffled[order], order[graph])

    def test_extension_requires_complete_monthly_rates(self):
        rows = [f"LAUCN010010000000003 {m[:4]} M{m[5:]} 4.2" for m in MONTHS]
        rows += ["LAUCN010010000000004 2024 M05 1234", "LAUCN010010000000003 2024 M13 8"]
        self.assertEqual(extension(rows, ["01001", "09001"]), {"01001": [4.2] * 17})
        self.assertFalse(extension(rows[1:], ["01001"]))
        with self.assertRaises(ValueError):
            extension(rows + rows[:1], ["01001"])

    def test_shared_wave_traces(self):
        with patch("waves.trace", wraps=trace) as calls:
            simulate(87, 1)
            self.assertEqual(calls.call_count, 25)

    def test_confirmation_uses_previous_error(self):
        detector = Detector()
        detector.update(0)
        scores = trace(detector, [2., 0.], [1., 1.], confirm=True)
        fixed = trace(detector, [2., 0.])
        self.assertEqual(scores[0], fixed[0])
        self.assertGreater(scores[1], fixed[1])
        np.testing.assert_array_equal(trace(detector, [2.], [0.], confirm=True),
                                      trace(detector, [2.], [0.]))

    def test_threshold_uses_window_maxima(self):
        stopped = np.arange(120).reshape(10, 6, 2)
        limits = thresholds(stopped)
        np.testing.assert_array_equal((stopped > limits).any(axis=1).sum(axis=0), [1, 1])
