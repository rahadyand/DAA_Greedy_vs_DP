"""Independent exhaustive enumeration for small 0/1 Knapsack fixtures."""

from metrics import Solution, validate_items


def solve_exhaustive(items, capacity_kg):
    validate_items(items, capacity_kg)
    if len(items) > 20:
        raise ValueError("exhaustive oracle supports at most 20 items")
    best = Solution((), 0, 0, capacity_kg)
    for mask in range(1, 1 << len(items)):
        subset = tuple(item for i, item in enumerate(items) if mask & (1 << i))
        weight = sum(item.weight_kg for item in subset)
        if weight <= capacity_kg:
            score = sum(item.priority_score for item in subset)
            if score > best.total_priority_score:
                best = Solution(tuple(item.package_id for item in subset), weight, score,
                                capacity_kg - weight)
    return best
