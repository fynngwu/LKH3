"""Route PF — reproduce L4-PR-001 (chord law) and T4-PR-002 (turn-deficiency
identity) on real TSPLIB tours, and compute the quantities a threshold would
need.  Offline research instrument: reference tours are READ here only; no
solver ever sees them.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsp.harness import parse_tsplib, read_tour, check_tour  # noqa: E402


def analyze(name: str) -> dict:
    inst = parse_tsplib(ROOT / f"data/raw/tsplib/instances/{name}.tsp")
    tour = read_tour(ROOT / f"data/raw/tsplib/tours/{name}.tour")
    ok, cost, msg = check_tour(inst, tour)
    assert ok, msg
    pts = inst.coords  # (n,2) or dict?
    xy = {k: (float(v[0]), float(v[1])) for k, v in pts.items()} if isinstance(pts, dict) else \
         {i + 1: (float(p[0]), float(p[1])) for i, p in enumerate(pts)}
    seq = [xy[v] for v in tour]
    n = len(seq)
    L = 0.0
    ds, gs, legs, ts = [], [], [], []
    for i in range(n):
        x, y, z = seq[i - 1], seq[i], seq[(i + 1) % n]
        a = math.dist(x, y)
        c = math.dist(y, z)
        g = math.dist(x, z)
        L += a
        # turn angle R = rotation carrying direction y->x to y->z
        ux, uy = x[0] - y[0], x[1] - y[1]
        wx, wy = z[0] - y[0], z[1] - y[1]
        cr = ux * wy - uy * wx
        dt = ux * wx + uy * wy
        R = abs(math.atan2(cr, dt))
        ds.append(a + c - g)
        gs.append(g)
        legs.append((a, c, g, R))
        ts.append(a + c)
    Sg = sum(gs)
    Sd = sum(ds)
    # (1) chord law: g^2 = a^2+c^2+2ac cos R  and  delta = 4ac cos^2(R/2)/(a+c+g)
    err_g, err_d = 0.0, 0.0
    for a, c, g, R in legs:
        err_g = max(err_g, abs(g * g - (a * a + c * c + 2 * a * c * math.cos(R))) / max(1e-9, a * a))
        pred = 4 * a * c * math.cos(R / 2) ** 2 / (a + c + g)
        err_d = max(err_d, abs(pred - (a + c - g)) / max(1e-12, a + c - g))
    # (2) identities
    resid_correct = 2 * L - Sg - Sd          # T4-PR-002 §1: 2L = Sg + Sd
    resid_prompt = 2 * L - Sg - 2 * Sd       # prompt's written form: 2L = Sg + 2Sd
    # (3) thresholds
    maxleg = max(max(a, c) for a, c, g, R in legs)
    C = maxleg / (L / n)
    D = Sd / L
    max_triple = max(a + c + g for a, c, g, R in legs)
    max_pair = max(a + c for a, c, g, R in legs)
    m = Sd / n
    return dict(
        instance=name, n=n, L_float=L, L_tsplib=cost, L_over_n=L / n,
        max_abs_err_chordlaw=err_g, max_rel_err_deficit=err_d,
        sum_g=Sg, sum_delta=Sd, identity_2L_minus_Sg_minus_Sd=resid_correct,
        prompt_form_2L_minus_Sg_minus_2Sd=resid_prompt,
        D_deficiency=D, C_concentration=C,
        max_triple_over_L=max_triple / L, max_pair_over_L=max_pair / L,
        max_delta=m, max_delta_over_mean_delta=max(ds) / m,
        sound_filter_fires=(max_triple > L),
        inert_margin_n_over_3C=n / (3 * C),
        frac_vertices_pair_gt_mean=sum(1 for t in ts if t > 2 * L / n) / n,
        delta_quantiles=sorted(ds)[:: max(1, n // 20)][:21],
    )


if __name__ == "__main__":
    out = [analyze(s) for s in (sys.argv[1:] or ["pr1002", "a280", "ch150", "eil51"])]
    for r in out:
        print(json.dumps({k: (round(v, 10) if isinstance(v, float) else v)
                          for k, v in r.items() if k != "delta_quantiles"}))
    Path(ROOT / "tsp/routes/r4_pf/data").mkdir(parents=True, exist_ok=True)
    (ROOT / "tsp/routes/r4_pf/data/identity_check.json").write_text(json.dumps(out, indent=1))
