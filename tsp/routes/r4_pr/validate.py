"""R4-PR validation of hkband.
(1) brute force, all undirected tours, n=5..8, eps in {0,1,2}, 5 processes x 3 seeds;
(2) tsp/analysis/struct/enumtours.c at n=8,10,12.
Compares opt length, m, and the full per-edge multiplicity vector.
"""
import os, sys, subprocess, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen, inst

def enumtours_check(D, eps):
    src = '/home/wufy/projects/LKH3/tsp/analysis/struct/enumtours.c'
    exe = os.path.join(tempfile.gettempdir(), 'enumtours_r4pr')
    if not os.path.exists(exe):
        if subprocess.run(['cc','-O2','-o',exe,src]).returncode: return None
    n=len(D)
    inp = f"{n}\n" + "\n".join(" ".join(map(str,r)) for r in D) + "\n"
    out = subprocess.run([exe,str(eps),'20000000'],input=inp,capture_output=True,text=True)
    lines=[l for l in out.stdout.splitlines() if l.strip()]
    hdr=lines[-1].split()
    return int(hdr[0]),int(hdr[1]),int(hdr[3])

bad=0; tot=0
for kind in ['uniform','cluster','grid','gmm','circle']:
    for n in [5,6,7,8]:
        for s in range(3):
            P=gen.gen_int(kind,n,seed=1000+37*s+n); D=inst.int_matrix(P)
            for eps in [0,1,2]:
                b=inst.enumerate_band(D,eps); o,m,e=inst.brute_force(D,eps); tot+=1
                if not (b.opt==o and b.m==m and b.emul==e and not b.capped):
                    bad+=1; print('MISMATCH',kind,n,s,eps,b.opt,o,b.m,m)
print(f'brute: bad {bad} of {tot}')
bad2=0; tot2=0
for kind in ['uniform','cluster','grid','gmm','circle']:
    for n in [8,10,12]:
        for s in range(2):
            P=gen.gen_int(kind,n,seed=5000+11*s+n); D=inst.int_matrix(P)
            for eps in [0,1,3]:
                b=inst.enumerate_band(D,eps); r=enumtours_check(D,eps)
                if r is None: continue
                tot2+=1
                if b.opt!=r[0] or (not b.capped and b.m!=r[1]):
                    bad2+=1; print('MISMATCH-enumtours',kind,n,s,eps,b.opt,b.m,r)
print(f'enumtours: bad {bad2} of {tot2} (capped rows skipped)')
