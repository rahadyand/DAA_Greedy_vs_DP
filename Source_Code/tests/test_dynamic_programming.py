from random import Random
import unittest

from brute_force import solve_exhaustive
from dynamic_programming import DPTableLimitError, MAX_SCORE, solve_dp
from greedy import solve_greedy
from metrics import Item, verify_solution

RANDOM_SEED = 2026112203


class DynamicProgrammingTests(unittest.TestCase):
    def test_100_seeded_instances_against_exhaustive_oracle(self):
        rng = Random(RANDOM_SEED)
        for i in range(100):
            n = i % 13
            scores = [rng.randrange(0, 24) for _ in range(n)]
            weights = [rng.randrange(1, 14) for _ in range(n)]
            if i % 5 == 0:
                scores = [weight * (i % 3) for weight in weights]
            items = tuple(Item(f"P{index:03}", weight, score)
                          for index, (weight, score) in enumerate(zip(weights, scores)))
            capacity = rng.randrange(sum(weights) + 6)
            with self.subTest(index=i, n=n, capacity=capacity):
                dp, greedy = solve_dp(items, capacity), solve_greedy(items, capacity)
                for result in (dp, greedy):
                    verify_solution(items, capacity, result)
                oracle = solve_exhaustive(items, capacity)
                self.assertEqual(dp.total_priority_score, oracle.total_priority_score)
                self.assertGreaterEqual(dp.total_priority_score, greedy.total_priority_score)

    def test_objective_is_nondecreasing_with_capacity(self):
        items = (Item("A", 2, 9), Item("B", 4, 12), Item("C", 3, 10))
        values = [solve_dp(items, w).total_priority_score for w in range(11)]
        self.assertEqual(values, sorted(values))

    def test_table_size_guard(self):
        items = tuple(Item(f"P{i:03}", 1, 1) for i in range(100))
        with self.assertRaisesRegex(DPTableLimitError, "100001.*raw bytes"):
            solve_dp(items, 100000)

    def test_representation_guard_and_uint_boundary(self):
        with self.assertRaisesRegex(DPTableLimitError, "32-bit"):
            solve_dp((Item("A", 1, MAX_SCORE), Item("B", 2, 1)), 1)
        self.assertEqual(solve_dp((Item("A", 1, MAX_SCORE),), 1).total_priority_score, MAX_SCORE)
