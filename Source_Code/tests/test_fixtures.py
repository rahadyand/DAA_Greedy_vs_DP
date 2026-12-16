import re
from pathlib import Path
import unittest

from brute_force import solve_exhaustive
from dynamic_programming import solve_dp
from greedy import solve_greedy
from metrics import Item, Solution, optimality_gap, verify_solution

PLAN = Path(__file__).resolve().parent.parent / "specification" / "test_plan.md"
ORIGINAL_IDS = ("T01", "T02", "T03", "T04", "T05", "T06", "T07a", "T07b", "T08", "T09a", "T09b")


def parse_outcome(cell, capacity):
    ids, weight, score = (entry.strip() for entry in cell.split("/"))
    return Solution(tuple(ids.split()) if ids != "\u2205" else (), int(weight), int(score), capacity - int(weight))


def original_fixtures():
    for line in PLAN.read_text(encoding="utf-8").splitlines():
        if not re.match(r"\| T0[1-9][ab]? ", line):
            continue
        label, block, limit, greedy, dp = [cell.strip() for cell in line.strip("|").split("|")]
        items = tuple(Item(key, int(weight), int(score))
                      for key, weight, score in re.findall(r"([A-Z])\((\d+),(\d+)\)", block))
        capacity = int(limit)
        yield label.split()[0], items, capacity, parse_outcome(greedy, capacity), parse_outcome(dp, capacity)


class FixtureTests(unittest.TestCase):
    def test_all_11_original_acceptance_fixtures(self):
        fixtures = list(original_fixtures())
        self.assertEqual(tuple(case[0] for case in fixtures), ORIGINAL_IDS)
        for name, items, capacity, expected_greedy, expected_dp in fixtures:
            with self.subTest(fixture=name):
                greedy, dp = solve_greedy(items, capacity), solve_dp(items, capacity)
                self.assertEqual(greedy, expected_greedy)
                self.assertEqual(dp, expected_dp)
                self.assertEqual(solve_exhaustive(items, capacity), expected_dp)
                for result in (greedy, dp):
                    verify_solution(items, capacity, result)

    def test_requested_three_package_counterexample(self):
        items = (Item("A", 10, 60), Item("B", 20, 100), Item("C", 30, 120))
        greedy, dp = solve_greedy(items, 50), solve_dp(items, 50)
        self.assertEqual(greedy, Solution(("A", "B"), 30, 160, 20))
        self.assertEqual(dp, Solution(("B", "C"), 50, 220, 0))
        self.assertEqual(solve_exhaustive(items, 50), dp)
        self.assertAlmostEqual(optimality_gap(160, 220), 27.2727272727)
