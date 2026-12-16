"""Audit inputs, run paired benchmarks, and export observations."""

import argparse
import csv
import ctypes
from datetime import datetime, timedelta, timezone
import gc
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import tracemalloc

from data_loader import DATA_DIR, PROJECT, SIZES, load_bundle
from dynamic_programming import CELL_BYTES, DPTableLimitError, solve_dp, table_estimate, table_shape
from greedy import solve_greedy
from metrics import input_digest, optimality_gap, timing_summary, utilization, verify_solution

SOLVERS = {"greedy": solve_greedy, "dp": solve_dp}
KEYS = ("run_id", "instance_id", "dataset_id", "scenario_id", "capacity_rule", "n",
        "capacity_kg", "profile", "replicate", "seed", "input_sha256")
OUTCOME = ("selected_ids_json", "total_weight_kg", "total_priority_score",
           "remaining_capacity_kg", "utilization_pct")
SUMMARY = tuple(f"{method}_{key}" for method in SOLVERS for key in (
    "total_priority_score", "total_weight_kg", "remaining_capacity_kg", "utilization_pct",
    "median_ns", "iqr_ns", "q1_ns", "q3_ns"))
RESULT_FIELDS = (*KEYS, "urgency_weight_pct", "shortage_weight_pct", "coverage_weight_pct",
                 "total_available_weight_kg", "capacity_to_available_pct", "eligible_package_count",
                 "dp_cells", "dp_raw_table_bytes", "dp_estimated_table_bytes", *SUMMARY,
                 "optimality_gap_pct", "greedy_matches_dp", "repetitions_per_algorithm",
                 "status", "error")
TIMING_FIELDS = (*KEYS, "algorithm", "trial_index", "round_order", "position", "batch_size",
                 "elapsed_ns", *OUTCOME, "status", "error")
SELECTION_FIELDS = (*KEYS, "algorithm", "selection_rank", "package_id", "category", "package_name",
                    "weight_kg", "priority_score")
MEMORY_FIELDS = (*KEYS, "algorithm", "trial_index", "peak_traced_bytes", "live_traced_bytes",
                 "status", "error")
PRIMARY_OUT = PROJECT / "Reproduksi"


def csv_export(path, fields, rows):
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: "NA" if value is None else value for field, value in row.items()})


def digest_file(path):
    return sha256(path.read_bytes()).hexdigest()


def timestamp():
    return datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds")


def host_info():
    cpu = platform.processor() or "unavailable"
    ram = None
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
                cpu = winreg.QueryValueEx(key, "ProcessorNameString")[0]
        except OSError:
            pass
        # MEMORYSTATUSEX is two DWORDs followed by seven DWORDLONGs.
        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32),
                        ("total", ctypes.c_uint64), ("other", ctypes.c_uint64 * 6)]
        stats = MemoryStatus()
        stats.length = ctypes.sizeof(stats)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stats)):
            ram = stats.total
    elif hasattr(os, "sysconf"):
        try:
            ram = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
        except (OSError, ValueError):
            pass
    return {
        "python": sys.version, "os": platform.platform(), "cpu": cpu,
        "logical_processors": os.cpu_count(), "ram_bytes": ram,
        "pointer_bits": ctypes.sizeof(ctypes.c_void_p) * 8, "dp_cell_bytes": CELL_BYTES,
        "gc_enabled": gc.isenabled(), "timer": vars(time.get_clock_info("perf_counter")),
    }


def info_dict(instance, run_id):
    return dict(zip(KEYS, (run_id, instance.instance_id, instance.dataset_id, instance.scenario_id,
                          instance.capacity_rule, len(instance.items), instance.capacity_kg,
                          instance.profile, instance.replicate, instance.seed,
                          input_digest(instance.items, instance.capacity_kg))))


def run_case(instance, keys, index, warmups, repetitions):
    items, capacity = instance.items, instance.capacity_kg
    outcome = {}
    observations = []
    times = {method: [] for method in SOLVERS}
    metadata = dict(keys, **dict(zip(RESULT_FIELDS[len(KEYS):len(KEYS)+3], instance.weights)))
    rows, columns = table_shape(len(items), capacity)
    table_bytes, estimate = table_estimate(len(items), capacity)
    metadata.update(total_available_weight_kg=instance.total_weight_kg,
                    capacity_to_available_pct=100 * capacity / instance.total_weight_kg,
                    eligible_package_count=sum(item.weight_kg <= capacity for item in items),
                    dp_cells=rows * columns, dp_raw_table_bytes=table_bytes, dp_estimated_table_bytes=estimate,
                    repetitions_per_algorithm=repetitions)
    phase, method = "setup", "pair"
    try:
        for round_index in range(warmups + repetitions):
            measuring = round_index >= warmups
            phase = f"trial {round_index - warmups + 1}" if measuring else f"warm-up {round_index + 1}"
            order = ("greedy", "dp") if (index + round_index) % 2 == 0 else ("dp", "greedy")
            for position, method in enumerate(order, 1):
                solver = SOLVERS[method]
                if measuring:
                    start = time.perf_counter_ns()
                    result = solver(items, capacity, validated=True)
                    elapsed = time.perf_counter_ns() - start
                else:
                    result = solver(items, capacity, validated=True)
                verify_solution(items, capacity, result)
                if outcome.setdefault(method, result) != result:
                    raise ValueError("solver output changed across repeats")
                if measuring:
                    if elapsed <= 0:
                        raise ValueError(f"nonpositive timing {elapsed} ns")
                    times[method].append(elapsed)
                    observations.append(dict(
                        keys, algorithm=method, trial_index=round_index - warmups + 1,
                        round_order=">".join(order), position=position, batch_size=1, elapsed_ns=elapsed,
                        selected_ids_json=json.dumps(result.selected_ids, separators=(",", ":")),
                        total_weight_kg=result.total_weight_kg, total_priority_score=result.total_priority_score,
                        remaining_capacity_kg=result.remaining_capacity_kg,
                        utilization_pct=utilization(result.total_weight_kg, capacity), status="PASS", error="",
                    ))
        phase, method = "cross-solver comparison", "pair"
        gap = optimality_gap(outcome["greedy"].total_priority_score, outcome["dp"].total_priority_score)
        if input_digest(items, capacity) != keys["input_sha256"]:
            raise ValueError("shared input was mutated")
    except (ValueError, RuntimeError, MemoryError, OverflowError) as error:
        status = "RESOURCE_ERROR" if isinstance(error, (DPTableLimitError, MemoryError)) else "FAIL"
        message = f"{phase}, {method}, {type(error).__name__}: {error}"
        return dict(metadata, status=status, error=message), observations, []

    selections = []
    package_lookup = {p.package_id: p for p in instance.packages}
    items_by_id = {item.package_id: item for item in items}
    for method, result in outcome.items():
        median, iqr, q1, q3 = timing_summary(times[method])
        values = (result.total_priority_score, result.total_weight_kg, result.remaining_capacity_kg,
                  utilization(result.total_weight_kg, capacity), median, iqr, q1, q3)
        destinations = [field for field in SUMMARY if field.startswith(method + "_")]
        metadata.update(zip(destinations, values))
        for rank, package_id in enumerate(result.selected_ids, 1):
            package = package_lookup[package_id]
            selections.append(dict(keys, algorithm=method, selection_rank=rank, package_id=package_id,
                                   category=package.category, package_name=package.name, weight_kg=package.weight,
                                   priority_score=items_by_id[package_id].priority_score))
    metadata.update(optimality_gap_pct=gap, greedy_matches_dp=int(
        outcome["greedy"].total_priority_score == outcome["dp"].total_priority_score), status="PASS", error="")
    return metadata, observations, selections


def measure_memory(instances, run_id):
    """Run separately from timing. Capture Python-traced allocation bytes per call."""
    observations = []
    for case in instances:
        if case.scenario_id != "S1":
            continue
        keys = info_dict(case, run_id)
        for method, solver in SOLVERS.items():
            for rep in range(1, 4):
                gc.collect()
                tracemalloc.start()
                try:
                    result = solver(case.items, case.capacity_kg, validated=True)
                    live, peak = tracemalloc.get_traced_memory()
                    verify_solution(case.items, case.capacity_kg, result)
                    observations.append(dict(keys, algorithm=method, trial_index=rep,
                                             peak_traced_bytes=peak, live_traced_bytes=live, status="PASS", error=""))
                except (ValueError, RuntimeError, MemoryError) as error:
                    observations.append(dict(keys, algorithm=method, trial_index=rep, status="FAIL", error=str(error)))
                finally:
                    tracemalloc.stop()
    return observations


def bundle_hashes(folder):
    return {name: digest_file(folder / name) for name in (
        "experimental_scenarios.csv", *(f"dataset_{n}.csv" for n in SIZES))}


def generate_replication_bundles(output, source):
    for profile, replicates in (("baseline", range(1, 5)), ("mass_linked_coverage", range(5))):
        for rep in replicates:
            folder = output / "inputs" / f"{profile}_r{rep:03}"
            subprocess.run([sys.executable, str(source / "dataset_generation.py"), "--profile", profile,
                            "--replicate", str(rep), "--output-dir", str(folder)], check=True)
            yield folder


def run(args):
    target = args.output_dir.resolve()
    target.mkdir(parents=True, exist_ok=True)
    expected_outputs = ("experiment_results.csv", "benchmark_timings.csv", "selected_packages.csv",
                        "memory_measurements.csv", "run_manifest.json")
    if any((target / name).exists() for name in expected_outputs):
        raise ValueError(f"result files already exist in {target}. Choose a new output directory.")
    folders = (list(generate_replication_bundles(target, args.data_dir)) if args.mode == "replications"
               else [args.data_dir.resolve()])
    instances = {}
    inputs = {}
    for folder in folders:
        before = bundle_hashes(folder)
        bundle = load_bundle(folder, primary=args.mode != "replications")
        if bundle_hashes(folder) != before:
            raise ValueError(f"input files changed during audit: {folder}")
        if instances.keys() & bundle.keys():
            raise ValueError("duplicate instance across input bundles")
        inputs[folder.relative_to(PROJECT).as_posix() if folder.is_relative_to(PROJECT) else str(folder)] = before
        instances.update(bundle)

    start = timestamp()
    manifest = {
        "run_id": args.run_id or f"{args.mode}-{time.time_ns()}", "mode": args.mode,
        "started_at_asia_jakarta": start, "repetitions": args.repetitions, "warmups": args.warmups,
        "batch_size": 1, "quartiles": "statistics.quantiles(n=4, method='inclusive'); IQR=Q3-Q1",
        "order": "alternate each round and also alternate starting solver by scenario index",
        "interval": "solver call only, including sorting or allocation/fill/reconstruction and response",
        "environment": host_info(), "command": [sys.executable, *sys.argv],
        "input_sha256": inputs, "generator_sha256": digest_file(args.data_dir / "dataset_generation.py"),
        "source_sha256": {p.name: digest_file(p) for p in sorted(Path(__file__).parent.glob("*.py"))},
    }
    print(f"Input audit PASS: {len(instances)} scenarios / {len({c.dataset_id for c in instances.values()})} sets",
          flush=True)
    summary, timings, selections = [], [], []
    for index, instance in enumerate(instances.values()):
        result, observations, packages = run_case(instance, info_dict(instance, manifest["run_id"]),
                                                  index, args.warmups, args.repetitions)
        summary.append(result)
        timings.extend(observations)
        selections.extend(packages)
        if result["status"] != "PASS":
            print(f"{result['instance_id']} {result['status']}: {result['error']}", flush=True)
        if (index + 1) % 48 == 0:
            print(f"Completed {index+1}/{len(instances)} scenarios", flush=True)
    csv_export(target / "experiment_results.csv", RESULT_FIELDS, summary)
    csv_export(target / "benchmark_timings.csv", TIMING_FIELDS, timings)
    csv_export(target / "selected_packages.csv", SELECTION_FIELDS, selections)
    memory = measure_memory(tuple(instances.values()), manifest["run_id"]) if args.memory else []
    if args.memory:
        csv_export(target / "memory_measurements.csv", MEMORY_FIELDS, memory)
    manifest.update(finished_at_asia_jakarta=timestamp(), attempted=len(summary),
                    passed=sum(row["status"] == "PASS" for row in summary), timing_observations=len(timings),
                    memory_observations=len(memory), memory_failed=sum(r["status"] != "PASS" for r in memory))
    with (target / "run_manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(manifest, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(f"{manifest['passed']}/{len(summary)} PASS | {len(timings)} timings | {target}", flush=True)
    return 0 if manifest["passed"] == len(summary) and not manifest["memory_failed"] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("pilot", "primary", "replications"), default="primary")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--run-id")
    parser.add_argument("--repetitions", type=int, default=20)
    parser.add_argument("--warmups", type=int, default=2)
    parser.add_argument("--memory", action="store_true")
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()
    if args.repetitions < 1 or args.warmups < 0:
        parser.error("repetitions must be positive and warmups must be nonnegative")
    if args.output_dir is None:
        args.output_dir = PRIMARY_OUT if args.mode == "primary" else PRIMARY_OUT / args.mode
    try:
        if args.audit_only:
            cases = load_bundle(args.data_dir, primary=args.mode != "replications")
            print(f"PASS: {len(cases)} valid scenarios and {len({c.dataset_id for c in cases.values()})} package sets")
            for file, digest in bundle_hashes(args.data_dir).items():
                print(digest, file)
            return
        sys.exit(run(args))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
