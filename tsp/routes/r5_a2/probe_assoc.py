"""probe_assoc — is the full (extended) interface merge associative?

Fast probe: plain dictionaries, all blocks singletons or size 2, exhaustive
tour-free enumeration.  Prints every counterexample found.
"""
import itertools, random, sys

def pdist(pts):
    n=len(pts); return [[abs(pts[i][0]-pts[j][0])+abs(pts[i][1]-pts[j][1]) for j in range(n)] for i in range(n)]

def interface(C,S):
    S=list(S); out={}
    for i,j in itertools.permutations(S,2):
        best=None
        for p in itertools.permutations([v for v in S if v not in (i,j)]):
            seq=(i,)+p+(j,); c=sum(C[seq[q]][seq[q+1]] for q in range(len(seq)-1))
            best=c if best is None or c<best else best
        out[frozenset((i,j))]=best
    return out

def merge(C,PA,A,PB,B):
    out={}
    for x in A:
        for y in B:
            out[frozenset((x,y))]=min(PA[frozenset((x,p))]+C[p][q]+PB[frozenset((q,y))]
                                      for p in A if p!=x for q in B if q!=y)
    return out

def ext(PA,A,PB,B,M):
    out={}
    for x,y in itertools.combinations(list(A)+list(B),2):
        k=frozenset((x,y))
        if (x in A) != (y in A):
            out[k]=M[k]
        else:
            out[k]= (PA[k] if x in A else PB[k]) if x != y else 0
    return out

def compose(C,FX,X,FY,Y):
    return ext(FX,X,FY,Y,merge(C,FX,X,FY,Y))

def triples(C,A,B,D):
    MA,MB,MC=interface(C,A),interface(C,B),interface(C,D)
    AB=compose(C,MA,A,MB,B)
    BC=compose(C,MB,B,MC,D)
    # both sides are synthesised on the same 4 vertices (right external in D):
    # traverse the doubled matrix with the anti-diagonal 0, then drop the clones.
    C2=[row[:] + [0]*len(row) for row in C] + [[0]*len(C) + row[:] for row in C]
    synl=compose(C2,AB,A,MC,list(D)+list(D))
    synr=compose(C2,MA,A,BC,list(B)+list(B)+list(D))
    l={k:v for k,v in synl.items() if max(k)<len(C)-len(D)}
    r={k:v for k,v in synr.items() if max(k)<len(C)-len(D)}
    return [(tuple(sorted(k)),l[k],r[k]) for k in l if l[k]!=r[k]], (l,r)

if __name__=='__main__':
    rng=random.Random(3); cnt=0
    for t in range(400):
        pts=[(rng.randint(0,9),rng.randint(0,9)) for _ in range(6)]
        C=pdist(pts)
        diff,_=triples(C,[0,1],[2,3],[4,5])
        if diff:
            print('NONASSOC',pts,diff[:4]); cnt+=1
            if cnt>=2: break
    print('found',cnt)
