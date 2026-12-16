# Priority scoring

**Simulation assumption.** Rubric v2 uses a common snapshot at \(t_0\) and an illustrative 96-hour planning horizon after a fictional flood. Need segments 1–3 represent synthetic groups for each category at one destination. A package’s urgency and shortage correspond to its intended segment. The score is fixed for the selection decision.

| Rating | Urgency \(u\), hours from \(t_0\) to latest acceptable delivery | Shortage \(s\), unmet fraction at \(t_0\) | Coverage \(c\), eligible households a package could serve once | Illustrative anchors \(h,\%,\mathrm{households}\) |
| --- | --- | --- | --- | --- |
| 1 | \(72<h\le96\) | \(r=0\) | 1 | 96, 0, 1 |
| 2 | \(48<h\le72\) | \(0<r\le0.25\) | 2–5 | 60, 15, 3 |
| 3 | \(24<h\le48\) | \(0.25<r\le0.50\) | 6–10 | 36, 40, 8 |
| 4 | \(6<h\le24\) | \(0.50<r\le0.75\) | 11–20 | 12, 65, 15 |
| 5 | \(0\le h\le6\) | \(0.75<r\le1\) | ≥21 | 3, 90, 24 |

For observed use, obtain the deadline from a documented needs assessment. Calculate \(r=\max(0,D-Q)/D\) for gross demand \(D>0\) and usable destination stock \(Q\ge0\) in the same service units and time window. A documented \(D=0\), verified zero eligible coverage or deadline beyond the horizon removes the package from the current field scoring pool. Resolve unknown inputs before scoring. A shortage of zero can accompany positive gross need. The benchmark still allows such packages as candidates.

Coverage uses the count of distinct eligible households a package could serve at the category’s minimum service amount during the chosen window, limited to the eligible pool. For field use, define the service amount per category and a common household unit. The generator draws ordinal ratings with the illustrative anchors as their reproducible interpretation. A synthetic demand of 100 service equivalents and stock of \(100-\text{anchor percentage}\) reproduces each shortage anchor. The CSV stores ratings. It contains no household data or historical stock observations.

## Canonical formula

| Scenario | Urgency weight | Shortage weight | Coverage weight | Integer score |
| --- | ---: | ---: | ---: | --- |
| S1 | 50% | 30% | 20% | \(50u+30s+20c\) |
| S2 | 40% | 40% | 20% | \(40u+40s+20c\) |
| S3 | 40% | 30% | 30% | \(40u+30s+30c\) |

Apply percentage-point coefficients to integer ratings 1–5. Package scores range from 100 to 500, at multiples of 10. All artifacts and later outputs use this integer scale. Store S1 in each package file and derive S2/S3 from raw ratings. The differences \(p_{S2}-p_{S1}=10(s-u)\) and \(p_{S3}-p_{S1}=10(c-u)\) provide implementation checks. The weights and thresholds are **Group approval required**. BNPB, Sphere and the reviewed papers supply context for these criteria. The numeric scheme is a study assumption.

## Construct limitations

- Urgency describes tolerable delay, shortage describes the stock position, and coverage describes how far a package goes. Use distinct evidence when collecting each criterion. Scarcity and urgency can correlate and repeat the same signal. Check empirical association if such ratings are collected.
- The weighted sum assumes equal spacing between ordinal levels and allows criteria to compensate. High coverage can favor bulk services over smaller groups with specialized needs. Weight sensitivity tests preference assumptions. Construct validation and humanitarian outcome validation require different evidence.
- A package earns the same points regardless of other selections. Two packages that serve overlapping households both earn coverage points, and repeated packages can oversupply a segment. Modeling incremental distinct coverage, demand saturation or equity requires group approval and a revised objective or feasibility rule.

## Paired sensitivity

Within each dataset and capacity rule, keep kg, raw ratings, candidate IDs and tie rules fixed. Compare selected IDs, changed IDs or Jaccard overlap (both empty equals 1), utilization, and total score. Compute gaps against the DP optimum in each scenario. Raw totals reflect different priorities across scenarios. Compare selections under a common scoring rule by evaluating both under S1 and again under the alternate rule. Record equal objectives with different selections as possible ties. Compare timing across weights separately from changes in \(n,W\). Dataset validation checked per-package score changes. Selection effects await the main algorithms.
