# DEV02-P1 — bounded archive replay and resource audit

PASS: 19 archived N=100 trajectory keys, 50,000 attempts each; 10 ideal (also original legacy parity) and 9 assumed-offset. All full stage archive output comparisons passed.
Offline split-half: even vs odd registered replicate indices, 32 each per graph; 16 QG01 contrasts across 144 existing graph-bank pairs. All full means reproduced within 1e-8 pp. Descriptive only; no new scientific conditions.

| Family | Regimes | Remaining if ideal reused | Estimated CPU hours | Estimated standalone gzip MiB |
|---|---:|---:|---:|---:|
| ring | 2 | 41472 | 2.13 | 29.03 |
| ring | 3 | 73728 | 3.79 | 51.60 |
| ring | 4 | 105984 | 5.45 | 74.18 |
| torus | 2 | 41472 | 1.36 | 34.27 |
| torus | 3 | 73728 | 2.41 | 60.93 |
| torus | 4 | 105984 | 3.47 | 87.58 |

Estimates use only one graph and seed per family, observed archived-format execution on this host; FP4/INT4 and measured joint gains not benchmarked. Standalone gzip estimates differ from actual sharded compression; metadata, graph setup, queue, IO, analysis, parallel scaling and memory overhead not included. No measured runtime bound or scheduling authorization.
Split halves share graphs and banks; no independent population validation, no change of sample size justified by this retrospective check. Main protocol and empirical input remain unfrozen. No new scientific trajectories or EDA; 19 engineering replays only.
