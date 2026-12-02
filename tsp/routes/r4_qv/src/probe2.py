import sys, itertools
sys.path.insert(0,'tsp/routes/r4_qv/src')
import core as C
n=6
ident=list(range(n))
raw=set()
for s in C.cut_shapes(n):
    for r in C.REST:
        seq=C.reconnect(ident,s,r[0],r[1],r[2])
        raw.add(tuple(seq))
print("raw distinct directed cycles", len(raw))
# canonicalise each raw cycle manually
can=set()
for seq in raw:
    can.add(C.canonical(seq))
print("canonical", len(can))
