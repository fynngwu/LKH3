import sys
sys.path.insert(0,'tsp/routes/r4_qv/src')
import core as C
n=6
ident=list(range(n))
sh=C.cut_shapes(n)
res={}
for s in sh:
    for r in C.REST:
        res.setdefault(C.canonical(C.reconnect(ident,s,r[0],r[1],r[2])), []).append((s,r))
print("distinct", len(res))
# count how many distinct per first-coordinate group
for name, fn in [("recon_vals", lambda s,r: C.reconnect(ident,s,r[0],r[1],r[2]))]:
    vals=[fn(s,r) for s in sh for r in C.REST]
    print("total", len(vals), "distinct raw", len({tuple(v) for v in vals}))
print("n shapes", len(sh))
