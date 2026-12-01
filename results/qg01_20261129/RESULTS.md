# QG01: Common-reference quality audit

Descriptive offline analysis of 64,512 ideal and 41,472 assumed-offset archived trajectories. Original and top-16 outputs reuse trajectories; they are not independent samples.

All 16 previously imported HW01 candidate contrast means reproduced to 1e-8 pp.

| Family | Regime | Policy | Format | Mean shortfall (pp) | P90 graph-mean shortfall (pp) | Extra vs ideal original FP64 (pp) |
|---|---|---|---|---:|---:|---:|
| ring | assumed_offset | original | fp5 | 5.0689 | 6.7143 | 0.3164 |
| ring | assumed_offset | original | int6 | 5.0460 | 6.3083 | 0.2935 |
| ring | assumed_offset | original | ref64 | 4.7752 | 6.0395 | 0.0226 |
| ring | assumed_offset | top16 | fp5 | 4.8871 | 6.4136 | 0.1345 |
| ring | assumed_offset | top16 | int6 | 4.8994 | 6.0869 | 0.1469 |
| ring | assumed_offset | top16 | ref64 | 4.7752 | 6.0395 | 0.0226 |
| ring | ideal | original | fp5 | 5.0650 | 6.6161 | 0.3124 |
| ring | ideal | original | int5 | 5.4421 | 6.8526 | 0.6896 |
| ring | ideal | original | int6 | 4.9866 | 6.3617 | 0.2340 |
| ring | ideal | original | ref64 | 4.7525 | 5.9973 | 0.0000 |
| ring | ideal | top16 | fp5 | 4.8812 | 6.3318 | 0.1286 |
| ring | ideal | top16 | int5 | 5.0532 | 6.4052 | 0.3007 |
| ring | ideal | top16 | int6 | 4.8419 | 6.2385 | 0.0893 |
| ring | ideal | top16 | ref64 | 4.7525 | 5.9973 | 0.0000 |
| torus | assumed_offset | original | fp5 | 3.4771 | 4.4791 | 0.5751 |
| torus | assumed_offset | original | int5 | 3.4450 | 4.4552 | 0.5430 |
| torus | assumed_offset | original | int6 | 3.3419 | 4.3860 | 0.4400 |
| torus | assumed_offset | original | ref64 | 3.3108 | 4.2679 | 0.4088 |
| torus | assumed_offset | top16 | fp5 | 3.4347 | 4.4648 | 0.5327 |
| torus | assumed_offset | top16 | int5 | 3.3598 | 4.3469 | 0.4578 |
| torus | assumed_offset | top16 | int6 | 3.3203 | 4.3735 | 0.4183 |
| torus | assumed_offset | top16 | ref64 | 3.3108 | 4.2679 | 0.4088 |
| torus | ideal | original | fp5 | 2.9969 | 3.9460 | 0.0949 |
| torus | ideal | original | int5 | 3.0666 | 3.9772 | 0.1647 |
| torus | ideal | original | int6 | 2.9176 | 3.7203 | 0.0157 |
| torus | ideal | original | ref64 | 2.9020 | 3.8310 | 0.0000 |
| torus | ideal | top16 | fp5 | 2.9540 | 3.9022 | 0.0521 |
| torus | ideal | top16 | int5 | 2.9760 | 3.8662 | 0.0740 |
| torus | ideal | top16 | int6 | 2.8964 | 3.6924 | -0.0055 |
| torus | ideal | top16 | ref64 | 2.9020 | 3.8310 | 0.0000 |

## Limits

- B_g is a fixed best-observed feasible original cut, not a certified optimum.
- P90 and threshold fractions refer to the 72 per-graph means, not individual solver runs or manufacturing yield.
- Threshold sweep is descriptive; no externally justified absolute quality threshold has been frozen.
- Assumed offset data are not physical measurements. Missing arms are not imputed.
- Offset top-16 results and nonregistered arm contrasts are descriptive; no additional confirmatory claim.
- Cross-policy cost optimality is not established; no host/control cost synthesis.
- No new simulations, no changes to old outputs, no measured-device conclusions.
