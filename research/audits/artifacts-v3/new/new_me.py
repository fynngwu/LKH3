"""Independent exhaustive rooted basis oracle, with a separate updater check.

Default does not execute route or Lead code. With a snapshot argument, the
oracle is used in an integration check against the frozen route updater.
"""
import importlib.util
import json
import sys
from itertools import combinations
from pathlib import Path

from new_common import components, cost, neighbors, readtour, tours


def submasks(u):
    f=u
    while True:
        yield f
        if f==0: break
        f=(f-1)&u


def oracle(n,root,c,pi=None,exclude=()):
    pi=pi if pi is not None else (0,)*n
    e=list(c); ix={f:1<<i for i,f in enumerate(e)}
    w={f:c[f]+sum(pi[z] for z in f) for f in e}
    W=set(range(n))-{root}
    inner=[f for f in e if root not in f and f not in exclude]
    outer=[f for f in e if root in f and f not in exclude]
    values={}; attainers={}; bases={}
    for tree in combinations(inner,n-2):
        if len(components(W,tree))!=1: continue
        for pair in combinations(outer,2):
            s=tree+pair; mask=sum(ix[f] for f in s)
            value=cost(w,s)-2*sum(pi)
            bases[mask]=value
            for f in submasks(mask):
                if f not in values or value<values[f]:
                    values[f]=value; attainers[f]=[mask]
                elif value==values[f]:
                    attainers[f].append(mask)
    return values,attainers,bases,ix,w


def audit_family(n,root,c,pi,updater=None):
    values,arg,bases,ix,w=oracle(n,root,c,pi)
    E=list(c); W=set(range(n))-{root}; N=1<<len(E)
    basis0=arg[0]; base=values[0]
    layers=sorted(set(w.values()))
    cutoffs=[sum(ix[f] for f in E if w[f]<=a) for a in layers]
    spacings=[b-a for a,b in zip(layers,layers[1:])]
    rank=[]
    for f in range(N):
        g=[e for e in E if ix[e]&f]
        z=[e for e in g if root not in e]; h=len(g)-len(z)
        r0=len(W)-len(components(W,z)); r=r0+min(2,h)
        rank.append(r)
        assert (f in values)==(r==len(g))
    ndiff=positive=0
    for f,val in values.items():
        singles=sum(values[ix[e]]-base for e in E if ix[e]&f)
        calc=sum(d*(rank[a]-rank[a|f]+(f&~a).bit_count()) for a,d in zip(cutoffs,spacings))
        loss=sum(d*(sum(rank[a|ix[e]]-rank[a] for e in E if f&ix[e])-rank[a|f]+rank[a])
                 for a,d in zip(cutoffs,spacings))
        assert val-base==calc>=singles and val-base-singles==loss
        assert all(any((x & ~(b|f))==0 for x in arg[f]) for b in basis0)
        outside=[e for e in E if not f&ix[e] and f|ix[e] in values]
        for e in outside:
            t=next(i for i,a in enumerate(cutoffs) if rank[a|f|ix[e]]==rank[a|f])
            assert values[f|ix[e]]-val==w[e]-layers[t]>=0
        for e,g in combinations(outside,2):
            if (union:= f|ix[e]|ix[g]) not in values: continue
            diff=values[union]+val-values[f|ix[e]]-values[f|ix[g]]
            assert diff>=0
            ndiff+=1; positive+=diff>0
    report=dict(n=n,root=root,c=list(c.values()),pi=pi,bases=len(bases),queries=len(values),
                inadmissible=N-len(values),optimal_unforced_bases=len(basis0),
                finite_second_differences=ndiff,strict_second_differences=positive)
    if updater is not None:
        obj=updater(n,root,w,2*sum(pi)); accepted=rejected=0
        def check(f):
            b=sum(ix[e] for e in obj.selected)
            assert obj.bound==values[f]==bases[b] and (f&b)==f
            assert f==sum(ix[e] for e in obj.forced)
        def snapshot(): return obj.bound,obj.selected,obj.forced
        original=snapshot()
        for f in range(N):
            force=[e for e in E if ix[e]&f]
            for order in (force,force[::-1]):
                states=[]; s=0
                for e in order:
                    before=snapshot(); t=s|ix[e]
                    if obj.push(e):
                        assert t in values
                        s=t; states.append((e,before)); check(s); accepted+=1
                    else:
                        assert t not in values and snapshot()==before
                        rejected+=1; break
                for e,before in states[::-1]:
                    assert obj.pop()==e and snapshot()==before
                assert snapshot()==original
        report['author_integration']={'accepted_pushes':accepted,'rejected_pushes':rejected}
    return report


def aux_and_scopes():
    # Optimized-price companion: exact tour upper bounds + exhaustive finite bank.
    E=list(combinations(range(4),2)); t=tours(4)
    u,e,f=(0,1),(0,2),(1,3)
    sets=((),(u,),(e,),(f,),(e,f),(u,e))
    bank=[(0,0,0,0),(0,0,1,0),(0,0,-1,0),(0,0,0,-2)]
    c=dict(zip(E,(3,4,2,2,4,3)))
    top=[min(cost(c,s) for s in t if set(F)<=s) for F in sets]
    all_roots={}
    for root in range(4):
        vals=[]
        for pi in bank:
            exact,_,_,ix,_=oracle(4,root,c,pi)
            vals.append([exact[sum(ix[z] for z in F)] for F in sets])
        all_roots[root]=vals
    at0=all_roots[0]
    assert list(map(max,zip(*at0)))==top==[10,10,12,12,12,14]
    assert [at0[i][j] for j,i in enumerate((0,0,1,2,0,3))]==top
    mix=[top[4]+top[0]-top[2]-top[3],top[5]+top[0]-top[1]-top[2]]
    assert mix==[-2,2]
    # A changed price cannot reuse an arbitrary old unconstrained optimal base.
    old,old_arg,_,_,_=oracle(4,0,c)
    new,new_arg,_,ix,w=oracle(4,0,c,(0,0,0,10))
    assert any(b not in new_arg[0] for b in old_arg[0]); assert old[0]==10
    # Same-root fixed-price positive second difference, and unsafe scopes.
    c=dict(zip(E,(3,2,3,2,4,3)))
    F,G=(1,3),(2,3)
    vals,_,_,ix,_=oracle(4,0,c)
    b=[vals[q] for q in (0,ix[F],ix[G],ix[F]|ix[G])]
    assert b==[10,11,10,12]
    root=[vals[q] for q in (ix[0,1],ix[0,3],ix[0,1]|ix[0,3])]
    assert root==[10,10,11]
    vt=[min(cost(c,s) for s in t if set(query)<=s) for query in ((),(F,),(G,),(F,G))]
    assert vt==[11,11,11,12]  # equality at U cannot exclude singleton F
    restrict=oracle(4,0,c,exclude={(0,2)})[0][ix[F]]
    assert restrict==12>vt[1]
    c2=dict(zip(E,(4,2,3,2,5,4))); vt2=oracle(4,0,c2)[0]
    p=[readtour(s) for s in ('0123','0132','0213')]
    path=[cost(c2,s) for s in p]
    assert path==[13,15,12] and {F,G}<=p[1] and G not in p[2]
    assert all(neighbors(v,z,'=2') for v,z in zip(p,p[1:])) and vt2[ix[F]|ix[G]]==14>path[0]
    c5=dict.fromkeys(combinations(range(5),2),1); q={(1,2),(1,3),(1,4)}
    v5,_,_,ix5,_=oracle(5,0,c5)
    assert v5[sum(ix5[e] for e in q)]==5 and not any(q<=s for s in tours(5))
    return dict(optimized_price_K4={'bank':bank,'by_root':all_roots,'true_tour_bounds':top,'mixed':mix},
                same_price_metric={'exact':b,'tour_upper_bounds':vt,'root_force':root,
                                   'bad_candidate_bound':restrict,'transient_costs':path,
                                   'transient_joint_bound':vt2[ix[F]|ix[G]], 'finite_K5_star_bound':5})


if __name__=='__main__':
    upd=None
    if len(sys.argv)>1:
        src=Path(sys.argv[1])/'tsp/routes/r6_dual/joint_one_tree.py'
        module=importlib.util.module_from_spec(spec:=importlib.util.spec_from_file_location('frozen_me',src))
        spec.loader.exec_module(module)
        upd=module.RootedForcing
    cases=[]
    for n,r,c,pi in [(3,1,(0,0,0),(0,0,0)), (4,0,(-3,-8,-5,-1,-3,-8),(1,-4,-1,0)),
                      (5,3,(0,0,0,0,0,0,0,0,0,0),(-1,)*5),
                      (5,4,(2,3,-8,5,0,-3,6,-2,4,1),(-2,3,0,1,-5))]:
        cases.append(audit_family(n,r,dict(zip(combinations(range(n),2),c)),pi,upd))
    print(json.dumps(dict(independent_cases=cases,scopes=aux_and_scopes()),sort_keys=True))
