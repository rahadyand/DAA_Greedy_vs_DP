"""Shared immutable inputs, solution verification, and benchmark metrics."""

from dataclasses import dataclass
from hashlib import sha256
import json
from statistics import median, quantiles


@dataclass(frozen=True, slots=True)
class Item:
    package_id: str
    weight_kg: int
    priority_score: int


@dataclass(frozen=True, slots=True)
class Solution:
    selected_ids: tuple[str, ...]
    total_weight_kg: int
    total_priority_score: int
    remaining_capacity_kg: int


def validate_items(items, capacity_kg):
    """Check the core API, including canonical ascending package ID order."""
    if type(capacity_kg) is not int or capacity_kg < 0:
        raise ValueError("capacity_kg must be a nonnegative integer")
    previous = None
    for i, item in enumerate(items):
        if not isinstance(item, Item):
            raise ValueError(f"items[{i}] must be an Item")
        key = item.package_id
        if not isinstance(key, str) or not key.strip() or key != key.strip():
            raise ValueError(f"items[{i}].package_id must be nonempty and trimmed")
        if previous is not None and key <= previous:
            raise ValueError(f"package_id {key!r} violates unique ascending ID order")
        previous = key
        if type(item.weight_kg) is not int or item.weight_kg <= 0:
            raise ValueError(f"{key}: weight_kg must be a positive integer")
        if type(item.priority_score) is not int or item.priority_score < 0:
            raise ValueError(f"{key}: priority_score must be a nonnegative integer")


def verify_solution(items, capacity_kg, solution):
    """Recompute totals from the original items, independently of either solver."""
    ids = solution.selected_ids
    if ids != tuple(sorted(set(ids))):
        raise ValueError("selected package IDs must be unique and sorted")
    lookup = {item.package_id: item for item in items}
    if any(key not in lookup for key in ids):
        raise ValueError("solution contains an unknown package ID")
    weight = sum(lookup[key].weight_kg for key in ids)
    score = sum(lookup[key].priority_score for key in ids)
    if weight > capacity_kg:
        raise ValueError("selection exceeds capacity")
    if (weight, score, capacity_kg - weight) != (
        solution.total_weight_kg, solution.total_priority_score, solution.remaining_capacity_kg
    ):
        raise ValueError("reported totals or remaining capacity differ from selection")


def utilization(weight_kg, capacity_kg):
    return 100 * weight_kg / capacity_kg if capacity_kg else None


def optimality_gap(greedy_score, optimum):
    if greedy_score > optimum:
        raise ValueError("Greedy exceeds DP on the same input")
    return 100 * (optimum - greedy_score) / optimum if optimum else None


def timing_summary(times):
    middle = median(times)
    if len(times) == 1:
        return middle, 0, middle, middle
    q1, _, q3 = quantiles(times, n=4, method="inclusive")
    return middle, q3 - q1, q1, q3


def input_digest(items, capacity_kg):
    fields = [(item.package_id, item.weight_kg, item.priority_score) for item in items]
    canonical = json.dumps([capacity_kg, fields], ensure_ascii=True, separators=(",", ":"))
    return sha256(canonical.encode("ascii")).hexdigest()
