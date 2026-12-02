import time, numpy as np, sys
sys.path.insert(0,'.')
from tsp.mathtools import tourio
from tsp.routes.r4_re import kwin
D = tourio.distance_matrix('d1291')
for k in (10,12):
  V = np.arange(0, k+1)
  dw = D[np.ix_(V,V)]
  t=time.time(); b,i = kwin.fixed_outside(dw,0,k); t1=time.time()-t
  print(k, 'fo', b, i, f'{t1*1000:.2f}ms', flush=True)
