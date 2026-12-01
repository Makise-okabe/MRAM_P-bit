# Current FYP plan — 30 November 2026 (SGT)

**Read this first. Research direction locked; DEV02 experimental protocol not yet frozen.**
This is the operational roadmap, not a replacement for historical frozen protocols or an authorization to launch the main experiment. Updates to this page should reflect decisions, not invent new research directions.

## Research identity

Formal thesis title: **Bits Worth Storing: Low-Order Floating-Point versus Integer Coupling Matrices for Nonideal STT-MRAM p-Bit Ising Machines** (unchanged; [formal LaTeX source](https://github.com/Makise-okabe/FYP_Report_MRAM_P_Bit/blob/main/main.tex)).
Supervisor: Prof Xuanyao (Kelvin) Fong. CA2 passed 28 November 2026.

Question: How does physical p-bit response variation change the useful digital coupling encoding and precision, and which qualified choice offers lower implementation cost under a stated architecture?

Contribution hierarchy:
1. Numerical representation comparison and mechanisms: substantial completed evidence.
2. Device-aware precision selection: primary remaining scientific contribution.
3. Conditional hardware design methodology: integrate quality with cost.
4. Predictive analytical model: optional future work, not a thesis success criterion.

No presumed FP superiority, masking, amplification or shifted precision threshold. An unresolved or negative result is valid.

## Only three active workstreams

| Stream | Next action | Exit gate |
|---|---|---|
| DEV02 physical input | Route C first: Lei published wafer-level statistics; Yang supplementary evidence cross-check; clarify within-die and dependence assumptions. Unpublished-data request optional. | Documented source, compatible voltage/probability mapping and defensible model with explicit limits |
| DEV02 implementation and protocol | P0/P1 complete; prepare final statistical registry, device-bank assignment and runner/storage specification | Exact pre-outcome freeze after physical input validation |
| Thesis writing | Draft methods and ideal-results chapters from archived evidence, including negative results | Accurate claims, clear provenance and figures |

P1 is complete ([results](../results/dev02_p1_20261129/RESULTS.md), commit `f3c3dde`): 19/19 full-output N=100 archived replays, 144 archived graph pairs checked, 16/16 split-half full means matched within 1e-8 pp. Four-regime ceiling implies 211968 remaining trajectories if 46080 ideal records are reusable, estimated 8.92 CPU hours and 161.76 MiB standalone gzip output. Estimates are preliminary: only graph 000 and replicate 0 per family, no FP4/INT4 or measured joint-response timing, excluding setup/queue/analysis/orchestration. Even/odd half family-mean differences at most 0.09385 pp; per-graph half difference RMS ranges approximately 0.328–0.665 pp. Same graph/bank samples, descriptive only; no sample-size reduction or new inference authorized. Main campaign remains blocked.

## Schedule and decision gates

| When | Work |
|---|---|
| 30 Nov–5 Dec | P1 complete; verify Route C source evidence and prepare freeze specifications; write methods and existing results |
| 5 Dec | Review public-data availability, model assumptions and optional within-die inquiry |
| 15 Dec | Hard model decision: prefer compatible public paired data if obtained, otherwise approve explicitly literature-informed synthetic population or narrower sensitivity study |
| Dec–Jan | Validate physical model; freeze executable protocol, statistical registry, resource cap and quality requirements; execute main DEV02 only after gates pass |
| February | Combine qualified representations with matched hardware cost, including uncertainty and conditional recommendations |
| March | Targeted validation and closeout, no open-ended research expansion |
| April–May | Complete thesis and final presentation |

Dates are planning targets, not automatic authorizations. Public pooled marginal statistics verified; paired records and within-die decomposition unconfirmed. Student prefers public-data route before contacting the group; no supervisor data request confirmed sent. See [public-data audit](FYP_DEV02_PUBLIC_DATA_AUDIT_20261130.md).

## DEV02 non-negotiables

- Proposed roster FP4/5/6, INT4/5/6, FP64. Symmetric one-copy nominal J; source-only global scale; original weighted Max-Cut, original output policy primary, 50k sequential random-site updates, frozen B_g (best-observed feasible reference, not optimum).
- Proposed two independently sampled device banks per graph, 32 paired seeds per bank; protect independent bank coverage. Actual number and registry pending throughput and physical data. 258048 condition-trajectories is a ceiling including potentially reusable ideal runs, NOT an approved execution count.
- Use physically supported response scales and explicitly declared dependence/marginal assumptions. Lei pooled statistics do not identify a joint empirical or within-die population. Derive g and delta from paired synthetic slope/center draws if Route C proxy adopted; distinguish hypothetical center trim from measured residual calibration. Proposed offset-scale and correlation sensitivities are not frozen; keep within workload cap and predeclare limited secondary contrasts.
- Primary interaction contrast and multiplicity registry pending freeze. Relative tolerance +0.5 pp with +0.25/+1 sensitivity; absolute criterion justified before measured outcomes or QG01 threshold sensitivity. Graph-cluster inference, no individual/yield guarantee.
- Shared serial datapath P=1, matched Nangate45 HW01 area; analytical memory area/bit and host/access cost separately. Historical Sky130 HD is not comparable. No physical chip-area or energy signoff claim.

Technical draft: [DEV02 protocol](FYP_DEV02_DEVICE_PRECISION_DRAFT_20261129.md). Evidence and provenance: [post-CA2 checkpoint](FYP_WORKBENCH_CHECKPOINT_20261129.md). Historical 20 November lock remains authoritative for its registered completed experiments, not for current execution permission.

## Completed evidence index (archive in place)

| Evidence | Record | Status and interpretation |
|---|---|---|
| Registered ideal study | [Protocol](FYP_STUDY_LOCK_20261120.md), [results](../results/fyp_ideal_20261120/RESULTS.md) | 144 generated graphs; family-level precision qualification, no universal optimum/instance guarantee |
| Weak-tail mechanism | [Results](../results/fyp_tail_probe_20261121/RESULTS.md), [checkpoint](FYP_WEAK_TAIL_CHECKPOINT_20261121.md) | Causal contribution to selection loss under tested conditions; not all FP advantages |
| Output policy and assumed offsets | [Results](../results/fyp_policy_device_20261121/RESULTS.md) | Top-16 passive output affects quality; assumed offsets are not physical measurements |
| HW01 | [Archive](../results/hw01_20261129_archive) | 558 RTL tests, matched Nangate45 component logic; raw local simulation logs preserved |
| HW02-A | [Results](../results/hw02a_20261129/RESULTS.md) | Conditional area proxy, not measured chip |
| QG01 | [Results](../results/qg01_20261129/RESULTS.md) | Common reference and threshold sensitivity, no absolute requirement frozen |
| PRED01 | [Results](../results/pred01_20261129/RESULTS.md) | Held-out FP64 device-sensitivity predictor failed improvement screen; closed |
| BFP01 | [Audit](FYP_BFP01_ARCHITECTURE_AUDIT_20261129.md) | Global, tiled and per-row scaling considered; no additional arm |
| DEV02-P0 | [Results](../results/dev02_p0_20261129/RESULTS.md) | 1344 codebook checks, 112 tiny-fixture calls, all parity/rejection checks pass |
| DEV02-P1 | [Results](../results/dev02_p1_20261129/RESULTS.md) | 19 archived engineering replays pass, offline split-half and preliminary resource estimates complete |
| DEV01 | [Checkpoint](FYP_WORKBENCH_CHECKPOINT_20261129.md#dev01--closed--no-go) | PDK parameter-source route permanently closed; inconclusive stochasticity, NDA raw data local |
| Early E0, M1, M3–M6, EX1 | [Archived original README](https://github.com/Makise-okabe/MRAM_P-bit/blob/archive/pre-consolidation-20261129/README.md) | Historical calibration, pilots and supporting results, no active direction |
| Route C | [Public-data audit](FYP_DEV02_PUBLIC_DATA_AUDIT_20261130.md) | Lei pooled statistics verified; Yang supplements and journal PDF verification pending; model not frozen |
| Literature | [DEV02 draft](FYP_DEV02_DEVICE_PRECISION_DRAFT_20261129.md#targeted-novelty-audit-29-november) | Targeted novelty boundary strengthened, supplement and full exhaustive coverage not established |

## Later / closed — not on critical path

- DEV01, Spectre, PDK, CIM, ADC, array layout, TSP, MIMO: closed.
- PRED01 further tuning, predictive useful-width model, calibration exchange-rate experiment: deferred.
- Global/tiled/row-scaled BFP variants, new architectures, new exploratory workloads: deferred; no extra campaign.
- Further EDA: only separately justified if a newly qualified boundary actually changes the recommendation; no currently authorized run.
- Novelty audit: finish narrow relevant gaps (including Hizzani supplement if accessible); do not restart a broad literature survey.

## Workspace policy

Active branch: `research/m4-gain-fusion-20261107`. Backup snapshot: `archive/pre-consolidation-20261129`. Historical docs, source, raw results and manifests remain at original paths for reproducibility. Do not move/delete tracked results or frozen source files; no history rewriting. Local private/PDK files, official downloaded data and local-only EDA logs must not be deleted or pushed. Cache cleanup is limited to regenerable ignored Python bytecode in source directories, with inventory before/after. No broad git clean, no wildcard deletion of results, no unnecessary environments deleted.

Future sessions: read this page first, then the evidence checkpoint and DEV02 draft only as needed. Every proposed task must directly support DEV02, the engineering recommendation or thesis writing. No new direction without explicit decision.

## 1 December 2026 continuation — status and proposed freeze path

- Student reports migration to schrodinger01.seeder.org, workspace `$HOME/MRAM_Pbit_M0`, Python `$HOME/.venvs/mram-pbit-h2/bin/python3` (NumPy 2.3.5); 40 visible logical CPUs and 121 GiB available RAM at last check. Python-only pbit launcher; no Genus/Spectre required. Student terminal output subsequently confirms clean fast-forward from ee98ca5 to d92c958 on schrodinger01, correct Python/NumPy 2.3.5, P0 3/3 and P1 7/7 archive SHA256 checks PASS. Migration/evidence-integrity gate closed; permanent shell setup remains unconfirmed but is not blocking DEV02. Do not rerun completed experiments for migration alone.
- Publisher-indexed Lei abstract independently reconfirmed the numerical margins and ideal midpoint-trim Gaussian gain methodology; publisher lists Acta Physica Sinica 76(8), 2027, DOI 10.7498/aps.76.20261217 (online article available). Direct PDF access remains blocked. Exact probability-sweep pulse width, measured voltage domain, joint pairs and within-die variance remain unverified. Zheng et al. (DOI 10.1002/advs.78508, online 3 Nov 2026) indexed journal text confirms independent pairing of reconstructed marginal histograms; final PDF and primary Yang supplementary figures still not inspected. No new empirical bank accepted.
- Proposal for student review, NOT frozen: retain full roster D0, D1* (hypothetical perfect midpoint trim), and pooled-wafer D3 synthetic reference with declared zero slope-midpoint correlation; allocate remaining four-regime-equivalent budget to prespecified focused sensitivity (e.g. FP64 and INT5 at intermediate approximate offset SD 1.0 and D3 correlation +/-0.5). This example totals 248832 condition-trajectories, 202752 remaining if all 46080 ideal records qualify for reuse, below existing proposed ceiling; not a full intermediate-regime frontier or measured within-die population. Other levels/dependence values are assumptions, not evidence. Preserve 144 graphs, two banks per graph, 32 seeds per bank, original policy and common reference; no new scientific trajectory authorized. Final physical applicability, sensitivity roster, bank-generation and statistical/executable registry require student review and freeze. If voltage range remains unverified, restrict claims to literature-informed affine-logit behavioural sensitivity, not hardware operating-range validation. Existing 5/15 December gates remain.
