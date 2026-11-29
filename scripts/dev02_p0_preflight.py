#!/usr/bin/env python3
"""DEV02-P0: deterministic tiny-fixture verification only; not scientific runs."""
import csv
import hashlib
import json
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.biqmac_maxcut import load_rudy
from experiments.fyp_dev02_solver import FORMATS, dev02_representation, solve_joint_buffered
from experiments.fyp_output_device_solver import solve_offset_buffered
from experiments.fyp_tail_probe import solve_buffered
from experiments.fyp_ideal_solver import representation, solve_logged
from experiments.fyp_first_block_20261120 import hex_state
from experiments.m1_precision_codebooks import levels, scalar_quantize
from experiments.m1_biqmac_ideal_pilot import beta_from_original_graph

OUT=ROOT/"results/dev02_p0_20261129"
STEPS=128
CHECKS=tuple(range(1,STEPS+1))
FIXTURES={
    "signed_dense":"4 6\n1 2 17\n1 3 -3\n1 4 1\n2 3 9\n2 4 -21\n3 4 6\n",
    "signed_sparse":"5 5\n1 2 101\n2 3 -7\n3 4 1\n4 5 29\n1 5 -53\n",
}
def require(ok,msg):
    if not ok: raise AssertionError(msg)

def independent_levels(fmt):
    w=int(fmt[-1])
    if fmt.startswith("int"):
        return list(range(1<<(w-1)))
    e,m={4:(2,1),5:(2,2),6:(3,2)}[w]
    bias=(1<<(e-1))-1
    return [math.ldexp(k/(1<<m),1-bias) if j==0 else math.ldexp(1+k/(1<<m),j-bias)
            for j in range(1<<e) for k in range(1<<m)]

def codebook_checks():
    count=0
    for fmt in FORMATS[1:]:
        fam="fp" if fmt.startswith("fp") else "int"; w=int(fmt[-1])
        lv=independent_levels(fmt)
        require(len(lv)==1<<(w-1),"code count")
        if fam=="fp": require(list(levels(w))==lv,"FP levels")
        for scale in (0.25,1.,8.):
            values=list(lv)+[(a+b)/2 for a,b in zip(lv,lv[1:])]+[lv[-1]*2]
            for x in values:
                expected=min(range(len(lv)), key=lambda k:(abs(x-lv[k]),k%2))
                for sign in (-1,1):
                    require(scalar_quantize(sign*x*scale,fam,w,scale)==sign*lv[expected]*scale,
                            f"codebook {fmt}/{x}/{scale}")
                    count+=1
    return count

def oracle(graph,rep,beta,seed,gains,offsets):
    # Independent direct recomputation: no field or energy caches, no buffer.
    rng=random.Random(seed)
    s=[1 if rng.randrange(2) else -1 for _ in range(graph.n)]
    def energy():
        return -sum(q*s[i]*s[j] for i,j,q in rep["edges"])
    def cut():
        return sum(int(w) for i,j,w in graph.edges if s[i]!=s[j])
    best=energy(); returned=hex_state(s); r=cut(); flips=0
    states=[]
    for t in range(STEPS):
        i=rng.randrange(graph.n); u=rng.random()
        h=sum(q*s[v] if i==a else q*s[a] if i==v else 0.0
              for a,v,q in rep["edges"])
        b=beta*(0.5+1.5*t/(STEPS-1))
        z=(2*b*h)*gains[i]+offsets[i]
        p=1/(1+math.exp(-z)) if z>=0 else math.exp(z)/(1+math.exp(z))
        new=1 if u<p else -1
        flips+=int(new!=s[i]); s[i]=new
        e=energy()
        if e<best:
            best=e; returned=hex_state(s); r=cut()
        states.append(hex_state(s))
    return states,returned,r,best,flips

def run():
    require(not OUT.exists(),"Output exists; refuse overwrite")
    ncode=codebook_checks()
    print(f"CODEBOOK PASS: {ncode} signed level/tie/saturation checks",flush=True)
    rows=[]; invalid=0
    with tempfile.TemporaryDirectory() as d:
        for name,txt in FIXTURES.items():
            path=Path(d)/name; path.write_text(txt); g=load_rudy(path)
            beta=beta_from_original_graph(g)
            ref=dev02_representation(g,"ref64")
            ones=[1.]*g.n; zeros=[0.]*g.n
            gain=[0.8+0.1*i for i in range(g.n)]
            off=[(-1)**i*(0.13+0.04*i) for i in range(g.n)]
            for fmt in FORMATS:
                rep=dev02_representation(g,fmt)
                if fmt not in ("fp4","int4"):
                    require(rep==representation(g,fmt),"legacy representation parity")
                for seed in (19,73):
                    args=dict(source_rep=ref,checkpoints=CHECKS)
                    for mode,gs,ds in (("ideal",ones,zeros),("offset_only",ones,off),
                                       ("gain_only",gain,zeros),("joint",gain,off)):
                        a=solve_joint_buffered(g,rep,beta,STEPS,seed,gains=gs,offsets=ds,**args)
                        expected=oracle(g,rep,beta,seed,gs,ds)
                        actual=([x["current_state_hex"] for x in a["checkpoints"]],
                                a["returned_state_hex"],a["R"],a["returned_represented_energy"],a["actual_flips"])
                        require(actual==expected,f"direct oracle mismatch {name}/{fmt}/{seed}/{mode}")
                        if mode in ("ideal","offset_only"):
                            old=solve_offset_buffered(g,rep,beta,STEPS,seed,offsets=ds,**args)
                            require(a==old,"offset-kernel full-output mismatch")
                        if mode=="ideal":
                            old=solve_buffered(g,rep,beta,STEPS,seed,**args)
                            require(a==old,"ideal-buffer full-output mismatch")
                            old=solve_logged(g,rep,beta,STEPS,seed,**args)
                            require(all(a[k]==v for k,v in old.items()),"ideal logged output mismatch")
                        rows.append({"fixture":name,"format":fmt,"seed":seed,"mode":mode,
                                     "updates":STEPS,"direct_oracle":"PASS",
                                     "legacy_offset_parity":"PASS" if mode in ("ideal","offset_only") else "NA",
                                     "legacy_ideal_parity":"PASS" if mode=="ideal" else "NA"})
            bad=dict(ref); bad["adjacency"]=[list(row) for row in ref["adjacency"]]
            bad["adjacency"][0]=bad["adjacency"][0][1:]
            for kw in ({"gains":[1.]},{"gains":[0.]*g.n},{"gains":[float("nan")]*g.n},
                       {"offsets":[0.]},{"offsets":[float("inf")]*g.n},{"rep":bad}):
                rep2=kw.get("rep",ref); params={k:v for k,v in kw.items() if k!="rep"}
                try:
                    solve_joint_buffered(g,rep2,beta,STEPS,19,checkpoints=CHECKS,**params)
                except ValueError: invalid+=1
                else: raise AssertionError("invalid input accepted")
            print(f"{name}: all seven formats, four response modes PASS",flush=True)
    require(len(rows)==112 and invalid==12,"test count")
    OUT.mkdir()
    with (OUT/"verification.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    sources=("experiments/fyp_dev02_solver.py","experiments/fyp_output_device_solver.py",
             "experiments/fyp_ideal_solver.py","experiments/fyp_tail_probe.py",
             "experiments/fyp_first_block_20261120.py","experiments/m1_precision_codebooks.py",
             "experiments/m1_coupling_formats.py","experiments/m1_biqmac_ideal_pilot.py",
             "experiments/m1_biqmac_reference_quality_gate.py","experiments/biqmac_maxcut.py",
             "experiments/m0_ising_math.py","scripts/dev02_p0_preflight.py")
    manifest={"status":"PASS","scope":"TINY_SYNTHETIC_FIXTURES_ONLY",
              "source_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
              "sources_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
              "fixtures":FIXTURES,"codebook_checks":ncode,"joint_kernel_fixture_calls":len(rows),
              "offset_parity_checks":56,"ideal_buffer_parity_checks":28,"ideal_logged_parity_checks":28,
              "invalid_input_checks":invalid,"scientific_campaign_runs":0,"eda_runs":0,
              "physical_data_used":False,"protocol_frozen":False}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    (OUT/"RESULTS.md").write_text("# DEV02-P0 tiny-fixture preflight\n\n"
        f"PASS: {ncode} codebook checks; 112 candidate-kernel fixture calls (128 updates each); "
        "56 full-output offset-kernel parity comparisons; 28 ideal-buffer and 28 ideal-logged parity comparisons; "
        "12 invalid-input rejection checks. Independent direct recomputation compares every state and retained objective.\n\n"
        "No registered scientific trajectories, no measured device data, no EDA. "
        "No full-scale runtime benchmark, archived N=100 replay, empirical bank validation or protocol freeze yet.\n")
    with (OUT/"SHA256SUMS").open("w") as f:
        for p in sorted(OUT.iterdir()):
            if p.name!="SHA256SUMS": f.write(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n")
    print((OUT/"RESULTS.md").read_text())
    print("DEV02-P0 PASS")
if __name__=="__main__":
    run()
