"""Build the GE per-edge dataset for one instance.

Candidate edges = all 1-neighbourhood edges of (a) the Delaunay graph (reduced to the
sphere of influence, see GM-2) and (b) the 10-NN graph, plus (c) the top-K alpha edges
(present only as their float value).  Labels:
  1 = 0 if not in the labelled tour, else 1 + (ex-novice index in the tour, capped)
The two exact optima for n <= 16 are kept in the label field ``hk_opt`` (tour == True).

Usage:
  python make_dataset.py --instance pr1002 --tour data/raw/tsplib/tours/pr1002.tour \
      --near <lkh tour file> --out data/ds_pr1002.npz
"""
from __future__ import annotations

import argparse
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geomlib as G
import features as F

INST = G.ROOT / "data" / "raw" / "tsplib" / "instances"


def candidate_pairs(xy, dt_edges):
    """Union of the 10-NN undirected graph and the Delaunay graph restricted to the
    sphere of influence: keep Delaunay edge (i,j) iff it is a mutual kNN edge or one of
    the two endpoints' kNN lists contains the other within the size of the other's NN disk.
    Concretely: keep all 10-NN edges, and Delaunay edges not in the 10-NN graph."""
    idx, d2 = G.knn(xy, 10)
    s = set()
    for i in range(len(xy)):
        for j in idx[i].tolist():
            a, b = (i, j) if i < j else (j, i)
            s.add((a, b))
    kk10 = set(s)
    for (a, b) in dt_edges.tolist():
        s.add((a, b))
    pairs = np.array(sorted(s), dtype=np.int64)
    return pairs, kk10, idx, d2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", required=True)
    ap.add_argument("--tsp", default=None)
    ap.add_argument("--tour", default=None, help="reference/labelled tour file")
    ap.add_argument("--tour-label", default="tour", help="label name for --tour")
    ap.add_argument("--near", default=None, help="second tour file (e.g. LKH near-opt)")
    ap.add_argument("--near-label", default="near")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rebuild", action="store_true", help="force recompute (ignore cache)")
    args = ap.parse_args()

    tsp = args.tsp or str(INST / f"{args.instance}.tsp")
    inst = G.parse_tsp(tsp)
    n = inst["n"]
    xy = inst["xy"]
    if xy is None:
        raise SystemExit("EXPLICIT instance: no coordinates, geometry not applicable")
    t0 = time.time()
    cache = args.out.replace(".npz", "") + "_cache.npz"
    if os.path.exists(cache) and not args.rebuild:
        z = np.load(cache, allow_pickle=True)
        pairs, feats = z["pairs"], {k: z["f_" + k] for k in z["fnames"]}
    else:
        de = G.delaunay_edges(xy)
        pairs, kk10, idx, d2 = candidate_pairs(xy, de)
        feats = F.compute_features(xy, pairs, do_alpha1=True, do_visible=True)
        feats = {k: np.asarray(v) for k, v in feats.items()}
        np.savez_compressed(cache, pairs=pairs, fnames=np.array(list(feats.keys())),
                            **{"f_" + k: v for k, v in feats.items()})
    t_feat = time.time() - t0

    out = {"name": args.instance, "n": n, "pairs": pairs,
           "dist_type": inst["dist_type"], "t_feat": t_feat}
    for k, v in feats.items():
        out["f_" + k] = v
    D = G.dist_matrix(inst)
    out["w_int"] = D[pairs[:, 0], pairs[:, 1]]

    def to_bitset(tour):
        e = G.tour_edges(tour)
        s = set(map(tuple, e.tolist()))
        return np.fromiter((1 if tuple(p) in s else 0 for p in pairs.tolist()),
                           dtype=np.int8, count=len(pairs)), s

    if args.tour:
        tr = G.read_tour(args.tour, n)
        b, s = to_bitset(tr)
        out["y_" + args.tour_label] = b
        out["len_" + args.tour_label] = G.tour_length(inst, tr)
        print(f"{args.instance}: {args.tour_label} tour length {out['len_'+args.tour_label]}"
              f" ({len(s)} edges)")
    if args.near:
        tr = G.read_tour(args.near, n)
        b, s = to_bitset(tr)
        out["y_" + args.near_label] = b
        out["len_" + args.near_label] = G.tour_length(inst, tr)
    if n <= 16:
        c, tour = G.held_karp(D)
        b, s = to_bitset(tour)
        out["y_hk_opt"] = b
        out["len_hk_opt"] = c
        print(f"{args.instance}: Held-Karp optimum {c}")
    np.savez_compressed(args.out, **out)
    print(f"{args.instance}: {len(pairs)} candidate pairs, {len(feats)} features, "
          f"features {t_feat:.1f}s, total {time.time()-t0:.1f}s -> {args.out}")


if __name__ == "__main__":
    main()
