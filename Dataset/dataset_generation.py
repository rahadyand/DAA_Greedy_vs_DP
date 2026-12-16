"""Generate the DAA relief-package simulation. Requires Python 3.10+."""

import argparse
import csv
import io
import platform
from pathlib import Path
from random import Random


SIZES = (10, 30, 50, 100)
BASE_SEED = 2026112200
SHARED_CAPACITY_KG = 80
WEIGHT_SCENARIOS = {"S1": (50, 30, 20), "S2": (40, 40, 20), "S3": (40, 30, 30)}
CAPACITY_RULES = {"P25": 25, "P50": 50, "P75": 75, "FIX80": None}
PROFILES = {"baseline": ("BASE", 0), "mass_linked_coverage": ("LINK", 1_000_000)}
CATEGORIES = {
    "water": ("Paket air bersih", 6, 20),
    "hygiene": ("Kit kebersihan", 3, 14),
    "food": ("Paket pangan", 4, 18),
    "shelter": ("Paket hunian darurat", 8, 24),
    "household": ("Paket perlengkapan rumah tangga", 3, 16),
}
SEGMENTS = (1, 2, 3)
CRITERIA = ("urgency_score", "shortage_score", "coverage_score")
PACKAGE_FIELDS = (
    "dataset_id", "package_id", "category", "package_name", "weight_kg",
    *CRITERIA, "priority_score", "data_source_type", "scenario_id",
)
SCENARIO_FIELDS = (
    "instance_id", "dataset_id", "dataset_file", "n", "profile", "replicate", "seed",
    "scenario_id", "urgency_weight_pct", "shortage_weight_pct", "coverage_weight_pct",
    "capacity_rule", "capacity_pct", "capacity_kg", "total_available_weight_kg",
    "min_package_weight_kg", "sum_available_priority", "scores_changed_vs_s1",
)


def priority(row, weights):
    return sum(int(row[field]) * weight for field, weight in zip(CRITERIA, weights))


def generate_packages(n, profile, replicate):
    profile_id, profile_seed_offset = PROFILES[profile]
    seed = BASE_SEED + profile_seed_offset + replicate * 1000 + n
    dataset_id = f"N{n:03d}-R{replicate:03d}-{profile_id}"
    need_rng = Random(seed)
    package_rng = Random(seed + 200_000_000)
    coverage_rng = Random(seed + 400_000_000)
    categories = tuple(CATEGORIES)
    needs = {
        (category, segment): (need_rng.randint(1, 5), need_rng.randint(1, 5))
        for category in categories
        for segment in SEGMENTS
    }
    rows = []
    for index in range(1, n + 1):
        category = package_rng.choice(categories)
        segment = package_rng.choice(SEGMENTS)
        name, low_kg, high_kg = CATEGORIES[category]
        weight = package_rng.randint(low_kg, high_kg)
        urgency, shortage = needs[category, segment]
        coverage = coverage_rng.randint(1, 5)
        if profile == "mass_linked_coverage":
            coverage = 1 + 5 * (weight - low_kg) // (high_kg - low_kg + 1)
        row = {
            "dataset_id": dataset_id,
            "package_id": f"P{index:03d}",
            "category": category,
            "package_name": f"{name} (segmen {segment})",
            "weight_kg": weight,
            "urgency_score": urgency,
            "shortage_score": shortage,
            "coverage_score": coverage,
            "data_source_type": "simulated",
            "scenario_id": "S1",
        }
        row["priority_score"] = priority(row, WEIGHT_SCENARIOS["S1"])
        rows.append(row)
    return seed, rows


def generate_scenarios(packages, profile, replicate, seed, dataset_file):
    dataset_id = packages[0]["dataset_id"]
    total_kg = sum(row["weight_kg"] for row in packages)
    min_kg = min(row["weight_kg"] for row in packages)
    rows = []
    for capacity_rule, percent in CAPACITY_RULES.items():
        capacity = SHARED_CAPACITY_KG if percent is None else total_kg * percent // 100
        for scenario, weights in WEIGHT_SCENARIOS.items():
            scores = [priority(row, weights) for row in packages]
            rows.append({
                "instance_id": f"{dataset_id}-{capacity_rule}-{scenario}",
                "dataset_id": dataset_id,
                "dataset_file": dataset_file,
                "n": len(packages),
                "profile": profile,
                "replicate": replicate,
                "seed": seed,
                "scenario_id": scenario,
                "urgency_weight_pct": weights[0],
                "shortage_weight_pct": weights[1],
                "coverage_weight_pct": weights[2],
                "capacity_rule": capacity_rule,
                "capacity_pct": "" if percent is None else percent,
                "capacity_kg": capacity,
                "total_available_weight_kg": total_kg,
                "min_package_weight_kg": min_kg,
                "sum_available_priority": sum(scores),
                "scores_changed_vs_s1": sum(
                    score != row["priority_score"] for score, row in zip(scores, packages)
                ),
            })
    return rows


def csv_bytes(rows, fields):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def make_bundle(profile, replicate):
    files = {}
    scenarios = []
    for n in SIZES:
        seed, packages = generate_packages(n, profile, replicate)
        filename = f"dataset_{n}.csv"
        files[filename] = csv_bytes(packages, PACKAGE_FIELDS)
        scenarios.extend(generate_scenarios(packages, profile, replicate, seed, filename))
    files["experimental_scenarios.csv"] = csv_bytes(scenarios, SCENARIO_FIELDS)
    return files


def write_bundle(directory, files):
    directory.mkdir(parents=True, exist_ok=True)
    for name, expected in files.items():
        path = directory / name
        if path.exists() and path.read_bytes() != expected:
            raise FileExistsError(f"Existing file differs: {path}. Choose another output directory.")
    for name, expected in files.items():
        path = directory / name
        if not path.exists():
            with path.open("xb") as file:
                file.write(expected)
        if path.read_bytes() != expected:
            raise OSError(f"Read-back mismatch: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--profile", choices=PROFILES, default="baseline")
    parser.add_argument("--replicate", type=int, default=0)
    args = parser.parse_args()
    if not 0 <= args.replicate <= 999:
        parser.error("--replicate must be in 0..999")
    try:
        files = make_bundle(args.profile, args.replicate)
        write_bundle(args.output_dir, files)
    except OSError as error:
        parser.exit(1, f"{error}\n")
    print(f"Python {platform.python_version()} | {args.profile} | replicate {args.replicate}")
    print(f"Verified round-trip of {len(files)} CSV files in {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
