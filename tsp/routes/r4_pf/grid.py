"""Route PF — how much of a near-optimal tour does the turn filter forbid?

For each vertex of a tour (reference or LKH output) with a,c,g,delta:
  mode 1  a + c > theta * 2L/n      (= g + delta > Lambda; the literal mechanism)
  mode 2  delta  > theta * 2L/n     (turn-aware)
  mode 3  a + c + g > L             (the PROVEN-sound threshold, L4-PF-002)
Reported as the fraction of vertices (and of tour-edge mass) that the filter
would refuse.  This is an upper bound on how often it can fire during the
search: a filter that refuses a large share of the edges of an optimal tour is
fighting the optimum, and one that refuses none is inert.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsp.harness import parse_tsplib, read_tour, check_tour

THETAS = [0.5, 1.0, 2.0, 3.0, 4.0, 8.0]


def vertex_data(inst_path, tour):
    inst = parse_tsplib(inst_path)
    pts = inst.coords
    xy = {k: (float(v[0]), float(v[1])) for k, v in pts.items()} if isinstance(pts, dict) \
         else {i+1: (float(p[0]), float(p[1])) for i, p in enumerate(pts)}
    seq = [xy[v] for v in tour]; n = len(seq)
    rows = []
    for i in range(n):
        x, y, z = seq[i-1], seq[i], seq[(i+1) % n]
        a = math.dist(x, y); c = math.dist(y, z); g = math.dist(x, z)
        rows.append((a, c, g, a + c - g))
    return rows


def analyse(name, inst_path, tour_path, label):
    tour = read_tour(tour_path)
    ok, Lcost, msg = check_tour(parse_tsplib(inst_path), tour)
    assert ok, msg
    rows = vertex_data(inst_path, tour)
    n = len(rows)
    L = sum(r[0] for r in rows)
    mu = 2.0 * L / n
    out = {"instance": name, "tour": label, "n": n, "L": L, "n_tsplib": Lcost}
    for theta in THETAS:
        m1 = sum(1 for a, c, g, d in rows if a + c > theta * mu) / n
        m2 = sum(1 for a, c, g, d in rows if d > theta * mu) / n
        out[f"m1_theta{theta:g}"] = round(m1, 4)
        out[f"m2_theta{theta:g}"] = round(m2, 4)
    out["m3_sound"] = round(sum(1 for a, c, g, d in rows if a + c + g > L) / n, 4)
    # distribution of delta / mu
    ds = sorted(d / mu for a, c, g, d in rows)
    out["delta_over_mu_q"] = {q: round(ds[min(n-1, int(q*n))], 3) for q in (0.5, 0.9, 0.99, 1.0)}
    out["max_triple_over_L"] = round(max(a + c + g for a, c, g, d in rows) / L, 4)
    return out


if __name__ == "__main__":
    res = []
    for name in ("pr1002", "a280", "ch150", "eil51", "att532", "d1291"):
        res.append(analyse(name, ROOT / f"data/raw/tsplib/instances/{name}.tsp",
                           ROOT / f"data/raw/tsplib/tours/{name}.tour", "reference"))
    # LKH 100-trial tours collected by run_pf.py (near-optimal, produced by the solver)
    for p in sorted((ROOT / "tsp/routes/r4_pf/data").glob("gate_*/**/tour.tsp")):
        name = p.parts[-4]
        tag = p.parts[-5] + "/" + p.parts[-3]
        res.append(analyse(name, ROOT / f"data/raw/tsplib/instances/{name}.tsp", p, tag))
    out = ROOT / "tsp/routes/r4_pf/data/filter_grid.json"
    out.write_text(json.dumps(res, indent=1))
    for r in res:
        print(json.dumps(r))
