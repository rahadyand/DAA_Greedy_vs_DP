import csv
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from data_loader import DATA_DIR, PRIMARY_VALUES, SIZES, WEIGHTS, load_bundle
from dynamic_programming import solve_dp
from greedy import solve_greedy
from metrics import Item, Solution, input_digest, verify_solution


class ValidationTests(unittest.TestCase):
    def test_primary_files_and_identical_canonical_solver_input(self):
        cases = load_bundle(DATA_DIR, primary=True)
        self.assertEqual(len(cases), 48)
        self.assertEqual(len({case.dataset_id for case in cases.values()}), 4)
        self.assertEqual(sum(SIZES), 190)
        for key, case in cases.items():
            with self.subTest(instance=key):
                total, *levels = PRIMARY_VALUES[len(case.items)]
                self.assertEqual(sum(item.weight_kg for item in case.items), total)
                self.assertEqual(case.capacity_kg, dict(zip(("P25", "P50", "P75", "FIX80"), (*levels, 80)))[case.capacity_rule])
                self.assertEqual(case.weights, WEIGHTS[case.scenario_id])
                self.assertEqual(tuple(item.package_id for item in case.items), tuple(p.package_id for p in case.packages))
                expected = tuple((p.package_id, p.weight, sum(a*b for a, b in zip(p.criteria, case.weights)))
                                 for p in case.packages)
                self.assertEqual(tuple((item.package_id,item.weight_kg,item.priority_score) for item in case.items), expected)
                self.assertEqual(len(input_digest(case.items, case.capacity_kg)), 64)

    def test_core_invalid_weights_scores_ids_and_capacity(self):
        invalid = [
            ((Item("A", 0, 1),), 1, "weight_kg"), ((Item("A", -1, 1),), 1, "weight_kg"),
            ((Item("A", 2.5, 1),), 1, "weight_kg"), ((Item("A", True, 1),), 1, "weight_kg"),
            ((Item("A", 1, -1),), 1, "priority_score"), ((Item("A", 1, True),), 1, "priority_score"),
            ((Item("A", 1, 1.5),), 1, "priority_score"), ((Item("", 1, 1),), 1, "package_id"),
            ((Item("A", 1, 1), Item("A", 1, 1)), 1, "unique ascending"),
            ((Item("B", 1, 1), Item("A", 1, 1)), 1, "unique ascending"),
            ((), -1, "capacity_kg"), ((), False, "capacity_kg"), ((), 2.5, "capacity_kg"),
        ]
        for method in (solve_greedy, solve_dp):
            for items, capacity, message in invalid:
                with self.subTest(method=method.__name__, items=items, capacity=capacity):
                    with self.assertRaisesRegex(ValueError, message):
                        method(items, capacity)

    def test_independent_verifier_rejects_invalid_selections(self):
        items = (Item("A", 2, 1),)
        for result, message in (
            (Solution(("X",), 1, 1, 0), "unknown"),
            (Solution(("A", "A"), 4, 2, 0), "unique"),
            (Solution(("A",), 2, 1, -1), "exceeds"),
            (Solution((), 0, 1, 1), "totals"),
        ):
            with self.subTest(result=result):
                with self.assertRaisesRegex(ValueError, message):
                    verify_solution(items, 1, result)

    def test_csv_rejects_header_domain_count_links_and_score_errors(self):
        scenarios = "experimental_scenarios.csv"
        items = "dataset_10.csv"
        for filename, field, bad, required in (
            (items, "header", "", "header"), (items, "weight_kg", "3.5", "weight_kg"),
            (items, "urgency_score", "0", "urgency_score"),
            (items, "priority_score", "100", "priority_score"),
            (items, "drop_row", "", "count"), (scenarios, "drop_row", "", "scenario count"),
            (scenarios, "dataset_id", "missing", "dataset_id"),
            (scenarios, "instance_id", "other", "instance_id"),
            (scenarios, "scenario_id", "S9", "scenario_id"),
            (scenarios, "capacity_kg", "9999", "capacity_kg"),
            (scenarios, "capacity_kg", "-1", "capacity_kg"),
            (scenarios, "scores_changed_vs_s1", "1", "scores_changed_vs_s1"),
        ):
            with self.subTest(file=filename, field=field, value=bad), TemporaryDirectory() as folder:
                path = Path(folder)
                for source in DATA_DIR.glob("*.csv"):
                    shutil.copyfile(source, path / source.name)
                target = path / filename
                with target.open(encoding="utf-8", newline="") as stream:
                    data = list(csv.reader(stream))
                if field == "header":
                    data[0][0] = "unexpected"
                elif field == "drop_row":
                    data.pop()
                else:
                    data[1][data[0].index(field)] = bad
                with target.open("w", encoding="utf-8", newline="") as stream:
                    csv.writer(stream).writerows(data)
                with self.assertRaisesRegex(ValueError, required):
                    load_bundle(path, primary=True)
