import math
import unittest

from mmtir_two_state import MMTIR_TwoState


class TestMMTIRTwoState(unittest.TestCase):
    def setUp(self):
        self.model = MMTIR_TwoState()

    def test_rates_positive(self):
        q_lh, q_hl = self.model.rates(P=0.2, I=0.1)
        self.assertGreater(q_lh, 0.0)
        self.assertGreater(q_hl, 0.0)

    def test_transition_rows_sum_to_one(self):
        tm = self.model.trans_matrix(P=0.2, I=0.1, dt=1.5)
        self.assertAlmostEqual(sum(tm[0]), 1.0, places=12)
        self.assertAlmostEqual(sum(tm[1]), 1.0, places=12)

    def test_stationary_distribution_valid(self):
        pi_l, pi_h = self.model.stationary(P=-0.1, I=0.0)
        self.assertGreaterEqual(pi_l, 0.0)
        self.assertGreaterEqual(pi_h, 0.0)
        self.assertAlmostEqual(pi_l + pi_h, 1.0, places=12)

    def test_simulation_reproducible_with_seed(self):
        p = [0.1 * math.sin(i / 5) for i in range(20)]
        i = [0.05 for _ in range(20)]
        a = self.model.simulate(p, i, seed=123)
        b = self.model.simulate(p, i, seed=123)
        self.assertEqual(a, b)

    def test_simulation_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            self.model.simulate([0.1, 0.2], [0.1], seed=1)


if __name__ == "__main__":
    unittest.main()
