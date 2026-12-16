"""Verify recorded runs, derive paired sensitivity, and render the six figures."""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
from statistics import median
from math import isclose

from data_loader import DATA_DIR, PROJECT, RULES, SIZES, WEIGHTS, load_bundle
from metrics import Solution, input_digest, optimality_gap, timing_summary, utilization, verify_solution
from run_experiments import PRIMARY_OUT, bundle_hashes, csv_export

METHODS = ("greedy", "dp")
METHOD_NAMES = ("Greedy", "Dynamic programming")
COLORS = ("#BC4D1F", "#176183")
PRIMARY_CHARTS = PROJECT / "Reproduksi" / "figures"


def csv_rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream, strict=True))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def grouped(rows, keys):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in keys)].append(row)
    return groups


def check_number(stored, calculated, label):
    if calculated is None:
        check(stored == "NA", f"{label} must be NA")
    else:
        check(isclose(float(stored), calculated, rel_tol=1e-12, abs_tol=1e-12), f"{label} mismatch")


def verify_run(folder, inputs, *, primary):
    folder = Path(folder)
    manifest = json.loads((folder / "run_manifest.json").read_text(encoding="utf-8"))
    all_cases = {}
    for path in inputs:
        recorded_path = path.relative_to(PROJECT).as_posix() if path.is_relative_to(PROJECT) else str(path)
        if recorded_path not in manifest["input_sha256"] and len(manifest["input_sha256"]) == 1:
            recorded_path = next(iter(manifest["input_sha256"]))
        check(bundle_hashes(path) == manifest["input_sha256"].get(recorded_path), f"source file digest mismatch: {path}")
        bundle = load_bundle(path, primary=primary)
        check(not (all_cases.keys() & bundle.keys()), "duplicate input ID")
        all_cases.update(bundle)
    rows = csv_rows(folder / "experiment_results.csv")
    observation_groups = grouped(csv_rows(folder / "benchmark_timings.csv"), ("instance_id", "algorithm"))
    selection_groups = grouped(csv_rows(folder / "selected_packages.csv"), ("instance_id", "algorithm"))
    check(len(rows) == len(all_cases) == manifest["attempted"] == manifest["passed"], "incomplete paired run")
    check({r["instance_id"] for r in rows} == all_cases.keys(), "summary keys differ from the source scenarios")
    repetitions = manifest["repetitions"]
    check(sum(map(len, observation_groups.values())) == 2 * repetitions * len(rows) == manifest["timing_observations"],
          "observation total mismatch")
    run_id = manifest["run_id"]
    selected = {}
    core_keys = ("run_id", "instance_id", "dataset_id", "scenario_id", "capacity_rule", "n",
                 "capacity_kg", "profile", "replicate", "seed", "input_sha256")
    for index, row in enumerate(rows):
        key = row["instance_id"]
        case = all_cases[key]
        w = case.capacity_kg
        digest = input_digest(case.items, w)
        expected_keys = (run_id, key, case.dataset_id, case.scenario_id, case.capacity_rule, str(len(case.items)),
                         str(w), case.profile, str(case.replicate), str(case.seed), digest)
        check(tuple(row[k] for k in core_keys) == expected_keys and row["status"] == "PASS", f"{key}: bad summary key")
        check(tuple(int(row[f"{name}_weight_pct"]) for name in ("urgency", "shortage", "coverage")) == case.weights,
              f"{key}: scoring metadata mismatch")
        check(int(row["total_available_weight_kg"]) == case.total_weight_kg and
              int(row["eligible_package_count"]) == sum(i.weight_kg <= w for i in case.items),
              f"{key}: input total or eligibility mismatch")
        check_number(row["capacity_to_available_pct"], 100*w/case.total_weight_kg, key + " capacity share")
        lookup = {i.package_id: i for i in case.items}
        for method in METHODS:
            timings = observation_groups.pop((key, method), [])
            chosen_rows = selection_groups.pop((key, method), [])
            ids = tuple(item["package_id"] for item in chosen_rows)
            selected[(key, method)] = ids
            check(all(tuple(item[k] for k in core_keys) == expected_keys and
                      int(item["selection_rank"]) == rank and item["package_id"] in lookup and
                      int(item["weight_kg"]) == lookup[item["package_id"]].weight_kg and
                      int(item["priority_score"]) == lookup[item["package_id"]].priority_score
                      for rank, item in enumerate(chosen_rows, 1)), f"{key}: invalid selection record")
            result = Solution(ids, *(int(row[f"{method}_{field}"]) for field in
                                     ("total_weight_kg", "total_priority_score", "remaining_capacity_kg")))
            verify_solution(case.items, w, result)
            used = utilization(result.total_weight_kg, w)
            check_number(row[f"{method}_utilization_pct"], used, f"{key}/{method} utilization")
            check(len(timings) == repetitions, f"{key}/{method}: wrong repetition count")
            for trial, raw in enumerate(timings, 1):
                first = METHODS[(index + manifest["warmups"] + trial - 1) % 2]
                second = METHODS[1 - METHODS.index(first)]
                check(tuple(raw[k] for k in core_keys) == expected_keys and raw["status"] == "PASS" and
                      int(raw["trial_index"]) == trial and int(raw["batch_size"]) == 1 and
                      int(raw["elapsed_ns"]) > 0 and raw["round_order"] == f"{first}>{second}" and
                      int(raw["position"]) == (1 if method == first else 2), f"{key}: invalid raw timing")
                check(tuple(json.loads(raw["selected_ids_json"])) == ids and
                      tuple(int(raw[f]) for f in ("total_weight_kg", "total_priority_score", "remaining_capacity_kg"))
                      == (result.total_weight_kg, result.total_priority_score, result.remaining_capacity_kg),
                      f"{key}: timing selection or totals mismatch")
                check_number(raw["utilization_pct"], used, f"{key}/{method} timing utilization")
            numbers = [int(r["elapsed_ns"]) for r in timings]
            for field, expected in zip(("median", "iqr", "q1", "q3"), timing_summary(numbers)):
                check_number(row[f"{method}_{field}_ns"], expected, f"{key}/{method} {field}")
        g, dp = (int(row[f"{method}_total_priority_score"]) for method in METHODS)
        check_number(row["optimality_gap_pct"], optimality_gap(g, dp), f"{key} gap")
        check(int(row["greedy_matches_dp"]) == int(g == dp), f"{key}: invalid match flag")
    check(not observation_groups and not selection_groups, "orphan output records")
    return rows, selected, all_cases, manifest


def paired_sensitivity(rows, selected, cases):
    paired = grouped(rows, ("dataset_id", "capacity_rule"))
    for group in paired.values():
        conditions = {row["scenario_id"]: row for row in group}
        base = conditions["S1"]
        base_case = cases[base["instance_id"]]
        base_scores = {i.package_id: i.priority_score for i in base_case.items}
        for alt_id in ("S2", "S3"):
            alt = conditions[alt_id]
            alt_case = cases[alt["instance_id"]]
            check(alt_case.packages == base_case.packages and alt_case.capacity_kg == base_case.capacity_kg,
                  "paired comparison has different packages or capacity")
            alt_scores = {i.package_id: i.priority_score for i in alt_case.items}
            for method in METHODS:
                base_set = set(selected[(base["instance_id"], method)])
                alt_set = set(selected[(alt["instance_id"], method)])
                union = base_set | alt_set
                yield {
                    "run_id": base["run_id"], "dataset_id": base["dataset_id"], "n": base["n"],
                    "capacity_rule": base["capacity_rule"], "capacity_kg": base["capacity_kg"],
                    "baseline_instance_id": base["instance_id"], "alternative_instance_id": alt["instance_id"],
                    "algorithm": method, "alternative": alt_id, "ids_changed": int(base_set != alt_set),
                    "added_ids_json": json.dumps(sorted(alt_set - base_set)),
                    "removed_ids_json": json.dumps(sorted(base_set - alt_set)),
                    "jaccard": len(base_set & alt_set) / len(union) if union else 1,
                    "baseline_set_under_s1": sum(base_scores[key] for key in base_set),
                    "alternative_set_under_s1": sum(base_scores[key] for key in alt_set),
                    "baseline_set_under_alternative": sum(alt_scores[key] for key in base_set),
                    "alternative_set_under_alternative": sum(alt_scores[key] for key in alt_set),
                    "baseline_greedy_gap_pct": base["optimality_gap_pct"],
                    "alternative_greedy_gap_pct": alt["optimality_gap_pct"],
                }


def summarize(rows):
    gaps = [float(row["optimality_gap_pct"]) for row in rows if row["optimality_gap_pct"] != "NA"]
    return {
        "scenarios": len(rows), "independent_sets": len({r["dataset_id"] for r in rows}),
        "matched": sum(int(row["greedy_matches_dp"]) for row in rows),
        "median_gap_pct": median(gaps) if gaps else None, "max_gap_pct": max(gaps, default=None),
    }


def draw_figures(rows, paired, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titleweight": "bold", "axes.labelcolor": "#172833",
                         "text.color": "#172833", "axes.axisbelow": True, "figure.facecolor": "white",
                         "savefig.dpi": 320})
    target.mkdir(parents=True, exist_ok=True)
    base = [r for r in rows if r["scenario_id"] == "S1"]
    index = {(int(r["n"]), r["capacity_rule"]): r for r in base}
    repetitions = int(rows[0]["repetitions_per_algorithm"])
    handles = [Line2D([], [], color=color, label=label, marker=marker, linestyle=style, linewidth=2)
               for color, label, marker, style in zip(COLORS, METHOD_NAMES, ("o", "s"), ("-", "--"))]
    rule_labels = ("25%", "50%", "75%", "80 kg")

    def layout(title, subtitle, shape=(1, 1), size=(8.2, 4.7)):
        fig, axes = plt.subplots(*shape, figsize=size, layout="constrained", squeeze=False)
        fig.suptitle(title + "\n" + subtitle, fontsize=13, fontweight="bold", linespacing=1.5)
        for ax in axes.flat:
            ax.grid(axis="y", alpha=.30, color="#A7B7C0")
        return fig, axes.flat

    def save(fig, name):
        path = target / name
        with path.open("xb") as stream:
            fig.savefig(stream, format="png", facecolor="white")
        plt.close(fig)

    fig, axes = layout("Priority scores at a shared payload", "Primary simulation · S1 · 80 kg")
    ax = next(axes)
    for j, (method, label, color) in enumerate(zip(METHODS, METHOD_NAMES, COLORS)):
        ax.bar([i + (j - 0.5)*.34 for i in range(4)], [int(index[n, "FIX80"][f"{method}_total_priority_score"])
               for n in SIZES], .34, color=color, label=label)
    ax.set(xticks=range(4), xticklabels=SIZES, xlabel="Available packages (n)", ylabel="Total priority score (points)")
    ax.legend(frameon=False)
    save(fig, "01_priority_scores.png")

    fig, axes = layout("Solver runtime by package count and payload rule",
                       f"Primary simulation · S1 · median and Q1–Q3 of {repetitions} calls", (1, 2), (11.2, 4.8))
    for ax, rule, label in zip(axes, ("FIX80", "P75"), ("Fixed 80 kg", "75% of available mass")):
        for method, line in zip(METHODS, handles):
            positions = [index[n, rule] for n in SIZES]
            q = [[float(r[f"{method}_{s}_ns"])/1000 for r in positions] for s in ("q1", "median", "q3")]
            ax.plot(SIZES, q[1], color=line.get_color(), marker=line.get_marker(), ls=line.get_linestyle(), label=line.get_label())
            ax.fill_between(SIZES, q[0], q[2], color=line.get_color(), alpha=.18)
        ax.set(yscale="log", xticks=SIZES, xlabel="Available packages (n)", ylabel="Runtime (µs, log scale)", title=label)
        ax.legend(frameon=False)
    save(fig, "02_solver_runtime.png")

    fig, axes = layout("Greedy optimality gap by package count",
                       "Primary simulation · 12 scenarios per size")
    ax = next(axes)
    gapcolors = ("#176183", "#BC4D1F", "#27836C", "#714481")
    for j, (rule, label, color) in enumerate(zip(RULES, rule_labels, gapcolors)):
        for i, n in enumerate(SIZES):
            block = [r for r in rows if int(r["n"]) == n and r["capacity_rule"] == rule]
            xpos = [i + (j - 1.5)*.17 + (k-1)*.035 for k in range(len(block))]
            ax.scatter(xpos, [float(r["optimality_gap_pct"]) for r in block], s=27, color=color,
                       edgecolor="white", linewidth=.4, label=label if i == 0 else None)
    ax.set(xticks=range(4), xticklabels=SIZES, xlabel="Available packages (n)", ylabel="Greedy gap vs DP optimum (%)")
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, ncols=4, title="Payload rule", loc="outside lower center")
    save(fig, "03_optimality_gap.png")

    fig, axes = layout("Capacity use by solver", "Primary simulation · S1 · each panel uses one fixed package set",
                       (2, 2), (9.0, 6.6))
    for ax, n in zip(axes, SIZES):
        for j, (method, color, label) in enumerate(zip(METHODS, COLORS, METHOD_NAMES)):
            ax.bar([i + (j - 0.5)*.34 for i in range(4)],
                   [float(index[n, rule][f"{method}_utilization_pct"]) for rule in RULES],
                   .34, color=color, label=label)
        ax.set(xticks=range(4), xticklabels=rule_labels, ylim=(0, 110), title=f"n = {n}",
               xlabel="Payload rule", ylabel="Capacity utilization (%)")
    legend_handles, legend_labels = fig.axes[0].get_legend_handles_labels()
    fig.legend(legend_handles, legend_labels, frameon=False, loc="outside lower center", ncols=2)
    save(fig, "04_capacity_utilization.png")

    fig, axes = layout("Priority score as payload changes", "Primary simulation · S1 · package IDs held fixed within each panel",
                       (2, 2), (9.0, 6.6))
    for ax, n in zip(axes, SIZES):
        cases = [index[n, rule] for rule in ("P25", "P50", "P75")]
        x = [int(r["capacity_kg"]) for r in cases]
        for method, line in zip(METHODS, handles):
            ax.plot(x, [int(r[f"{method}_total_priority_score"]) for r in cases],
                    color=line.get_color(), marker=line.get_marker(), ls=line.get_linestyle(), label=line.get_label())
        ax.set(xticks=x, title=f"n = {n}", xlabel="Capacity (kg)", ylabel="Total priority score (points)")
    fig.axes[0].legend(frameon=False)
    save(fig, "05_score_vs_capacity.png")

    fig, axes = layout("Sensitivity to priority weights", "Primary simulation · packages and capacity fixed in each comparison",
                       (1, 2), (12.0, 5.2))
    ax, changes_ax = axes
    order = [(n, rule) for n in SIZES for rule in RULES]
    labels = [f"{n} · {rule_labels[list(RULES).index(rule)]}" for n, rule in order]
    gap_index = {(int(r["n"]),r["capacity_rule"],r["scenario_id"]):float(r["optimality_gap_pct"]) for r in rows}
    matrix = [[gap_index[n, rule, s] for s in WEIGHTS] for n, rule in order]
    ax.grid(False)
    heat = ax.imshow(matrix, aspect="auto", cmap="YlGnBu", vmin=0)
    ax.set(xticks=range(3), xticklabels=WEIGHTS, yticks=range(16), yticklabels=labels,
           xlabel="Scoring rule", ylabel="Package count · capacity rule", title="Greedy gap vs DP (%)")
    fig.colorbar(heat, ax=ax, shrink=.78, label="Gap (%)")
    counts = {(m,s):sum(r["ids_changed"] for r in paired if r["algorithm"] == m and r["alternative"]==s)
              for m in METHODS for s in ("S2","S3")}
    for j, (method, color, label) in enumerate(zip(METHODS,COLORS,METHOD_NAMES)):
        bars = changes_ax.bar([i+(j-.5)*.34 for i in range(2)], [counts[method,s] for s in ("S2","S3")],
                              .34, color=color, label=label)
        changes_ax.bar_label(bars, padding=3)
    changes_ax.set(xticks=(0,1), xticklabels=("S1 → S2","S1 → S3"), ylim=(0,18),
                   ylabel="Selections that changed (out of 16)", title="Selected IDs relative to S1")
    changes_ax.legend(frameon=False)
    save(fig, "06_scoring_sensitivity.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--primary-dir", type=Path, default=PRIMARY_OUT)
    parser.add_argument("--replication-dir", type=Path)
    parser.add_argument("--charts-dir", type=Path, default=PRIMARY_CHARTS)
    args = parser.parse_args()
    rows, selected, cases, manifest = verify_run(args.primary_dir, [args.data_dir.resolve()], primary=True)
    paired = list(paired_sensitivity(rows, selected, cases))
    totals = {"primary": summarize(rows), "primary_by_n": {
        str(n): summarize([r for r in rows if int(r["n"]) == n]) for n in SIZES},
        "by_rule": {rule: summarize([r for r in rows if r["capacity_rule"] == rule]) for rule in RULES}}
    if args.replication_dir:
        folders = sorted((args.replication_dir / "inputs").resolve().iterdir())
        rep, _, _, _ = verify_run(args.replication_dir, folders, primary=False)
        totals["additional_replications"] = summarize(rep)
        totals["combined_by_profile"] = {profile: summarize([r for r in [*rows, *rep] if r["profile"] == profile])
                                         for profile in sorted({r["profile"] for r in rep})}
    with (args.primary_dir / "analysis_summary.json").open("x", encoding="utf-8") as stream:
        json.dump(totals, stream, indent=2)
        stream.write("\n")
    csv_export(args.primary_dir / "paired_sensitivity.csv", tuple(paired[0]), paired)
    draw_figures(rows, paired, args.charts_dir)
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    main()
