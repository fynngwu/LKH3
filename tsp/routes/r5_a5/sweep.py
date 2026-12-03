"""sweep — the decisive attribution sweep: is the coarse move ever stronger than 2/3-opt?

For many seeded clustered instances (n = 6..10) we test, at every *tour* rather
than at selected incumbents:

1. ``coarse_only`` — tours where a "reorder clusters only" move improves the
   tour although **no** 2-opt and **no** 3-opt move does.  This is the only way
   the coarse operation is genuinely different from the fine neighbourhoods;
   every such tour is reported with its full witness.
2. ``fine_only`` — the mirror statistic for "reorder inside one cluster".
3. ``any_coarse`` / ``any_fine`` — how often each move set improves at all.

At n <= 8 *every* tour is tested; at n = 9, 10 a seeded sample of tours plus
all 2-opt optima is tested (exact per tour, sampled over tours; the sampling
frame and size are recorded).

Run: ``.venv/bin/python -m tsp.routes.r5_a5.sweep``
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import enumerate as en                        # noqa: E402
from tsp.routes.r5_a5 import census as C                         # noqa: E402
from tsp.routes.r5_a5.run_census import clustered_matrix         # noqa: E402


def instance_set():
    """(name, n, clusters, seed, kind) — clustered families only, as the BRIEF asks."""
    out = []
    for n, clusters in ((6, [[0, 1], [2, 3], [4, 5]]),
                        (7, [[0, 1], [2, 3], [4, 5, 6]]),
                        (8, [[0, 1, 2], [3, 4], [5, 6, 7]]),
                        (8, [[0, 1], [2, 3], [4, 5], [6, 7]]),
                        (9, [[0, 1, 2], [3, 4, 5], [6, 7, 8]]),
                        (10, [[0, 1, 2, 3], [4, 5, 6], [7, 8, 9]])):
        for kind in ("euclid", "l1"):
            for s in range(3):
                out.append((f"n{n}_{len(clusters)}c_{kind}_s{s}", n, clusters,
                            1000 + 10 * s + n, kind))
    return out


def scan(name, n, clusters, seed, kind, sample_9plus=400):
    D = clustered_matrix(n, clusters, seed, kind)
    cl = C.cluster_of(n, clusters)
    tours = [list(T) for T in en.iter_tours(n)]
    if n <= 8:
        frame, mode = tours, "all"
    else:
        rng = np.random.default_rng(seed)
        idx = rng.choice(len(tours), size=min(sample_9plus, len(tours)), replace=False)
        frame = [tours[int(i)] for i in idx] + [T for T in tours if C.best_2opt(D, T)[0] >= 0]
        mode = f"sample({len(idx)})+all 2opt optima"
    res = {"name": name, "n": n, "kind": kind, "clusters": clusters, "seed": seed,
           "tours_total": len(tours), "frame": mode, "frame_size": len(frame),
           "any_coarse": 0, "any_fine": 0, "any_g2": 0, "any_g3": 0,
           "coarse_only": [], "fine_only": [], "coarse_only_on_2opt_optima": 0,
           "witnesses": []}
    for T in frame:
        g2 = C.best_2opt(D, T)[0]
        g3 = C.best_3opt(D, T)[0]
        gc = C.best_coarse(D, T, cl)[0]
        gf = C.best_fine(D, T, cl)[0]
        res["any_g2"] += g2 < 0
        res["any_g3"] += g3 < 0
        res["any_coarse"] += gc < 0
        res["any_fine"] += gf < 0
        if gc < 0 and g2 >= 0 and g3 >= 0:
            res["coarse_only"].append(T)
            if g2 >= 0:
                res["coarse_only_on_2opt_optima"] += 1
                if len(res["witnesses"]) < 5:
                    res["witnesses"].append(
                        {"tour": T, "cost": C.tour_cost(D, T), "gcoarse": gc,
                         "g2": g2, "g3": g3, "macro": list(C.macro_of(T, cl))})
        if gf < 0 and g2 >= 0 and g3 >= 0:
            res["fine_only"].append(T)
    res["n_coarse_only"] = len(res["coarse_only"])
    res["n_fine_only"] = len(res["fine_only"])
    res["coarse_only"] = res["coarse_only"][:20]
    res["fine_only"] = res["fine_only"][:20]
    return res


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    quick = "--quick" in argv
    specs = instance_set()
    if quick:
        specs = [s for s in specs if s[1] <= 8]
    out = []
    for spec in specs:
        r = scan(*spec)
        out.append(r)
        print(f"{r['name']:22s} n={r['n']:2d} frame={r['frame_size']:6d} "
              f"any g2={r['any_g2']:6d} g3={r['any_g3']:6d} "
              f"coarse={r['any_coarse']:6d} fine={r['any_fine']:6d} | "
              f"COARSE-ONLY={r['n_coarse_only']:3d} FINE-ONLY={r['n_fine_only']:3d}",
              flush=True)
    p = Path(__file__).resolve().parent / "data" / ("sweep_quick.json" if quick else "sweep_full.json")
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, indent=1, default=str))
    tot_c = sum(r["n_coarse_only"] for r in out)
    tot_f = sum(r["n_fine_only"] for r in out)
    tot_t = sum(r["frame_size"] for r in out)
    print(f"\nTOTAL tours tested {tot_t}: coarse-only {tot_c}, fine-only {tot_f}")
    print("wrote", p)
    return out


if __name__ == "__main__":
    main()
