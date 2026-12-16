# Data dictionary and generation audit

Four CSV datasets · baseline, replicate 0 · simulated

## Package files

The package files are `dataset_10.csv`, `dataset_30.csv`, `dataset_50.csv` and `dataset_100.csv`. They use a comma separator, UTF-8, a header and LF line endings.

| Field | Type and meaning | Provenance |
| --- | --- | --- |
| `dataset_id` | String `N{n:03d}-R{replicate:03d}-{BASE or LINK}` | Generator configuration |
| `package_id` | String, `P001` through final row, unique within dataset | Generator sequence, keyed with `dataset_id` |
| `category` | String, one of the category codes below | Reviewed humanitarian guidance supplied context. Draws are synthetic. |
| `package_name` | String, category label with fictional need segment 1–3 | Synthetic name and segment |
| `weight_kg` | Positive integer gross package mass in kg | Synthetic category-specific draw, inclusive bounds |
| `urgency_score`, `shortage_score` | Integers 1–5 | Synthetic draws per category and segment, shared by packages in that cell |
| `coverage_score` | Integer 1–5 | Synthetic draw per package or derived from its mass under the linked profile |
| `priority_score` | Integer 100–500 in S1 | Calculated as \(50u+30s+20c\) |
| `data_source_type` | String `simulated` | Provenance label |
| `scenario_id` | String `S1` | Identifies the baseline formula stored in package rows |

| Category code | Label | Simulated weight range, kg |
| --- | --- | ---: |
| `water` | Paket air bersih | 6–20 |
| `hygiene` | Kit kebersihan | 3–14 |
| `food` | Paket pangan | 4–18 |
| `shelter` | Paket hunian darurat | 8–24 |
| `household` | Paket perlengkapan rumah tangga | 3–16 |

## Scenario file

`experimental_scenarios.csv` contains one row per dataset × capacity rule × scoring scenario. All 48 rows refer to the four delivered datasets. Use raw ratings and scenario coefficients to derive a per-package score vector. Audit fields provide summary checks.

| Field | Type and meaning |
| --- | --- |
| `instance_id`, `dataset_id`, `dataset_file` | Unique instance key `dataset_id-capacity_rule-scenario_id`, package set ID and relative filename |
| `n`, `profile`, `replicate`, `seed` | Integer count, profile name, replicate 0–999 and integer set seed |
| `scenario_id`, `urgency_weight_pct`, `shortage_weight_pct`, `coverage_weight_pct` | S1/S2/S3 and integer coefficients summing to 100 |
| `capacity_rule`, `capacity_pct`, `capacity_kg` | P25/P50/P75/FIX80, integer percent or blank for FIX80, and integer kg |
| `total_available_weight_kg`, `min_package_weight_kg` | Total and minimum individual package mass |
| `sum_available_priority`, `scores_changed_vs_s1` | Sum of all input package scores in this scenario and count differing from S1, prior to selection |

P25/P50/P75 use floor division \(\lfloor q\sum_i w_i/100\rfloor\). FIX80 uses exactly 80 kg. The shared case holds the DP capacity dimension constant while the available mass and tightness vary. All individual packages in the four sets fit at 80 kg and each full set exceeds 80 kg. For later seeds, an all-fit case informs workload and ceiling behavior, while a case with few eligible packages reflects very restrictive capacity. Report total mass, the ratio of capacity to available mass and the number of individually eligible packages when interpreting these cases.

## Deterministic generation

Run from the project root using Python 3.10 or later. Reproducibility was checked under Python 3.10.10. The standard library is sufficient. Existing identical files are accepted. An existing file with different bytes causes a clear error.


```powershell
python Dataset/dataset_generation.py --output-dir Reproduksi/dataset-check
python Dataset/dataset_generation.py --profile mass_linked_coverage --replicate 1 --output-dir Reproduksi/linked_r001
```

The `Reproduksi/` directory is a separate folder for repeated dataset generation. Reproduced CSV files are stored there to keep the original historical datasets unchanged.

Seeds for the supplied data are 2026112210, 2026112230, 2026112250 and 2026112300 for \(n=10,30,50,100\). Use \(2026112200+n+1000r+o\), with replicate \(r\) and offset \(o=0\) for baseline or \(1{,}000{,}000\) for `mass_linked_coverage`. Three Python `random.Random` streams use the seed, seed + 200,000,000 and seed + 400,000,000 for needs, package identity and weight, and coverage. In declared category order, generate three need segments per category. Draw urgency and shortage independently and uniformly from integers 1–5 for each cell. Draw a category and segment uniformly for each package, then weight uniformly within its category bounds. Baseline coverage is uniform 1–5. The linked profile uses \(1+\lfloor5(w-\ell)/(h-\ell+1)\rfloor\) with category endpoints \(\ell,h\). This gives a monotone relationship with mass within category. Shared needs introduce dependence within category-segment. Baseline does not force an empirical zero association between weight and total score.

The proposed later experiment uses five separate seeds per size/profile (replicates 0–4 in both profiles). Store each future bundle separately. Compare size using the same generator rules and report profile and measured weight–score association. Keep deterministic stress cases outside the package files.

## Executed validation

Independent Python read-back checked exact headers, row counts, within-set IDs, type and category domains, integer kg, shared segment ratings, simulation tags, every baseline and alternative score formula, scenario links and keys, and all capacity rules. Two fresh baseline runs in different temporary folders matched all five delivered CSV files byte for byte. Alternate baseline replicate 1 and linked replicate 0 ran and passed the same structural checks. The linked formula was independently checked. Attempted overwrite with different inputs failed with the expected message and preserved all file digests.

| \(n\) | Total kg | P25 | P50 | P75 | FIX80 | S2 score changes | S3 score changes | Total available scores S1 / S2 / S3 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 113 | 28 | 56 | 84 | 80 | 10 | 8 | 3250 / 3380 / 3180 |
| 30 | 274 | 68 | 137 | 205 | 80 | 22 | 26 | 8440 / 8260 / 8380 |
| 50 | 662 | 165 | 331 | 496 | 80 | 38 | 42 | 15840 / 15740 / 15510 |
| 100 | 1241 | 310 | 620 | 930 | 80 | 82 | 87 | 28910 / 29820 / 29900 |

The largest delivered DP shape is \(101\times931=94{,}031\) cells at \(n=100,W=930\), for S1–S3. Four bytes per cell require 376,124 raw bytes. One representative row and a list of row slots measured on 64-bit Python 3.10.10 yield an estimated 385,068 total bytes (about 0.37 MiB) for the table components. This is an estimate for the proposed layout. All 48 combinations fall below the proposed 8,000,000-cell limit. Selected IDs, execution times and process memory await implementation.
