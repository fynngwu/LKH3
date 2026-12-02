"""Experiment Q1 (route RE): segment optimality, optimum vs near-optimum tours.

For each (instance, labelled tour, k in K) over ALL n windows (every rotation,
so no cut placement enters):

  fo_bad : fixed-outside windows that are improvable (R2 block-LNS predicate)
  fb_bad : free-boundary windows that are improvable (= certificate that the
           tour is not "segment-local" at this k; R2 did not measure this)
  t2_bad : windows containing a strictly improving 2-opt move with all four
           endpoints in-window (= certificate of non-2-optimality)

Commands:
  .venv/bin/python tsp/routes/r4_re/exp_q1.py --inst pr1002 --tours ref,2s_seed1 --k 10 12 14
Output: one JSON line per (instance, tour, k) appended to --out.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tsp.mathtools import tourio
from tsp.routes.r4_re import query_dp

ROOT = Path(__file__).resolve().parents[3]
TD = ROOT / "tsp/routes/r4_re/data/tours"


def load_tour(inst, label):
    if label == "ref":
        p = tourio.find_reference_tour(inst)
        if p is None:
            raise SystemExit(f"no reference tour for {inst}")
        return tourio.read_tour_file(p), str(p)
    p = TD / inst / label / "tour.tsp"
    if not p.exists():
        raise SystemExit(f"missing tour {p}")
    return tourio.read_tour_file(p), str(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inst", required=True)
    ap.add_argument("--tours", required=True)
    ap.add_argument("--k", nargs="*", type=int, default=[8, 10, 12, 14])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    D = tourio.distance_matrix(a.inst)
    opt = tourio.published_optimum(a.inst)
    for lab in a.tours.split(","):
        t, path = load_tour(a.inst, lab)
        c = tourio.tour_cost(D, t)
        for k in a.k:
            s = query_dp.segment_stats(D, t, k)
            row = {"inst": a.inst, "n": len(D), "tour": lab, "path": path, "cost": c,
                   "opt": opt, "gap_ppm": ((c - opt) / opt * 1e6) if opt else None, **s}
            row.pop("bad_starts", None)
            with open(a.out, "a") as f:
                f.write(json.dumps(row) + "\n")
            print(f"{a.inst:9s} {lab:10s} k={k:2d} cost={c} gap={(row['gap_ppm'] or 0):8.1f}ppm "
                  f"fo_bad={s['fo_bad']:4d} fb_bad={s['fb_bad']:4d} t2_bad={s['t2_bad']:4d} "
                  f"fo_gain={s['fo_gain_sum']} fb_gain={s['fb_gain_sum']}", flush=True)


if __name__ == "__main__":
    main()
