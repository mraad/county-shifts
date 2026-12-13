import unittest
from unittest.mock import patch

import numpy as np

from factor import correction, parameters
from regional import change_prior, hazards, run_county
from replay import replay, warm_errors
from waves import simulate


class RegionalTests(unittest.TestCase):
    def test_warm_errors_match_replay(self):
        rates = np.random.default_rng(5).normal(5, 0.3, 312)
        months = [f"{1990+i//12}-{1+i%12:02}" for i in range(312)]
        expected = [row["z"] for row in replay(months, rates) if row["month"] < "2015-01"]
        self.assertEqual(len(expected), 96)
        np.testing.assert_array_equal(warm_errors(months, rates), expected)

    def test_warm_up_uses_header_dates(self):
        months = [f"{1991+i//12}-{1+i%12:02}" for i in range(300)]
        rates = np.random.default_rng(7).normal(5, 0.3, len(months))
        expected = [r["z"] for r in replay(months, rates) if r["month"] < "2015-01"]
        np.testing.assert_array_equal(warm_errors(months, rates), expected)

    def test_prior_odds_follow_default_hazard(self):
        with patch("regional.DEFAULT_HAZARD", 0.1):
            self.assertAlmostEqual(change_prior(1 - 0.9**3), 0.1)

    def test_preceding_month_only(self):
        graph = np.array([[1, 2], [2, 3], [0, 3], [0, 1]])
        p = np.zeros((4, 5))
        before = hazards(p, graph)
        p[1, 2] = 1
        after = hazards(p, graph)
        np.testing.assert_array_equal(before[:, :, :2], after[:, :, :2])
        np.testing.assert_array_equal(before[1], after[1])
        self.assertGreater(after[0, 0, 2], before[0, 0, 2])
        self.assertAlmostEqual(change_prior(1 - (35/36)**3), 1/36)

    def test_fixed_prior_reproduces_replay(self):
        rates = np.random.default_rng(5).normal(5, 0.3, 312)
        months = [f"{1990+i//12}-{1+i%12:02}" for i in range(312)]
        rows = list(replay(months, rates))[-12:]
        z = [row["z"] for row in rows]
        result = run_county(months, rates, z, np.full((1, 11), 1/36))[0]
        for row, (shift, logp, recent) in zip(rows[1:], result, strict=True):
            self.assertAlmostEqual(row["path"], row["kalman"] + shift * row["sd"])
            self.assertAlmostEqual(row["path_logp"], logp - np.log(row["sd"]))
            self.assertAlmostEqual(row["path_break"], recent)

    def test_wave_controls(self):
        scores = simulate(14, 4)
        np.testing.assert_array_equal(scores[:, 0, :, 0], scores[:, 4, :, 0])
        np.testing.assert_array_equal(scores[:, 1, :, 0], scores[:, 3, :, 0])
        np.testing.assert_array_equal(scores[:, 3, :3], scores[:, 4, :3])

    def test_factor_forecast_precedes_measurement(self):
        forecast = correction(np.array([[2., 0., 0.]]), 1., 1., 0.5)
        np.testing.assert_allclose(forecast[:, :2], [[0., 0.5]])
        with self.assertRaises(ValueError):
            parameters(np.zeros((2, 3)), np.zeros((2, 3)))
