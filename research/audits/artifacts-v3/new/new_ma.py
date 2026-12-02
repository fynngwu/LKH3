"""V independent MA edge masks, exact contacts of LP certificates, and lifts.

SciPy proposes rational primal/dual certificates; the checked problem uses a
mass <= 1 row (not the author's equality formulation). All target checks are
exact. Only the labeled witness companion imports a pinned toolkit utility.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import lcm
from pathlib import Path

from new_common import active_parts, cost, edge, edges, label, neighbors, readtour, tours


def triangle_rows(n):
    for a, b in combinations(range(n), 2):
        for x in set(range(n)) - {a, b}:
            yield (a, b), edge(a, x), edge(b, x)


def is_metric(c, strict=False):
    return min(c.values()) > 0 and all(
        c[e] < c[f]+c[g] if strict else c[e] <= c[f]+c[g]
        for e, f, g in triangle_rows(1+max(max(e) for e in c)))


def verify(c, t, s, n, mode):
    ts = tours(n)
    ct, cs = cost(c, t), cost(c, s)
    assert cs < ct and not neighbors(t, s, mode)
    gs = [cost(c, u)-ct for u in ts if neighbors(t, u, mode)]
    assert min(gs, default=0) >= 0
    low = min(cost(c, u) for u in ts)
    return dict(costs=[ct, cs], min_neighbor_gain=min(gs, default=None),
                optima=[label(v) for u,v in ts.items() if cost(c,u)==low],
                strict_metric=is_metric(c, True))


def structure(snap):
    counts, covers = {}, {}
    for n, rad in [(5,2), (6,3), (7,5)]:
        ts, t = tours(n), edges(tuple(range(n)))
        ds = {u: u^t for u in ts if u != t}
        counts[n] = dict(sorted(Counter(len(d)//2 for d in ds.values()).items()))
        near = {d: u for u,d in ds.items() if len(d)//2 <= rad}
        out = {}
        for s,d in ds.items():
            if len(d)//2 <= rad:
                continue
            compatible = [p for p in near if p <= d]
            two = next(((p, d-p) for p in compatible if d-p in near), None)
            key = label(ts[s])
            if two is not None:
                out[key] = [label(ts[near[p]]) for p in two]
            elif n == 5 and len(d)//2 == 5:
                assert Counter(e for p in compatible for e in p) == {e: 2 for e in d}
                assert len(d)//2 % 2
                out[key] = {'q':2, 'overlay':[label(ts[near[p]]) for p in compatible]}
            else:
                missing = d - frozenset().union(*compatible)
                assert n < 7 and missing, (n,key)
                out[key] = {'compatible':[label(ts[near[p]]) for p in compatible],
                            'missing':[''.join(map(str,e)) for e in sorted(missing)]}
        covers[n] = out
    assert counts == {5:{2:5,3:5,5:1}, 6:{2:9,3:20,4:15,5:12,6:3},
                      7:{2:14,3:49,4:91,5:112,6:70,7:23}}
    assert len(covers[7]) == 93 and all(isinstance(v,list) for v in covers[7].values())
    class6 = Counter((len(readtour(s)^readtour('012345'))//2,isinstance(v,list)) for s,v in covers[6].items())
    assert class6 == {(4,False):12,(4,True):3,(5,True):12,(6,True):3}
    # Verify every *printed* K6 certificate (not just independently finding one).
    text=(snap/'research/lemmas/L-MA-003-exact-thresholds-delta-star.md').read_text()
    printed=re.findall(r'^\| ([456]) \| `([0-5]{6})` \| `([0-5]{6})` ([+/]) `([0-5]+)` \|$',text,re.M)
    assert len(printed)==30 and {s for _,s,_,_,_ in printed}==set(covers[6])
    t=readtour('012345')
    for k,s,u,op,v in printed:
        d=t^readtour(s); p=t^readtour(u)
        assert len(d)==2*int(k) and 0<len(p)<=6 and p<=d
        if op=='+':
            q=t^readtour(v)
            assert 0<len(q)<=6 and not p&q and p|q==d
        else:
            assert covers[6][s]['compatible']==[u] and v in covers[6][s]['missing']
    return dict(distance_histogram=counts, certificates=covers, printed_k6_rows=len(printed))


def witnesses():
    t=readtour('01234'); s=readtour('01342')
    c5=dict(zip(combinations(range(5),2),(10,10,20,20,10,10,20,10,10,10)))
    five=verify(c5,t,s,5,'simple')
    assert five['optima']==['01342'] and is_metric(c5)
    c_exact3=dict(zip(c5,(1,2,1,2,1,2,2,2,1,1)))
    exact3=verify(c_exact3,t,readtour('01243'),5,'=3')
    t6=readtour('012345'); s6=readtour('013542')
    c6={e: 5 if e in t6&s6 else 6 if e==(0,2) else 7 if e in t6|s6 else 9
        for e in combinations(range(6),2)}
    six=verify(c6,t6,s6,6,'<3')
    assert six==verify(c6,t6,s6,6,'simple') and six['strict_metric']
    t7=readtour('0123456'); s7=readtour('0135642')
    c7=dict(zip(combinations(range(7),2),(1,1,3,3,3,2,2,2,4,4,3,2,2,4,3,2,2,3,2,1,1)))
    seven=verify(c7,t7,s7,7,'<4')
    assert seven['costs']==[12,10] and seven['optima']==['0135642'] and is_metric(c7)
    n=8; t8=readtour('01234567'); s8=readtour('05634127')
    c8={e:11 if e in t8&s8 else 16 if e in t8 else 15 if e in s8 else 21
        for e in combinations(range(n),2)}
    eight=verify(c8,t8,s8,n,'trail')
    assert eight['optima']==['05634127'] and eight['costs']==[108,104] and eight['strict_metric']
    d=t8^s8
    fs=[t8^frozenset(e for e in d if set(e) <= vs) for vs in active_parts(d)]
    assert len(fs)==2 and all(len(active_parts(f))==2 and cost(c8,f)==106 for f in fs)
    ts8=tours(8)
    assert [label(seq) for u,seq in ts8.items() if t8&s8 <= u <= t8|s8] == ['01234567','05634127']
    assert min(cost(c8,u) for u in ts8.keys()-{t8,s8})>=109
    trail_counts={n:sum(neighbors(edges(tuple(range(n))),u,'trail') for u in tours(n)) for n in range(3,9)}
    assert all(trail_counts[n]==len(tours(n))-1 for n in range(3,8))
    return dict(X_MA_001=five, exactly3_K5=exact3, K6_uncovered=six, K7=seven,
                K8=eight, K8_subtours=[[sorted(v) for v in active_parts(f)] for f in fs],
                trail_counts=trail_counts),c5


def padding(c5):
    # Exhaust the first lift, including a real-cost case with negative old edges.
    n,x,a,b=5,5,0,1
    old={e:v-15 for e,v in c5.items()}
    t,s=readtour('01234'),readtour('01342')
    te,se=readtour('051234'),readtour('051342')
    st={**old,**{(p,x): 0 if p in (a,b) else 70 for p in range(n)}}
    leaf={**c5,**{(p,x):2+(c5[edge(p,a)] if p!=a else 0) for p in range(n)}}
    allnew={**c5,**{(p,x):100 for p in range(n)}}
    before=cost(allnew,te); wrong=cost(allnew,readtour('012345'))
    assert before==250 and wrong==240 and neighbors(te,readtour('012345'),'<2')
    assert is_metric(leaf) and not is_metric(leaf,True)
    assert cost(leaf,te)-cost(c5,t)==cost(leaf,se)-cost(c5,s)==4
    assert cost(st,te)-cost(old,t)==cost(st,se)-cost(old,s)==-old[a,b]
    assert verify(st,te,se,6,'<2')['costs']==[-10,-20]
    assert verify(st,te,se,6,'simple')['costs']==[-10,-20]
    verify(leaf,te,se,6,'<2')
    cases=Counter()
    for u in tours(6):
        spokes={e for e in u if x in e}
        p,q=sorted(v for e in spokes for v in e if v!=x)
        contracted=u-spokes|{(p,q)}
        assert contracted in tours(5)
        d_old, d_new=len(t-contracted),len(te-u)
        assert d_old<=d_new and cost(leaf,u)-cost(c5,contracted)>=4
        cases[f'spokes={len(spokes&te)},distance_equal={d_old==d_new}']+=1
        if spokes<=te:
            assert t^contracted==te^u and cost(st,u)==cost(old,contracted)-old[a,b]
        else:
            assert cost(st,u)>cost(st,te)
    assert any('False' in k for k in cases)
    return dict(class_counts=cases, bad_all_expensive=[before,wrong])


def numerical(snap):
    from scipy.optimize import linprog
    sys.path.insert(0,str(snap))
    from tsp.mathtools.lpmatrix import verify_witness

    def rat(v): return Fraction(float(v)).limit_denominator(100_000)
    def dot(a,b): return sum(a[i]*b[i] for i in range(len(a)) if a[i] and b[i])
    reports=[]
    for n,k,expected in [(4,2,(None,None)),(5,2,('1/3','1/9')),(5,3,('0','0')),
                         (6,2,('2/7','2/17')),(6,3,('1/6','1/16')),(6,4,('0','0')),
                         (7,4,('1/10','1/25')),(7,5,('0','0'))]:
        E=list(combinations(range(n),2)); t=edges(tuple(range(n))); m=len(E)
        ts=tours(n); del ts[t]
        g={u:[int(e in t)-int(e in u) for e in E] for u in ts}
        local=[g[u] for u in ts if len(t-u)<=k]
        targets=[u for u in ts if len(t-u)>k]
        for metric,want in zip((False,True),expected):
            if not targets:
                assert want is None
                reports.append(dict(n=n,k=k,metric=metric,near=len(local),far=0,max_gap=None))
                continue
            G=local.copy()
            if metric:
                G += [[int(a==e)-int(a in (f,h)) for a in E] for e,f,h in triangle_rows(n)]
            rows=G+[[1]*m]; b=[0]*len(G)+[1]; cols=list(zip(*rows))
            best=(Fraction(-1),None,None)
            all_values={}; dual_zero_edges={}
            for u in targets:
                d=g[u]; name=label(ts[u])
                res=linprog([-x for x in d], A_ub=rows, b_ub=b, method='highs-ipm')
                assert res.success,(n,k,metric,name,res.message)
                p=list(map(rat,res.x)); y=[-rat(x) for x in res.ineqlin.marginals]; val=dot(d,p)
                assert min(p+y)>=0 and all(dot(r,p)<=cap for r,cap in zip(rows,b))
                slack=[dot(col,y)-a for col,a in zip(cols,d)]
                assert min(slack)>=0 and val==y[-1]
                if n==6 and k==2 and metric and str(val)==want:
                    # Recover a strict dual slack if the optimal dual is degenerate.
                    if max(slack)==0:
                        for i in (i for i,z in enumerate(p) if z==0):
                            q=linprog([-x for x in cols[i]], A_ub=[[-x for x in col] for col in cols],
                                      b_ub=[-a for a in d], bounds=[(0,None)]*(len(y)-1)+[(float(val),float(val))],
                                      method='highs-ds')
                            if not q.success:
                                # Feasible for every original dual; unbounded permits finite positive slack.
                                q=linprog([0]*len(y), A_ub=[[-x for x in col] for col in cols]+[[-x for x in cols[i]]],
                                          b_ub=[-a for a in d]+[-(d[i]+1)],
                                          bounds=[(0,None)]*(len(y)-1)+[(float(val),float(val))],method='highs-ds')
                                if not q.success: continue
                            yp=list(map(rat,q.x)); s=[dot(col,yp)-a for col,a in zip(cols,d)]
                            if min(yp)>=0 and yp[-1]==val and min(s)>=0 and s[i]>0:
                                slack=s
                                break
                    assert max(slack)>0
                    dual_zero_edges[name]=[E[i] for i,s in enumerate(slack) if s>0]
                all_values[name]=str(val)
                if val>best[0]: best=val,name,p
            val,name,p=best
            assert str(val)==want, (n,k,metric,val,want)
            if n==6 and k==2 and metric: assert len(dual_zero_edges)==12
            rec=dict(n=n,k=k,metric=metric,near=len(local),far=len(targets),max_gap=str(val),
                     all_target_gaps=all_values, dual_forced_zero=dual_zero_edges)
            if val>0:
                c=dict(zip(E,[int(x*lcm(*(f.denominator for f in p))) for x in p]))
                mat=[[0 if a==b else c[edge(a,b)] for b in range(n)] for a in range(n)]
                q=verify_witness(mat,k,metric=metric)
                flags=[q[x] for x in ('local','optimal','metric_ok')]
                assert flags==[True,False,True]
                rec.update(witness=name,c=list(c.values()),witness_flags=flags,
                           triangle_if_tested_independently=all(c[e]<=c[f]+c[h] for e,f,h in triangle_rows(n)),
                           positive_off_diagonal=min(c.values())>0)
            reports.append(rec)
    return reports


if __name__=='__main__':
    snap=Path(sys.argv[1]).resolve()
    wit,c5=witnesses()
    d=dict(structure=structure(snap),witnesses=wit,padding=padding(c5),normalized=numerical(snap))
    print(json.dumps(d,indent=None,sort_keys=True))
