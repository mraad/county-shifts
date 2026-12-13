import unittest
from unittest.mock import patch

import numpy as np

from diagnostics import fdr, gi_star, local_moran, trend
from geography import neighborhoods
from kriging import compare
from validation import paired_interval


class SpatialTests(unittest.TestCase):
    def test_neighbors_release_full_sort_array(self):
        lon = np.arange(10) / 100
        with patch("geography.centroids", return_value=(lon, np.zeros_like(lon))):
            nearest, _, _ = neighborhoods(range(10), None)
        self.assertTrue(nearest.flags.owndata)
        np.testing.assert_array_equal(nearest[0], np.arange(1, 9))

    def test_constant_and_order(self):
        near = np.array([[1], [0], [3], [2]])
        values = np.ones((4, 2))
        np.testing.assert_array_equal(gi_star(values, near), 0)
        np.testing.assert_array_equal(trend(np.array([[1, 2, 3], [3, 2, 1], [1, 1, 1]])),
                                      [1, -1, 0])
        np.testing.assert_array_equal(fdr(np.array([0.001, 0.03, 0.5])), [True, True, False])

    def test_local_to_global(self):
        near = np.array([[1], [0], [3], [2]])
        values = np.array([-2., -2., 2., 2.])
        local, quadrant, p = local_moran(values, near, np.random.default_rng(5))
        self.assertAlmostEqual(local.sum() / 3, 1)
        np.testing.assert_array_equal(quadrant, ["LL", "LL", "HH", "HH"])
        np.testing.assert_allclose(p, 2/3, atol=0.04)
        self.assertTrue((gi_star(np.tile(values[:, None], 2), near) > 0).tolist()
                        == [False, False, True, True])

    def test_no_held_out_leakage(self):
        rng = np.random.default_rng(5)
        xyz = rng.normal(size=(16, 3))
        states = np.repeat(np.arange(4), 4)
        z = rng.normal(size=(16, 5))
        for block in (True, False):
            _, before, p = compare(z, xyz, states, block)
            self.assertTrue(np.all((0 <= p) & (p <= 1)))
            changed = z.copy()
            changed[:4 if block else 1] += 100
            _, after, _ = compare(changed, xyz, states, block)
            np.testing.assert_array_equal(before[0], after[0])

    def test_block_weights(self):
        np.testing.assert_allclose(paired_interval(np.full((3, 2), 0.25),
                                                   ["A", "A", "B"], [2019, 2020]), 0.25)
