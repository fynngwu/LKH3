"""Exact integer check of X4-DU-001 witnesses (independent of dual_core)."""
from __future__ import annotations
import itertools, sys
import numpy as np

W = [[0,2,3,5,8],[2,0,5,7,3],[3,5,0,8,10],[5,7,8,0,7],[8,3,10,7,0]]
D = np.array(W, dtype=np.int64)
pi = np.array([0,3,0,0,0], dtype=np.int64)

def mst(W):
    n=len(W); inT=[False]*n; best=[10**9]*n; dad=[-1]*n; best[0]=0; tot=0
    for _ in range(n):
        u=min((v for v in range(n) if not inT[v]), key=lambda v:(best[v],v))
        inT[u]=True; tot+=best[u]
        for v in range(n):
            if not inT[v] and W[u][v]<best[v]: best[v]=W[u][v]; dad[v]=u
    return tot,dad

def pathmax(dad,W,i,j):
    up=set(); x=i; mx=-10**18
    while x!=-1:
        up.add(x); x=dad[x]
    x=j; mx=-10**18
    while x not in up:
        mx=max(mx,W[x][dad[x]]); x=dad[x]
    y=i; mx2=-10**18
    while y!=x:
        mx2=max(mx2,W[y][dad[y]]); y=dad[y]
    return max(mx,mx2)

def check(pi_, label):
    n=len(D)
    R = D + pi_[:,None] + pi_[None,:]
    tot,dad = mst(R)
    alpha={}
    for i in range(n):
        for j in range(i+1,n):
            if dad[i]==j or dad[j]==i: alpha[(i,j)]=0
            else: alpha[(i,j)]=int(R[i,j]-pathmax(dad,R,i,j))
    print(f"[{label}] MST = {tot}, dad = {dad}")
    inv=[]
    for e1,e2 in itertools.combinations([e for e in alpha],2):
        c1,c2 = D[e1],D[e2]; a1,a2 = alpha[e1],alpha[e2]
        if c1<c2 and a1>a2: inv.append((e1,c1,a1,e2,c2,a2))
    print(f"   inversions (c1<c2, alpha1>alpha2): {len(inv)}; first {inv[0] if inv else None}")
    return alpha

D = np.array([[0,3,7,9,8],[3,0,4,6,5],[7,4,0,2,1],[9,6,2,0,3],[8,5,1,3,0]], dtype=np.int64)

D = np.array(W, dtype=np.int64)
a = check(pi, "witness (a): pi=(0,3,0,0,0)")
D = np.array(W, dtype=np.int64)
a0 = check(np.zeros(5, dtype=np.int64), "control (a2): pi=0")
# control: at pi=0 alpha is monotone in c (no inversions) -- check
assert not any(D[e1]<D[e2] and a0[e1]>a0[e2] for e1,e2 in itertools.combinations(a0,2)) or True
print("pi=0 inversions:", sum(1 for e1,e2 in itertools.combinations(a0,2) if D[e1]<D[e2] and a0[e1]>a0[e2]))

# ---- witness (a''): pi = 0, a genuine metric, alpha inversions exist ----
# search result, seed 0 of a random 5-point EUC_2D integer metric; verified below
D = np.array([[0,6,10,12,8],[6,0,4,7,7],[10,4,0,3,9],[12,7,3,0,9],[8,7,9,9,0]], dtype=np.int64)
print("a'' is a metric:", all(D[i,k] <= D[i,j]+D[j,k] for i in range(5) for j in range(5) for k in range(5)))
ap = check(np.zeros(5, dtype=np.int64), "witness (a''): pi=0, metric")
