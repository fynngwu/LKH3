"""RK feature bank — generation 0 + 1.

Every feature is edge-local, deterministic and computable from the point set
alone (no reference tour, no model).  IDs follow research/features/F4-RK-NNN.

Design: for a set of edges (i,j) (0-based) we compute a dict of float arrays.
All quantities are scale-free where noted, so a model trained on dev instances
transfers across n and instance families.

FEATURES (gen 0)
  F4-RK-001 d_over_nn      d_ij / (nn_i + nn_j)/2  -- edge length relative to the
                           endpoints' nearest-neighbour scales (local density)
  F4-RK-002 d_over_R       d_ij / circumradius of the point set
  F4-RK-003 rank_min       min(NN rank of i at j, NN rank of j at i) (id tiebreak)
  F4-RK-004 rank_max
  F4-RK-005 rank_sum       rank_i + rank_j
  F4-RK-006 rank_asym      |rank_i - rank_j| / (rank_i + rank_j + 1)
  F4-RK-007 lens_empty     largest alpha such that the beta-lune of (i,j) is empty
                           (beta-lune emptiness; 2 = empty disk on both sides)
  F4-RK-008 clock_ratio    #points within disk d_ij/2 about i / same about j
  F4-RK-009 north_count    #points p with angle(p-i, j-i) in +/-60 deg, p inside
                           disk(i, d_ij)   (directional crowding on i's side)
  F4-RK-010 angle_fan_rank rank of direction (j-i) among the k nearest directions
                           of i (are i and j "angularly adjacent"?)

FEATURES (gen 1 -- written after reading gen-0 SHAP)
  F4-RK-011 knn_overlap    |N_k(i) ∩ N_k(j)| / k   (local neighbourhood identity)
  F4-RK-012 ring_count     #points in the annulus [d/2, d] around the midpoint
  F4-RK-013 eccen_rank     mean normalised projection eccentricity of i and j
                           w.r.t. their own local point clouds
  F4-RK-014 straddle       is the edge a "bridge" between two density clusters:
                           d_ij / (d_i,5th + d_j,5th)
"""
from __future__ import annotations

import math

import numpy as np
from scipy.spatial import cKDTree


class FeatBank:
    def __init__(self, inst, knn_k: int = 20):
        self.inst = inst
        self.n = inst.n
        self.k = knn_k
        self.xy = np.asarray(inst.coords, dtype=np.float64)
        # integer TSPLIB distances are what LKH uses; ranks use them so that
        # ties are broken exactly as LKH's distance comparisons would.
        from rkdata import pair_dists
        self.pd = pair_dists
        self.tree = cKDTree(self.xy)
        # R = circumradius of the bounding box circumcircle (scale only)
        c = (self.xy.max(0) + self.xy.min(0)) / 2
        self.R = float(np.hypot(*(self.xy.max(0) - self.xy.min(0))) / 2 + 1e-9)
        self.center = c
        # k-NN by Euclidean, ranks by integer distance with id tiebreak
        kq = min(self.k, self.n - 1)
        self.kq = kq
        dd, ii = self.tree.query(self.xy, k=kq + 1)
        self.knn_d = dd[:, 1:]
        self.knn_i = ii[:, 1:]
        self.nn1 = np.maximum(self.knn_d[:, 0], 1e-9)
        self.nn5 = np.maximum(self.knn_d[:, min(4, kq - 1)], 1e-9)
        self.nn10 = np.maximum(self.knn_d[:, min(9, kq - 1)], 1e-9)
        # per-node sorted (distance, id) lists -> rank lookup via dict
        self._rank_cache: dict[int, dict[int, int]] = {}

    # -- helpers -----------------------------------------------------------
    def rank(self, i: int, j: int) -> int:
        """0-based NN rank of j among i's neighbours (rank 0 = nearest)."""
        r = self._rank_cache.get(i)
        if r is None:
            js = self._knn_ids_by_dist(i)
            r = {int(v): int(t) for t, v in enumerate(js)}
            self._rank_cache[i] = r
        v = r.get(j)
        return v if v is not None else self.kq + 5

    def _knn_ids_by_dist(self, i: int) -> np.ndarray:
        """k-NN ids of i ordered by (integer distance, node id).

        Explicit list sort: np.lexsort and negated-argsort are unreliable on
        this numpy build (see rktrain.py numpy-safety note), and LKH compares
        integer distances, so ordering on d then id matches it."""
        cand = self.knn_i[i]
        d = self.pd(self.inst, np.full(len(cand), i + 1), cand + 1)
        pairs = sorted((int(a), int(b)) for a, b in zip(d, cand))
        return np.array([b for _, b in pairs], dtype=np.int64)

    # -- the feature function ---------------------------------------------
    def compute(self, ei: np.ndarray, ej: np.ndarray) -> dict[str, np.ndarray]:
        """ei, ej: 0-based node arrays of equal length.  Returns feature dict."""
        ei = np.asarray(ei, np.int64)
        ej = np.asarray(ej, np.int64)
        xy = self.xy
        d = self.pd(self.inst, ei + 1, ej + 1).astype(np.float64)
        f: dict[str, np.ndarray] = {}

        # 001 local-density-normalised length
        f["d_over_nn"] = d / (0.5 * (self.nn1[ei] + self.nn1[ej]))
        # 002 global-scale-normalised length
        f["d_over_R"] = d / self.R
        # 003-006 ranks
        rmin = np.empty(len(ei)); rmax = np.empty(len(ei))
        for t in range(len(ei)):
            a = self.rank(int(ei[t]), int(ej[t]))
            b = self.rank(int(ej[t]), int(ei[t]))
            rmin[t] = min(a, b); rmax[t] = max(a, b)
        f["rank_min"] = rmin
        f["rank_max"] = rmax
        f["rank_sum"] = rmin + rmax
        f["rank_asym"] = np.abs(rmin - rmax) / (rmin + rmax + 1.0)

        # 007 beta-lune emptiness (largest beta with empty lune, in {1.0,1.25,...,2.0})
        f["lens_empty"] = self._lune_beta(xy[ei], xy[ej], d)
        # 008 clock ratio: #points closer to i than d/2 over same for j
        ci = np.array([len(self.tree.query_ball_point(xy[a], 0.5 * dd + 1e-12))
                       for a, dd in zip(ei, d)], dtype=np.float64)
        cj = np.array([len(self.tree.query_ball_point(xy[b], 0.5 * dd + 1e-12))
                       for b, dd in zip(ej, d)], dtype=np.float64)
        f["clock_ratio"] = np.log1p(ci) - np.log1p(cj)
        # 009 directional crowding (north count on i's side)
        f["north_count"] = self._north(xy[ei], xy[ej], d)
        # 010 angle-fan rank
        f["angle_fan_rank"] = self._angle_rank(ei, ej)
        # ---- generation 1 -------------------------------------------------
        # 011 k-NN overlap
        f["knn_overlap"] = self._knn_overlap(ei, ej)
        # 012 annulus count around the midpoint
        mid = 0.5 * (xy[ei] + xy[ej])
        r2 = np.array([len(self.tree.query_ball_point(m, dd)) for m, dd in zip(mid, d)],
                      dtype=np.float64)
        f["ring_count"] = r2 - (ci + cj)
        # 013 eccentricity rank of the endpoints in their local 10-NN cloud
        f["eccen"] = self._eccen(ei) + self._eccen(ej)
        # 014 cluster-bridge ratio
        f["straddle"] = d / (self.nn5[ei] + self.nn5[ej])
        return f

    # -- sub-computations --------------------------------------------------
    def _lune_beta(self, P, Q, d):
        """Largest beta in {1,1.25,...,2} whose beta-lune of (P,Q) is empty.

        beta-lune = lens intersection of the two disks of radius beta*d/2; for
        beta=2 it is the disk with PQ as diameter (Gabriel lens).  Emptiness is
        tested with the standard two-centre criterion (point p is in both disks
        iff |p-c1| <= beta d/2 and |p-c2| <= beta d/2).
        """
        betas = [1.0, 1.25, 1.5, 1.75, 2.0]
        out = np.zeros(len(P))
        m = len(P)
        for t in range(m):
            p, q, dd = P[t], Q[t], d[t]
            u = q - p
            L = math.hypot(*u)
            if L < 1e-12:
                out[t] = 2.0
                continue
            u = u / L
            # two centres of intersection of disks radius b*L/2 about p and q
            got = 0.0
            for b in betas:
                h = 0.5 * L * math.sqrt(max(b * b - 1.0, 0.0))
                c1 = p + 0.5 * u * L + np.array([-u[1], u[0]]) * h
                c2 = p + 0.5 * u * L - np.array([-u[1], u[0]]) * h
                rad = 0.5 * b * L
                # candidate points: those within rad of the midpoint
                idx = self.tree.query_ball_point(p + 0.5 * u * L, rad)
                ok = True
                for w in idx:
                    pw = self.xy[w]
                    if np.linalg.norm(pw - c1) <= rad and np.linalg.norm(pw - c2) <= rad:
                        ok = False
                        break
                if ok:
                    got = b
                else:
                    break
            out[t] = got
        return out

    def _north(self, P, Q, d):
        out = np.zeros(len(P))
        for t in range(len(P)):
            p, q, dd = P[t], Q[t], d[t]
            u = q - p
            L = math.hypot(*u)
            if L < 1e-12:
                continue
            u = u / L
            idx = self.tree.query_ball_point(p, dd)
            cnt = 0
            for w in idx:
                v = self.xy[w] - p
                Lv = math.hypot(*v)
                if Lv < 1e-12:
                    continue
                cosang = (v @ u) / Lv
                if cosang > 0.5:          # within 60 deg of the edge direction
                    cnt += 1
            out[t] = cnt
        return out

    def _angle_rank(self, nodes_i, nodes_j):
        """Rank (0-based) of direction Q-P among the directions of i's k NN.

        Feature F4-RK-010 measures whether the two endpoints are *angularly
        adjacent*: if few neighbours of i lie within +-18 deg of the direction
        to j, the edge points into an empty wedge (a Delaunay-like direction),
        which a tour prefers unless the edge is a long bridge.
        """
        out = np.zeros(len(nodes_i))
        for t in range(len(nodes_i)):
            a, b = int(nodes_i[t]), int(nodes_j[t])
            v = self.xy[b] - self.xy[a]
            L = math.hypot(*v)
            if L < 1e-12:
                continue
            u = v / L
            w = self.xy[self.knn_i[a]] - self.xy[a]
            Lw = np.maximum(np.hypot(w[:, 0], w[:, 1]), 1e-12)
            cosang = (w @ u) / Lw
            out[t] = float(np.sum(cosang > 0.951))   # within +-18 deg
        return out

    def _knn_overlap(self, ei, ej):
        out = np.zeros(len(ei))
        sets = {}
        for t in range(len(ei)):
            a, b = int(ei[t]), int(ej[t])
            for x in (a, b):
                if x not in sets:
                    sets[x] = set(int(v) for v in self.knn_i[x])
            out[t] = len(sets[a] & sets[b]) / max(self.kq, 1)
        return out

    def _eccen(self, nodes):
        out = np.zeros(len(nodes))
        cache = {}
        for t, x in enumerate(nodes):
            x = int(x)
            if x not in cache:
                c = self.xy[self.knn_i[x]].mean(0)
                r = np.linalg.norm(self.xy[self.knn_i[x]] - c, axis=1)
                cache[x] = float(r.max() / max(r.mean(), 1e-9))
            out[t] = cache[x]
        return out
