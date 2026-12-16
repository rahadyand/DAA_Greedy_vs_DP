# Algorithm design and experiment specification

**Methodological proposal.** The core program and runner are the next stage. The simulation generator already produced and verified the input files.

## Input and output contracts

| Interface | Contract |
| --- | --- |
| File loader | Read UTF-8 package and scenario CSVs in the documented schemas. Check filename, dataset/scenario join, unique package IDs, row count, integer units, raw ratings, baseline score, capacities and scenario coefficients. Recompute scenario priority from ratings. Check aggregate audit fields. Report file, row and field on invalid input. |
| Preprocessed shared input | Immutable sequence of (package ID, weight kg, score), in ascending lexical ID order, plus capacity \(W\). Supply identical values and ordering to both methods. IDs must be unique and nonempty. Each weight is a positive integer, each objective score a nonnegative integer, and \(W\) a nonnegative integer. Reject noninteger numeric values and booleans. An empty sequence and \(W=0\) are valid in core tests. |
| Scoring contract | Generated files store canonical S1 scores 100–500. Recompute S1/S2/S3 from integers and validate the match for S1. Direct core fixtures admit other nonnegative integer scores, including zero. |
| Function shape | `solve_greedy(items, capacity_kg)` and `solve_dp(items, capacity_kg)` each return `Solution(selected_ids, total_weight_kg, total_priority_score)`. Return IDs in canonical ascending order, totals as integers, and (empty, 0, 0) for empty selection. |
| Timed outcome | One row per run, instance, algorithm and repetition with `run_id`, `instance_id`, `dataset_id`, `scenario_id`, `capacity_rule`, `n`, `capacity_kg`, `profile`, `replicate`, `seed`, `algorithm`, `trial_index`, `elapsed_ns`, `selected_ids_json`, `total_weight_kg`, `total_priority_score`, `utilization_pct` and `status`. Serialize ID arrays as JSON in one CSV field. Record a separate context record with execution date, source revision, input digests, OS, Python version and architecture, CPU, RAM, timing policy and settings. |
| Paired result | Join both methods by run and instance. Report both scores, gap percent, match flag, selected weights/utilization, timing median and IQR. Encode an undefined derived percentage as `NA` in CSV. Put validation and resource failures in the result/status records. Include the attempted and valid paired counts. |

Parse and validate package and scenario data once. Canonical sort once as shared preprocessing outside timing. Recompute totals directly from selected rows after each timed run as an independent correctness check outside the timer. Verify selection IDs are valid and unique and total kg does not exceed \(W\).

## Greedy

Compare items \(a,b\) by the exact integer products \(p_a w_b\) and \(p_b w_a\). A larger left product ranks \(a\) before \(b\). On equal products use the lexically smaller ID. Python integers and `functools.cmp_to_key` can implement the ordering without floating-point ratio rounding. Keep scanning after any item that exceeds remaining weight capacity, including any item heavier than \(W\). A zero-priority item can fit and be selected by this version.

~~~text
rank items by decreasing ratio using cross-products and increasing ID on ties
remaining = W
chosen = empty set
for item in rank order
    if item.weight <= remaining
        mark item.id chosen
        remaining = remaining - item.weight
in canonical input order, produce the IDs and sum weights and scores of chosen items
return IDs, total weight, total score
~~~

With bounded-size integer keys, sorting costs \(O(n\log n)\), scanning and response assembly cost \(O(n)\), and auxiliary space is \(O(n)\). Large arbitrary integers increase the per-comparison bit cost. Ratio ordering uses the value of an item per unit mass. This local choice can consume capacity needed for a higher-total-value whole item or combination.

## Exact Dynamic Programming

Let \(F[i,c]\) be the maximum score attainable using the first \(i\) items and at most \(c\) kg. Set \(F[0,c]=0\) and \(F[i,0]=0\). In the following recurrence, item \(i\) uses one-based mathematical indexing.

\[
F[i,c] =
\begin{cases}
F[i-1,c], & w_i>c,\\
\max\{F[i-1,c],\ p_i+F[i-1,c-w_i]\}, & w_i\le c.
\end{cases}
\]

Every feasible subset either excludes item \(i\), leaving the first subproblem, or includes it and uses at most \(c-w_i\) with earlier items. Each subproblem optimum is attainable by induction, so the maximum is attainable and optimal. The take branch accesses row \(i-1\), which prevents reusing the same item.

~~~text
allocate n+1 independent rows of W+1 unsigned integer zeros
for i from 1 to n
    for c from 1 to W
        skip = F[i-1,c]
        best = skip
        if item[i].weight <= c
            take = item[i].score + F[i-1,c-item[i].weight]
            best = max(skip, take)
        F[i,c] = best

c = W
chosen = empty list
for i from n down to 1
    if F[i,c] > F[i-1,c]
        append item[i] and subtract its weight from c
reverse chosen, compute its total weight and priority and return with IDs
~~~

On an equal take/skip value, skip the current item. This compares solutions by favoring a zero inclusion flag for the largest differing ID. Backtracking decreases \(i\) every step and updates residual capacity only on a take. Overweight and zero-score items can be skipped during reconstruction. Check the reconstructed score equals \(F[n,W]\).

Use independent `array('I')` rows, e.g. each row constructed with its own `array('I', [0]) * (W + 1)`. Verify `itemsize == 4`. Preflight the cell count \((n+1)(W+1)\) and sum of scores. Given this representation, treat a sum beyond \(2^{32}-1\) as an unsupported bound, even when the true optimum might fit. Above 8,000,000 cells, flag `DPTableLimitError` with dimensions and estimated bytes. That limit is a proposed local workload guard (about 30.52 MiB of raw cells), and row and process overhead are additional. Catch allocation failure and record it as a resource failure with no valid paired result. Do not substitute a different algorithm within a benchmark run.

Allocation and tabulation take \(O((n+1)(W+1))\) time and space as stated including \(n=0,W=0\). For positive \(n,W\) this is \(O(nW)\). Reconstruction and aggregation are \(O(n)\), and the output needs at most \(O(n)\) extra items. With capacity encoded in \(\lfloor\log_2 W\rfloor+1\) bits for \(W\ge1\), linear dependence on numeric \(W\) can be exponential in the bit count. The largest provided instance uses 94,031 cells, with a table estimate of about 0.37 MiB from per-row components. Benchmark process memory has not been measured.

## Experimental protocol

1. Validate the code against the [test plan](test_plan.md), then use the 48 supplied scenarios as a pilot. For the main run, generate five independently seeded sets per size/profile across two profiles. Record each input bundle hash and the actual profiles and sizes used. Capacity and scoring rows from the same set are paired conditions.
2. Compare relative changes in capacity on the same package set and with scoring held fixed. Compare \(n\) at 80 kg and report changing tightness and individual eligibility. Segment by profile. Plot gap and timing with variability by condition, and keep score sensitivity paired by dataset and capacity.
3. Use `time.perf_counter_ns()` around each solver call, through construction of its complete response. Include ratio sorting, scans, DP table allocation and fill, reconstruction and returned totals. Exclude CSV I/O, input loading/validation, canonical ordering, score construction, checks, and output/reporting. Use single-process, sequential calls under the same interpreter and hardware. Leave garbage collection policy consistent and record it. Use two warm-up rounds and 20 measured repetitions per method as a starting protocol. Alternate Greedy-first and DP-first, and alternate the starting order by instance. Retain each measured value and record anomalies.
4. Compute empirical time median and IQR per method and instance using inclusive quartiles. Report summaries across independent sets separately from repeated timings. For sub-timer-scale or unstable values, report the issue and use a documented batch pilot if needed. Run any memory instrumentation separately and label it independently from the theoretical estimate.
5. Compute \(Z,B\) from selections. Compute \(U=100B/W\) for \(W>0\), and \(G=100(Z_{DP}-Z_G)/Z_{DP}\) for \(Z_{DP}>0\). Zero denominators yield `NA`. Abort interpretation of any observed Greedy > DP pair until investigated. Count equal objective values once per distinct valid paired instance (including zero-valued matches if present), give the denominator explicitly, and aggregate only defined gap values. Report missing/failed pairs and do not count repeat timings as extra instances.
6. Within each (dataset, capacity rule), compare selected IDs and cross-score choices under S1 and under each alternate weighting. Report paired changes in gap, match and utilization. Total scores computed under different preferences can be shown with their scenario labels. Use cross-scoring for direct comparison of chosen sets under a common rule.
