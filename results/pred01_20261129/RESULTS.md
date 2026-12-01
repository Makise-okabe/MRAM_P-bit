# PRED01: retrospective prediction audit

Primary endpoint: FP64 device-induced reference shortfall change under assumed persistent U[-0.8,0.8] offsets; gain=1. Original output policy.
96 development graphs; 48 fixed held-out graphs (24 per family). Four-fold development-only selection of baseline or single-feature model.
Static independent spin probes, normalized logits at actual four anneal checkpoint betas; no solver trajectories. Equal checkpoint weighting, not actual trajectory occupation.
Primary graph-only features integrate over the assumed offset distribution; secondary known-bank track uses the exact supplied bank.
Held-out split is retrospective because previous full-ensemble results were inspected; not independent external validation.

| Track | Family | Selected feature | Baseline RMSE (pp) | Model RMSE (pp) | Baseline MAE (pp) | Model MAE (pp) |
|---|---|---|---:|---:|---:|---:|
| graph_only | pooled | expected_offset_ratio | 0.37807 | 0.38696 | 0.25417 | 0.26133 |
| graph_only | ring | expected_offset_ratio | 0.17939 | 0.18939 | 0.13907 | 0.14995 |
| graph_only | torus | expected_offset_ratio | 0.50368 | 0.51342 | 0.36927 | 0.37271 |
| known_bank | pooled | expected_offset_ratio | 0.37807 | 0.38696 | 0.25417 | 0.26133 |
| known_bank | ring | expected_offset_ratio | 0.17939 | 0.18939 | 0.13907 | 0.14995 |
| known_bank | torus | expected_offset_ratio | 0.50368 | 0.51342 | 0.36927 | 0.37271 |

Prespecified descriptive improvement screen: NOT MET (strict RMSE improvement pooled and in both families, plus pooled MAE improvement). This is not a significance test.

## Interpretation boundaries

- No tuning after held-out evaluation; a negative result is retained.
- Device variation is assumed, not measured; one bank per graph prevents separating graph and bank variance.
- Family intercepts remove the simplest between-family distinction; within-family prediction is required.
- Static fields are not the visited-state distribution, and probability distortion does not guarantee solution-quality distortion.
- No energy-ranking or trajectory-derived features in this first bounded audit; these are deferred rather than selected after seeing test scores.
- FP5 quantization interaction and matched FP5-minus-INT6 interaction in both families are descriptive only; torus INT6 is an unregistered arm.
- No claim of a precision predictor from the FP64 target alone.
- Hardware replication sensitivity assumes linear mapped logic and shared triangular storage; no parallel control/access or memory macro.
- All 144 graphs and 144 banks matched archived source hashes. No new solver or EDA runs.
