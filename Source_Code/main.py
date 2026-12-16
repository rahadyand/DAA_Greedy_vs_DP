"""Terminal interface for the DAA relief-package project."""

import argparse
import json
from pathlib import Path

from data_loader import DATA_DIR, load_bundle
from dynamic_programming import solve_dp
from greedy import solve_greedy
from metrics import Item, optimality_gap, utilization, verify_solution

SOLVERS = {"greedy": solve_greedy, "dp": solve_dp}


def display(items, capacity, method, names):
    choices = SOLVERS if method == "both" else (method,)
    results = {}
    print(f"Items: {len(items)} | Payload limit: {capacity} kg")
    for algorithm in choices:
        solution = SOLVERS[algorithm](items, capacity)
        verify_solution(items, capacity, solution)
        results[algorithm] = solution
        used = utilization(solution.total_weight_kg, capacity)
        used_label = "NA" if used is None else f"{used:.2f}%"
        print(f"\n{algorithm.upper()} | score={solution.total_priority_score} | "
              f"weight={solution.total_weight_kg} kg | remaining={solution.remaining_capacity_kg} kg | "
              f"utilization={used_label}")
        lookup = {item.package_id: item for item in items}
        print("Selected IDs:", json.dumps(solution.selected_ids))
        for key in solution.selected_ids:
            item = lookup[key]
            print(f"  {key}  {names.get(key, '')}  {item.weight_kg} kg  score {item.priority_score}")
    if method == "both":
        gap = optimality_gap(results["greedy"].total_priority_score, results["dp"].total_priority_score)
        print("\nGreedy optimality gap:", "NA" if gap is None else f"{gap:.2f}%")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--algorithm", choices=("greedy", "dp", "both"), default="both")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--sample", action="store_true", help="run a three-package counterexample")
    selection.add_argument("--list", action="store_true", help="list the available instance IDs")
    selection.add_argument("--instance", help="run a named dataset scenario")
    args = parser.parse_args()
    try:
        if args.sample or not (args.instance or args.list):
            display((Item("A", 10, 60), Item("B", 20, 100), Item("C", 30, 120)), 50, args.algorithm, {})
            return
        cases = load_bundle(args.data_dir)
        if args.list:
            for case in cases.values():
                print(f"{case.instance_id} | {len(case.items)} packages | {case.capacity_kg} kg")
            return
        if args.instance not in cases:
            parser.error(f"unknown instance {args.instance!r}. Use --list.")
        case = cases[args.instance]
        print(f"Simulated scenario {case.instance_id} | scoring weights {case.weights}")
        display(case.items, case.capacity_kg, args.algorithm, {p.package_id: p.name for p in case.packages})
    except (ValueError, OSError, MemoryError) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
