# Post-CA2 workbench checkpoint — 29 November 2026 (SGT)

**Evidence record. For current actions and deadlines, read [FYP_CURRENT_PLAN.md](FYP_CURRENT_PLAN.md) first.** Historical findings and frozen evidence are retained here; the current roadmap controls operational priority.

Student-authorized continuation of the 20 November study. Formal thesis title (verified against main.tex): **Bits Worth Storing: Low-Order Floating-Point versus Integer Coupling Matrices for Nonideal STT-MRAM p-Bit Ising Machines**. Retain until a deliberate post-DEV02 title decision. Question: Does physical p-bit device quality change how many coupling bits are worth storing, and how should this guide hardware implementation? Historical completed evidence and the original protocol remain unchanged; this checkpoint supersedes their old stop notices only for the work explicitly described here.

## DEV01 — CLOSED / NO-GO

Three historical nominal reproductions succeeded. The subsequent 12-case bounded feasibility experiment (four noise-free controls and eight noise-enabled trials including repeated seeds) completed. Every case remained AP. Noise-free controls did not reproduce nominal switching at the previously observed transition; thus intrinsic stochastic switching was **not tested conclusively**, not shown absent. Statistical mismatch variables exist in the wrapper, but switching-relevant mismatch is unconfirmed; the executed feasibility experiment contained no MC runs. No additional Spectre runs, device characterization or debugging are authorized. This is a rejection of the PDK parameter-source route within the feasibility budget, not a claim of deterministic MTJ physics. Raw PDK materials remain local under NDA. Evidence basis: student-reported terminal results, not independently audited raw logs.

Preferred alternative: group measured per-device STT-MTJ response data (reported 480 devices and three operating voltages), subject to access, operating-protocol compatibility and publication permission. Request joint sensitivity/offset distributions, residuals and conditions. 5 December 2026 is the initial access checkpoint; 15 December 2026 is the hard fallback decision. If suitable data remain unavailable at the hard decision, seek student approval for a documented published-data alternative or explicitly limited physically motivated sensitivity study. Do not invent joint device distributions or reopen DEV01. No claim that data has been received or permission granted.

## HW01 — mapped logic and RTL test suite complete

Student-reported NUS server output, 29 November SGT: three Genus 15.22 synthesis jobs succeeded on bose01, using NangateOpenCellLibrary typical, shared illustrative 10 ns constraint and medium effort. One 99-term serial datapath; finite FP5 E2M2 with decoded integer /4, signed symmetric INT5/INT6; one externally supplied Q4.28 gain, common Q6.12 output rounding and clipping. One global binary32 scale, no physical memory macro.

| Format | Cells | Mapped area (reported library area units, nominal square micrometres) | Row area | Accumulator bits | Triangular bits | Duplicated-row bits | Torus CSR bits | Torus bitmap bits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FP5 | 1460 | 2760 | 229 | 13 | 24782 | 49532 | 5741 | 11932 |
| INT5 | 1335 | 2503 | 180 | 12 | 24782 | 49532 | 5741 | 11932 |
| INT6 | 1426 | 2728 | 197 | 13 | 29732 | 59432 | 6141 | 12332 |

FP5 vs INT6: +32 area units (+1.17% from rounded reports), -4950 triangular stored bits (-16.65% including scale). Illustrative linear memory-area break-even 32/4950 = 0.00646 area units/bit, excluding memory peripherals, address/control and routing; not a measured memory macro or total chip area. Row difference accounts for total difference at displayed precision. INT5 has less mapped logic than FP5 at equal storage width. All 558 generated RTL cases passed in Xcelium 23.09-s008 according to the student's terminal output (FP5 166/166, INT5 164/164, INT6 228/228). The original testbenches and RTL were used with the simulator default timescale set to 1ns/1ps; the initial elaboration failed only on missing timescales and was superseded by the successful run. This verifies the specified arithmetic test suite, not exhaustive system-level behavior or equivalence of mapped netlists. No new Max-Cut solver runs. No claim of device-aware cost optimality.

Local evidence directory relative to workbench: `results/hw01_20261128T172900Z`; successful synthesis subdirectory `genus_fixed.S7YAkc`. Original RTL, testbenches, manifests and synthesis reports were archived at [results/hw01_20261129_archive](../results/hw01_20261129_archive) in commit `d8347e3e9117bc6f5fa28c94a2285f3726569015`; student terminal output reports all 24 archived-file hashes passed. The successful RTL simulation is in local subdirectory `rtl_verify_fixed.i0U5UH`; its raw logs remain local; the pass markers, verification CSV and local-log hashes were archived in commit `dc34f72dc5d9be4143f104f58c8f64a68a544ca4`.

Archived timing reports were inspected directly: FP5 and INT6 each report 7.229 ns data path and +2.730 ns setup slack; INT5 reports 7.021 ns and +2.938 ns. All three reported setup checks meet the common 10 ns constraint. These are pre-layout, typical-corner, wireload-based results for the reported path, not full timing sign-off.

The historical archive STATUS.txt is a snapshot taken before RTL simulation; this checkpoint supersedes its pending labels. Historical FP6/INT6/BFP6 Sky130 HD area results must not be combined numerically with current Nangate45 HW01 results; memory remains an analytical sensitivity, not a characterized macro.

## HW02-A — offline conditional cost integration COMPLETE

Archived [results](../results/hw02a_20261129/RESULTS.md) in commit `72c9e8beee4354431a6fd197c028991d0b598af8`. Student terminal output confirms all output hashes pass; archived result table, break-even table and manifest inspected directly. Sixteen registered candidate-to-FP64 contrasts imported, 486 conditional selection rows, zero new solver/RTL/EDA runs. Figures not generated (optional plotting dependency); CSVs retained.

At +0.5 pp relative tolerance, dense triangular storage and illustrative 0.5 square micrometres/bit, conditional least logic-plus-memory proxy among qualified HW01 candidates:

| Regime/policy | Ring | Torus |
|---|---|---|
| Ideal original | FP5 | INT5 |
| Ideal top-16 | INT5 | INT5 |
| Assumed persistent offset, original | FP5 | INT5 |

Offset-stage unregistered contrasts remain unknown, not failed. Within-format top-16 host overhead is accounted for separately, not included in an area estimate; cross-policy winners cannot be inferred. Break-even FP5 vs INT6 effective bit-area proxy: 0.006465 dense triangular, 0.003232 duplicated, 0.08 torus CSR/bitmap. All values are sensitivity assumptions; physical memory, addressing, routing, controller and gain/offset circuitry unimplemented. Relative family-average tolerance is not an absolute quality gate or individual-instance guarantee. No final device-aware choice certified. No new runs until review of the next study step.

## QG01 — common-reference quality audit COMPLETE

[Archived results](../results/qg01_20261129/RESULTS.md), commit `8f4e5e9c698398c78aee9854c7f55b074750e271`. Student terminal output confirms 16/16 registered contrast mean parity checks, 3312 graph-policy-format rows, six output files verified by SHA256, and successful push. The archived report was retrieved directly. Reused 64512 ideal and 41472 assumed-offset trajectories; no new simulations.

For original output, mean reference shortfalls (percentage points of fixed best-observed feasible B_g):

| Family | Ideal FP64 | Assumed-offset FP64 | Ideal FP5 | Assumed-offset FP5 |
|---|---:|---:|---:|---:|
| Ring | 4.7525 | 4.7752 | 5.0650 | 5.0689 |
| Torus | 2.9020 | 3.3108 | 2.9969 | 3.4771 |

The descriptive FP64 device change is +0.0226 pp ring versus +0.4088 pp torus (from unrounded results as reported). FP5's matched FP64 quantization penalty is 0.2938 pp ring and 0.1663 pp torus under assumed offset. Graph-family differences are descriptive, not a causal topology or measured-device conclusion. Both policies reuse the same trajectories. P90 refers to per-graph means, not individual runs or manufacturing yield. No absolute threshold has been frozen; the existing sweep must not be used to retrospectively certify a chosen threshold. Define a prospective engineering requirement before measured-device outcomes are inspected, or explicitly report sensitivity instead of claiming a universal threshold.

## PRED01 — retrospective prediction audit COMPLETE / improvement screen NOT MET

[Archived results](../results/pred01_20261129/RESULTS.md), commit `73aef51`. Student terminal output confirms 144 graph/bank source hash checks, all eight output hashes verified, and successful push. Development CV, held-out metrics and descriptive interaction CSVs retrieved directly. No new solver or EDA runs. NumPy 2.3.5 and pip installed in existing workbench venv.

Fixed retrospective split: 48 development and 24 held-out graphs per family; four-fold development-only selection among family baseline and single-feature ridge models. Static probes at four actual anneal checkpoint betas; not sampled trajectory occupancy. Both graph-only and known-bank candidate tracks selected expected offset-to-logit RMS ratio. Development pooled RMSE baseline 0.405211 vs selected 0.401441 pp; held-out pooled baseline 0.378074 vs model 0.386958 pp, ring 0.179394 vs 0.189391 pp, torus 0.503684 vs 0.513424 pp. Pooled MAE also worsened. Prespecified descriptive improvement screen not met. Retain negative result and do not tune against the same holdout. This does not establish that all physics-based predictors are impossible. A predictor of precision/interaction itself was not fitted; the secondary interaction endpoints were descriptive only. Prior full-ensemble inspection limits external-validation claims.

Descriptive paired graph-bank results (means, standard errors in pp):

| Endpoint | Ring mean | Ring SE | Torus mean | Torus SE |
|---|---:|---:|---:|---:|
| FP64 device-induced shortfall change | 0.022635 | 0.022781 | 0.408849 | 0.061372 |
| FP5 quantization-device interaction | -0.018657 | 0.025737 | 0.071344 | 0.044690 |
| Matched FP5-minus-INT6 interaction | -0.055460 | 0.027533 | 0.055891 | 0.046285 |

The matched FP5/INT6 pair is now descriptive in both families; torus INT6 was not registered. No confirmatory interaction, causal topology or physical-device conclusion. One bank per graph confounds instance and bank variance. Same-pair comparison removes format-pair difference only.

Replication sensitivity archived with PRED01: primary architecture P=1 serial shared datapath, one-copy triangular memory. FP5-minus-INT6 proxy = 32P - 4950a, where a is assumed effective area/bit, no technology-matched macro or replication routing/control included. No new architecture implementation.

PRED01 is closed at this bounded screen. Do not launch further predictor searches or arbitrary synthetic distributions solely to rescue the result. DEV02 physical parameter availability, prospective device × precision protocol and targeted novelty audit are priorities. Any subsequent predictor study requires a separate justification and fresh validation, not repeated use of this held-out set.

## DEV02 prospective protocol — direction retained, execution blocked

[Updated draft](FYP_DEV02_DEVICE_PRECISION_DRAFT_20261129.md), corrected in commit `ad89213b0052b249dc2ee7125b759d01b6649835`. Main contribution remains the controlled digital encoding × physical sampler-response interaction and conditional hardware selection. Predictive modelling is optional. Hizzani's main paper overlaps broadly in precision/optimization tradeoffs and includes asymmetric perturbed couplings; asymmetry alone is not a novelty claim. Supplement remains unaudited. Onizawa and Hanyu's full author-posted text was inspected (arXiv:2601.14476v1, published journal DOI 10.1038/s41598-025-90520-3); their MTJ variability model and Max-Cut tests use unit-magnitude couplings, not a low-order FP/INT weighted encoding factorial. Do not claim exhaustive novelty. Before freeze: confirm physical input and permission, check response model and candidate parity, benchmark actual throughput/storage, protect independent device-bank coverage, finalize multiplicity and executable registry. The proposed 258048 condition-trajectories is a ceiling including reusable ideal runs, not authorization. No new simulations or EDA work in this amendment.

## BFP01 — bounded architectural audit COMPLETE

[Source and analytical audit](FYP_BFP01_ARCHITECTURE_AUDIT_20261129.md), commit `bbc2c01aaa76a475e385305654bfa3408f2bb8a8`. Existing global BFP6 has same signed integer alphabet and scalar quantizer as INT6 at common power-of-two scale, but different scale search and metadata. It saves only 24 global metadata bits (29708 vs 29732 dense triangular bits). No separate BFP6 HW01 implementation or quality qualification claimed. Older tiled BFP helper is distinct: 4x4 tile-pair scales would add 2600 coupling metadata bits at N=100 and require scale-aware partial sums/alignment. This is illustrative, not implemented. Retain historical BFP evidence and keep DEV02 candidate roster unchanged; no BFP6 arm or new EDA/solver work authorized. Not evidence that BFP is inferior.

## DEV02-P0 — tiny-fixture implementation verification COMPLETE

Candidate joint-response kernel `experiments/fyp_dev02_solver.py` (75c00fc) and preflight `scripts/dev02_p0_preflight.py` (71e86cb); [archived results](../results/dev02_p0_20261129/RESULTS.md) commit `6e62f33a613becbf0744f2103a3b9d82e6cb5a4f`. Student terminal output and retrieved manifest agree: 1344 scalar codebook checks, 112 candidate-kernel calls on two synthetic 4/5-node fixtures (128 updates each), 56 full-output offset parity comparisons, 28 ideal-buffer and 28 ideal-logged parity comparisons, 12 invalid-input rejections. Independent direct recomputation checks every state, retention and score. Student terminal reports all three archived output hashes PASS. No measured data, registered scientific campaign trajectories or EDA runs. No N=100 archive parity, throughput/storage benchmark, empirical bank validation or protocol freeze yet. Existing historical solver sources unchanged. BFP01 row-scale clarification recorded in fb83bed: independent per-row scaling generally breaks nominal stored symmetry and requires directional coefficient storage; reviewer statistics not independently reproduced. Next implementation gate is a separately bounded N=100 replay/throughput preflight, not authorization for the main campaign.

## DEV02-P1 — archived replay and resource audit COMPLETE

[Results](../results/dev02_p1_20261129/RESULTS.md), commit `f3c3dde953ad2237f297130c56d074444e8153c8`. Student terminal reports 19/19 full stage-archive output parity at N=100 and 50k updates (10 ideal also checked against original legacy records, nine assumed-offset), all seven output hashes pass. Manifest, split-half and resource CSVs retrieved directly. Offline check of 144 graph-bank pairs and 16 QG01 registered contrasts; full means reproduce within 1e-8 pp. Even/odd replicate halves (32 each) have maximum absolute family-mean difference 0.093846 pp and graph-level half-difference RMS range 0.32794–0.66515 pp. Same graphs/banks, descriptive only, no new precision qualification or sample-size reduction.

Indicative remaining resources if 46080 compatible ideal records reused: 82944 / 147456 / 211968 trajectories for two/three/four regimes; total estimated 3.49 / 6.21 / 8.92 CPU hours and 63.30 / 112.53 / 161.76 MiB standalone gzip output (rounded aggregate from CSV). Single graph and seed per family, no FP4/INT4 or measured joint gain timings; excludes setup, job scheduling, analysis, IO, storage metadata and concurrency overhead. No measured resource guarantee. No new scientific conditions, physical data or EDA. P1 is closed; physical data and statistical/runner freeze remain pending. Current roadmap records next actions.

## Resume

- Python: existing `pbit` shortcut on login node; no Genus needed.
- Hardware: installed `pbit-hw` shortcut (launcher fix commit `24010f0`) verified by student to start Genus 15.22 directly on bose01. Xcelium executable: `/apps/eda/cadence/XCELIUM23-09-008/tools/bin/xrun`; use `-64bit -sv -timescale 1ns/1ps -top tb` for HW01. Avoid login-host legacy library and license network failures.
- Next work: follow [FYP_CURRENT_PLAN.md](FYP_CURRENT_PLAN.md): measured-data request, prepare final registry and runner specification after completed DEV02-P1, and thesis writing. Main scientific campaign remains blocked until physical input and executable/statistical gates pass. No new PDK/EDA campaign.
- No new device simulations. No repeated solver or synthesis runs without a specific justification. No report/main branch edits in this checkpoint.
