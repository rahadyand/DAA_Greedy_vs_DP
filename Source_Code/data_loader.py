"""Read and audit the documented simulation bundles."""

import csv
from dataclasses import dataclass
from pathlib import Path
import re

from metrics import Item, validate_items

PROJECT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT / "Dataset"
SIZES = (10, 30, 50, 100)
RULES = {"P25": 25, "P50": 50, "P75": 75, "FIX80": None}
WEIGHTS = {"S1": (50, 30, 20), "S2": (40, 40, 20), "S3": (40, 30, 30)}
PROFILES = {"baseline": ("BASE", 0), "mass_linked_coverage": ("LINK", 1_000_000)}
CATEGORIES = {
    "water": ("Paket air bersih", 6, 20), "hygiene": ("Kit kebersihan", 3, 14),
    "food": ("Paket pangan", 4, 18), "shelter": ("Paket hunian darurat", 8, 24),
    "household": ("Paket perlengkapan rumah tangga", 3, 16),
}
CRITERIA = ("urgency_score", "shortage_score", "coverage_score")
COEFFICIENTS = ("urgency_weight_pct", "shortage_weight_pct", "coverage_weight_pct")
PACKAGE_FIELDS = ("dataset_id", "package_id", "category", "package_name", "weight_kg",
                  *CRITERIA, "priority_score", "data_source_type", "scenario_id")
SCENARIO_FIELDS = ("instance_id", "dataset_id", "dataset_file", "n", "profile", "replicate",
                   "seed", "scenario_id", *COEFFICIENTS, "capacity_rule", "capacity_pct",
                   "capacity_kg", "total_available_weight_kg", "min_package_weight_kg",
                   "sum_available_priority", "scores_changed_vs_s1")
PRIMARY_VALUES = {10: (113, 28, 56, 84), 30: (274, 68, 137, 205),
                  50: (662, 165, 331, 496), 100: (1241, 310, 620, 930)}


@dataclass(frozen=True, slots=True)
class Package:
    package_id: str
    category: str
    name: str
    weight: int
    criteria: tuple[int, int, int]
    baseline: int


@dataclass(frozen=True, slots=True)
class Instance:
    instance_id: str
    dataset_id: str
    dataset_file: str
    scenario_id: str
    capacity_rule: str
    capacity_kg: int
    profile: str
    replicate: int
    seed: int
    weights: tuple[int, int, int]
    total_weight_kg: int
    packages: tuple[Package, ...]
    items: tuple[Item, ...]


def require(condition, location, field, message):
    if not condition:
        raise ValueError(f"{location}, {field}: {message}")


def integer(row, field, location, low=0, high=None):
    raw = row[field]
    require(re.fullmatch(r"[0-9]+", raw), location, field, "expected an unsigned integer")
    number = int(raw)
    require(number >= low and (high is None or number <= high), location, field,
            f"out of range ({low}..{high if high is not None else 'unbounded'})")
    return number


def records(path, fields):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        try:
            require(tuple(reader.fieldnames or ()) == fields, path, "header", "unexpected CSV schema")
            for row in reader:
                location = f"{path}:{reader.line_num}"
                require(None not in row and None not in row.values(), location, "row", "incorrect column count")
                yield location, row
        except csv.Error as error:
            raise ValueError(f"{path}:{reader.line_num}, CSV: {error}") from error


def score(criteria, weights):
    return sum(value * coefficient for value, coefficient in zip(criteria, weights))


def read_packages(path, n, dataset_id, profile):
    packages = {}
    needs = {}
    for location, row in records(path, PACKAGE_FIELDS):
        require(row["dataset_id"] == dataset_id, location, "dataset_id", f"expected {dataset_id}")
        key = row["package_id"]
        require(re.fullmatch(r"P[0-9]{3}", key) and key not in packages, location,
                "package_id", "expected a unique ID of the form P001")
        category = row["category"]
        require(category in CATEGORIES, location, "category", "unknown category")
        label, low, high = CATEGORIES[category]
        weight = integer(row, "weight_kg", location, low, high)
        ratings = tuple(integer(row, field, location, 1, 5) for field in CRITERIA)
        name = row["package_name"]
        require(re.fullmatch(re.escape(label) + r" \(segmen [123]\)", name), location,
                "package_name", "category label or segment differs from schema")
        require(needs.setdefault(name, ratings[:2]) == ratings[:2], location,
                "urgency_score/shortage_score", "inconsistent ratings within a segment")
        if profile == "mass_linked_coverage":
            require(ratings[2] == 1 + 5 * (weight - low) // (high - low + 1),
                    location, "coverage_score", "does not match mass-linked profile")
        baseline = integer(row, "priority_score", location, 100, 500)
        require(baseline == score(ratings, WEIGHTS["S1"]), location,
                "priority_score", "does not match S1 formula")
        require(row["data_source_type"] == "simulated", location, "data_source_type", "expected simulated")
        require(row["scenario_id"] == "S1", location, "scenario_id", "expected S1")
        packages[key] = Package(key, category, name, weight, ratings, baseline)
    expected = {f"P{i:03}" for i in range(1, n + 1)}
    require(packages.keys() == expected, path, "package_id/count", f"expected {n} IDs P001–P{n:03}")
    return tuple(packages[k] for k in sorted(packages))


def load_bundle(directory, *, primary=False):
    directory = Path(directory)
    scenario_file = directory / "experimental_scenarios.csv"
    package_cache = {}
    instances = {}
    bundle_metadata = None
    for location, row in records(scenario_file, SCENARIO_FIELDS):
        n = integer(row, "n", location, 1)
        require(n in SIZES, location, "n", f"expected one of {SIZES}")
        filename = f"dataset_{n}.csv"
        require(row["dataset_file"] == filename, location, "dataset_file", f"expected {filename}")
        profile = row["profile"]
        require(profile in PROFILES, location, "profile", "unknown profile")
        replicate = integer(row, "replicate", location, 0, 999)
        if bundle_metadata is None:
            bundle_metadata = profile, replicate
        require(bundle_metadata == (profile, replicate), location, "profile/replicate", "mixed bundle")
        if primary:
            require(bundle_metadata == ("baseline", 0), location, "profile/replicate", "invalid primary bundle")
        profile_id, offset = PROFILES[profile]
        seed = integer(row, "seed", location)
        require(seed == 2026112200 + offset + replicate * 1000 + n, location, "seed", "seed rule mismatch")
        dataset_id = f"N{n:03}-R{replicate:03}-{profile_id}"
        require(row["dataset_id"] == dataset_id, location, "dataset_id", f"expected {dataset_id}")
        config = row["scenario_id"]
        require(config in WEIGHTS, location, "scenario_id", "unknown scoring configuration")
        weights = tuple(integer(row, field, location, 0, 100) for field in COEFFICIENTS)
        require(weights == WEIGHTS[config], location, "scoring weights", f"incorrect coefficients for {config}")
        rule = row["capacity_rule"]
        require(rule in RULES, location, "capacity_rule", "unknown capacity rule")
        percent = RULES[rule]
        require(row["capacity_pct"] == (str(percent) if percent is not None else ""), location,
                "capacity_pct", "does not match rule")
        key = f"{dataset_id}-{rule}-{config}"
        require(row["instance_id"] == key and key not in instances, location,
                "instance_id", "incorrect or duplicate instance ID")
        if n not in package_cache:
            package_cache[n] = read_packages(directory / filename, n, dataset_id, profile)
        packages = package_cache[n]
        total = sum(p.weight for p in packages)
        capacity = integer(row, "capacity_kg", location)
        expected_capacity = 80 if percent is None else total * percent // 100
        require(capacity == expected_capacity, location, "capacity_kg", f"expected {expected_capacity} kg")
        if primary:
            expected_total, *expected_levels = PRIMARY_VALUES[n]
            require((total, capacity) == (expected_total, dict(zip(RULES, (*expected_levels, 80)))[rule]),
                    location, "primary totals/capacity", "values differ from verified design")
        items = tuple(Item(p.package_id, p.weight, score(p.criteria, weights)) for p in packages)
        audit_fields = {
            "total_available_weight_kg": total, "min_package_weight_kg": min(p.weight for p in packages),
            "sum_available_priority": sum(item.priority_score for item in items),
            "scores_changed_vs_s1": sum(item.priority_score != p.baseline for item, p in zip(items, packages)),
        }
        for field, expected in audit_fields.items():
            require(integer(row, field, location) == expected, location, field, f"expected {expected}")
        validate_items(items, capacity)
        instances[key] = Instance(key, dataset_id, filename, config, rule, capacity, profile,
                                  replicate, seed, weights, total, packages, items)
    expected_count = len(SIZES) * len(RULES) * len(WEIGHTS)
    require(len(instances) == expected_count, scenario_file, "scenario count",
            f"expected {expected_count}, found {len(instances)}")
    return instances
