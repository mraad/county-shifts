import unittest
from math import exp, log, pi, sqrt

import numpy as np

from model import Detector, Kalman, fit, path_parameters
from replay import replay
from experiment import simulate


class ModelTests(unittest.TestCase):
    def test_detector_owns_correlations(self):
        correlations = np.array([0.5])
        detector = Detector(correlations)
        correlations[0] = 0.8
        np.testing.assert_array_equal(detector.rho, [0.5])
        np.testing.assert_allclose(detector.rho**2 + detector.noise, 1)

    def test_kalman_predicts_before_update(self):
        k = Kalman(3, 1, 1, 2)
        self.assertEqual(k.update(6, 1), (4, 2, 1))
        self.assertEqual((k.level, k.variance), (4, 1))

    def test_variance_and_order(self):
        rho = np.array([-0.9, 0, 0.9])
        loading, noise = path_parameters(rho)
        np.testing.assert_allclose((1 - loading)**2 + noise, 1)
        d = Detector()
        for z in [2, -2] * 10:
            d.update(z)
        self.assertGreater(np.exp(d.log_weights[:, 0]).sum(), 0.95)

    def test_two_sample_bayes_rule(self):
        d = Detector((0,), hazard=0.2)
        self.assertEqual(d.update(2)[2], 0)
        forecast, score, probability = d.update(-1)
        reset = 0.2 * exp(-1 / 4) / sqrt(4 * pi)
        growth = 0.8 * exp(-4 / 3) / sqrt(3 * pi)
        self.assertAlmostEqual(forecast, 0.8)
        self.assertAlmostEqual(score, log(reset + growth))
        self.assertAlmostEqual(probability, reset / (reset + growth))

    def test_large_shock_and_recovery(self):
        d = Detector()
        for z in [0] * 50 + [40] + [0] * 20:
            _, score, p = d.update(z)
            self.assertTrue(np.isfinite(score))
            self.assertAlmostEqual(np.exp(d.log_weights).sum(), 1)
            if z == 40:
                self.assertGreater(p, 0.99)
        self.assertLess(p, 0.1)

    def test_no_lookahead(self):
        months = [f"{1990+i//12}-{1+i%12:02}" for i in range(240)]
        values = np.full(240, 4.0)
        before = list(replay(months, values))
        values[-1] = 20
        after = list(replay(months, values))
        self.assertEqual(before[:-1], after[:-1])
        for name in ("kalman", "independent", "path"):
            self.assertEqual(before[-1][name], after[-1][name])

    def test_predictive_cdf(self):
        d = Detector()
        self.assertEqual(d.predictive_cdf(0), 0.5)
        d.update(0)
        self.assertAlmostEqual(d.predictive_cdf(0), 0.5)
        self.assertAlmostEqual(d.predictive_cdf(1) + d.predictive_cdf(-1), 1)

    def test_paired_experiment(self):
        scores = simulate(Kalman(8, 0, 0.1, 0.2), np.zeros(12), 5, 3)
        np.testing.assert_array_equal(scores[:, 1, 0], scores[:, 2, 0])
        self.assertTrue(np.all((scores >= 0) & (scores <= 1)))

    def test_invalid_inputs(self):
        for bad in [1, -1, np.nan]:
            with self.assertRaises(ValueError):
                Detector((bad,))
        with self.assertRaises(ValueError):
            fit([0] * 23)
        with self.assertRaises(ValueError):
            Detector().update(np.nan)


if __name__ == "__main__":
    unittest.main()
