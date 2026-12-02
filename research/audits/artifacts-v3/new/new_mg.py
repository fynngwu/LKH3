"""Independent exact primal/dual certificates; Hamilton subset DP and 2-factors."""
import json
from collections import Counter
from fractions import Fraction as F
from itertools import combinations

from new_common import cost, edge, readtour


def hk(n,c):
    # Orient at anchor 0, optimize and count each direction then divide by two.
    N=1<<n; dp={(1,0):(0,1)}
    for m in range(1,N,2):
        for a in range(n):
            if (m,a) not in dp: continue
            v,k=dp[m,a]
            for b in range(1,n):
                if m&(1<<b): continue
                key=(m|(1<<b),b); nxt=v+c[edge(a,b)]
                old,j=dp.get(key,(float('inf'),0))
                if nxt<=old: dp[key]=(nxt,k+j if nxt==old else k)
    vs=[(v+c[0,a],k) for a in range(1,n) for v,k in [dp[N-1,a]]]
    best=min(v for v,k in vs); cnt=sum(k for v,k in vs if v==best)
    assert cnt%2==0
    return best,cnt//2


def dual(n,c,y,cuts=(),capped=True):
    residual={e:v-y[e[0]]-y[e[1]]-sum(z for s,z in cuts if len(s&set(e))==1) for e,v in c.items()}
    floor=2*sum(y)+2*sum(z for s,z in cuts)
    if capped: floor+=sum(min(0,q) for q in residual.values())
    else: assert all(q>=0 for q in residual.values()) and not cuts
    return floor,residual


def primal(n,c,x,bound,capped=True,sec=False):
    assert all(e in c and 0<=a<=(1 if capped else 2) for e,a in x.items())
    assert all(sum(z for e,z in x.items() if v in e)==2 for v in range(n))
    assert sum(c[e]*a for e,a in x.items())==bound
    if sec:
        assert all(sum(z for e,z in x.items() if len(set(s)&set(e))==1)>=2
                   for k in range(1,n//2+1) for s in combinations(range(n),k))


def asx(es): return dict.fromkeys(es,1)


def main():
    E4=set(combinations(range(4),2)); E6=set(combinations(range(6),2)); E10=set(combinations(range(10),2))
    match4={(0,1),(2,3)}; match6={(i,i+3) for i in range(3)}
    A={0,1,2}; tri=set(combinations(range(3),2))|set(combinations(range(3,6),2))
    pet={edge(i,(i+1)%5) for i in range(5)}|{edge(i+5,(i+2)%5+5) for i in range(5)}|{(i,i+5) for i in range(5)}
    K4=asx(readtour('0123')); doubled4=dict.fromkeys(match4,2); x62=asx(readtour('034521'))
    xs={**asx(match6),**dict.fromkeys(tri,F(1,2))}
    candidates=[
        ('uniform4',4,dict.fromkeys(E4,1),doubled4,dict.fromkeys(E4,F(2,3)),dict.fromkeys(E4,F(2,3)),F(1,2),(),(4,4,4,4,4,3,3)),
        ('matching4',4,{e:1 if e in match4 else 2 for e in E4},doubled4,K4,K4,1,(),(4,6,6,6,6,2,2)),
        ('bridged_triangles6',6,{e:1 if e in tri|{(0,3)} else 2 for e in E6},asx(tri),asx(tri),x62,F(1,2),((A,1),),(6,6,6,7,7,1,4)),
        ('prism6',6,{e:1 if e in match6 else 2 if e in tri else 3 for e in E6},dict.fromkeys(match6,2),xs,xs,1,(),(6,9,10,9,10,9,9)),
        ('petersen10',10,{e:1 if e in pet else 2 for e in E10},dict.fromkeys({(i,i+5) for i in range(5)},2),
         dict.fromkeys(pet,F(2,3)),dict.fromkeys(pet,F(2,3)),F(1,2),(),(10,10,10,10,11,6,120)),
    ]
    rows={}
    for name,n,c,xu,xc,xs,y,cuts,expected in candidates:
        assert all(c[e]<=c[edge(e[0],k)]+c[edge(e[1],k)] for e in c for k in set(range(n))-set(e))
        u,_=dual(n,c,[F(1,2)]*n,capped=False)
        q,r=dual(n,c,[y]*n)
        s,d=dual(n,c,[y]*n,cuts=cuts)
        primal(n,c,xu,u,capped=False); primal(n,c,xc,q); primal(n,c,xs,s,sec=True)
        tt,ct=hk(n,c)
        binary=Counter()
        # For Petersen, an all-cheap factor meets universal n lower bound, so
        # counting the cheap factors gives the full minimum multiplicity.
        for es in combinations(sorted(c if n<10 else pet),n):
            if Counter(v for e in es for v in e)=={j:2 for j in range(n)}:
                binary[cost(c,es)]+=1
        i=min(binary); ci=binary[i]
        assert (u,q,i,s,tt,ci,ct)==expected
        item=dict(U=int(u),C=int(q),I=i,S=int(s),T=tt,I_optima=ci,T_optima=ct)
        if name=='matching4':
            assert q==tt and {e for e,z in r.items() if z<0}==match4
            assert all((c[e]-1)>=0 for e in c)
        if name=='bridged_triangles6':
            q1,r1=dual(n,c,[F(3,8) if j in (0,3) else F(3,4) for j in range(n)])
            assert q1==q==6 and sum(z>0 for z in r.values())==8 and all(z>=0 for z in r.values())
            assert r[0,3]==0 and r1[0,3]>0
            assert {e for e,z in r1.items() if z<0}==tri and {e for e,z in r1.items() if z>0}==E6-tri
            assert all(z>0 for z in r1.values() if z>=0)
            item['weak_sign_forbidden']=8; item['exact_forbidden']=9; item['exact_mandatory']=6
        if name=='petersen10':
            cutmin=min(sum(len(set(key)&set(e))==1 for e in pet) for k in range(1,6) for key in combinations(range(n),k))
            assert cutmin==3 and {e for e,z in d.items() if z==0}==pet and len(xs)==15
            assert all(0<z<1 for z in xs.values())
            item['min_allowed_cut']=cutmin; item['exact_forbidden']=30; item['exact_mandatory']=0
        rows[name]=item
    print(json.dumps(rows,sort_keys=True,indent=2))


if __name__=='__main__': main()
