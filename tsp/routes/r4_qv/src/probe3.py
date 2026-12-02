import sys
sys.path.insert(0,'tsp/routes/r4_qv/src')
import core as C
n=6
seq=[0,2,1,3,4,5]
print("seq", seq)
print("canon", C.canonical(seq))
# also reversed
print("canon rev", C.canonical(seq[::-1]))
print("expect (0,2,1,3,4,5)")
