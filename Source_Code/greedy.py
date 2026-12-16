"""Decreasing priority-to-weight ratio heuristic for 0/1 Knapsack."""

from functools import cmp_to_key

from metrics import Solution, validate_items


def compare_ratio(a, b):
    left = a.priority_score * b.weight_kg
    right = b.priority_score * a.weight_kg
    if left != right:
        return -1 if left > right else 1
    return (a.package_id > b.package_id) - (a.package_id < b.package_id)


def solve_greedy(items, capacity_kg, *, validated=False):
    """Return a feasible solution. Items must be in ascending ID order."""
    if not validated:
        validate_items(items, capacity_kg)
    remaining = capacity_kg
    selected = set()
    for item in sorted(items, key=cmp_to_key(compare_ratio)):
        if item.weight_kg <= remaining:
            selected.add(item.package_id)
            remaining -= item.weight_kg
    chosen = tuple(item for item in items if item.package_id in selected)
    return Solution(tuple(item.package_id for item in chosen), capacity_kg - remaining,
                    sum(item.priority_score for item in chosen), remaining)
