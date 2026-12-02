"""Route PF — settle the angle convention of L4-PR-001 §1 by exact numerics.

Two candidate 'turn angles' at a path i-j-k:
  theta = angle between the vectors y->x and y->z   (the triangle's interior
          angle at y; record text calls this "the rotation carrying y->x to y->z")
  R     = pi - theta  (the *bend*: R=0 iff the path goes straight through,
          R=pi iff it doubles back)
The record's section 1 states BOTH  g^2 = a^2+c^2+2ac cos R  AND
delta = 4ac cos^2(R/2)/(a+c+g).  This script tests all four combinations on
random triangles plus every vertex of the reference tours.
"""
from __future__ import annotations
import math, random, sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsp.harness import parse_tsplib, read_tour


def check(x, y, z):
    a = math.dist(x, y); c = math.dist(y, z); g = math.dist(x, z)
    ux, uy = x[0]-y[0], x[1]-y[1]; wx, wy = z[0]-y[0], z[1]-y[1]
    theta = abs(math.atan2(ux*wy-uy*wx, ux*wx+uy*wy))
    R = math.pi - theta
    d = a + c - g
    out = {}
    out["chord_plus_2ac_cosR"]  = abs(g*g - (a*a+c*c+2*a*c*math.cos(R)))
    out["chord_minus_2ac_cosR"] = abs(g*g - (a*a+c*c-2*a*c*math.cos(R)))
    out["chord_plus_2ac_costheta"] = abs(g*g - (a*a+c*c+2*a*c*math.cos(theta)))
    pred_cosR = 4*a*c*math.cos(R/2)**2/(a+c+g)
    pred_sinR = 4*a*c*math.sin(R/2)**2/(a+c+g)
    pred_costheta = 4*a*c*math.cos(theta/2)**2/(a+c+g)
    out["d_cos2_R"] = abs(pred_cosR-d)
    out["d_sin2_R"] = abs(pred_sinR-d)
    out["d_cos2_theta"] = abs(pred_costheta-d)
    out["kappa_R2_minus_delta"] = abs(a*c/(2*(a+c))*R*R - d)/max(1e-12,d)
    return out


def main():
    random.seed(7)
    agg = {}
    def add(o):
        for k, v in o.items():
            agg[k] = max(agg.get(k, 0.0), v)
    for _ in range(200000):
        add(check((random.uniform(-5,5), random.uniform(-5,5)),
                  (random.uniform(-5,5), random.uniform(-5,5)),
                  (random.uniform(-5,5), random.uniform(-5,5))))
    tourcnt = 0
    for name in ("pr1002", "a280", "ch150", "eil51", "att532", "d1291"):
        inst = parse_tsplib(ROOT / f"data/raw/tsplib/instances/{name}.tsp")
        tour = read_tour(ROOT / f"data/raw/tsplib/tours/{name}.tour")
        pts = inst.coords
        xy = {k: (float(v[0]), float(v[1])) for k, v in pts.items()} if isinstance(pts, dict) \
             else {i+1: (float(p[0]), float(p[1])) for i, p in enumerate(pts)}
        seq = [xy[v] for v in tour]; n = len(seq); tourcnt += n
        for i in range(n):
            add(check(seq[i-1], seq[i], seq[(i+1)%n]))
    print(json.dumps({"max_abs_residual": {k: round(v, 12) for k, v in agg.items()},
                      "triangles": 200000, "tour_vertices": tourcnt}, indent=1))


main()
