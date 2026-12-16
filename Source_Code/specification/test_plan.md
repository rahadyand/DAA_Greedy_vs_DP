# Test plan and fixtures

The fixtures use core input triples (ID, kg, priority). Fixture scores may be any nonnegative integers. Keep these cases separate from the simulation files. The table lists the expected outputs under the documented ratio and DP tie policies. An output cell shows IDs / total kg / total score.

| ID and purpose | Items | \(W\) kg | Greedy expected | DP expected |
| --- | --- | ---: | --- | --- |
| T01 All fit | A(2,8), B(3,9), C(4,10) | 9 | A B C / 9 / 27 | A B C / 9 / 27 |
| T02 None fit | A(3,9), B(5,10) | 2 | ∅ / 0 / 0 | ∅ / 0 / 0 |
| T03 Zero capacity | A(1,1), B(2,9) | 0 | ∅ / 0 / 0 | ∅ / 0 / 0 |
| T04 Overweight item first by ratio | A(8,100), B(4,12), C(2,5) | 6 | B C / 6 / 17 | B C / 6 / 17 |
| T05 Equal scores, different weights | A(4,9), B(3,9) | 4 | B / 3 / 9 | A / 4 / 9 |
| T06 Equal ratios | A(2,6), B(4,12), C(3,9) | 4 | A / 2 / 6 | B / 4 / 12 |
| T07a Some zero scores | A(2,5), B(3,0) | 5 | A B / 5 / 5 | A / 2 / 5 |
| T07b All zero scores | A(1,0), B(2,0) | 3 | A B / 3 / 0 | ∅ / 0 / 0 |
| T08 Greedy strict loss | A(3,40), B(5,50) | 5 | A / 3 / 40 | B / 5 / 50 |
| T09a Skip and continue | A(3,18), B(4,20), C(2,8) | 5 | A C / 5 / 26 | A C / 5 / 26 |
| T09b Empty input | ∅ | 5 | ∅ / 0 / 0 | ∅ / 0 / 0 |

**Hand check for T08.** Empty gives 0. A gives 40 at 3 kg. B gives 50 at 5 kg. A+B needs 8 kg, so it is infeasible. The Greedy order starts with A because \(40\cdot5>50\cdot3\). DP must achieve 50. The expected gap is 20% and utilizations are 60% and 100%. For T05 the gap is zero although utilization differs. For T02, T03, T07b and T09b the gap is undefined and both scores are zero. For T03 utilization is also undefined.

## Independent oracle and invalid cases

For small \(n\), enumerate every subset using combinations or bit masks. Recompute each subset's feasibility and score directly. Compare the best score to DP, check that its returned subset has that score, and test canonical tie behavior on the fixtures. Optionally verify the tie rule with a second oracle key that minimizes the bit mask among equal scores, where bit 0 corresponds to the smallest ID. Keep the oracle independent of the solver recurrence. Add randomized cases with \(n\le12\), varied \(W\), equal ratios, zero scores, overweight items and ties. Independently check IDs, uniqueness, returned totals and capacity for both solvers.

| Case | Example input | Expected failure |
| --- | --- | --- |
| T10a Invalid package weight | A with 0 kg, -1 kg or 2.5 kg | Reject with offending field and integer/positive constraint. |
| T10b Invalid score or cap | Negative, noninteger or Boolean score or capacity | Reject with field and type/domain requirement. |
| T10c Invalid ID | Duplicate ID or blank ID | Reject with offending ID or row. |
| T10d Broken CSV input | Missing header, bad cell, wrong count, absent scenario link, unknown scoring ID, wrong S1 score, or invalid capacity | Reject with file, row and field when applicable. |
| T10e Table representation limit | 100 items, \(W=100000\), or a total score above \(2^{32}-1\) | Record explicit resource or representation failure for DP before allocation. |

Additional invariants for a fixed objective include nondecreasing DP score as \(W\) increases, DP score at least the Greedy score for any validated pair, and agreement of both objectives with the all-fit score when priorities are nonnegative. Compare selected subsets when purposefully testing ties. Greedy skip behavior can change across capacities, so do not assume monotonicity of its objective. For technology-independent confidence, first run deterministic fixtures, then the exhaustive oracle cases, then a timed pilot with the generated files. Correctness gates timing interpretation.

**Execution status.** Historical status: At the time this test plan was initially written, the expected fixture optima had been checked using independent subset enumeration. The core algorithms, error paths, and repeated timings were still awaiting implementation and execution.

Final verification status (December 2, 2026): Subsequent implementation and verification results are documented in FINAL_SOURCE_CODE_AUDIT.md and Hasil_Pengujian/Ringkasan_Terverifikasi.md.

All 14 unit tests passed, including independent oracle checks covering 100 randomized instances with n = 0–12.

Dataset audit validated 48 conditions across four dataset sets.

Primary benchmark: 48/48 scenarios passed, with 1,920 timing observations.

Replication benchmark: 432/432 scenarios passed, with 17,280 timing observations.

Combined results: 40 datasets, 480 passed scenarios, and 19,200 timing observations.

Greedy achieved the optimal score in 158 of 480 combined conditions (32.92%).

Combined median optimality gap was 0.478%, with a maximum gap of 10.476%.

The median runtime ratio of Dynamic Programming to Greedy was 16.94× for the combined results.

Six analysis graphs were generated and inspected.

The final source package passed documented portability, archive integrity, and extraction checks.

Known limitation: Installing Matplotlib 3.10.0 in a fresh virtual environment failed because the host could not resolve the PyPI DNS address. The audit reports that all 14 unit tests still passed in that environment.

Verification note: This update is based on reviewing existing audit and benchmark documentation. It does not claim that the contributor independently executed the tests or experiments.

The original fixture definitions, expected outputs, and independent oracle requirements remain unchanged.
