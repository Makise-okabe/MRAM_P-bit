#!/usr/bin/env python3
"""QG01: descriptive common-reference audit, using archived records only."""
import csv
import gzip
import hashlib
import json
import math
import statistics as st
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results/fyp_policy_device_20261121"
IDEAL = ROOT / "results/fyp_ideal_20261120/analysis/core_contrasts.csv"
OUT = ROOT / "results/qg01_20261129"
ALL = ("ref64", "fp5", "fp6", "int5", "int6", "int7", "int8")
ARMS = {"ring": ("ref64", "fp5", "int6", "fp6"),
        "torus": ("ref64", "fp5", "int5", "fp6", "int6")}
FIELDS = {"original": "R", "top16": "buffer_best_original_cut"}
THRESHOLDS = (2, 3, 4, 5, 6, 8, 10)
hashes = {}
graph_rows = []
lookup = {}

def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def read_bytes(path):
    data = path.read_bytes()
    hashes[str(path.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    return data

def write_csv(path, rows):
    require(bool(rows), "Empty output: " + str(path))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def index_bundle(family, i, stage):
    path = SRC / stage / family / f"{i:03d}.json.gz"
    obj = json.loads(gzip.decompress(read_bytes(path)))
    arms = ALL if stage == "stage_a" else ARMS[family]
    n = len(arms)*64
    require(obj["family"] == family and obj["index"] == i, f"Wrong graph {path}")
    require(obj["status"] == ("FULL_PARITY_PASS" if stage == "stage_a" else "COMPLETE"), f"Wrong status {path}")
    require(obj["records"] == n and len(obj["rows"]) == n, f"Record count {path}")
    require(obj["B_g"] > 0, f"Nonpositive B_g {path}")
    if stage == "stage_b":
        require(obj["gain"] == 1.0 and obj["offset_halfspan"] == 0.8, f"Wrong device regime {path}")
        require(len(obj["offsets"]) == 100 and all(abs(x) <= 0.8 for x in obj["offsets"]), f"Offset bank {path}")
    groups = defaultdict(dict)
    for r in obj["rows"]:
        f, seed = r["representation"], r["seed"]
        require(f in arms and seed not in groups[f], f"Duplicate/unknown key {path}")
        require(r["attempted_updates"] == 50000, f"Update count {path}")
        require(r["R"] <= r["buffer_best_original_cut"] <= r["V"], f"Cut order {path}")
        groups[f][seed] = r
    require(set(groups) == set(arms), f"Wrong arms {path}")
    seeds = set(groups["ref64"])
    require(len(seeds) == 64 and all(set(g) == seeds for g in groups.values()), f"Unpaired seeds {path}")
    return obj, groups

def main():
    require(not OUT.exists(), "Output exists; preserve it and do not overwrite.")
    for family in ARMS:
        for i in range(72):
            a, ga = index_bundle(family, i, "stage_a")
            b, gb = index_bundle(family, i, "stage_b")
            require(a["graph_sha256"] == b["graph_sha256"] and a["B_g"] == b["B_g"], "Graph/reference mismatch")
            require(set(ga["ref64"]) == set(gb["ref64"]), "Cross-regime seed mismatch")
            bg = a["B_g"]
            baseline = st.mean(100*(bg-r["R"])/bg for r in ga["ref64"].values())
            for regime, groups in (("ideal", ga), ("assumed_offset", gb)):
                for policy, field in FIELDS.items():
                    ref = groups["ref64"]
                    ref_loss = st.mean(100*(bg-r[field])/bg for r in ref.values())
                    for fmt, runs in groups.items():
                        losses = [100*(bg-r[field])/bg for r in runs.values()]
                        loss = st.mean(losses)
                        row = {
                            "family": family, "graph_index": i,
                            "regime": regime, "policy": policy, "format": fmt,
                            "B_g": bg, "seeds": len(losses),
                            "mean_reference_shortfall_pp": loss,
                            "matched_fp64_shortfall_pp": ref_loss,
                            "quantization_extra_pp": loss-ref_loss,
                            "total_extra_vs_ideal_original_fp64_pp": loss-baseline,
                            "matched_fp64_extra_vs_ideal_original_fp64_pp": ref_loss-baseline,
                        }
                        graph_rows.append(row)
                        lookup[(family, i, regime, policy, fmt)] = row
        print(f"{family}: 72 paired graph-bank bundles PASS", flush=True)

    # Match all 16 previously imported registered HW01 candidate contrasts.
    targets = ("fp5", "int5", "int6")
    checks = []
    def check(family, regime, policy, fmt, reported):
        actual = st.mean(lookup[(family, i, regime, policy, fmt)]["quantization_extra_pp"] for i in range(72))
        require(math.isclose(actual, float(reported), rel_tol=0, abs_tol=1e-8), f"Contrast mismatch {family}/{regime}/{policy}/{fmt}: {actual} vs {reported}")
        checks.append({"family": family, "regime": regime, "policy": policy, "format": fmt,
                       "archived_mean_pp": float(reported), "recomputed_mean_pp": actual, "status": "PASS"})
    for r in csv.DictReader(read_bytes(IDEAL).decode().splitlines()):
        for f in targets:
            if r["contrast"] == f+"-ref64":
                check(r["family"], "ideal", "original", f, r["mean"])
    for name, regime, policy in (("stage_a_certification.json", "ideal", "top16"),
                                  ("stage_b_device_contrasts.json", "assumed_offset", "original")):
        obj = json.loads(read_bytes(SRC/"analysis"/name))
        for r in obj["contrasts"]:
            for f in targets:
                if r["contrast"] == f+"-ref64":
                    check(r["family"], regime, policy, f, r["mean"])
    require(len(checks) == 16, "Registered contrast count mismatch")
    require(len(graph_rows) == 3312, f"Expected 3312 graph-policy rows, got {len(graph_rows)}")

    groups = defaultdict(list)
    for row in graph_rows:
        groups[tuple(row[k] for k in ("family","regime","policy","format"))].append(row)
    summary = []
    sweep = []
    registered = {(r["family"],r["regime"],r["policy"],r["format"]) for r in checks}
    for key, rows in sorted(groups.items()):
        require(len(rows) == 72, "Incomplete group")
        losses = [r["mean_reference_shortfall_pp"] for r in rows]
        q = st.quantiles(losses, n=10, method="inclusive")
        base = dict(zip(("family","regime","policy","format"), key))
        summary.append({
            **base, "graphs": 72,
            "mean_shortfall_pp": st.mean(losses),
            "median_graph_mean_shortfall_pp": st.median(losses),
            "p90_graph_mean_shortfall_pp": q[8],
            "max_graph_mean_shortfall_pp": max(losses),
            "mean_extra_vs_matched_fp64_pp": st.mean(r["quantization_extra_pp"] for r in rows),
            "mean_extra_vs_ideal_original_fp64_pp": st.mean(r["total_extra_vs_ideal_original_fp64_pp"] for r in rows),
            "hw01_registered_relative_contrast": "YES" if key in registered else "NO",
            "scope": "DESCRIPTIVE_NOT_CONFIRMATORY",
        })
        for threshold in THRESHOLDS:
            sweep.append({
                **base, "reference_shortfall_threshold_pp": threshold,
                "graphs_at_or_below_threshold": sum(x <= threshold for x in losses),
                "fraction_of_graph_means_at_or_below_threshold": sum(x <= threshold for x in losses)/72,
                "family_mean_at_or_below_threshold": st.mean(losses) <= threshold,
                "scope": "DESCRIPTIVE_NOT_YIELD_OR_CERTIFICATION",
            })

    OUT.mkdir()
    write_csv(OUT/"graph_quality.csv", graph_rows)
    write_csv(OUT/"family_quality.csv", summary)
    write_csv(OUT/"threshold_sensitivity.csv", sweep)
    write_csv(OUT/"registered_parity.csv", checks)
    lines = ["# QG01: Common-reference quality audit", "",
             "Descriptive offline analysis of 64,512 ideal and 41,472 assumed-offset archived trajectories. Original and top-16 outputs reuse trajectories; they are not independent samples.", "",
             "All 16 previously imported HW01 candidate contrast means reproduced to 1e-8 pp.", "",
             "| Family | Regime | Policy | Format | Mean shortfall (pp) | P90 graph-mean shortfall (pp) | Extra vs ideal original FP64 (pp) |",
             "|---|---|---|---|---:|---:|---:|"]
    for r in summary:
        if r["format"] in ("ref64", *targets):
            lines.append("| {family} | {regime} | {policy} | {format} | {mean_shortfall_pp:.4f} | {p90_graph_mean_shortfall_pp:.4f} | {mean_extra_vs_ideal_original_fp64_pp:.4f} |".format(**r))
    lines += ["", "## Limits", "",
              "- B_g is a fixed best-observed feasible original cut, not a certified optimum.",
              "- P90 and threshold fractions refer to the 72 per-graph means, not individual solver runs or manufacturing yield.",
              "- Threshold sweep is descriptive; no externally justified absolute quality threshold has been frozen.",
              "- Assumed offset data are not physical measurements. Missing arms are not imputed.",
              "- Offset top-16 results and nonregistered arm contrasts are descriptive; no additional confirmatory claim.",
              "- Cross-policy cost optimality is not established; no host/control cost synthesis.",
              "- No new simulations, no changes to old outputs, no measured-device conclusions.", ""]
    (OUT/"RESULTS.md").write_text("\n".join(lines))
    manifest = {"experiment":"QG01", "status":"DESCRIPTIVE_AUDIT_COMPLETE",
                "source_commit":subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"], text=True).strip(),
                "source_hashes":hashes, "script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "graph_policy_rows":len(graph_rows), "registered_parity_checks":len(checks),
                "family_rows":len(summary), "threshold_rows":len(sweep),
                "new_solver_runs":0, "new_eda_runs":0, "absolute_gate_frozen":False}
    (OUT/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    with (OUT/"SHA256SUMS").open("w") as f:
        for p in sorted(OUT.iterdir()):
            if p.name != "SHA256SUMS":
                f.write(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n")
    print((OUT/"RESULTS.md").read_text())
    print("QG01 AUDIT PASS: 16/16 contrast checks; 3312 graph-policy rows; no new simulations")

if __name__ == "__main__":
    main()
