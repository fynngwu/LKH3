"""Mechanism-level yield: exact DP on a converged incumbent, no budget charged.

This is the honest ceiling of the compression idea: the fragment system is cut
from a *mature* tour, then every arrangement of the fragments is searched
exactly (m <= 12).  Gain > 0 is only possible if the fragment system admits an
arrangement the incumbent does not use -- which cannot happen for `inc`, by the
charter's corollary, and can happen for a source that deliberately breaks the
incumbent's own segmentation (`disp`) or for random cuts (`rand`).

Command:
  taskset -c 17 .venv/bin/python -m tsp.routes.r7_a9.dp_ceiling
"""
import csv, json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import tsp.harness as H
from tsp.routes.r7_common import tourlib as TL
from tsp.routes.r7_common import reference as R
from tsp.routes.r7_a9 import amso

OUT = Path(__file__).resolve().parent / "results"
BASE = ROOT / "tsp" / "runs" / "r7_base" / "inputs"
INSTS = ["eil101", "u1k", "c1k", "g1k", "pr1002"]
MS = [4, 8, 12]
REPEATS_RAND = 3


def main():
    rows = []
    for name in INSTS:
        inst = TL.load_instance(name)
        tpath = BASE / f"{name}_s1_B10.tour"
        tour = H.read_tour(tpath)
        c0 = int(inst.tour_length(tour))
        ok, c0h, _ = H.check_tour(inst, tour)
        assert ok and c0 == c0h, (name, c0, c0h)
        for m in MS:
            for src in ("inc", "rand", "disp"):
                reps = REPEATS_RAND if src == "rand" else 1
                for rep in range(reps):
                    if src == "inc":
                        frags = amso.cut_inc(tour, m)
                    elif src == "rand":
                        frags = amso.cut_rand(tour, m, np.random.default_rng(100 * m + rep))
                    else:
                        frags = amso.cut_disp_inst(inst, tour, m)
                    c, order, orient, _ = R.exact_arrangement_dp(inst, frags)
                    exp = TL.expand(frags, order, orient)
                    okv, cv, _ = H.check_tour(inst, exp)
                    assert okv and cv == c, (name, src, m, rep, cv, c)
                    rows.append({"instance": name, "n": inst.n, "source": src, "m": m,
                                 "rep": rep, "incumbent": c0, "dp_optimum": int(c),
                                 "gain": c0 - int(c), "gain_ppm": round(1e6 * (c0 - c) / c0, 2),
                                 "changed": int(c0 != c)})
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "dp_ceiling.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # markdown, aggregated by (source, m)
    lines = ["# R7 — exact-DP ceiling on converged LKH tours (no budget charged)", "",
             "Every row: incumbent = LKH-3.0.6 10 s seed 1 (verified); `dp_optimum` = exact best",
             "arrangement of the fragment system (all m!2^m arrangements, validated against",
             "brute force at m <= 7); `gain_ppm` = 1e6*(incumbent-dp)/incumbent.", "",
             "| instance | n | source | m | incumbent | dp optimum | gain | gain ppm | changed |",
             "|---|---:|---|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        lines.append(f"| {r['instance']} | {r['n']} | {r['source']} | {r['m']} | {r['incumbent']} | "
                     f"{r['dp_optimum']} | {r['gain']} | {r['gain_ppm']} | {r['changed']} |")
    lines += ["", "## Aggregates (mean ppm by source and m)", "",
              "| source | m | cells | mean ppm | cells with gain |", "|---|---:|---:|---:|---:|"]
    for src in ("inc", "rand", "disp"):
        for m in MS:
            sel = [r for r in rows if r["source"] == src and r["m"] == m]
            if not sel:
                continue
            lines.append(f"| {src} | {m} | {len(sel)} | {np.mean([r['gain_ppm'] for r in sel]):.2f} | "
                         f"{sum(r['changed'] for r in sel)} |")
    (OUT / "dp_ceiling.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[-12:]))


if __name__ == "__main__":
    main()
