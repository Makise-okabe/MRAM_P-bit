# Bits Worth Storing

**Low-Order Floating-Point versus Integer Coupling Matrices for Nonideal STT-MRAM p-Bit Ising Machines**

NUS Electrical Engineering FYP · Post-CA2 workbench · 29 November 2026

## Start here

**[CURRENT PLAN — roadmap, next actions and evidence index](docs/FYP_CURRENT_PLAN.md)**

Research direction locked. DEV02 execution protocol pending freeze. Do not launch the main campaign from this README.

| Document | Purpose |
|---|---|
| [Current plan](docs/FYP_CURRENT_PLAN.md) | Single operational entry point |
| [DEV02 prospective protocol](docs/FYP_DEV02_DEVICE_PRECISION_DRAFT_20261129.md) | Technical draft, not execution permission |
| [Post-CA2 checkpoint](docs/FYP_WORKBENCH_CHECKPOINT_20261129.md) | Detailed verified evidence and limitations |
| [Historical study lock](docs/FYP_STUDY_LOCK_20261120.md) | Original registered study and completed-experiment methods |
| [Formal thesis source](https://github.com/Makise-okabe/FYP_Report_MRAM_P_Bit/blob/main/main.tex) | Formal title and manuscript |

## Current priorities

1. Obtain compatible measured p-bit response data and publication permission (5 Dec initial checkpoint; 15 Dec fallback decision).
2. DEV02-P0/P1 complete; prepare the prospective statistical registry and runner specification before scientific runs.
3. Write thesis methods and completed ideal/device-assumption/hardware results.

The proposed DEV02 roster is FP4/5/6, INT4/5/6 and FP64. Physical conditions, bank allocation, workload cap and final statistical registry remain pending. No measured-device result or confirmed final precision recommendation yet.

## Completed / archived in place

| Work | Outcome |
|---|---|
| [Ideal precision study](results/fyp_ideal_20261120/RESULTS.md) | Registered family-level comparisons |
| [Weak-tail experiment](results/fyp_tail_probe_20261121/RESULTS.md) | Supported weak-tail contribution to selection loss under tested conditions |
| [Output policy and assumed offsets](results/fyp_policy_device_20261121/RESULTS.md) | Output policy matters; assumed offsets only |
| [HW01](results/hw01_20261129_archive) | Matched Nangate45 logic and 558 passing RTL tests |
| [HW02-A](results/hw02a_20261129/RESULTS.md) | Conditional logic-plus-memory proxy |
| [QG01](results/qg01_20261129/RESULTS.md) | Common-reference quality audit |
| [PRED01](results/pred01_20261129/RESULTS.md) | Closed; negative held-out predictor result |
| [BFP01](docs/FYP_BFP01_ARCHITECTURE_AUDIT_20261129.md) | Closed; no additional architecture arm |
| [DEV02-P0](results/dev02_p0_20261129/RESULTS.md) | Joint-response solver tiny-fixture verification PASS |
| [DEV02-P1](results/dev02_p1_20261129/RESULTS.md) | 19/19 archived N=100 engineering replays pass; offline split-half and resource audit complete |

DEV01 is permanently closed. No new PDK, Spectre, predictor or architecture campaign authorized. Historical Sky130 results must not be numerically mixed with HW01 Nangate45. The memory estimate is analytical, not a characterized macro.

## Workspace and archival rules

Active research branch: `research/m4-gain-fusion-20261107`.

[Pre-consolidation archive branch](https://github.com/Makise-okabe/MRAM_P-bit/tree/archive/pre-consolidation-20261129) preserves the previous README, sources and evidence. Historical files remain at their original paths; older stop notices and proposed directions apply to their historical context, not the current roadmap. Do not delete or move registered inputs, raw results, frozen sources, local-only logs or private/NDA data. No history rewriting.

NUS local workbench: `$HOME/MRAM_Pbit_M0`. Existing Python environment: `$HOME/.venvs/mram-pbit-h2/bin/python3`, NumPy 2.3.5. No EDA environment required for solver work.

Only pursue tasks that directly help DEV02, the final engineering recommendation or the thesis.
