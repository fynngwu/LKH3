"""M-C: statistics of the *optimal-tour ensemble* by exhaustive enumeration.

For small instances (n <= 16) enumerate ALL optimal tours exactly (allopt.c,
Held-Karp DP with path counts + backtracking).  Ground-truth objects:

  OPT(I)  set of optimal tours, m = |OPT(I)|
  T ~ Uniform(OPT(I)); p_e = P(e in T) = f_e / m
  uncertain edges: 0 < f_e < m; universal edges: f_e = m
  overlap  O = E[|T1 n T2|] = sum_e p_e^2        (T1,T2 iid uniform)
  edge entropy H = -sum_e [p_e log p_e + (1-p_e) log(1-p_e)]
  pairwise symmetric difference cycle structure of Ti △ Tj

Families: uniform, clustered, grid subsets, mirror-symmetric, convex polygon,
small full grids, degenerate (coarse integer lattice).
Outputs /tmp/r3/optensemble.json  (+ per-instance tours for small m in
/tmp/r3/opt/*.txt).

Usage: .venv/bin/python optensemble.py [--quick]
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tspio as T  # noqa: E402

ALLOPT = Path("/tmp/r3/bin/allopt")
OUT = T.WORK


def dist_int(P: np.ndarray) -> np.ndarray:
    d = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
    return np.rint(d).astype(np.int64)


def enumerate_optima(P: np.ndarray):
    n = len(P)
    D = dist_int(P)
    inp = f"{n}\n" + "\n".join(" ".join(map(str, r)) for r in D) + "\n"
    out = subprocess.run([str(ALLOPT)], input=inp, capture_output=True,
                         text=True, check=True).stdout.splitlines()
    hdr = out[0].split()
    cost, nd, flag = int(hdr[0]), int(hdr[1]), int(hdr[2])  # nd = directed
    tours = []
    if flag:
        for line in out[1:]:
            if line.startswith("#"):
                continue
            tours.append(tuple(map(int, line.split())))
    # canonicalise undirected tours (start 0 is fixed; orientation up to reversal)
    canon = set()
    for t in tours:
        r = (0,) + tuple(reversed(t[1:]))
        canon.add(min(t, r))
    return cost, nd // 2, sorted(canon), flag


def edge_of(t) -> frozenset[tuple[int, int]]:
    n = len(t)
    return frozenset((min(t[i], t[(i + 1) % n]), max(t[i], t[(i + 1) % n]))
                     for i in range(n))


def cycles_of_symdiff(A: frozenset, B: frozenset) -> list[int]:
    """Lengths (in edges) of the alternating cycles of the symmetric difference
    of two Hamiltonian cycles (the symmetric difference is a disjoint union of
    even cycles, each alternating between A-only and B-only edges)."""
    from collections import defaultdict
    D = A ^ B
    adj: dict[int, list[int]] = defaultdict(list)
    for u, v in D:
        adj[u].append(v)
        adj[v].append(u)
    seen: set[int] = set()
    lens: list[int] = []
    for v0 in adj:
        if v0 in seen:
            continue
        start, prev, cur, cnt = v0, None, v0, 0
        closed = False
        while True:
            seen.add(cur)
            cnt += 1
            nxts = [w for w in adj[cur] if w != prev]
            if not nxts:
                break
            nxt = nxts[0]
            if nxt == start:
                closed = True
                break
            prev, cur = cur, nxt
        if closed and cnt >= 3:
            lens.append(cnt)
    return lens


def family_instances(kind: str, n: int, rng: np.random.Generator,
                     count: int) -> list[np.ndarray]:
    out = []
    for _ in range(count):
        if kind == "uniform":
            P = rng.integers(0, 1000, size=(n, 2)).astype(float)
        elif kind == "clustered":
            c = rng.integers(2, 4)
            centers = rng.integers(0, 1000, size=(c, 2))
            lab = rng.integers(0, c, size=n)
            P = centers[lab] + rng.normal(0, 40, size=(n, 2))
            P = np.clip(np.rint(P), 0, 1000)
        elif kind == "mirror":
            half = (n + 1) // 2
            A = rng.integers(0, 500, size=(half, 2)).astype(float)
            B = A[::-1].copy()
            B[:, 0] = 1000 - B[:, 0]
            P = np.vstack([A, B])[:n]
            P = np.rint(P)
        elif kind == "convex":
            # regular polygon, integer-rounded (approximate convex position)
            th = np.sort(rng.uniform(0, 2 * np.pi, n))
            R = 500.0
            P = np.rint(np.stack([500 + R * np.cos(th),
                                  500 + R * np.sin(th)], axis=1))
        elif kind == "gridsub":
            g = np.array([[x, y] for y in range(5) for x in range(5)],
                         dtype=float) * 10
            idx = rng.choice(len(g), size=min(n, len(g)), replace=False)
            P = g[idx]
        elif kind == "lattice":
            g = np.array([[x, y] for y in range(4) for x in range(4)],
                         dtype=float) * 5
            idx = rng.choice(len(g), size=min(n, len(g)), replace=False)
            P = g[idx]
        else:
            raise ValueError(kind)
        out.append(np.asarray(P, dtype=float))
    return out


def analyse(P: np.ndarray, fam: str) -> dict:
    n = len(P)
    cost, m, tours, flag = enumerate_optima(P)
    res = {"family": fam, "n": n, "cost": cost, "n_optima": m,
           "enum": int(flag)}
    if m == 1:
        res.update({"uncertain": 0, "universal": n, "H_edge": 0.0,
                    "overlap": float(n), "overlap_frac": 1.0})
        return res
    sets = [edge_of(t) for t in tours]
    freq: dict[tuple[int, int], int] = {}
    for s in sets:
        for e in s:
            freq[e] = freq.get(e, 0) + 1
    p = np.array([c / m for c in freq.values()])
    res.update({
        "uncertain": int(((p > 0) & (p < 1)).sum()),
        "universal": int((p == 1).sum()),
        "universe": len(p),
        "H_edge": float(-(p * np.log(p + 1e-300) +
                          (1 - p) * np.log(1 - p + 1e-300)).sum()),
        "overlap": float((p * p).sum()),
    })
    res["overlap_frac"] = float((p * p).sum() / n)
    # public edge probability mass: fraction of optimal tours' edge mass
    # carried by edges with p<1 (i.e. variable part of the structure)
    res["var_edge_mass"] = float((p * (1 - p)).sum() / n)
    # pairwise symmetric-difference/cycle structure (all pairs when m small)
    if len(tours) <= 60:
        cycle_lens = []
        d_hist: dict[int, int] = {}
        for i in range(len(tours)):
            for j in range(i + 1, len(tours)):
                D = sets[i] ^ sets[j]
                d_hist[len(D)] = d_hist.get(len(D), 0) + 1
                cycle_lens.extend(cycles_of_symdiff(sets[i], sets[j]))
        res["pairwise_symdiff_hist"] = {str(k): v for k, v in
                                        sorted(d_hist.items())}
        if cycle_lens:
            cl = np.asarray(cycle_lens)  # cycle lengths in *edges*
            res["cycle_len"] = {"n": len(cl),
                                "min": int(cl.min()), "max": int(cl.max()),
                                "mean": float(cl.mean()),
                                "hist": {str(k): int((cl == k).sum())
                                         for k in np.unique(cl)}}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    rng = np.random.default_rng(2026)
    sizes = (8, 9, 10, 11, 12, 13, 14) if not a.quick else (9, 11, 13)
    cnt = {"uniform": 40, "clustered": 25, "mirror": 15, "convex": 15,
           "lattice": 20, "gridsub": 12}
    rows = []
    for fam, c in cnt.items():
        for n in sizes:
            for P in family_instances(fam, n, rng, c):
                r = analyse(P, fam)
                rows.append(r)
            print(f"  {fam} n={n} done (cum {len(rows)})", flush=True)
    # full small grids
    for r_, c_ in ((3, 3), (3, 4), (4, 4)):
        P = np.array([[x, y] for y in range(r_) for x in range(c_)],
                     dtype=float) * 10
        rows.append(analyse(P, "fullgrid"))
    # persist
    (OUT / "optensemble.json").write_text(json.dumps(rows, indent=1))
    # summary tables
    import collections
    print("=== n_optima distribution by family (fraction m=1 / m=2 / 3-5 / >5) "
          "and mean m")
    for fam in ("uniform", "clustered", "mirror", "convex", "lattice",
                "gridsub", "fullgrid"):
        rr = [r for r in rows if r["family"] == fam]
        if not rr:
            continue
        ms = np.array([r["n_optima"] for r in rr])
        print(f"{fam:9s} n_inst={len(rr):4d} P(m=1)={np.mean(ms == 1):.3f} "
              f"P(m=2)={np.mean(ms == 2):.3f} P(3-5)={np.mean((ms >= 3) & (ms <= 5)):.3f} "
              f"P(>5)={np.mean(ms > 5):.3f} mean={ms.mean():.2f} max={ms.max()}")
    print("=== by n, uniform+mirror pooled: mean m, P(multi), mean overlap_frac")
    for n in sizes:
        rr = [r for r in rows if r["n"] == n and r["family"] in
              ("uniform", "mirror", "convex", "clustered", "lattice", "gridsub")]
        if not rr:
            continue
        ms = np.array([r["n_optima"] for r in rr])
        ov = np.mean([r["overlap_frac"] for r in rr])
        print(f"n={n:2d} n_inst={len(rr):4d} mean_m={ms.mean():.2f} "
              f"P(m>1)={np.mean(ms > 1):.3f} mean_overlap_frac={ov:.3f}")
    print("=== full grids")
    for r in rows:
        if r["family"] == "fullgrid":
            print(" n=", r["n"], "cost=", r["cost"], "m=", r["n_optima"],
                  "uncertain=", r["uncertain"], "overlap=", round(r["overlap"], 2),
                  r.get("cycle_len", {}).get("hist", ""))
    print(f"wrote {OUT/'optensemble.json'}  ({len(rows)} instances)")


if __name__ == "__main__":
    main()
