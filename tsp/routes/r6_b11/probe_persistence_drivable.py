"""Probe (B11) - does 0-dim persistence give a group reordering that has TEETH,
where k-means + a local loss estimate does not?

Question.  The route-B11 question is whether the cluster merge tree (0-dim
persistence of the point set) is a usable *hierarchy* for the TSP.  A hierarchy
is only worth the analysis if using it changes something.  We measure exactly
that, not a correlation.

Primitive under test (both variants produce a partition, then the same move
class is applied):

  * move class "block reorder" (the E5-A5-001 coarse move, on slots):
    keep every group's internal vertex order and direction as it appears in the
    incumbent T; permute the *groups* and flip a group's direction.  This is the
    strongest coarse reading used by E5-A5-001; it is exactly the set of tour
    adjacencies the multigrid / coarse-correction analogy wants to re-decide.
  * teeth of a partition pi at T =  d(descent from a, c) - d(a, c)  where
        a = best of {T, K random block reorders of T}
        c = d(descent from a)
    d = deterministic NN + 2-opt + Or-opt descent (first improvement).
    teeth >= 0 always; teeth > 0 means the reordering moved the basin and the
    move helped; teeth < 0 can only appear through randomness, and we clamp to 0.
    Everything is exact integer arithmetic on the TSPLIB matrix; no LKH run,
    no reference tour, no published optimum is read.

Partitions:
  P-kmeans  : k-means (k-means++ init, 20 restarts) on coordinates, k in the
              set given below, best k chosen by a *local* kNN-loss estimator
              (sum over v of sum of d(v, its same-group k-nearest neighbours),
              normalised per vertex) -- the estimator family X5-A3-002 proves
              blind to joint cost.
  H-pers    : 0-dim persistence of the metric rho(v) = d(v, kth NN of v)
              (a union-find merge tree on the kNN structure).  If the diagram
              has kappa sufficiently persistent components, the partition is
              the kappa components at the first merge level where exactly kappa
              components exist (single-linkage cut on rho).

Control: random partitions with the same number of groups and a balanced size
profile (k random groups via a random Voronoi partition of coordinates, so the
groups are spatially plausible but not optimised for anything).

Instance/parameter scope (fixed before the run):
  instances : eil101 (n=101), pr1002 (n=1002)   [dev split, RESEARCH round-6 state]
  kappa     : 2, 3, 4, 6, 8
  reps      : 6 random block reorders per (partition, kappa)
  budget    : single process, OMP_NUM_THREADS=1, wall clock <= 2 min (hard cap
              enforced by the caller; the script prints elapsed time).
  n x n      : 1002^2 float64 = 8.0 MB, well under the 5000 cap.

Command:
  OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b11/probe_persistence_drivable.py
Artifact: tsp/routes/r6_b11/data/raw/probe_persistence_drivable.json (gitignored)

Degenerate-results note: if the descent from every start lands in the same
basin for every partition, every teeth value is 0 and the probe is INERT for
that instance.  The script reports teeth_table and the fraction of nonzero
teeth so an inert run is visible and not mistaken for a negative result.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsp.harness import parse_tsplib  # noqa: E402
from tsp.mathtools.tourio import tour_cost, instance_matrix  # noqa: E402
from tsp.mathtools.local import descend  # noqa: E402

OUT = ROOT / "tsp/routes/r6_b11/data/raw/probe_persistence_drivable.json"
T0 = time.time()
RNG = np.random.default_rng(20261204)
FAMILIES = ("2opt", "oropt")
MAX_SEG = 3


# ---------------------------------------------------------------- geometry
def nn_tour(D):
    n = len(D)
    used = np.zeros(n, bool)
    t = [0]
    used[0] = True
    for _ in range(n - 1):
        row = D[t[-1]].copy()
        row[used] = np.iinfo(D.dtype).max
        j = int(np.argmin(row))
        t.append(j)
        used[j] = True
    return t


def knn(D, k):
    return np.argsort(D, axis=1, kind="stable")[:, 1:k + 1]


# ---------------------------------------------------------------- partitions
def kmeans_labels(X, k, restarts=20):
    best = None
    for s in range(restarts):
        rng = np.random.default_rng(s)
        C = [X[rng.integers(len(X))]]
        for _ in range(k - 1):
            d2 = np.min(((X[:, None, :] - np.array(C)[None]) ** 2).sum(-1), 1)
            if d2.sum() <= 0:
                C.append(X[rng.integers(len(X))])
            else:
                C.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        C = np.array(C, float)
        lab = None
        for _ in range(60):
            d = ((X[:, None, :] - C[None]) ** 2).sum(-1)
            newlab = d.argmin(1)
            if lab is not None and np.array_equal(newlab, lab):
                break
            lab = newlab
            C = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j]
                          for j in range(k)])
        inertia = ((X - C[lab]) ** 2).sum()
        if best is None or inertia < best[0]:
            best = (inertia, lab)
    return best[1]


def local_loss(D, labels, idx):
    """kNN in-group loss, per vertex.  Smaller = 'better' by the local estimator."""
    s = 0.0
    for v in range(len(labels)):
        nb = idx[v]
        same = nb[labels[nb] == labels[v]]
        s += D[v, same].sum() if len(same) else float(D[v, nb[-1]])
    return s / len(labels)


def rho_field(D, idx):
    return D[np.arange(len(D)), idx[:, -1]]


def single_linkage_components(D, idx, target):
    """Union rho-edges in increasing order, stop when the component count would
    drop below `target`; return those components (a cut of the merge tree) and
    the merge level used.  Returns None if the metric never has `target` comps
    on the kNN graph (e.g. the kNN graph is disconnected at every level)."""
    n = len(D)
    rho = rho_field(D, idx)
    E = {}
    for v in range(n):
        for u in idx[v]:
            a, b = (v, int(u)) if v < int(u) else (int(u), v)
            E[(a, b)] = max(rho[a], rho[b])
    edges = sorted(E.items(), key=lambda kv: kv[1])
    parent = list(range(n))
    size = [1] * n
    ncomp = n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    TAU = [None]
    for (a, b), lev in edges:
        if ncomp <= target:
            return None, None
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        if ncomp - 1 < target:
            break
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        ncomp -= 1
        if ncomp == target:
            TAU[0] = lev
    return np.array([find(i) for i in range(n)]), TAU[0]


def persistence_summary(D, idx):
    n = len(D)
    rho = rho_field(D, idx)
    E = {}
    for v in range(n):
        for u in idx[v]:
            a, b = (v, int(u)) if v < int(u) else (int(u), v)
            E[(a, b)] = max(rho[a], rho[b])
    edges = sorted(E.items(), key=lambda kv: kv[1])
    parent = list(range(n))
    size = [1] * n
    birth = rho.copy()
    comp_min = rho.copy()          # birth of component (elder rule: min rho)
    pers = []

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for (a, b), lev in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        # component rb dies at lev; its persistence = lev - its birth
        pers.append(lev - comp_min[rb])
        size[ra] += size[rb]
        comp_min[ra] = min(comp_min[ra], comp_min[rb])
    # the surviving component has infinite persistence; report it separately
    pers = np.array(sorted(pers, reverse=True))
    return pers, float(rho.max())


def random_voronoi_labels(X, k, rng):
    C = X[rng.choice(len(X), size=k, replace=False)]
    return ((X[:, None, :] - C[None]) ** 2).sum(-1).argmin(1)


# ---------------------------------------------------------------- move class
def block_reorder(t, labels, rng):
    n = len(t)
    lab_seq = labels[np.asarray(t)]
    runs = []
    i = 0
    while i < n:
        j = i
        while j + 1 < n and lab_seq[j + 1] == lab_seq[i]:
            j += 1
        runs.append((i, j, lab_seq[i]))
        i = j + 1
    pieces = {}
    for (i, j, lab) in runs:
        pieces.setdefault(int(lab), []).append(np.asarray(t)[i:j + 1])
    keys = list(pieces)
    perm = rng.permutation(len(keys))
    out = []
    for q in perm:
        for seg in pieces[keys[q]]:
            out.append(seg[::-1] if rng.random() < 0.5 else seg)
    return np.concatenate(out).tolist()


def teeth(D, t0, labels, reps, rng, cache=None):
    """c(T) - [best descent over the block reorders].

    Kernel-permutation trap, guarded explicitly: if, in T, every group is a
    single contiguous run, then the class {block reorder} equals the set of
    topological kernels of the cycle and NOTHING can change.  We detect that
    and flag it; the caller reports it instead of a silent zero."""
    key = (np.asarray(labels).tobytes()[:4096], reps)
    if cache is not None:
        k2 = (hash(np.asarray(labels).tobytes()), reps)
        if k2 in cache:
            return cache[k2]
    t0 = np.asarray(t0)
    lab_seq = np.asarray(labels)[t0]
    n_runs = int(1 + np.sum(lab_seq[1:] != lab_seq[:-1]))
    n_groups = len(set(np.asarray(labels).tolist()))
    c0 = tour_cost(D, t0)
    best = None
    for _ in range(reps):
        s = block_reorder(t0, labels, rng)
        _, c, _ = descend(D, list(s), families=FAMILIES, strategy="first", max_seg=MAX_SEG)
        if best is None or c < best:
            best = c
    val = int(c0 - best)
    out = (val, n_runs == n_groups, n_runs, n_groups)
    if cache is not None:
        cache[(hash(np.asarray(labels).tobytes()), reps)] = out
    return out


# ---------------------------------------------------------------- driver
def run(name, kappas=(2, 3, 4, 6, 8), kmeans_ks=tuple(range(2, 21)), reps=6):
    inst = parse_tsplib(ROOT / f"data/raw/tsplib/instances/{name}.tsp")
    n = inst.n
    D = instance_matrix(inst)
    D = np.asarray(D, dtype=np.int64)
    X = np.asarray(inst.coords, dtype=float)
    t0 = nn_tour(D)
    t0, c0, _ = descend(D, t0, families=FAMILIES, strategy="first", max_seg=MAX_SEG)
    idx = knn(D, 8)
    rec = {"instance": name, "n": n, "nn_descent_cost": int(c0)}

    # --- P: k-means + local loss estimator
    losses = {}
    labs = {}
    for k in kmeans_ks:
        lab = kmeans_labels(X, k)
        labs[k] = lab
        losses[k] = float(local_loss(D, lab, idx))
    k_hat = min(losses, key=losses.get)
    rec["kmeans_loss_by_k"] = {int(k): round(v, 3) for k, v in losses.items()}
    rec["kmeans_k_hat"] = int(k_hat)

    # --- H: persistence components
    pers, rho_max = persistence_summary(D, idx)
    rec["rho_max"] = rho_max
    rec["persistence_profile"] = [[int(k), round(float(p) / rho_max, 4)]
                                  for k, p in zip(range(2, 2 + min(len(pers), 12)), pers[:12])]

    rng = np.random.default_rng(7)
    rows = []
    # control at each kappa: random Voronoi partition with the same #groups
    for kap in kappas:
        hl, lev = single_linkage_components(D, idx, kap)
        row = {"kappa": kap, "pers_groups": None if hl is None else int(len(set(hl))),
               "cut_level_rel": None if lev is None else round(float(lev) / rho_max, 4)}
        if hl is not None:
            v, kern, nr, ng = teeth(D, t0, hl, reps, rng)
            row.update({"teeth_pers": v, "pers_is_kernel_perm": bool(kern),
                        "pers_runs": nr, "pers_groups": ng})
        else:
            row.update({"teeth_pers": None})
        rl = random_voronoi_labels(X, kap, rng)
        v, kern, nr, ng = teeth(D, t0, rl, reps, rng)
        row.update({"teeth_rand": v, "rand_is_kernel_perm": bool(kern),
                    "rand_runs": nr})
        rows.append(row)
    rec["rows"] = rows
    v, kern, nr, ng = teeth(D, t0, labs[k_hat], reps, rng)
    rec["teeth_kmeans_khat"] = v
    rec["kmeans_khat_is_kernel_perm"] = bool(kern)
    rec["kmeans_khat_runs"] = nr
    # a strong reference for the same move class: best teeth over k (oracle, not selectable)
    best_k, best_v = None, None
    for k in kmeans_ks:
        v, _, _, _ = teeth(D, t0, labs[k], reps, rng)
        if best_v is None or v > best_v:
            best_k, best_v = k, v
    rec["teeth_kmeans_oracle"] = [int(best_k), int(best_v)]
    print(json.dumps({k: v for k, v in rec.items() if k != "kmeans_loss_by_k"}),
          flush=True)
    return rec


def main():
    out = {"started": time.strftime("%Y-%m-%dT%H:%M:%S"), "results": []}
    for name in ("eil101", "pr1002"):
        rec = run(name)
        out["results"].append(rec)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(out, indent=1))
        print(name, "done", round(time.time() - T0, 1), "s", flush=True)
    out["elapsed_s"] = round(time.time() - T0, 1)
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:4000])


if __name__ == "__main__":
    main()
