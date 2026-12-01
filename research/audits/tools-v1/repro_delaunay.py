#!/usr/bin/env python3
"""Independent re-run of the struct-stats 'optimal tour not in Delaunay' experiment.

Replicates their instance stream exactly (np.random.default_rng(7);
P = rng.integers(0,1000,(n,2)) for n=8..12, 300 each) but computes the optimum
with the reviewer's own C Held-Karp (n>=10) / brute force (n=8,9) and tests
Delaunay membership with the reviewer's own exact linear-feasibility test.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, "/tmp/v/math")
import small as sm  # noqa: E402

HK = "/tmp/v/math/hk"


def exact_tour_c(P: np.ndarray):
    D = sm.dist_matrix(P)
    inp = f"{len(P)}\n" + "\n".join(" ".join(map(str, row)) for row in D) + "\n"
    out = subprocess.run([HK], input=inp, capture_output=True, text=True, check=True).stdout.split()
    cost = int(out[0])
    cnt = int(out[1])
    tour = [int(x) for x in out[2:]]
    return cost, cnt, tour


def main():
    sizes = (8, 9, 10, 11, 12)
    per = 300
    rng = np.random.default_rng(7)
    out = {"stream": "np.random.default_rng(7); rng.integers(0,1000,(n,2))",
           "sizes": list(sizes), "per_size": per,
           "stats": {}, "examples": []}
    t0 = time.time()
    for n in sizes:
        viol_dt = 0
        viol_gab = viol_rng = viol_b15 = 0
        non_dt_counts = []
        multi = 0
        examples = []
        for k in range(per):
            P = rng.integers(0, 1000, size=(n, 2)).astype(float)
            if n <= 9:
                cost, cnt, tours = sm.brute_force(P)
                tour = tours[0]
            else:
                cost, cnt, tour = exact_tour_c(P)
            multi += int(cnt > 1)
            dt = sm.delaunay_edges(P)
            edges = [(min(a, b), max(a, b)) for a, b in
                     zip(tour, tour[1:] + tour[:1])]
            bad = [e for e in edges if e not in dt]
            non_dt_counts.append(len(bad))
            if bad:
                viol_dt += 1
                if any(not sm.gabriel_edge(P, u, v) for (u, v) in bad):
                    viol_gab += 1
                if any(not sm.beta_skeleton_edge(P, u, v, 1.5) for (u, v) in bad):
                    viol_b15 += 1
                if any(not sm.rng_edge(P, u, v) for (u, v) in bad):
                    viol_rng += 1
                if len(examples) < 4:
                    examples.append({"n": n, "cost": cost, "n_opt": cnt,
                                     "tour": tour, "coords": P.astype(int).tolist(),
                                     "bad_edges": [[int(u), int(v)] for (u, v) in bad]})
        out["stats"][str(n)] = {
            "trials": per,
            "p_instance_has_non_dt_edge": viol_dt / per,
            "p_instance_has_non_rng_edge": viol_rng / per,
            "p_instance_has_non_gabriel_edge": viol_gab / per,
            "p_instance_has_non_beta15_edge": viol_b15 / per,
            "mean_non_dt_edges_per_tour": float(np.mean(non_dt_counts)),
            "n_instances_with_multiple_optima": multi,
        }
        out["examples"].extend(examples)
        print(f"n={n}: {out['stats'][str(n)]}  ({time.time()-t0:.1f}s)", flush=True)
    json.dump(out, open("/tmp/v/math/delaunay_stats.json", "w"), indent=1)
    print("saved /tmp/v/math/delaunay_stats.json")


if __name__ == "__main__":
    main()
