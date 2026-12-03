"""globalnull — exact binomial null for the coarse-residual prediction test.

For every census instance: enumerate all tours, compute the exact share p0 of
tours whose coarse gain is non-negative (g_coarse >= 0), then test the event
"every 2-opt optimum has g_coarse >= 0" against Binomial(K, p0) exactly.

Run: .venv/bin/python -m tsp.routes.r5_a5.globalnull
"""
from __future__ import annotations
import json
from pathlib import Path
import json, math
import numpy as np
from math import comb
from tsp.mathtools import enumerate as en
from tsp.routes.r5_a5 import census as C
from tsp.routes.r5_a5.run_census import clustered_matrix, instance_specs

DATA = Path(__file__).resolve().parent / 'data'
rows=[]
for name,n,cls,seed,kind in instance_specs(False):
    D=clustered_matrix(n,cls,seed,kind); clv=C.cluster_of(n,cls)
    allzero=0; tot=0; opt2=[]
    for T in en.iter_tours(n):
        T=list(T); gc=C.best_coarse(D,T,clv)[0]; tot+=1
        if gc>=0: allzero+=1
        if C.best_2opt(D,T)[0]>=0: opt2.append(gc)
    rows.append(dict(name=name,n=n,tot=tot,allzero=allzero,p0=allzero/tot,k=len(opt2),kz=sum(1 for g in opt2 if g>=0)))
    print(f"{name:10s} n={n:2d} p0={allzero/tot:.4f} 2opt={len(opt2)} zero={sum(1 for g in opt2 if g>=0)}")
# pooled: sum p0 weights
T=sum(r['tot'] for r in rows); Z=sum(r['allzero'] for r in rows); K=sum(r['k'] for r in rows); KZ=sum(r['kz'] for r in rows)
print(f"\nPOOLED tours={T} gcoarse>=0: {Z} (p0={Z/T:.4f}); 2-opt optima K={K}, all with gcoarse>=0: {KZ}")
p0=Z/T
pv=sum(comb(K,j)*p0**j*(1-p0)**(K-j) for j in range(KZ,K+1))
print(f"exact binomial P(X>={KZ} | n={K}, p={p0:.4f}) = {pv:.6g}")
# also pooled over n<=9 only, and n=10 only
for grp,lab in ((lambda r: r['n']<=9,'n<=9'),(lambda r: r['n']==10,'n=10')):
    rr=[r for r in rows if grp(r)]
    T=sum(r['tot'] for r in rr); Z=sum(r['allzero'] for r in rr); K=sum(r['k'] for r in rr); KZ=sum(r['kz'] for r in rr)
    p0=Z/T; pv=sum(comb(K,j)*p0**j*(1-p0)**(K-j) for j in range(KZ,K+1))
    print(f"{lab}: tours={T} p0={p0:.4f} K={K} KZ={KZ} p={pv:.6g}")
DATA.mkdir(exist_ok=True)
json.dump(rows, open(DATA/'globalnull_pooled.json','w'), indent=1)
