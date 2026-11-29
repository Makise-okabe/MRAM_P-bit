#!/usr/bin/env python3
"""PRED01: fixed retrospective predictive audit; no trajectory generation."""
import csv, gzip, hashlib, json, math, statistics as st, subprocess, sys, tarfile, tempfile
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.biqmac_maxcut import load_rudy
from experiments.m1_biqmac_ideal_pilot import beta_from_original_graph
from experiments.m1_biqmac_reference_quality_gate import schedule_beta

OUT=ROOT/"results/pred01_20261129"
QG=ROOT/"results/qg01_20261129"
BANK=ROOT/"results/fyp_policy_device_20261121/stage_b"
TAR=ROOT/"data/fyp_locked_20261120/sources.tar.gz"
FAMILIES=("ring","torus")
STEPS=(4999,14999,29999,49999)
FEATURES=("logit_rms","expected_offset_ratio","weak_logit_fraction",
          "expected_probability_mae","log_dynamic_range")
BANK_FEATURES=("bank_offset_ratio","bank_weak_fraction","bank_probability_mae")
hashes={}
def require(x,msg):
    if not x: raise RuntimeError(msg)
def digest(p):
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    hashes[str(p.relative_to(ROOT))]=h
    return h
def readcsv(p):
    digest(p)
    with p.open(newline="") as f: return list(csv.DictReader(f))
def writecsv(p, rows):
    require(len(rows)>0,"Empty output "+str(p))
    with p.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
def sigmoid(x):
    return 1/(1+np.exp(-np.clip(x,-60,60)))
def splitkey(f,i):
    return hashlib.sha256(f"PRED01-20261129:{f}:{i}".encode()).hexdigest()

def fit_predict(train,test,feature):
    # Family intercepts; a single shared slope on within-family centered feature.
    # All centering and scale fitted exclusively using current training fold.
    means={}
    for f in FAMILIES:
        g=[r for r in train if r["family"]==f]
        require(len(g)>0,"Empty training family")
        means[f]=(st.mean(r["target"] for r in g),
                  st.mean(r[feature] for r in g) if feature else 0.)
    if feature:
        x=np.array([r[feature]-means[r["family"]][1] for r in train])
        y=np.array([r["target"]-means[r["family"]][0] for r in train])
        sd=float(np.sqrt(np.mean(x*x)))
        if sd<=1e-14: slope=0.
        else:
            z=x/sd
            # Fixed ridge penalty equivalent to 5 standardized observations.
            slope=float(np.dot(z,y)/(np.dot(z,z)+5))/sd
    else: slope=0.
    return np.array([means[r["family"]][0]+slope*((r[feature]-means[r["family"]][1]) if feature else 0) for r in test]), slope

def scores(y,p):
    e=np.asarray(p)-np.asarray(y)
    return float(np.sqrt(np.mean(e*e))),float(np.mean(np.abs(e)))

def main():
    require(not OUT.exists(),"Output exists; do not overwrite")
    subprocess.run(["sha256sum","-c","--quiet","SHA256SUMS"],cwd=QG,check=True)
    q=readcsv(QG/"graph_quality.csv")
    qmap={(r["family"],int(r["graph_index"]),r["regime"],r["policy"],r["format"]):r for r in q}
    require(len(qmap)==3312 and len(q)==3312,"QG01 row mismatch")
    # Fixed static Rademacher probes, common across all graphs, independent of solver RNG.
    rng=np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence([20261129,941])))
    base=(2*rng.integers(0,2,size=(128,100))-1).astype(float)
    spins=np.concatenate([base,-base],axis=0)
    offsets_grid=-0.8+(np.arange(16)+0.5)*1.6/16
    split={}
    for family in FAMILIES:
        order=sorted(range(72),key=lambda i:splitkey(family,i))
        for k,i in enumerate(order):
            split[family,i]=("development",k%4) if k<48 else ("heldout",-1)
    rows=[]
    digest(TAR)
    expected={f"{f}/{i:03d}.rudy" for f in FAMILIES for i in range(72)}
    with tempfile.TemporaryDirectory(prefix="pred01-") as temp, tarfile.open(TAR,"r:gz") as tf:
        members=tf.getmembers()
        require(len(members)==144 and {m.name for m in members}==expected and all(m.isfile() for m in members),"Frozen graph archive mismatch")
        for family in FAMILIES:
            for i in range(72):
                rel=f"{family}/{i:03d}.rudy"
                path=Path(temp)/rel
                path.parent.mkdir(exist_ok=True)
                data=tf.extractfile(rel).read()
                path.write_bytes(data)
                graph=load_rudy(path)
                p=BANK/family/f"{i:03d}.json.gz"
                digest(p)
                bank=json.loads(gzip.decompress(p.read_bytes()))
                require(bank["family"]==family and bank["index"]==i and bank["status"]=="COMPLETE","Bank identity")
                require(graph.sha256==bank["graph_sha256"] and graph.n==100,"Graph SHA mismatch")
                require(bank["gain"]==1 and bank["offset_halfspan"]==0.8,"Wrong response")
                delta=np.asarray(bank["offsets"],dtype=np.float64)
                require(delta.shape==(100,) and np.all(np.abs(delta)<=0.8),"Invalid offset")
                require(hashlib.sha256(delta.tobytes()).hexdigest()==bank["offset_bank_sha256"],"Bank hash mismatch")
                J=np.zeros((100,100))
                for u,v,w in graph.edges:
                    J[u,v]=J[v,u]=-float(w)
                require(np.all(np.diag(J)==0),"Diagonal")
                beta=beta_from_original_graph(graph)
                H=spins@J.T
                x=np.stack([2*schedule_beta(beta,"linear",t,50000)*H for t in STEPS])
                rms=float(np.sqrt(np.mean(x*x)))
                require(rms>0,"Zero field")
                prob=sigmoid(x)
                expected_mae=st.mean(float(np.mean(np.abs(sigmoid(x+d)-prob))) for d in offsets_grid)
                weights=np.abs(J[np.triu_indices(100,1)])
                weights=weights[weights>0]
                q05,q95=np.quantile(weights,[0.05,0.95])
                def get(regime,fmt):
                    return qmap[family,i,regime,"original",fmt]
                def loss(regime,fmt):
                    r=get(regime,fmt)
                    require(int(r["B_g"])==bank["B_g"] and int(r["seeds"])==64,"QG reference mismatch")
                    return float(r["mean_reference_shortfall_pp"])
                def quant_change(fmt):
                    return ((loss("assumed_offset",fmt)-loss("assumed_offset","ref64"))-
                            (loss("ideal",fmt)-loss("ideal","ref64")))
                d=loss("assumed_offset","ref64")-loss("ideal","ref64")
                z=quant_change("fp5")
                pair=z-quant_change("int6")
                role,fold=split[family,i]
                row={"family":family,"graph_index":i,"split":role,"fold":fold,
                     "graph_sha256":graph.sha256,"bank_sha256":bank["offset_bank_sha256"],
                     "beta0":beta,"logit_rms":rms,"expected_offset_ratio":0.8/math.sqrt(3)/rms,
                     "weak_logit_fraction":float(np.mean(np.abs(x)<=0.8)),
                     "expected_probability_mae":expected_mae,
                     "log_dynamic_range":float(np.log(q95/q05)),
                     "bank_offset_ratio":float(np.sqrt(np.mean(delta*delta)))/rms,
                     "bank_weak_fraction":float(np.mean(np.abs(x)<=np.abs(delta))),
                     "bank_probability_mae":float(np.mean(np.abs(sigmoid(x+delta)-prob))),
                     "target":d,"fp5_quantization_interaction_pp":z,
                     "fp5_minus_int6_interaction_pp":pair}
                require(all(math.isfinite(row[k]) for k in (*FEATURES,*BANK_FEATURES,"target")),"Nonfinite feature")
                rows.append(row)
            print(f"{family}: 72 source/bank hash checks and feature rows PASS",flush=True)
    require(len(rows)==144,"Wrong graph count")
    dev=[r for r in rows if r["split"]=="development"]
    test=[r for r in rows if r["split"]=="heldout"]
    require(len(dev)==96 and len(test)==48,"Split mismatch")
    # Offset ratio and RMS are monotonic transforms; do not combine correlated features.
    # Choose only among a family-only baseline and single-feature models in 4-fold development CV.
    cvrows=[]; held=[]; predictions=[]; chosen={}
    for track,features in (("graph_only",FEATURES),("known_bank",FEATURES+BANK_FEATURES)):
        candidates=(None,*features)
        cv={}
        for feat in candidates:
            truth=[]; pred=[]
            for k in range(4):
                tr=[r for r in dev if r["fold"]!=k]
                va=[r for r in dev if r["fold"]==k]
                p,_=fit_predict(tr,va,feat)
                truth.extend(r["target"] for r in va)
                pred.extend(p)
            rmse,mae=scores(truth,pred)
            cv[feat]=rmse
            cvrows.append({"track":track,"feature":feat or "family_only","cv_rmse_pp":rmse,"cv_mae_pp":mae})
        # Baseline wins ties. No held-out feature selection.
        winner=min(candidates,key=lambda f:cv[f])
        chosen[track]=winner or "family_only"
        base,_=fit_predict(dev,test,None)
        fit,slope=fit_predict(dev,test,winner)
        for r,p,b in zip(test,fit,base):
            predictions.append({"track":track,"family":r["family"],"graph_index":r["graph_index"],
                                "observed_device_change_pp":r["target"],"family_baseline_pp":b,
                                "prediction_pp":p,"chosen_feature":chosen[track]})
        for f in ("pooled",*FAMILIES):
            ix=[j for j,r in enumerate(test) if f=="pooled" or r["family"]==f]
            y=[test[j]["target"] for j in ix]
            br,bm=scores(y,base[ix]); pr,pm=scores(y,fit[ix])
            held.append({"track":track,"family":f,"n":len(ix),"selected_feature":chosen[track],
                         "slope_pp_per_feature_unit":slope,
                         "baseline_rmse_pp":br,"model_rmse_pp":pr,
                         "baseline_mae_pp":bm,"model_mae_pp":pm,
                         "rmse_improvement_pct":100*(1-pr/br) if br else "",
                         "rmse_improved":bool(pr<br),"mae_improved":bool(pm<bm)})
    diagnostics=[]
    for f in FAMILIES:
        rr=[r for r in rows if r["family"]==f]
        for endpoint in ("target","fp5_quantization_interaction_pp","fp5_minus_int6_interaction_pp"):
            v=[r[endpoint] for r in rr]; mean=st.mean(v); sd=st.stdev(v); se=sd/math.sqrt(len(v))
            diagnostics.append({"family":f,"endpoint":endpoint,"n":len(v),"mean_pp":mean,
                                "sd_pp":sd,"se_pp":se,"normal_approx_low_pp":mean-1.96*se,
                                "normal_approx_high_pp":mean+1.96*se,
                                "scope":"DESCRIPTIVE_UNADJUSTED; torus FP5-INT6 not registered"})
    # Analytic datapath replication sensitivity, one-copy triangular memory.
    hw={r["format"]:r for r in readcsv(ROOT/"results/hw02a_20261129/hardware_summary.csv")}
    a5=float(hw["fp5"]["logic_area_um2"]); a6=float(hw["int6"]["logic_area_um2"])
    b5=int(hw["fp5"]["dense_triangular_bits"]); b6=int(hw["int6"]["dense_triangular_bits"])
    require((a5-a6,b6-b5)==(32,4950),"HW01 mismatch")
    replication=[]
    for P in (1,2,4,8,16,32,100):
        for a in (0,0.005,0.01,0.05,0.1,0.25,0.5,1,2):
            c5=P*a5+a*b5; c6=P*a6+a*b6
            replication.append({"datapaths":P,"assumed_area_per_bit_um2":a,
                                "fp5_proxy_um2":c5,"int6_proxy_um2":c6,
                                "fp5_minus_int6_um2":c5-c6,"break_even_bit_area_um2":P*(a5-a6)/(b6-b5),
                                "lower_proxy":"fp5" if c5<c6 else "int6" if c6<c5 else "tie"})
    OUT.mkdir()
    for name,data in (("features_and_targets.csv",rows),("development_cv.csv",cvrows),
                      ("heldout_metrics.csv",held),("heldout_predictions.csv",predictions),
                      ("descriptive_interactions.csv",diagnostics),("replication_sensitivity.csv",replication)):
        writecsv(OUT/name,data)
    primary=[r for r in held if r["track"]=="graph_only"]
    success=all(r["rmse_improved"] for r in primary) and primary[0]["mae_improved"]
    lines=["# PRED01: retrospective prediction audit","",
           "Primary endpoint: FP64 device-induced reference shortfall change under assumed persistent U[-0.8,0.8] offsets; gain=1. Original output policy.",
           "96 development graphs; 48 fixed held-out graphs (24 per family). Four-fold development-only selection of baseline or single-feature model.",
           "Static independent spin probes, normalized logits at actual four anneal checkpoint betas; no solver trajectories. Equal checkpoint weighting, not actual trajectory occupation.",
           "Primary graph-only features integrate over the assumed offset distribution; secondary known-bank track uses the exact supplied bank.",
           "Held-out split is retrospective because previous full-ensemble results were inspected; not independent external validation.","",
           "| Track | Family | Selected feature | Baseline RMSE (pp) | Model RMSE (pp) | Baseline MAE (pp) | Model MAE (pp) |",
           "|---|---|---|---:|---:|---:|---:|"]
    for r in held:
        lines.append("| {track} | {family} | {selected_feature} | {baseline_rmse_pp:.5f} | {model_rmse_pp:.5f} | {baseline_mae_pp:.5f} | {model_mae_pp:.5f} |".format(**r))
    lines += ["",f"Prespecified descriptive improvement screen: {'MET' if success else 'NOT MET'} (strict RMSE improvement pooled and in both families, plus pooled MAE improvement). This is not a significance test.",
              "", "## Interpretation boundaries","",
              "- No tuning after held-out evaluation; a negative result is retained.",
              "- Device variation is assumed, not measured; one bank per graph prevents separating graph and bank variance.",
              "- Family intercepts remove the simplest between-family distinction; within-family prediction is required.",
              "- Static fields are not the visited-state distribution, and probability distortion does not guarantee solution-quality distortion.",
              "- No energy-ranking or trajectory-derived features in this first bounded audit; these are deferred rather than selected after seeing test scores.",
              "- FP5 quantization interaction and matched FP5-minus-INT6 interaction in both families are descriptive only; torus INT6 is an unregistered arm.",
              "- No claim of a precision predictor from the FP64 target alone.",
              "- Hardware replication sensitivity assumes linear mapped logic and shared triangular storage; no parallel control/access or memory macro.",
              "- All 144 graphs and 144 banks matched archived source hashes. No new solver or EDA runs.", ""]
    (OUT/"RESULTS.md").write_text("\n".join(lines))
    manifest={"experiment":"PRED01","source_commit":subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip(),
              "source_hashes":hashes,"script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "numpy_version":np.__version__,"development":96,"heldout":48,"folds":4,
              "split_seed_label":"PRED01-20261129","probe_seed":[20261129,941],
              "static_spin_states":256,"anneal_step_indices":STEPS,"offset_midpoint_nodes":16,
              "chosen_features":chosen,"primary_screen_met":success,"new_solver_runs":0,"new_eda_runs":0}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    with (OUT/"SHA256SUMS").open("w") as f:
        for p in sorted(OUT.iterdir()):
            if p.name!="SHA256SUMS": f.write(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n")
    print((OUT/"RESULTS.md").read_text())
    print("PRED01 AUDIT COMPLETE; 144 graphs; 0 new trajectories")

if __name__=="__main__": main()
