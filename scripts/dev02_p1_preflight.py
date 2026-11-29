#!/usr/bin/env python3
"""DEV02-P1: fixed archived replay, runtime/storage benchmark, offline seed halves.

No new scientific condition. Exactly 19 joint-kernel calls, all pre-existing
graph/format/seed/response keys (graph 000 of each family, replicate 0).
No tuning, no main campaign, no EDA, no physical data.
"""
import csv
import gzip
import hashlib
import json
import math
import os
import platform
import statistics as st
import subprocess
import sys
import tarfile
import tempfile
import time
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
from experiments.biqmac_maxcut import load_rudy
from experiments.fyp_dev02_solver import dev02_representation, solve_joint_buffered
from experiments.fyp_policy_device_20261121 import original_bundle, verify_parity
from experiments.fyp_ideal_sources import solver_seed
from experiments.m1_biqmac_ideal_pilot import beta_from_original_graph
from scripts.qg01_common_reference import index_bundle, hashes as bundle_hashes

OUT=ROOT/"results/dev02_p1_20261129"
QG=ROOT/"results/qg01_20261129"
P0=ROOT/"results/dev02_p0_20261129"
TAR=ROOT/"data/fyp_locked_20261120/sources.tar.gz"
FAMILIES=("ring","torus")
IDEAL=("ref64","fp5","fp6","int5","int6")
OFFSETS={"ring":("ref64","fp5","fp6","int6"),
         "torus":("ref64","fp5","fp6","int5","int6")}
UPDATES=50000
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def payload(obj):
    return (json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def writecsv(p,rows):
    require(bool(rows),"empty output")
    with p.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    require(not OUT.exists(),"Output already exists; do not overwrite")
    require(np.__version__=="2.3.5","NumPy version")
    for directory in (QG,P0):
        subprocess.run(["sha256sum","-c","--quiet","SHA256SUMS"],cwd=directory,check=True)
    p0=json.loads((P0/"manifest.json").read_text())
    require(p0["status"]=="PASS" and p0["joint_kernel_fixture_calls"]==112,"P0 status")
    for p,h in p0["sources_sha256"].items():
        require(sha(ROOT/p)==h,"P0 source changed: "+p)
    qg=json.loads((QG/"manifest.json").read_text())
    require(qg["registered_parity_checks"]==16,"QG status")
    expected_hashes=qg["source_hashes"]
    with (QG/"registered_parity.csv").open(newline="") as f:
        registry=list(csv.DictReader(f))
    require(len(registry)==16,"QG registry count")
    splits=defaultdict(list); replay=[]; samples={}; setup=[]
    source_hashes={str(TAR.relative_to(ROOT)):sha(TAR)}
    def load_checked(f,i,stage):
        obj,groups=index_bundle(f,i,stage)
        p=f"results/fyp_policy_device_20261121/{stage}/{f}/{i:03d}.json.gz"
        require(bundle_hashes[p]==expected_hashes[p],"QG archive hash mismatch: "+p)
        expected_f=FAMILIES.index(f)
        for fmt,records in groups.items():
            require({r["replicate"] for r in records.values()}==set(range(64)),"replicate coverage")
            for seed,r in records.items():
                require(seed==solver_seed("main",expected_f,i,r["replicate"]),"seed registry mismatch")
        return obj,groups
    # All 144 graph pairs, offline only: fixed even/odd replicate split.
    for fi,f in enumerate(FAMILIES):
        for i in range(72):
            a,ga=load_checked(f,i,"stage_a")
            b,gb=load_checked(f,i,"stage_b")
            require(a["graph_sha256"]==b["graph_sha256"] and a["B_g"]==b["B_g"],"reference mismatch")
            require(set(ga["ref64"])==set(gb["ref64"]),"paired seeds mismatch")
            bg=a["B_g"]
            for c in registry:
                if c["family"]!=f: continue
                groups=ga if c["regime"]=="ideal" else gb
                field="R" if c["policy"]=="original" else "buffer_best_original_cut"
                fmt=c["format"]
                ref=groups["ref64"]; candidate=groups[fmt]
                by_half=[[],[]]
                for seed,r in ref.items():
                    rr=candidate[seed]
                    require(rr["replicate"]==r["replicate"],"replicate mismatch")
                    by_half[r["replicate"]%2].append(100*(r[field]-rr[field])/bg)
                require(all(len(h)==32 for h in by_half),"half count")
                even,odd=map(st.mean,by_half)
                key=(f,c["regime"],c["policy"],fmt)
                splits[key].append({"family":f,"regime":c["regime"],"policy":c["policy"],"format":fmt,
                                    "graph_index":i,"even_mean_pp":even,"odd_mean_pp":odd,
                                    "even_minus_odd_pp":even-odd,"full_mean_pp":(even+odd)/2})
            if i==0: samples[f]=(a,ga,b,gb)
        print(f"{f}: 72 archived graph pairs checked; offline halves complete",flush=True)
    summary=[]
    for c in registry:
        key=tuple(c[k] for k in ("family","regime","policy","format"))
        rows=splits[key]; require(len(rows)==72,"graph coverage")
        ev=st.mean(r["even_mean_pp"] for r in rows); od=st.mean(r["odd_mean_pp"] for r in rows)
        full=st.mean(r["full_mean_pp"] for r in rows)
        require(math.isclose(full,float(c["recomputed_mean_pp"]),rel_tol=0,abs_tol=1e-8),"QG contrast parity")
        dif=[r["even_minus_odd_pp"] for r in rows]
        summary.append(dict(zip(("family","regime","policy","format"),key)) |
                       {"graphs":72,"seeds_per_half":32,"even_mean_pp":ev,"odd_mean_pp":od,
                        "full_mean_pp":full,"even_minus_odd_pp":ev-od,
                        "graph_half_difference_rms_pp":math.sqrt(st.mean(x*x for x in dif)),
                        "scope":"DESCRIPTIVE_SAME_GRAPH_BANKS_NOT_INDEPENDENT_VALIDATION"})
    # Replay exactly frozen keys. Source tar extracted only to a temporary directory.
    with tempfile.TemporaryDirectory(prefix="dev02-p1-") as d, tarfile.open(TAR,"r:gz") as tf:
        for fi,f in enumerate(FAMILIES):
            a,ga,b,gb=samples[f]
            member=f"{f}/000.rudy"
            path=Path(d)/f"{f}.rudy"
            path.write_bytes(tf.extractfile(member).read())
            graph=load_rudy(path)
            require(graph.n==100 and graph.sha256==a["graph_sha256"],"graph source")
            manifest,legacy=original_bundle(fi,0)
            require(manifest["graph_sha256"]==graph.sha256 and manifest["B_g"]==a["B_g"],"legacy source")
            prior={(r["representation"],r["seed"]):r for r in legacy}
            archive=f"results/fyp_ideal_20261120/raw_archives/generated-{f}-000-011.tar.gz"
            source_hashes[archive]=sha(ROOT/archive)
            offsets=np.asarray(b["offsets"],dtype=np.float64)
            require(hashlib.sha256(offsets.tobytes()).hexdigest()==b["offset_bank_sha256"],"bank SHA")
            seed=solver_seed("main",fi,0,0)
            beta=beta_from_original_graph(graph)
            reps={}
            for fmt in IDEAL:
                t=time.perf_counter()
                reps[fmt]=dev02_representation(graph,fmt)
                setup.append({"family":f,"format":fmt,"representation_setup_wall_s":time.perf_counter()-t})
            for stage,groups,formats,delta in (("stage_a",ga,IDEAL,None),
                                                 ("stage_b",gb,OFFSETS[f],offsets)):
                for fmt in formats:
                    old=groups[fmt][seed]
                    t=time.perf_counter(); cpu=time.process_time()
                    new=solve_joint_buffered(graph,reps[fmt],beta,UPDATES,seed,
                                              source_rep=reps["ref64"],offsets=delta)
                    cpu_s=time.process_time()-cpu; wall=time.perf_counter()-t
                    extras={"representation","replicate","source_record_sha256"} if stage=="stage_a" else {"representation","replicate"}
                    require(new=={k:v for k,v in old.items() if k not in extras},
                            f"Full archive output mismatch {f}/{stage}/{fmt}")
                    if stage=="stage_a":
                        orig=prior[fmt,seed]
                        require(old["source_record_sha256"]==orig["record_sha256"],"legacy record digest")
                        verify_parity(new,orig,(f,fmt,0))
                    encoded=payload({"representation":fmt,"replicate":0,**new})
                    replay.append({"family":f,"index":0,"stage":stage,"format":fmt,"replicate":0,"seed":seed,
                                   "updates":UPDATES,"wall_s":wall,"cpu_s":cpu_s,
                                   "json_bytes":len(encoded),"standalone_gzip_bytes":len(gzip.compress(encoded,compresslevel=6,mtime=0)),
                                   "full_archive_parity":"PASS","original_legacy_parity":"PASS" if stage=="stage_a" else "NA"})
                    print(f"REPLAY PASS {f}/{stage}/{fmt}: {wall:.3f}s",flush=True)
    require(len(replay)==19 and len(summary)==16,"scope mismatch")
    # Rough planning estimates, no concurrency or job-allocation promise.
    estimates=[]
    for f in FAMILIES:
        r=[x for x in replay if x["family"]==f]
        wall=st.mean(x["wall_s"] for x in r)
        cpu=st.mean(x["cpu_s"] for x in r)
        js=st.mean(x["json_bytes"] for x in r)
        gz=st.mean(x["standalone_gzip_bytes"] for x in r)
        for regimes in (2,3,4):
            # Per family 72 graphs, 64 seeds, 7 formats; 5 ideal arms potentially reusable.
            total=72*64*7*regimes
            reuse=72*64*5
            n=total-reuse
            estimates.append({"family":f,"regimes":regimes,"condition_trajectories":total,
                              "potentially_reusable_ideal":reuse,"remaining_if_reused":n,
                              "mean_sample_wall_s":wall,"mean_sample_cpu_s":cpu,
                              "estimated_remaining_cpu_hours":n*cpu/3600,
                              "estimated_remaining_serial_wall_hours":n*wall/3600,
                              "estimated_remaining_raw_MiB":n*js/2**20,
                              "estimated_remaining_standalone_gzip_MiB":n*gz/2**20,
                              "scope":"INDICATIVE_19_ARCHIVED_REPLAYS_NOT_JOINT_MEASURED_OR_FP4_INT4_BENCHMARK"})
    OUT.mkdir()
    for name,rows in (("replay.csv",replay),("representation_setup.csv",setup),
                      ("split_half_graph.csv",[r for v in splits.values() for r in v]),
                      ("split_half_summary.csv",summary),("resource_estimate.csv",estimates)):
        writecsv(OUT/name,rows)
    lines=["# DEV02-P1 — bounded archive replay and resource audit","",
           "PASS: 19 archived N=100 trajectory keys, 50,000 attempts each; 10 ideal (also original legacy parity) and 9 assumed-offset. All full stage archive output comparisons passed.",
           "Offline split-half: even vs odd registered replicate indices, 32 each per graph; 16 QG01 contrasts across 144 existing graph-bank pairs. All full means reproduced within 1e-8 pp. Descriptive only; no new scientific conditions.","",
           "| Family | Regimes | Remaining if ideal reused | Estimated CPU hours | Estimated standalone gzip MiB |",
           "|---|---:|---:|---:|---:|"]
    for r in estimates:
        lines.append("| {family} | {regimes} | {remaining_if_reused} | {estimated_remaining_cpu_hours:.2f} | {estimated_remaining_standalone_gzip_MiB:.2f} |".format(**r))
    lines += ["","Estimates use only one graph and seed per family, observed archived-format execution on this host; FP4/INT4 and measured joint gains not benchmarked. Standalone gzip estimates differ from actual sharded compression; metadata, graph setup, queue, IO, analysis, parallel scaling and memory overhead not included. No measured runtime bound or scheduling authorization.",
              "Split halves share graphs and banks; no independent population validation, no change of sample size justified by this retrospective check. Main protocol and empirical input remain unfrozen. No new scientific trajectories or EDA; 19 engineering replays only.",""]
    (OUT/"RESULTS.md").write_text("\n".join(lines))
    m={"status":"PASS","scope":"ARCHIVED_REPLAY_ONLY","source_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
       "python":sys.version,"numpy":np.__version__,"host":platform.node(),"platform":platform.platform(),
       "cpu_affinity_count":len(os.sched_getaffinity(0)) if hasattr(os,"sched_getaffinity") else None,
       "source_hashes":source_hashes|bundle_hashes,
       "p0_manifest_sha256":sha(P0/"manifest.json"),"qg_manifest_sha256":sha(QG/"manifest.json"),
       "script_sha256":sha(Path(__file__)),"p0_source_hashes_verified":p0["sources_sha256"],
       "engineering_replays":19,"scientific_campaign_runs":0,"eda_runs":0,
       "split_half_contrasts":16,"graph_pairs":144,"protocol_frozen":False,"physical_data_used":False}
    (OUT/"manifest.json").write_text(json.dumps(m,indent=2)+"\n")
    with (OUT/"SHA256SUMS").open("w") as f:
        for p in sorted(OUT.iterdir()):
            if p.name!="SHA256SUMS": f.write(f"{sha(p)}  {p.name}\n")
    print((OUT/"RESULTS.md").read_text())
    print("DEV02-P1 PASS")
if __name__=="__main__":
    main()
