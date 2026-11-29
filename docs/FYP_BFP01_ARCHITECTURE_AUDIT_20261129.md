# BFP01 — bounded architectural audit, 29 November 2026

Status: COMPLETE (source/analytical audit only). No solver trajectories, RTL simulation, synthesis, or new physical measurements. Decision: do not add BFP6 to the prospective DEV02 primary roster. This is a scope decision, not evidence of BFP inferiority.

## Inspected sources

- experiments/m1_precision_codebooks.py: scalar_quantize, candidate_scales, fit_global_scale, describe_codebook, build_global; GLOBAL_ONLY=True.
- experiments/m1_biqmac_precision_sweep.py: 936-run historical campaign is explicitly global-scale.
- experiments/m1_coupling_formats.py: quantize_couplings(J,h,kind,tile=4) is an older, distinct symmetry-safe tiled-BFP helper.
- results/hw01_20261129_archive/hw01_matched.v: hw01_row, hw01_logit, hw01_int6; gain externally supplied, latched on clear.
- results/hw01_20261129_archive/memory_cost.csv: matched storage proxies.
- README.md: historical Sky130 HD FP6/INT6/BFP6 row and interface area summaries. Historical synthesis reports themselves were not re-audited in this source-only check.

## Global BFP6

Both INT6 and global BFP6 quantize with the same symmetric signed six-bit integer alphabet [-31,+31] (unused -32), nearest-even rounding and finite saturation. For fixed common scale S=2^e, their scalar quantizers and reconstructed coefficients are identical. Global BFP6 restricts scale to signed 8-bit exponent; INT6 stores binary32 positive scale. Source coefficient MSE fitting can choose different scales. The implemented finite candidate grids are not identical or guaranteed nested; do not infer INT6 always wins coefficient MSE or optimization quality. Mathematical equivalence is conditional on common legal scale, not equivalence of independently fitted representations.

Under J_ij=S*q_ij, row sum A=sum_j(q_ij*s_j), and sampler input x_i=2*beta*g_i*S*A+delta_i. The single global scale may be folded into the externally supplied gain. For global BFP6 use S=2^e. 99*31=3069 fits signed 13-bit accumulator. Existing hw01_int6 arithmetic is structurally applicable at same legal codes and same delivered gain, not a separately verified BFP6 HW01 implementation. Q4.28 gain rounding/range, logit clipping and device offset implementation remain limitations; global exponent loading and gain generation not implemented or costed. No claim of BFP6 shift-only complete datapath: arbitrary beta and device gain still require scaling.

## Storage (N=100, coupling-only, h=0, one-copy triangular)

| Representation | Payload bits | Metadata bits | Total bits |
|---|---:|---:|---:|
| INT6 | 29700 | 32 | 29732 |
| Global BFP6 | 29700 | 8 | 29708 |
| FP5 | 24750 | 32 | 24782 |
| Tiled BFP6 (4x4, hypothetical dense J only) | 29700 | 2600 | 32300 |

Global BFP6 saves 24 bits (~0.0807% of INT6 total); FP5 saves 4926 bits vs global BFP6. If same row/logit area is assumed, global BFP6 proxy difference vs INT6 is -24a where a is effective area/bit; no realized BFP6 area claim or cost of exponent/gain delivery. Historical Sky130 HD results cannot be combined numerically with HW01 Nangate45.

## Tiled BFP is a separate architecture

Older helper groups unique undirected edges by (floor(i/tile),floor(j/tile)), mirrors encoded edges, and fits independent power-of-two scales. At N=100, tile=4, 25 groups along each dimension and 25*26/2=325 upper-triangle tile-pair groups including diagonal tiles. Illustrative coupling metadata 325*8=2600 bits, ignoring h (the older helper itself accounts for h and its separate scale; this table does not quote its total). Tiled BFP6 requires sum_j(2^e_block*q_ij*s_j), not one integer sum times a single global exponent. It needs scale alignment or block partial sums and rescaling, with width, rounding, scheduling, memory and control implications. Existing shared-gain HW01 does not implement it. The block scale freedom may improve coefficient fidelity, but neither quality benefit nor cost is established; a fair comparison would also control block-scale granularity for INT/FP. No expansion into tile architecture authorized.

## Decision

Keep FP4/5/6, INT4/5/6, FP64 prospective DEV02 roster. Global BFP6 is a historical comparator with near-identical payload and a restricted scale; tiled BFP6 changes architecture and scope. Neither needs a new arm to answer the approved primary interaction question. Retain prior BFP evidence without cross-library comparison or inference that BFP cannot be useful. Reopen only if a specific new decision requires it, with separate approval. DEV02 acquisition and executable/statistical freeze remain critical path.
