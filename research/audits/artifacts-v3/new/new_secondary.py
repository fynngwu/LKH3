"""Independent exact controls for Round 3 MB, MC, MD, MF and AUX.

Only the Lead's captured grid cycle *data* is read; no submitted verifier is
executed. The 4x4 block count is subset DP between fixed corner endpoints.
"""
import json
import sys
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial, gcd, isqrt
from pathlib import Path
from random import Random

from new_common import active_parts, cost, edge, edges, label, readtour, tours


def geometry():
    D=2**64
    fixtures={
        'crossed_diameters':([(-1,0),(1,0),(0,-1),(0,1)],(1,1)),
        'T':([(0,0),(3,0),(0,-2),(0,1)],(1,1)),
        'overlap_parallel':([(0,0),(3,0),(1,0),(2,0)],(1,0)),
        'overlap_antiparallel':([(0,0),(3,0),(2,0),(1,0)],(0,1)),
        'single_collinear_contact':([(0,0),(1,0),(1,0),(2,0)],(0,0)),
        'coincident_endpoints':([(0,0),(1,0),(0,1),(0,0)],(0,1)),
        'zero_edge':([(1,0),(1,0),(0,0),(2,0)],(0,0)),
    }
    def weights(pts): return {e:sum((a-b)**2 for a,b in zip(pts[e[0]],pts[e[1]])) for e in combinations(range(4),2)}
    def bounds(q):
        lo=isqrt(q*D*D)
        return lo, lo+(lo*lo != q*D*D)
    def gain(w, plus, minus):
        a=[bounds(w[e]) for e in plus]; b=[bounds(w[e]) for e in minus]
        return (F(sum(t[0] for t in a)-sum(t[1] for t in b),D),
                F(sum(t[1] for t in a)-sum(t[0] for t in b),D))
    def round1(q):
        a=isqrt(q)
        return a+(4*q>=(2*a+1)**2)
    R=((0,1),(2,3)); alt=(((0,2),(1,3)),((0,3),(1,2)))
    for pts,expected in fixtures.values():
        for A,sign in zip(alt,expected):
            lo,hi=gain(weights(pts),R,A)
            assert lo>0 if sign else lo==hi==0
    OUT=[]
    for m,s,target in ((4,2,1),(59584,408,1),(10293,239,2)):
        pts=[(0,m),(s,m),(m,0),(m,s)]; w=weights(pts)
        exact=gain(w,((0,3),(1,2)),((0,2),(1,3)))
        eps=F(1,10) if m>4 else F(1)
        assert target-eps<exact[0]<=exact[1]<target
        # Rational dot/cross checks for the removed segments, no geometry import.
        v=lambda a,b: tuple(x-y for x,y in zip(pts[b],pts[a]))
        cross=lambda a,b:a[0]*b[1]-a[1]*b[0]
        p,q,h=v(0,3),v(1,2),v(0,1)
        z=cross(p,q); ts=F(cross(h,q),z),F(cross(h,p),z)
        assert all(0<a<1 for a in ts)
        c={e:round1(x) for e,x in w.items()}
        vals={label(v):cost(c,u) for u,v in tours(4).items()}
        assert vals['0123']-vals['0132']==target-2 and vals['0213']>max(vals['0123'],vals['0132'])
        OUT.append(dict(m=m,s=s,gain=[str(x) for x in exact],parameters=list(map(str,ts)),rounded_tour_costs=vals))
    return dict(contact_signs={k:v[1] for k,v in fixtures.items()},crossing_sharpness_examples=OUT)


def overlap():
    def probs(t, law):
        return sum(p for S,p in law.items() if t<=S)
    A,B=map(readtour,('0123','0132')); E=list(combinations(range(4),2)); ctable=Counter()
    pairs=list(product((A,B),repeat=2))
    for e,f in product(E,repeat=2):
        xe,xf=int(e in A)+int(e in B),int(f in A)+int(f in B)
        both=int(e in A and f in A)+int(e in B and f in B)
        ye=sum(e in T&U for T,U in pairs); yf=sum(f in T&U for T,U in pairs)
        yef=sum({e,f}<=T&U for T,U in pairs)
        same=F(both,2)-F(xe*xf,4); replica=F(yef,4)-F(ye*yf,16)
        ctable[(str(same),str(replica))]+=1
    assert ctable=={('0','0'):20,('1/4','3/16'):8,('-1/4','-1/16'):8}
    data=[]
    for r in (2,3):
        n=3*r; M=r+2; E=list(combinations(range(n),2)); w=dict.fromkeys(E,2*M-1); triggers=[]
        for i in range(r):
            p,q=i,(i+1)%r; a,b=r+2*i,r+2*i+1
            for u,v in [(p,a),(p,b),(a,b),(a,q),(b,q)]: w[edge(u,v)]=M
            triggers.append(edge(p,b)); w[edge(p,b)]=M+1
        allc={T:cost(w,T) for T in tours(n)}
        assert min(allc.values())==n*M
        band={T:v for T,v in allc.items() if v<=n*M+r}
        assert len(band)==2**r and Counter(band.values())=={n*M+j:comb(r,j) for j in range(r+1)}
        P={T:F(1,2**r) for T in band}
        Q={T:v*(1+F((-1)**(band[T]-n*M),2)) for T,v in P.items()}
        assert sum(Q.values())==1
        for k in range(1,r):
            for E0 in combinations(E,k):
                assert probs(set(E0),P)==probs(set(E0),Q)
        assert probs(set(triggers),Q)-probs(set(triggers),P)==F((-1)**r,2**(r+1))
        def moment(P,k):
            return sum(p*q*len(a&b)**k for (a,p),(b,q) in product(P.items(),repeat=2))
        differences=[moment(Q,k)-moment(P,k) for k in range(1,r+1)]
        assert differences==[0]*(r-1)+[F(factorial(r),4)]
        data.append(dict(r=r,n=n,M=M,band=len(band),moment_differences=list(map(str,differences))))
    return dict(signed_table={','.join(x):k for x,k in ctable.items()},parity=data)


def grid(snap):
    def pts(r): return [(4*i+x,2*(i%2)+y) for i in range(r) for x in range(4) for y in range(4)]
    def adj(points): return {edge(i,j) for (i,a),(j,b) in combinations(enumerate(points),2)
                             if sum(abs(u-v) for u,v in zip(a,b))==1}
    H=adj(pts(1)); closing=(0,4); N=1<<16; dp=defaultdict(Counter)
    assert {e for e in H if 0 in e}=={(0,1),closing}
    allowed={i:[j for j in range(16) if edge(i,j) in H-{closing}] for i in range(16)}
    dp[1][0]=1
    for m in range(1,N):
        for i,ways in dp.get(m,{}).items():
            for j in allowed[i]:
                b=1<<j
                if m&b or (j==4 and m|b != N-1): continue
                dp[m|b][j]+=ways
    assert dp[N-1][4]==6
    def recover(m,i):
        if m==1:
            assert i==0
            yield (0,)
            return
        p=m^(1<<i)
        for j in allowed[i]:
            if dp.get(p,{}).get(j,0):
                for pre in recover(p,j): yield pre+(i,)
    sols=list(recover(N-1,4)); cycles={edges(p) for p in sols}
    source=json.loads((snap/'research/notes/artifacts-round3/grid_chain.json').read_text())['rows'][0]
    assert len(sols)==len(cycles)==6 and cycles=={edges(t) for t in source['cycles']}
    products={}
    for r in (2,3):
        full=adj(pts(r)); seams=[]
        for i in range(r-1):
            seam={e for e in full if (e[0]//16,e[1]//16)==(i,i+1)}
            left,right=tuple(sorted(e[0] for e in seam)),tuple(sorted(e[1] for e in seam))
            assert len(seam)==2 and left in full and right in full
            seams.append((seam,left,right))
        results=set()
        for block_cycles in product(cycles,repeat=r):
            t={edge(a+16*i,b+16*i) for i,T in enumerate(block_cycles) for a,b in T}
            for seam,left,right in seams:
                assert {left,right}<=t
                t.difference_update({left,right}); t.update(seam)
            assert t<=full and len(active_parts(t))==1 and Counter(v for e in t for v in e)=={v:2 for v in range(16*r)}
            results.add(frozenset(t))
        assert len(results)==6**r
        products[r]=len(results)
    return dict(method='fixed endpoints 0,4; DP on (subset,last)',states=sum(map(len,dp.values())),
                block_cycles=sorted(sols), products=products)


def md():
    raw=(31,25,41,48,26,30,32,25,26,46,29,47,36,32,28,35,39,47,36,33,37,
         33,36,32,31,36,35,32,34,48,41,38,32,43,39,38)
    c=dict(zip(combinations(range(9),2),raw,strict=True)); ts=tours(9)
    a=(0,5,8,1,2,7,3,4,6); T=edges(a)
    values={s:cost(c,s) for s in ts}
    assert 2*min(raw)>max(raw) and values[T]==271
    def trace(s):
        chain=[]
        while True:
            seq=ts[s]
            ordered=[edge(x,y) for x,y in zip(seq,seq[1:]+seq[:1])]
            cand=sorted((v,tuple(i for i,e in enumerate(ordered) if e not in u),u)
                        for u,v in values.items() if len(s-u)==2)
            assert len(cand)==27
            chain.append((label(seq),values[s],cand[0][0],cand[1][0]))
            if cand[0][0]>=values[s]: return chain
            s=cand[0][2]
    kicks={}
    for cuts in combinations(range(9),4):
        if min((y-x)%9 for x,y in zip(cuts,cuts[1:]+cuts[:1]))<2: continue
        i,j,k,l=cuts
        A,B,C,D=a[i+1:j+1],a[j+1:k+1],a[k+1:l+1],a[l+1:]+a[:i+1]
        kick=edges(A+D+C+B)
        assert len(T-kick)==4 and len(active_parts(T^kick))==2
        kicks[cuts]=kick
    assert len(kicks)==len(set(kicks.values()))==9
    hit={k:trace(v) for k,v in kicks.items() if values[v]==299}
    assert set(hit)=={(0,2,4,7),(1,3,5,7)}
    assert hit[0,2,4,7]==[('068521437',299,283,284),('021437586',283,275,280),
                         ('021857346',275,271,274),('058127346',271,274,274)]
    assert hit[1,3,5,7]==[('053427816',299,287,289),('027816435',287,276,279),
                         ('027346185',276,268,271),('027364185',268,271,273)]
    dest=Counter(trace(v)[-1][0] for v in kicks.values())
    assert dest=={'058127346':4,'027364185':2,'054637218':2,'063721458':1}

    n=6; ts6=list(tours(n)); N=len(ts6)
    nbr=[{j for j in range(N) if len(u-ts6[j])==2} for u in ts6]
    assert set(map(len,nbr))=={9}
    rng=Random(314159); E=list(combinations(range(n),2))
    def basin(vals,best):
        nex=[]
        for i,Ns in enumerate(nbr):
            ok=[j for j in Ns if vals[j]<vals[i]]
            nex.append((min(ok,key=lambda j:(vals[j],j)) if best else min(ok)) if ok else i)
        term=[]
        for i in range(N):
            while nex[i]!=i: i=nex[i]
            term.append(i)
        return term
    for attempt in range(1,31):
        c6=dict(zip(E,[rng.randrange(5,21) for _ in E])); v=[cost(c6,t) for t in ts6]
        roots=basin(v,True); R=sorted(set(roots)); first=basin(v,False)
        if len({v[i] for i in R})>=2 and roots!=first: break
    else: raise AssertionError('qualifying keyed fixture not found')
    assert R==sorted(set(first))
    def reach(a,pool):
        out={a}; todo=deque([a]); assert a in pool
        while todo:
            new=(nbr[todo.popleft()]&pool)-out
            out|=new; todo.extend(new)
        return out
    for assignments in (roots,first):
        for root in R:
            for height in sorted(set(v)):
                pool={i for i in range(N) if assignments[i]==root and v[i]<=height}
                if pool: assert reach(root,pool)==pool
    h=[[max(v[i],v[j]) if i==j or j in nbr[i] else float('inf') for j in range(N)] for i in range(N)]
    for k in range(N):
        for i in range(N):
            for j in range(N): h[i][j]=min(h[i][j],max(h[i][k],h[k][j]))
    for a,b in product(R,repeat=2):
        thresh=next(q for q in sorted(set(v)) if max(v[a],v[b])<=q and b in reach(a,{i for i in range(N) if v[i]<=q}))
        assert h[a][b]==thresh==min(h[i][j] for i,j in product(range(N),repeat=2) if (roots[i],roots[j])==(a,b))
    o=min(R,key=v.__getitem__); excess=lambda a,b:h[a][b]-max(v[a],v[b]); assert max(excess(a,b) for a,b in product(R,repeat=2))==max(excess(o,b) for b in R)
    for a in R:
        assert min(h[a][i] for i in range(N) if roots[i]!=a)==min(h[a][b] for b in R if a!=b)
    line=[0,1,3,6,8,12]; lv=[sum(line[j]-line[i] for i,j in t) for t in ts6]
    plateau={i for i,a in enumerate(lv) if a==min(lv)}
    assert len(plateau)==8 and reach(min(plateau),plateau)==plateau
    should_local={i for i in range(N) if all(lv[i]-lv[j]<=1 for j in nbr[i])}
    assert should_local==plateau
    return dict(kicks=dest,matched={'-'.join(map(str,k)):v for k,v in hit.items()},
                threshold_fixture=dict(seed=314159,attempt=attempt,c=list(c6.values()),root_costs=[v[a] for a in R],
                                       raw_height=[[h[a][b] for b in R] for a in R],line_plateau=len(plateau)))


def stopping():
    words=defaultdict(list)
    for t in range(1,6):
        for w in product(range(3),repeat=t): words[tuple(sorted(w))].append(w)
    ncheck=0
    for bag,arr in words.items():
        n=len(bag); k=bag.count(bag[0]); L=[w.index(bag[0])+1 for w in arr]
        for a in range(n+1):
            assert F(sum(x>a for x in L),len(L))==F(comb(n-a,k),comb(n,k))
            ncheck+=1
    null=F(0); replay=F(0); condition=defaultdict(Counter)
    for w in product(range(2),repeat=5):
        weight=F((2**w.count(1)),3**5)
        t=(w.index(0)+1) if 0 in w else 5
        p=w[:t]; L=p.index(min(p))+1
        bag=tuple(sorted(p)); reason='hit' if 0 in p else 'cap'
        condition[t,bag,reason][p]+=weight
        wrong=F(1,t) if reason=='hit' else F(1)
        if wrong<=F(1,2): null+=weight
    for (t,bag,reason), mass in condition.items():
        assert len(mass)==1 and sum(mass.values())>0
        replay+=sum(p*int(F(1)<=F(1,2)) for p in mass.values())
    assert null==F(130,243) and replay==0
    # Nondegenerate, tied, known prefix stop: first 0 (or cap=4). Verify rank
    # calibration independently by latent unequal-mass ternary paths.
    events=defaultdict(Counter)
    for w in product(range(3),repeat=4):
        t=w.index(0)+1 if 0 in w else 4
        p=w[:t]; mass=F(1)
        for x in w: mass*=F(x+1,6)
        events[t,tuple(sorted(p))][p]+=mass
    def records(p): return sum(x==min(p[:i+1]) and x not in p[:i] for i,x in enumerate(p))
    groups_with_variation=0
    for mass in events.values():
        assert len(set(mass.values()))==1
        vals=Counter(records(w) for w in mass)
        groups_with_variation+=len(vals)>1
        pvalues={s:F(sum(v for k,v in vals.items() if k>=s),len(mass)) for s in vals}
        for alpha in pvalues.values():
            assert F(sum(v for s,v in vals.items() if pvalues[s]<=alpha),len(mass))<=alpha
    assert groups_with_variation>0
    return dict(fixed_checks=ncheck,wrong_binary_rejection=str(null),right_binary_rejection=str(replay),
                ternary_groups=len(events),varying_statistic_groups=groups_with_variation)


def orbit():
    t=readtour('01234'); s=readtour('02413')
    near=[u for u in tours(5) if len(t-u)==3]
    assert len(near)==5 and Counter(e for u in near for e in t^u)=={e:3 for e in t^s}
    k=0
    for n in range(5,25):
        t=edges(tuple(range(n)))
        for step in range(2,n-1):
            if gcd(step,n)>1: continue
            s=edges(tuple(i*step%n for i in range(n))); changes=Counter()
            for i in range(n):
                a,b,c,d=i,(i+1)%n,(i+step)%n,(i+step+1)%n
                u=(t-{edge(a,b),edge(c,d)})|{edge(a,c),edge(b,d)}
                assert len(u)==n and len(active_parts(u))==1 and Counter(x for e in u for x in e)=={v:2 for v in range(n)}
                changes.update(t^u)
            assert changes=={e:2 for e in t^s}
            k+=1
    return dict(K5_exactly3_multiplicity=3,circulant_directed_step_cases=k)


if __name__=='__main__':
    snap=Path(sys.argv[1])
    print(json.dumps(dict(MB=geometry(),MC=overlap(),AUX=grid(snap),MD=md(),MF=stopping(),lead_orbit=orbit()),sort_keys=True))
