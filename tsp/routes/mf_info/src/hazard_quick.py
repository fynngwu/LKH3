#!/usr/bin/env python3
"""Quick M-F analysis from LKH TRACE_LEVEL=2 logs (session handoff block).
Parses per-trial costs, estimates improvement hazars, held-out predictive test,
and replica overlap / occupation entropy on final tours."""
import json, re, math, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT/"tsp"/"routes"/"mf_info"/"data"
sys.path.insert(0, str(ROOT/"tsp"))
import harness
RE_I = re.compile(r"^\*\s+(\d+):\s+Cost = (\d+).*?Time = ([0-9.]+) sec")
RE_F = re.compile(r"^\s{2,}(\d+):\s+Cost = (\d+).*?Time = ([0-9.]+) sec")
RE_P = re.compile(r"Preprocessing time = ([0-9.]+) sec")

def parse(tag, inst):
    runs=[]
    for log in sorted((DATA/"logs"/tag/inst).glob("seed*/solver.log")):
        seed=int(log.parent.name.replace("seed",""))
        ev={}
        for line in log.read_text(errors="replace").splitlines():
            m=RE_I.match(line)
            if m: ev[int(m.group(1))]=(int(m.group(2)),1); continue
            m=RE_F.match(line)
            if m: ev.setdefault(int(m.group(1)),(int(m.group(2)),0))
        if not ev: continue
        T=max(ev); costs=np.full(T,np.nan); imp=np.zeros(T,dtype=int)
        for t,(c,i) in ev.items():
            if t<=T: costs[t-1]=c; imp[t-1]=i
        ok=~np.isnan(costs)
        runs.append({"seed":seed,"T":T,"costs":costs,"impr":imp,"ok":ok,"preproc":float(RE_P.search(log.read_text(errors='replace')).group(1))})
    return runs

def gap_seq(r):
    g=0; gaps=[]
    for t in range(r["T"]):
        g = 0 if r["impr"][t] else g+1
        gaps.append(g)
    return np.array(gaps)

EDGES=[0,1,2,4,8,16,32,64,128,256,512,1024,10**9]
def binh(x):
    for k in range(1,len(EDGES)):
        if x<EDGES[k]: return k-1
    return len(EDGES)-2
GEDGES=[0,1,2,4,8,16,32,64,128,10**9]
def gbin(x):
    for k in range(1,len(GEDGES)):
        if x<GEDGES[k]: return k-1
    return len(GEDGES)-2

def fit_hazard(runs, mode):
    nb = len(EDGES)-1 if mode=="trial" else len(GEDGES)-1
    ev=np.zeros(nb); at=np.zeros(nb)
    for r in runs:
        g=gap_seq(r)
        for t in range(r["T"]):
            k = binh(t) if mode=="trial" else gbin(g[t])
            at[k]+=1; ev[k]+=r["impr"][t]
    p=(ev+0.5)/(at+1.0)
    return p, ev, at

def logloss(runs, p, mode):
    ll=0.0; n=0
    for r in runs:
        g=gap_seq(r)
        for t in range(r["T"]):
            k = binh(t) if mode=="trial" else gbin(g[t])
            q=min(max(p[k],1e-6),1-1e-6)
            ll += math.log(q) if r["impr"][t] else math.log(1-q); n+=1
    return ll, n

def boot_ci(runs, mode, B=1000, seed=7):
    rng=np.random.default_rng(seed); vals=[]
    n=len(runs)
    for _ in range(B):
        idx=rng.integers(0,n,n)
        p,_,_=fit_hazard([runs[i] for i in idx],mode); vals.append(p.copy())
    vals=np.array(vals)
    return np.percentile(vals,2.5,axis=0), np.percentile(vals,97.5,axis=0)

def overlaps(tag, inst):
    ts=[]
    for f in sorted((DATA/"tours"/inst).glob(f"{tag}_seed*.tsp")):
        ts.append(harness.read_tour(f))
    if len(ts)<2: return None
    inst_obj=harness.parse_tsplib(next(p for p in [ROOT/"tsp"/"instances"/"generated"/f"{inst}.tsp"] if p.exists())) if (ROOT/"tsp"/"instances"/"generated"/f"{inst}.tsp").exists() else harness.parse_tsplib(next(Path(s["path"]) for s in harness.suite_instances() if s["name"]==inst))
    n=inst_obj.n
    E=[]
    for t in ts:
        e=set()
        for i in range(n):
            a,b=t[i]-1,t[(i+1)%n]-1; e.add((min(a,b),max(a,b)))
        E.append(e)
    qs=[]; 
    for i in range(len(E)):
        for j in range(i+1,len(E)):
            qs.append(len(E[i]&E[j])/n)
    # occupation entropy
    cnt={}
    for e in E:
        for x in e: cnt[x]=cnt.get(x,0)+1
    K=len(E); p=np.array([c/K for c in cnt.values()]); H=float(-(p*np.log(p)).sum())
    costs=[]
    for t in ts:
        ok,l,_=harness.check_tour(inst_obj,t); costs.append(l)
    return {"K":K,"n":n,"mean_q":float(np.mean(qs)),"sd_q":float(np.std(qs)),
            "min_q":float(np.min(qs)),"max_q":float(np.max(qs)),
            "q_null":2/n,"H_over_n":H/n,"N_eff":float(math.exp(H/n)),
            "mean_cost":float(np.mean(costs)),"best_cost":int(np.min(costs)),
            "cv_q":float(np.std(qs)/np.mean(qs))}

out={}
for tag,inst in (("haz_u1k","u1k"),("haz_pcb3038","pcb3038"),("haz_pr1002","pr1002")):
    runs=parse(tag,inst)
    if not runs: continue
    d={"n_runs":len(runs),"trials_total":int(sum(r["T"] for r in runs)),
       "improvements_total":int(sum(int(r["impr"].sum()) for r in runs)),
       "preproc_s_mean":float(np.mean([r["preproc"] for r in runs]))}
    if inst!="pr1002":
        tr=runs[:4]; va=runs[4:]
        res={}
        for mode in ("trial","gap"):
            p,ev,at=fit_hazard(tr,mode); lo,hi=boot_ci(tr,mode)
            ll,n=logloss(va,p,mode)
            res[mode]={"p":p.tolist(),"ci_lo":lo.tolist(),"ci_hi":hi.tolist(),
                       "events":ev.tolist(),"atrisk":at.tolist(),"val_ll":ll,"val_n":n}
        # constant hazard model (memoryless)
        ev=sum(int(r["impr"].sum()) for r in tr); at=sum(r["T"] for r in tr)
        p0=ev/at; q=min(max(p0,1e-9),1-1e-9)
        ll0=sum(math.log(q) if r["impr"][t] else math.log(1-q) for r in va for t in range(r["T"]))
        res["const"]={"p":p0,"val_ll":ll0}
        # full-train fit for reporting + train eval
        pf=fit_hazard(runs,"gap")[0]
        d["hazard"]=res; d["hazard_gap_full"]=pf.tolist()
        gfull=gap_seq
        # aggregate gap hazard over all runs w/ bootstrap CI
        p_all,ev_all,at_all=fit_hazard(runs,"gap"); lo,hi=boot_ci(runs,"gap")
        d["gap_hazard_all"]={"p":p_all.tolist(),"lo":lo.tolist(),"hi":hi.tolist(),
                             "events":ev_all.tolist(),"atrisk":at_all.tolist(),
                             "gedges":GEDGES}
        t_all,evt,att=fit_hazard(runs,"trial"); lo2,hi2=boot_ci(runs,"trial")
        d["trial_hazard_all"]={"p":t_all.tolist(),"lo":lo2.tolist(),"hi":hi2.tolist(),
                               "events":evt.tolist(),"atrisk":att.tolist(),"tedges":EDGES}
    ov=overlaps(tag,inst)
    if ov: d["overlap"]=ov
    out[inst]=d
    print(f"== {inst} ==")
    print(json.dumps({k:v for k,v in d.items() if k not in ("hazard","gap_hazard_all","trial_hazard_all")},indent=1)[:1500])
    if "hazard" in d:
        h=d["hazard"]
        print(" const p=%.5f val_ll=%.1f | trial val_ll=%.1f | gap val_ll=%.1f"%(h["const"]["p"],h["const"]["val_ll"],h["trial"]["val_ll"],h["gap"]["val_ll"]))
        print(" gap haz:", [round(x,4) for x in h["gap"]["p"]])
        print(" CI:", [(round(a,4),round(b,4)) for a,b in zip(h["gap"]["ci_lo"],h["gap"]["ci_hi"])])
        print(" trial haz:", [round(x,4) for x in h["trial"]["p"]])
(DATA/"analysis_quick.json").write_text(json.dumps(out,indent=1))
print("wrote", DATA/"analysis_quick.json")
