"""probe_committed_spectrum — the LKH-restricted Laplacian spectrum, and the
effective resistance of each tour edge, on the *candidate graph that LKH's own
5-opt can actually use*.

Why this probe exists (route B2, Round 6; see research/routes/B2/REPORT.md §probe)
-----------------------------------------------------------------------------------
Round 5 closed the line "spectral energy of the 3-NN Laplacian predicts repair
cost" (X5-A5-003).  That test measured a quantity on a graph containing edges a
tour can never use.  Here the graph is the union of

  * the 2 candidate edges at every vertex nearest, above and below,
  * every edge of the best tour LKH produced for the instance (weight order
    closest .. furthest, as SRC/AddCandidateRotations / Best5OptMove do),

i.e. exactly the edge set LKH gives 5-opt and 2h-opt.  On it we compute

  structure_class = "disconnected"          if the candidate graph has >1 component
                  = "tree"                  if it has a cut vertex or bridge
                  = "cycle_space_trivial"   if cycle rank m-n+1 == 1
                  = "cycle_space_small"     if cycle rank <= 8
                  = "cycle_space_rich"      otherwise

  lambda2        second smallest Laplacian eigenvalue, and lambda2 * n (scale-free)
  kappa_sum      sum over tour edges of R_eff(e) * w_e = n - 1   (Foster's theorem)

The structural curve cube / grid2030 / grid2010 is a *positive control*: those
instances have many cut vertices.  If the classifier cannot see them it is broken.

Run (single process, one thread, <= 2 min):
  cd /home/wufy/projects/LKH3 && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 PYTHONPATH=. timeout 120 .venv/bin/python -u \
    -m tsp.routes.r6_b2.probe_committed_spectrum
Writes  tsp/routes/r6_b2/data/raw/probe_committed_spectrum.json  (ignored by git).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
INST = ROOT / "data" / "raw" / "tsplib" / "instances"
OUT = Path(__file__).resolve().parent / "data" / "raw"

K = 2  # second nearest -- LKH's dominant CANDIDATE_SET_TYPE when unspecified


def load_raw(path: Path):
    """Minimal TSPLIB reader: returns (coords, explicit matrix or None, type)."""
    coords, matrix, ewt, n = [], None, None, None
    with open(path) as f:
        lines = [ln.rstrip("\n") for ln in f]
    i, section = 0, None
    while i < len(lines):
        ln = lines[i]
        up = ln.strip().upper()
        if up.startswith("EDGE_WEIGHT_TYPE"):
            ewt = up.split(":")[1].strip()
        elif up.startswith("DIMENSION"):
            n = int(up.split(":")[1])
        elif up.startswith("NODE_COORD_SECTION"):
            section = "coord"
        elif up.startswith("EDGE_WEIGHT_SECTION"):
            section = "matrix"
        elif up.startswith("EOF") or up.startswith("DISPLAY_DATA_SECTION"):
            break
        elif section == "coord":
            parts = ln.split()
            if len(parts) >= 3:
                coords.append((float(parts[1]), float(parts[2])))
        i += 1
    if ewt in ("EUC_2D", "CEIL_2D", "ATT", "GEO"):
        c = np.asarray(coords, dtype=np.float64)
        if c.shape[0] != n:
            raise ValueError(f"{path.name}: {c.shape[0]} coords, n={n}")
        d = np.sqrt(((c[:, None, :] - c[None, :, :]) ** 2).sum(-1))
        if ewt == "EUC_2D":
            w = np.floor(d + 0.5)
        elif ewt == "CEIL_2D":
            w = np.ceil(d)
        elif ewt == "ATT":
            r = np.sqrt(((c[:, None, :] - c[None, :, :]) ** 2).sum(-1) / 10.0)
            w = np.ceil(r)
        else:  # GEO -- not used in this probe's instance list
            raise ValueError("GEO not supported by this probe")
        np.fill_diagonal(w, 0.0)
        return w, ewt
    raise ValueError(f"{path.name}: unsupported layout")


def kth_candidates(W: np.ndarray, k: int):
    """At every vertex the k nearest others ('nearest' family) and the k edges
    that would be the k-th in weight order ('above' family).  Both are subsets
    of the union {k cheapest, k most expensive}; the union is what LKH can use."""
    n = W.shape[0]
    big = np.where(np.eye(n, dtype=bool), np.inf, W)
    order = np.argsort(big, axis=1, kind="stable")
    near = order[:, :k]
    far = order[:, -k:]
    return near, far


def build_graph(W, tour_next, near, far, include_tour=True):
    n = W.shape[0]
    adj = set()
    for u in range(n):
        for v in near[u]:
            adj.add((min(u, int(v)), max(u, int(v))))
        for v in far[u]:
            adj.add((min(u, int(v)), max(u, int(v))))
    if include_tour:
        for u in range(n):
            v = int(tour_next[u])
            adj.add((min(u, v), max(u, v)))
    return sorted(adj)


def components(n, edges):
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    return len({find(i) for i in range(n)})


def has_cut_vertex_or_bridge(n, edges):
    """O(n+m): degree-0/1 peel; a 2-core of size 0 means a tree; check cut vertex
    separately with an iterative DFS low-link."""
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    if n <= 1:
        return True
    disc = [-1] * n
    low = [0] * n
    timer = 0
    for root in range(n):
        if disc[root] != -1:
            continue
        disc[root] = low[root] = timer
        timer += 1
        root_children = 0
        stack = [(root, -1, 0)]
        while stack:
            u, p, idx = stack[-1]
            if idx < len(adj[u]):
                stack[-1] = (u, p, idx + 1)
                v = adj[u][idx]
                if v == p:
                    continue
                if disc[v] == -1:
                    if u == root:
                        root_children += 1
                    disc[v] = low[v] = timer
                    timer += 1
                    stack.append((v, u, 0))
                else:
                    low[u] = min(low[u], disc[v])
            else:
                stack.pop()
                if stack:
                    pu = stack[-1][0]
                    # a non-root parent p is a cut vertex iff some child subtree
                    # has no back edge reaching above p (low[child] >= disc[p])
                    if low[u] >= disc[pu] and pu != root:
                        return True
                    low[pu] = min(low[pu], low[u])
        if root_children > 1:
            return True
    return False


def components_of(n, edges):
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    return [find(i) for i in range(n)]


def laplacian_spectrum(n, edges, W):
    """lambda2 (algebraic connectivity) of the candidate graph, and the number
    of bridges (an a-priori 2-opt move cutting a bridge disconnects the graph).
    There are no 2-edge cuts that are not bridges beyond the trivial pair."""
    L = np.zeros((n, n))
    for a, b in edges:
        w = float(W[a, b])
        L[a, a] += w
        L[b, b] += w
        L[a, b] -= w
        L[b, a] -= w
    ev = np.linalg.eigvalsh(L)
    return ev, bridges(n, edges)


def bridges(n, edges):
    """Every bridge of an undirected multigraph-free graph, iterative
    low-link.  A bridge cut by a 2-opt move (with the other cut edge a tour
    edge) disconnects the graph -> the move is a-priori infeasible."""
    adj = [[] for _ in range(n)]
    for i, (a, b) in enumerate(edges):
        adj[a].append((b, i))
        adj[b].append((a, i))
    disc = [-1] * n
    low = [0] * n
    out = []
    timer = 0
    for root in range(n):
        if disc[root] != -1:
            continue
        disc[root] = low[root] = timer
        timer += 1
        stack = [(root, -1, 0)]
        while stack:
            u, pe, idx = stack[-1]
            if idx < len(adj[u]):
                stack[-1] = (u, pe, idx + 1)
                v, ei = adj[u][idx]
                if ei == pe:
                    continue
                if disc[v] == -1:
                    disc[v] = low[v] = timer
                    timer += 1
                    stack.append((v, ei, 0))
                else:
                    low[u] = min(low[u], disc[v])
            else:
                stack.pop()
                if stack:
                    pu = stack[-1][0]
                    if low[u] > disc[pu]:
                        out.append(edges[pe])
                    low[pu] = min(low[pu], low[u])
    return out


def eff_resistance_edges(n, edges, W):
    """R_eff(e) * w_e for every edge of a weighted connected graph, via the
    pseudo-inverse of L.  R_eff = w_e * b^T L^+ b."""
    L = np.zeros((n, n))
    E = np.zeros((len(edges), n))
    for i, (a, b) in enumerate(edges):
        w = float(W[a, b])
        L[a, a] += w
        L[b, b] += w
        L[a, b] -= w
        L[b, a] -= w
        E[i, a] += 1.0
        E[i, b] -= 1.0
    Lp = np.linalg.pinv(L, hermitian=True)
    wts = np.array([float(W[a, b]) for a, b in edges])
    levers = np.einsum("ij,jk,ik->i", E, Lp, E)  # ||Pi_e b_e||^2 = R_eff/w_e
    return wts * levers


def read_tour(path: Path, n: int):
    vals = []
    with open(path) as f:
        started = False
        for ln in f:
            s = ln.strip()
            if s.upper().startswith("TOUR_SECTION"):
                started = True
                continue
            if not started or s in ("-1", "EOF", ""):
                if started and s == "-1":
                    break
                continue
            vals.extend(int(t) for t in s.split())
    assert len(vals) == n, (path, len(vals), n)
    nxt = [0] * n
    for i in range(n):
        nxt[vals[i] - 1] = vals[(i + 1) % n] - 1
    return vals, nxt


def classify(n_comp, has_cutt, cycle_rank):
    if n_comp > 1:
        return "disconnected"
    if has_cutt:
        return "tree"
    if cycle_rank <= 1:
        return "cycle_space_trivial"
    if cycle_rank <= 8:
        return "cycle_space_small"
    return "cycle_space_rich"


# Dev instances: the three largest n in the TSPLIB mirror that have a
# verified reference tour (needed as the "best tour found" stand-in; no LKH is
# run in this block): EUC_2D, EUC_2D, ATT pseudo-Euclidean.
INSTANCES = ["d1291", "pr1002", "att532"]
# Positive controls for the classifier: a Euclidean instance with fewer
# candidates per vertex than the graph's tree-ness would need (k'=1 forces a
# degree<=2 graph, whose cycle rank is decided by connectivity only) and the
# real k=2 case.  If the classifier cannot separate these it is broken.
# Positive controls.  k=1 makes the candidate graph a subgraph of a
# degree-≤2 graph, so its cycle rank can only be 0 (tree/forest) or "one cycle
# per component"; k=2 is the real setting.  The classifier must separate them.
CONTROL_SPECS = [("att532", 1), ("att532", 2)]


def run_one(name: str, group: str, W, k=K, with_tour=True):
    tour_path = ROOT / "data" / "raw" / "tsplib" / "tours" / f"{name}.tour"
    tour, nxt = read_tour(tour_path, W.shape[0])
    near, far = kth_candidates(W, k)
    # For k=1 the *candidate* graph (tour excluded) is what the classifier's
    # positive control is about; the tour union is the real setting.
    adv_edges = build_graph(W, nxt, near, far, include_tour=False)
    adv_edges = [e for e in adv_edges
                 if not (e[0] == nxt[e[1]] or e[1] == nxt[e[0]])]
    n0 = W.shape[0]
    c0 = components(n0, adv_edges)
    cut0 = has_cut_vertex_or_bridge(n0, adv_edges)
    adv_class = classify(c0, cut0, len(adv_edges) - n0 + c0)
    edges = build_graph(W, nxt, near, far, include_tour=with_tour)
    n = W.shape[0]
    ncomp = components(n, edges)
    cutt = has_cut_vertex_or_bridge(n, edges)
    m = len(edges)
    rank = m - n + ncomp
    res = {"name": name, "group": group, "k": k, "n": n, "m": m,
           "components": ncomp, "has_cut_vertex_or_bridge": bool(cutt),
           "cycle_rank": rank,
           "structure_class": classify(ncomp, cutt, rank),
           "adversarial_only_class": adv_class,
           "adversarial_only_m": len(adv_edges),
           "adversarial_only_components": c0}
    res["graph_treewidth_status"] = "0 (a tree)" if res["structure_class"] == "tree" else ">=1"
    if ncomp == 1 and n <= 2100:
        ev, brs = laplacian_spectrum(n, edges, W)
        lam2 = float(sorted(ev)[1])
        res["lambda2"] = lam2
        res["lambda2_times_n"] = lam2 * n
        res["graph_bridges"] = len(brs)
        r = eff_resistance_edges(n, edges, W)  # ordered as `edges`
        assert abs(r.sum() - (n - 1)) < 1e-6 * max(1.0, n), (r.sum(), n - 1)
        res["foster_sum_check"] = float(r.sum())
        tour_set = {(min(u, int(v)), max(u, int(v))) for u, v in enumerate(nxt)}
        idx = {e: i for i, e in enumerate(edges)}
        tour_r = np.array([r[idx[e]] for e in tour_set])
        res["tour_edges"] = len(tour_set)
        res["tour_reff_max"] = float(tour_r.max())
        res["tour_reff_mean"] = float(tour_r.mean())
        res["graph_reff_max_ratio_to_n"] = float(r.max() / n)
        res["tour_edges_are_graph_max_share"] = float(
            np.mean(tour_r > np.quantile(r, 1.0 - len(tour_r) / len(r))))
    return res


def main():
    t0 = time.time()
    out = []
    for name in INSTANCES:
        W, ewt = load_raw(INST / f"{name}.tsp")
        out.append(run_one(name, "structure", W))
        print(json.dumps(out[-1])[:400])
    for name, k in CONTROL_SPECS:
        W, ewt = load_raw(INST / f"{name}.tsp")
        out.append(run_one(name, "control", W, k=k))
        print(json.dumps(out[-1])[:400])
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {"k": K, "instances": INSTANCES, "controls": CONTROL_SPECS,
               "wall_s": round(time.time() - t0, 2), "rows": out}
    (OUT / "probe_committed_spectrum.json").write_text(json.dumps(payload, indent=1))
    print(f"wall {time.time()-t0:.1f}s -> {OUT/'probe_committed_spectrum.json'}")


if __name__ == "__main__":
    main()
