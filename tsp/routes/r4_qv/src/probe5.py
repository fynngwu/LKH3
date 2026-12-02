import sys, itertools
sys.path.insert(0,'tsp/routes/r4_qv/src')
import core as C
n=6
ident=list(range(n))
allreads=set()
for s in C.cut_shapes(n):
    for r in C.REST:
        allreads.add(tuple(C.reconnect(ident,s,r[0],r[1],r[2])))
print("G size (raw)", len(allreads))
t=(0,3,4,1,5,2)
nb={C.canonical([t[v] for v in rd]) for rd in allreads}
print("neighbours of t", len(nb))
# brute force over all cut triples x perms x dirs
res=set()
for cuts in itertools.combinations(range(1,n),3):
    c1,c2,c3=cuts
    paths=[t[c3:]+t[:c1], t[c1:c2], t[c2:c3]]
    for perm in itertools.permutations(range(3)):
        for dirs in itertools.product([0,1],repeat=3):
            seq=[]
            for pi in perm:
                seg=paths[pi] if dirs[pi]==0 else paths[pi][::-1]
                seq.extend(seg)
            res.add(C.canonical(seq))
print("brute neighbours", len(res), "covered by G", len(res & nb), "missing", len(res - nb))
