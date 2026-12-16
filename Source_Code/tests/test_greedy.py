import unittest

from greedy import solve_greedy
from metrics import Item, Solution, optimality_gap, timing_summary, utilization


class GreedyTests(unittest.TestCase):
    def test_cross_products_distinguish_ratios_that_round_equal(self):
        huge = 1 << 60
        items = (Item("A", huge, huge), Item("B", huge, huge + 1))
        self.assertEqual(float(items[0].priority_score / huge), float(items[1].priority_score / huge))
        self.assertEqual(solve_greedy(items, huge), Solution(("B",), huge, huge + 1, 0))

    def test_returns_in_input_id_order_even_if_rank_order_differs(self):
        items = (Item("P009", 3, 1), Item("P010", 1, 8))
        self.assertEqual(solve_greedy(items, 4).selected_ids, ("P009", "P010"))

    def test_metrics_undefined_zeros_and_reject_negative_gap(self):
        self.assertIsNone(utilization(0, 0))
        self.assertIsNone(optimality_gap(0, 0))
        self.assertEqual(utilization(0, 5), 0)
        with self.assertRaisesRegex(ValueError, "exceeds"):
            optimality_gap(2, 1)

    def test_inclusive_quartiles(self):
        self.assertEqual(timing_summary([10, 20, 30, 40]), (25, 15, 17.5, 32.5))
