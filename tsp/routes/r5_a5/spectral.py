"""spectral — does x^T L x of the symmetric-difference vector predict the repair scale?

BRIEF item 3.  Graph: the k-nearest-neighbour graph (k = 3) built from the
distance matrix itself (no coordinates used), symmetrised, unweighted.  Inner
product: the Euclidean form on the incidence difference x = 1_T - 1_{T*}, i.e.

    x(v) = (# T-edges at v) - (# T*-edges at v)  in {-2,-1,0,1,2}
    E(T) = x^T L x = sum_{{u,v} in G} (x(u) - x(v))^2

Projection: E(T) is the graph-Dirichlet energy of the difference of the two tour
incidence vectors; its "low-frequency part" is the energy in the lower half of
L's spectrum.  The question the BRIEF asks is whether E predicts the *scale* of
the needed repair better than edge count.

Measured, per instance, over all tours T != T*:
  corr(E(T), delta(T))             and  corr(|T \\ T*|, delta(T))
  Spearman versions, and the rank of E's predictive power vs edge count.
The answer is recorded whether or not it is interesting.
Run: .venv/bin/python -m tsp.routes.r5_a5.spectral
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from tsp.mathtools import enumerate as en
from tsp.routes.r5_a5 import census as C
from tsp.routes.r5_a5.run_census import clustered_matrix, instance_specs

DATA = Path(__file__).resolve().parent / "data"


def knn_laplacian(D, k=3):
    n = D.shape[0]
    W = np.zeros((n, n))
    A = D.astype(float).copy()
    np.fill_diagonal(A, np.inf)
    for i in range(n):
        for j in np.argsort(A[i])[:k]:
            W[i, j] = 1.0
            W[j, i] = 1.0
    return np.diag(W.sum(1)) - W


def incidence(T, n):
    x = np.zeros(n)
    for e in C.edges_of(T):
        a, b = tuple(e)
        x[a] += 1
        x[b] -= 1
    return x


def spearman(a, b):
    ra = np.argsort(np.argsort(a))
    rb = np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def analyse(name, n, clusters, seed, kind):
    D = clustered_matrix(n, clusters, seed, kind)
    L = knn_laplacian(D)
    tours = [list(T) for T in en.iter_tours(n)]
    costs = np.array([C.tour_cost(D, T) for T in tours])
    opt = costs.min()
    Tst = tours[int(np.argmin(costs))]
    Est = C.edges_of(Tst)
    E, EC, DL = [], [], []
    for T, c in zip(tours, costs):
        if c == opt:
            continue
        x = incidence(T, n)
        E.append(float(x @ L @ x))
        EC.append(len(C.edges_of(T) - Est))
        DL.append(float(c - opt))
    E, EC, DL = map(np.array, (E, EC, DL))
    return {"name": name, "n": n, "kind": kind, "num_tours": len(tours),
            "corr_energy_delta": round(float(np.corrcoef(E, DL)[0, 1]), 4),
            "corr_edgecount_delta": round(float(np.corrcoef(EC, DL)[0, 1]), 4),
            "spearman_energy_delta": round(spearman(E, DL), 4),
            "spearman_edgecount_delta": round(spearman(EC, DL), 4),
            "corr_energy_edgecount": round(float(np.corrcoef(E, EC)[0, 1]), 4)}


def main():
    out = []
    for spec in instance_specs(False):
        r = analyse(*spec)
        out.append(r)
        print(f"{r['name']:10s} n={r['n']:2d} r(E,delta)={r['corr_energy_delta']:+.3f} "
              f"r(edges,delta)={r['corr_edgecount_delta']:+.3f} | "
              f"rho(E,delta)={r['spearman_energy_delta']:+.3f} "
              f"rho(edges,delta)={r['spearman_edgecount_delta']:+.3f}", flush=True)
    DATA.mkdir(exist_ok=True)
    (DATA / "spectral.json").write_text(json.dumps(out, indent=1))
    e = np.mean([abs(r["corr_energy_delta"]) for r in out])
    c = np.mean([abs(r["corr_edgecount_delta"]) for r in out])
    print(f"\nmean |r(E,delta)| = {e:.3f}   mean |r(edgecount,delta)| = {c:.3f}")


if __name__ == "__main__":
    main()
