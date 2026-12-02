import sys
sys.path.insert(0,'tsp/routes/r4_qv/src')
import core as C
n=6
ident=list(range(n))
can={}
for s in C.cut_shapes(n):
    for r in C.REST:
        seq=C.reconnect(ident,s,r[0],r[1],r[2])
        can.setdefault(C.canonical(seq), set()).add(tuple(seq))
print("canonical", len(can))
for k,v in list(can.items())[:3]:
    print(k, sorted(v))
