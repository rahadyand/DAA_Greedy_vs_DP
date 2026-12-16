"""Exact 0/1 Knapsack with a two-dimensional, four-byte-per-cell table."""

from array import array
import sys

from metrics import Solution, validate_items

MAX_CELLS = 8_000_000
MAX_SCORE = (1 << 32) - 1
CELL_BYTES = array("I").itemsize


class DPTableLimitError(ValueError):
    """Raised if the instance exceeds the supported table representation."""


def table_shape(n, capacity_kg):
    return n + 1, capacity_kg + 1


def table_estimate(n, capacity_kg):
    rows, width = table_shape(n, capacity_kg)
    raw = rows * width * CELL_BYTES
    # Solver appends independent rows to a Python list. Measure that list's
    # allocation pattern using placeholder references only.
    slots = []
    for _ in range(rows):
        slots.append(None)
    return raw, raw + rows * sys.getsizeof(array("I")) + sys.getsizeof(slots)


def solve_dp(items, capacity_kg, *, validated=False):
    """Use row i-1 for both choices and reconstruct by taking strict improvements."""
    if not validated:
        validate_items(items, capacity_kg)
    rows, width = table_shape(len(items), capacity_kg)
    cells = rows * width
    if CELL_BYTES != 4:
        raise DPTableLimitError(f"array('I') must use 4 bytes, found {CELL_BYTES}")
    if cells > MAX_CELLS:
        raise DPTableLimitError(f"table {rows}x{width} needs {cells * CELL_BYTES} raw bytes "
                                f"and exceeds the {MAX_CELLS:,}-cell limit")
    if sum(item.priority_score for item in items) > MAX_SCORE:
        raise DPTableLimitError(f"sum of input scores exceeds unsigned 32-bit bound {MAX_SCORE}")

    table = [array("I", [0]) * width]
    for item in items:
        previous = table[-1]
        current = array("I", [0]) * width
        weight = item.weight_kg
        priority = item.priority_score
        for capacity in range(1, width):
            best = previous[capacity]
            if weight <= capacity:
                take = priority + previous[capacity - weight]
                if take > best:
                    best = take
            current[capacity] = best
        table.append(current)

    remaining = capacity_kg
    ids = []
    score = 0
    for i in range(len(items), 0, -1):
        if table[i][remaining] > table[i - 1][remaining]:
            item = items[i - 1]
            ids.append(item.package_id)
            remaining -= item.weight_kg
            score += item.priority_score
    if score != table[-1][capacity_kg]:
        raise RuntimeError("DP reconstruction does not reproduce the optimum")
    return Solution(tuple(reversed(ids)), capacity_kg - remaining, score, remaining)
