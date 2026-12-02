"""R4-DU instrumentation: Held-Karp 1-tree dual (exact LKH semantics) and α-nearness.

Conventions follow `vendor/lkh3-official/SRC/`:
  * transformed cost  r^pi(i,j) = c_ij + pi_i + pi_j   (Minimum1TreeCost.c).
  * admissible leaf roots v: degree(v)==1 in the transformed MST (Minimum1TreeCost.c:37-59).
  * L_v(pi) = MST_weight + q_v - 2*sum(pi) where q_v = cheapest non-tree edge at v
    (L-ME-003).  The leaf maximising q_v gives LKH's selected root.
  * alpha(e) at the selected root:
      - off the leaf star:  r_e - max_{f in MST path(e)} r_f      (= MST forcing gamma)
      - on the star:        r_{v,x} - q_v                        (x != p_v), 0 for p_v.

All routines are O(n^2) numpy unless stated.  No external solver is called; the
prices pi are INJECTED (e.g. extracted from LKH with the lab's own dump), and
`ascent_lkh_style` is a faithful re-implementation of LKH's Ascent() loop.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

BIG = float(2 ** 62)      # stand-in for "infinity" in float work matrices
NEGINF = np.int64(-(2 ** 61))  # "-infinity" for int64 weights; NEGINF + w cannot overflow


# ---------------------------------------------------------------------------
# 1-tree building blocks
# ---------------------------------------------------------------------------

def prim_mst(W: np.ndarray, exclude: int = -1):
    """Dense Prim MST on all vertices except `exclude`.

    `W` is a float matrix with the diagonal already masked (>= BIG).
    Returns (total_weight, parent) with parent[-1] for the root and, when
    exclude >= 0, for the excluded vertex.
    """
    n = W.shape[0]
    in_tree = np.zeros(n, dtype=bool)
    par = np.full(n, -1, dtype=np.int64)
    best = np.full(n, BIG)
    total = 0.0
    start = 0 if exclude != 0 else 1
    best[start] = -1.0  # sentinel: root
    if exclude >= 0:
        in_tree[exclude] = True
    for step in range(n - 1):
        u = int(np.argmin(best))
        if best[u] >= BIG:
            # disconnected (cannot happen on a complete graph)
            raise RuntimeError("graph disconnected in Prim")
        in_tree[u] = True
        if step > 0:
            total += float(best[u])
        row = W[u]
        upd = (~in_tree) & (row < best)
        if upd.any():
            best[upd] = row[upd]
            par[upd] = u
        best[u] = BIG  # never re-select
    return total, par


def mst_edges_from_parent(n: int, par: np.ndarray):
    return [(int(par[v]), int(v)) for v in range(n) if par[v] >= 0 and par[v] != v]


def _tree_root(n: int, par: np.ndarray) -> int:
    for v in range(n):
        if par[v] < 0:
            return v
    return 0


@dataclass
class OneTree:
    """LKH-style chosen-root minimum 1-tree at prices `pi`."""
    cost_sum: float          # sum of transformed edge weights of the 1-tree
    bound: float             # cost_sum - 2 sum(pi)  == L_v(pi)
    root: int                # selected leaf root
    root_edge: tuple         # (v, x) extra edge at the root
    q: float                 # transformed cost of that extra edge
    par: np.ndarray          # Prim parent array of the MST (on V\{v})
    degree: np.ndarray       # 1-tree degree vector
    edges: np.ndarray        # (n,2) int array of 1-tree edges


def leaf_1tree(W: np.ndarray, root: int):
    """Minimum 1-tree at the fixed leaf root `root` for weights `W` (float, diag masked).

    Returns (total_tree_weight, par_full, q, extra_node) where par_full is the
    parent array of the spanning tree on V\{root} (parent of root = -2).
    """
    n = W.shape[0]
    total, par = prim_mst(W, exclude=root)
    par = par.copy()
    par[root] = -2
    # transformed cost of each MST edge for the 'in tree' test
    deg = np.zeros(n, dtype=np.int64)
    for v in range(n):
        if par[v] >= 0:
            deg[v] += 1
            deg[par[v]] += 1
    deg[root] += 1000  # root must not be selectable as a leaf
    # cheapest edge at root that is not a tree edge
    row = W[root].copy()
    for v in range(n):
        if par[v] == root or v == root:
            row[v] = BIG
    x = int(np.argmin(row))
    q = float(row[x])
    return total, par, q, x


def chosen_root_1tree(Ci: np.ndarray, pi: np.ndarray):
    """LKH's dense Minimum1TreeCost selection (Minimum1TreeCost.c:37-59).

    `Ci` is the integer cost matrix (0-based); `pi` integer prices in the same
    units.  All arithmetic is exact integer.
    """
    n = Ci.shape[0]
    W = Ci.astype(np.int64) + pi[:, None] + pi[None, :]
    Wf = W.astype(np.float64)
    np.fill_diagonal(Wf, BIG)
    total, par = prim_mst(Wf, exclude=-1)
    par = par.copy()
    # MST edges (sum recomputed exactly in integers for reproducibility)
    medges = [(int(par[v]), v) for v in range(n) if par[v] >= 0 and par[v] != v]
    mst_int = sum(int(W[a, b]) for a, b in medges)
    deg = np.zeros(n, dtype=np.int64)
    for a, b in medges:
        deg[a] += 1
        deg[b] += 1
    leaves = np.nonzero(deg == 1)[0]
    tree_set = set()
    for a, b in medges:
        tree_set.add((min(a, b), max(a, b)))
    best_v, best_q, best_x = -1, None, -1
    for v in leaves:
        row = W[v].copy()
        row[v] = BIG
        for x in range(n):
            if x != v and (min(v, x), max(v, x)) in tree_set:
                row[x] = BIG
        x = int(np.argmin(row))
        q = int(row[x])
        if best_q is None or q > best_q or (q == best_q and v < best_v):
            best_v, best_q, best_x = int(v), q, x
    bound = mst_int + best_q - 2 * int(pi.sum())
    ot = OneTree(cost_sum=float(mst_int + best_q), bound=float(bound), root=best_v,
                 root_edge=(best_v, best_x), q=float(best_q), par=par,
                 degree=deg, edges=np.asarray(medges + [(best_v, best_x)], dtype=np.int64))
    return ot


# ---------------------------------------------------------------------------
# alpha at the chosen root
# ---------------------------------------------------------------------------

def alpha_all_pairs(Ci: np.ndarray, pi: np.ndarray, ot: OneTree | None = None,
                    dad: np.ndarray | None = None):
    """Full-graph LKH alpha for every vertex pair, n x n int64 (symmetric).

    `dad` is the Prim parent array of the span under which the alpha is meant:
    the MST edge set is { (v, dad[v]) : dad[v] >= 0 }.  For the LKH selected
    leaf root `v`, L-ME-003 says the 1-tree's spanning tree is the MST of the
    FULL graph (an MST has no cycles; Prim on all vertices is the same object),
    and `v` is a leaf; paths between other vertices never pass through `v`.
    We therefore use the full MST and additionally cut v's parent edge, which
    changes no path among V\{v}.

    Star edges: alpha(v,x) = r_vx - q_v, except alpha(v, dad[v]) = 0.
    """
    n = Ci.shape[0]
    if ot is None:
        ot = chosen_root_1tree(Ci, pi)
    if dad is None:
        dad = ot.par
    v_root = ot.root
    W = Ci.astype(np.int64) + pi[:, None] + pi[None, :]
    eweight = np.full(n, NEGINF, dtype=np.int64)
    has = dad >= 0
    idx = np.nonzero(has)[0]
    eweight[idx] = W[idx, dad[idx]]
    if dad[v_root] >= 0:
        eweight[v_root] = NEGINF
    pm = PathMax(dad, eweight)
    I, J = np.nonzero(np.tril(np.ones((n, n), dtype=bool), -1))
    best = pm.query(I, J)
    alpha = np.zeros((n, n), dtype=np.int64)
    off = (I != v_root) & (J != v_root)
    av = W[I, J] - best
    av[~off] = 0
    alpha[I[off], J[off]] = av[off]
    alpha[J[off], I[off]] = av[off]
    p = dad[v_root]
    row = W[v_root]
    for x in range(n):
        if x == v_root:
            continue
        val = int(row[x]) - int(ot.q)
        if x == p:
            val = 0
        alpha[v_root, x] = val
        alpha[x, v_root] = val
    return alpha, dad


class PathMax:
    """Sparse binary-lifting structure for maximum edge weight on a tree path.

    `ew[v]` is the weight of the edge (v, par[v]) (NEGINF if v is a root);
    query returns the max over the edges on u--v (NEGINF if u == v).
    Memory O(n log n) but sparse (only non-root rows).
    """

    def __init__(self, par: np.ndarray, ew: np.ndarray):
        n = len(par)
        self.n = n
        self.par = np.asarray(par, dtype=np.int64)
        self.depth = _depths(n, par)
        LOG = max(1, int(math.ceil(math.log2(max(n, 2)))) + 1)
        self.LOG = LOG
        rows = np.nonzero(par >= 0)[0]
        self.idx = rows
        k = len(rows)
        self.col = np.full(n, -1, dtype=np.int64)
        self.col[rows] = np.arange(k)
        up = np.full((LOG, k), -1, dtype=np.int64)
        mx = np.full((LOG, k), NEGINF, dtype=np.int64)
        if k:
            a0 = par[rows]
            up[0] = np.where(a0 >= 0, a0, -1)
            mx[0] = ew[rows]
            for l in range(1, LOG):
                a = up[l - 1]
                ok = a >= 0
                up[l] = np.where(ok, par[np.maximum(a, 0)], -1)
                mx[l] = np.where(ok, np.maximum(mx[l - 1], mx[l - 1][self.col[np.maximum(a, 0)]]), NEGINF)
        self.up = up
        self.mx = mx
        self.ew = ew

    def parent(self, u):
        """"One step up" for a mixed batch of vertices (par[u] or -1)."""
        return self.par[u]

    def query(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        a = np.asarray(a, dtype=np.int64).copy()
        b = np.asarray(b, dtype=np.int64).copy()
        d = self.depth
        if (d[a] < 0).any() or (d[b] < 0).any():
            raise ValueError("PathMax.query: vertex outside the tree")
        swap = d[a] < d[b]
        a[swap], b[swap] = b[swap], a[swap]
        best = np.full(len(a), NEGINF, dtype=np.int64)
        diff = d[a] - d[b]
        for l in range(self.LOG):
            sel = ((diff >> l) & 1).astype(bool)
            if sel.any():
                u = a[sel]
                c = self.col[u]
                best[sel] = np.maximum(best[sel], self.mx[l][c])
                a[sel] = self.up[l][c]
        neq = a != b
        for l in range(self.LOG - 1, -1, -1):
            if not neq.any():
                break
            c_a = np.where(a >= 0, self.col[np.maximum(a, 0)], -1)
            c_b = np.where(b >= 0, self.col[np.maximum(b, 0)], -1)
            ua = np.where(c_a >= 0, self.up[l][np.maximum(c_a, 0)], -1)
            ub = np.where(c_b >= 0, self.up[l][np.maximum(c_b, 0)], -1)
            sel = neq & (ua != ub)
            if sel.any():
                add = NEGINF
                m = self.mx[l]
                take = np.where(c_a[sel] >= 0, m[np.maximum(c_a[sel], 0)], NEGINF)
                take2 = np.where(c_b[sel] >= 0, m[np.maximum(c_b[sel], 0)], NEGINF)
                best[sel] = np.maximum(best[sel], np.maximum(take, take2))
                a[sel] = ua[sel]
                b[sel] = ub[sel]
                neq = a != b
        sel = a != b
        if sel.any():
            add = NEGINF
            take = np.where(a[sel] >= 0, self.ew[np.maximum(a[sel], 0)], NEGINF)
            take2 = np.where(b[sel] >= 0, self.ew[np.maximum(b[sel], 0)], NEGINF)
            best[sel] = np.maximum(best[sel], np.maximum(take, take2))
        return best


def _depths(n: int, par: np.ndarray):
    depth = np.full(n, -1, dtype=np.int64)
    for v0 in range(n):
        if depth[v0] >= 0:
            continue
        chain = []
        x = v0
        while x >= 0 and depth[x] < 0:
            chain.append(x)
            x = int(par[x])
        base = depth[x] if x >= 0 else -1
        for y in reversed(chain):
            base += 1
            depth[y] = base
    return depth


# ---------------------------------------------------------------------------
# ascent (faithful re-implementation of LKH Ascent.c, dense variant)
# ---------------------------------------------------------------------------

@dataclass
class AscentState:
    pi: np.ndarray
    history: list = field(default_factory=list)   # (period, T, P, W, norm)
    best_W: float = -1.0


def ascent_lkh_style(Ci: np.ndarray, periods: int = 0, T0: int = 1,
                     ub: float | None = None, max_steps: int | None = None,
                     warm_pi: np.ndarray | None = None):
    """Dense LKH-style subgradient ascent with integer prices.

    Faithful to Ascent.c:181-... (see vendor/lkh3-official/SRC/Ascent.c):
      period sequence InitialPeriod, /2 ... with step T starting at InitialStepSize
      (in Precision-scaled integer units) and halved per period; Pi += T*(7V+3LV)/10;
      step/period doubling after an improvement; initial-phase rule.  `T0` is the
      InitialStepSize in cost units (LKH default = Ascend 100 * Precision).
    We stop after `periods` halvings (periods=0 -> LKH default: until T==0).
    `ub` (a tour cost) replaces LKH's Optimum for the MaxAlpha cutoff only; it is
    optional and, when None, the cutoff is disabled (exactly LKH without OPTIMUM).
    """
    n = Ci.shape[0]
    pi = np.zeros(n, dtype=np.int64) if warm_pi is None else np.asarray(warm_pi, np.int64).copy()
    W0 = chosen_root_1tree(Ci, pi)
    W = W0.bound
    norm = int((W0.degree - 2) ** 2).__int__() if False else int(((W0.degree - 2) ** 2).sum())
    if norm == 0:
        return AscentState(pi, [], W)
    best_W, best_pi, best_norm = W, pi.copy(), norm
    lastV = W0.degree - 2
    V = lastV.copy()
    period = 50               # InitialPeriod default (Ascent.c parameter)
    T = int(T0)
    s = AscentState(pi=pi.copy(), best_W=W)
    initial_phase = True
    steps = 0
    per_tests = 0
    while period > 0 and T > 0 and norm != 0:
        per_tests += 1
        if periods and per_tests > periods:
            break
        P = 1
        while T and P <= period and norm != 0:
            steps += 1
            if max_steps is not None and steps > max_steps:
                period = 0
                break
            nz = V != 0
            pi = pi + np.where(nz, (T * (7 * V + 3 * lastV)) // 10, 0)
            pi = np.clip(pi, -2 ** 30, 2 ** 30)
            lastV = V.copy()
            ot = chosen_root_1tree(Ci, pi)
            W = ot.bound
            V = ot.degree - 2
            norm = int((V * V).sum())
            s.history.append((T, period, P, W, norm))
            if W > best_W or (W == best_W and norm < best_norm):
                best_W, best_norm = W, norm
                best_pi = pi.copy()
                if initial_phase and T * math.sqrt(norm) > 0:
                    T = 2 * T
                if P == period:
                    period = min(period * 2, 50)
            else:
                if initial_phase and P > period / 2:
                    initial_phase = False
                    P = 0
                    T = 3 * T // 4
            P += 1
        period //= 2
        T //= 2
    s.pi = best_pi
    s.best_W = best_W
    return s


# ---------------------------------------------------------------------------
# instance loading
# ---------------------------------------------------------------------------

def load_matrix(name_or_path: str):
    """0-based int64 cost matrix for a TSPLIB instance (via tsp/harness)."""
    sys.path.insert(0, str(ROOT / "tsp"))
    import harness  # noqa: E402
    p = Path(name_or_path)
    if not p.exists():
        p = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{name_or_path}.tsp"
    if not p.exists():
        p = ROOT / "tsp" / "instances" / "generated" / f"{name_or_path}.tsp"
    inst = harness.parse_tsplib(p)
    n = inst.n
    D = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(i + 1, n):
            D[i, j] = D[j, i] = inst.distances(i + 1, j + 1)
    return D, str(p)


def knn_pairs(D: np.ndarray, k: int):
    """k nearest neighbours of every node (ties by index).  Returns (n,k) int."""
    n = D.shape[0]
    W = D.astype(np.float64).copy()
    np.fill_diagonal(W, np.inf)
    order = np.argsort(W, axis=1, kind="stable")[:, :k]
    return order


def subgraph_mask(n: int, nn: np.ndarray, sym: bool = True):
    """Boolean n x n mask of the k-NN subgraph (symmetrised: either endpoint)."""
    m = np.zeros((n, n), dtype=bool)
    rows = np.repeat(np.arange(n), nn.shape[1])
    m[rows, nn.ravel()] = True
    if sym:
        m = m | m.T
    np.fill_diagonal(m, False)
    return m


def alpha_on_subgraph(Ci, pi, mask):
    """alpha of every pair computed with the MST of the SUBGRAPH `mask` only.

    Honest semantics: this is NOT alpha of the full instance.  It is the
    holding-forest (MST) sensitivity of the subgraph under the same prices, so
    it equals the LKH alpha of the *restricted* problem in which the pairs
    outside `mask` are simply absent.

    Returns (alpha_sub, dad_sub, reach) where `reach[v]` marks vertices in the
    Prim component (a k-NN subgraph need not be connected).  Pairs whose path
    does not exist in the subgraph get alpha_sub = -1.
    """
    n = Ci.shape[0]
    W = Ci.astype(np.int64) + pi[:, None] + pi[None, :]
    Wf = W.astype(np.float64)
    Wf[~mask] = BIG
    np.fill_diagonal(Wf, BIG)
    total, par = prim_mst_sub(Wf, mask)
    reach = par != -1
    eweight = np.full(n, NEGINF, dtype=np.int64)
    has = par >= 0
    idx = np.nonzero(has)[0]
    eweight[idx] = W[idx, par[idx]]
    dad = np.where(has, par, -1)
    pm = PathMax(dad, eweight)
    I, J = np.nonzero(np.tril(mask, -1))
    best = pm.query(I, J)
    alpha = np.full((n, n), -1, dtype=np.int64)
    av = W[I, J] - best
    alpha[I, J] = av
    alpha[J, I] = av
    return alpha, dad, reach


def prim_mst_sub(Wf: np.ndarray, mask: np.ndarray):
    """Dense Prim restricted to subgraph `mask`; returns (total, par) with -1 unreachable."""
    n = Wf.shape[0]
    in_tree = np.zeros(n, dtype=bool)
    par = np.full(n, -1, dtype=np.int64)
    best = np.full(n, BIG)
    best[0] = -1.0
    total = 0.0
    for step in range(n):
        u = int(np.argmin(best))
        if best[u] >= BIG:
            break
        in_tree[u] = True
        if par[u] >= 0:
            total += float(best[u])
        upd = (~in_tree) & mask[u] & (Wf[u] < best)
        if upd.any():
            best[upd] = Wf[u][upd]
            par[upd] = u
        best[u] = BIG
    return total, par


# ---------------------------------------------------------------------------
# rankings
# ---------------------------------------------------------------------------

def kendall_tau(a: np.ndarray, b: np.ndarray) -> float:
    """Kendall tau-b between two 1-D arrays (no scipy dependency)."""
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = len(a)
    if m < 2:
        return 1.0
    diff = m * (m - 1) // 2
    # count concordant/discordant with a vectorised outer comparison
    conc = disc = 0
    ties_a = ties_b = 0
    B = 512
    for s in range(0, m, B):
        aa = a[s:s + B][:, None]
        bb = b[s:s + B][:, None]
        A = a[None, :]
        Bo = b[None, :]
        sa = np.sign(aa - A)
        sb = np.sign(bb - Bo)
        conc += int(((sa * sb) > 0).sum())
        disc += int(((sa * sb) < 0).sum())
        ties_a += int(((sa == 0) & (sb != 0)).sum())
        ties_b += int(((sb == 0) & (sa != 0)).sum())
    tot = conc + disc + ties_a + ties_b + 0.0
    # pairs (i,i) contribute nothing; denominator excludes them
    tot -= m
    denom = math.sqrt((conc + disc + ties_a) * (conc + disc + ties_b))
    if denom <= 0:
        return 0.0
    return (conc - disc) / denom


# ---------------------------------------------------------------------------
# LKH-faithful dense Prim on the live Suc list (MinimumSpanningTree.c:83-113)
# ---------------------------------------------------------------------------

INT_MAX = 2147483647
INT_MIN = np.int64(-2 ** 31)


def lkh_dense_1tree_batch(Ci: np.ndarray, pi: np.ndarray, orders: np.ndarray):
    """Vectorised exact reconstruction of LKH's dense `Minimum1TreeCost(0)`.

    `orders` is (B, n): B independent circular node lists (orders[b,0] is that
    run's FirstNode).  All B runs are advanced simultaneously for the dense
    Prim part; the leaf scan / Connect / Precede part is then done per run.
    Returns a list of dicts (see `lkh_dense_1tree`).
    """
    n = Ci.shape[0]
    W = Ci.astype(np.int64) + pi[:, None] + pi[None, :]
    Nb = orders.shape[0]
    pos_lists = [list(map(int, o)) for o in orders]
    jpos = np.empty((Nb, n), dtype=np.int64)
    for b in range(Nb):
        jpos[b, pos_lists[b]] = np.arange(n)
    Cost = np.full((Nb, n), INT_MAX, dtype=np.int64)
    Dad = np.full((Nb, n), -1, dtype=np.int64)
    ar = np.arange(n)
    Bidx = np.arange(Nb)[:, None]
    cand_ok = np.zeros((Nb, n), dtype=bool)
    dv = np.zeros((Nb, n), dtype=np.int64)
    for step in range(1, n):
        pp = (step) % n
        v = jpos[:, pp]                       # node at each run's k-th successor
        blue = jpos[:, 0]
        dd = W[blue, v].astype(np.int64)
        old = Cost[Bidx[:, 0], v]
        valid = dd < old
        Cost[Bidx[:, 0], v] = np.where(valid, dd, old)
        rows = np.nonzero(valid)[0]
        Dad[rows, v[rows]] = blue[rows]
        ccur = Cost[Bidx[:, 0], v]
        cand_ok[:] = ccur < INT_MAX
        cmin = np.where(cand_ok, ccur, 10 ** 15)
        nb = np.argmin(cmin, axis=1)
        # physical Follow
        for b in range(Nb):
            k = int(nb[b])
            if k == 0:
                continue
            if k != 1:
                pos_lists[b].insert(1, pos_lists[b].pop(k))
        jpos = jpos + 0
        for b in range(Nb):
            jpos[b, pos_lists[b]] = np.arange(n)
    out = []
    for b in range(Nb):
        order = pos_lists[b]
        dad = Dad[b].copy()
        cost = Cost[b].copy()
        V = np.full(n, -2, dtype=np.int64)
        for v in range(n):
            V[v] += 1
            V[int(dad[v])] += 1
        Sum = int(sum(int(W[v, dad[v]]) for v in range(n)))
        fx, sx = order[0], order[1]
        dad[fx] = sx
        cost[fx] = cost[sx]
        Maxv = INT_MIN
        N1 = -1
        NextCost = np.full(n, INT_MAX, dtype=np.int64)
        for p in range(n):
            v = order[p]
            if V[v] != -1:
                continue
            allowed = (ar != v) & (ar != int(dad[v])) & (dad != v)
            m = np.where(allowed, W[v].astype(np.float64), np.inf)
            x = int(np.argmin(m))
            d = int(W[v, x])
            NextCost[v] = d
            if NextCost[v] > Maxv:
                N1 = v
                Maxv = NextCost[v]
        # increment degrees of the extra edge
        allowed = (ar != N1) & (ar != int(dad[N1])) & (dad != N1)
        m = np.where(allowed, W[N1].astype(np.float64), np.inf)
        xN = int(np.argmin(m))
        V[xN] += 1
        V[N1] += 1
        Sum += int(NextCost[N1])
        Norm = int((V * V).sum())
        if N1 == fx:
            dad[order[1]] = -1
            neworder = order
        else:
            dad[fx] = -1
            k = order.index(N1)
            order = order[:k] + order[k + 1:]
            kf = order.index(fx)
            order = order[kf:kf + 1] + order[:kf] + order[kf + 1:]
            order = [N1] + order
            neworder = order
        out.append({"Dad": dad, "Cost": cost, "W": Sum, "Norm": Norm,
                    "order": np.asarray(neworder, dtype=np.int64), "N1": N1,
                    "V": V, "root": int(neworder[0]),
                    "NextCost": NextCost})
    return out


def alpha_lkh_exact(Ci: np.ndarray, pi: np.ndarray, state: dict):
    """LKH's alpha (GenerateCandidates.c:56-101) on the live list `state`.

    The code's nested loop is executed literally, including the `Mark` test, so
    that Beta values left over from earlier iterations (the quirk behind the
    `To == FirstNode` branch) are reproduced.  A path containing a negative-cost
    edge therefore yields the same non-obvious values LKH uses.

    Two special rows are returned out of band because they need quantities we
    do not reconstruct (marked in `info`):
      * row  = the special node (FirstNode): all non-tree edges get
        `a = d - FirstNode->NextCost` (or 0 on the Dad edge);
      * col  = the special node: LKH computes it through the stale-Beta path;
        `info['col_quirk']` lists those entries; we DO NOT claim them.
    """
    n = Ci.shape[0]
    W = Ci.astype(np.int64) + pi[:, None] + pi[None, :]
    Dad = state["Dad"].astype(np.int32).copy()
    Cost = state["Cost"].astype(np.int32).copy()
    order = [int(x) for x in state["order"]]
    First = order[0]
    hdsentinel = n            # Dad sentinel node ("Dad = 0" in C)
    dad_s = np.append(Dad, -1)
    cost_s = np.append(Cost, 0)
    beta_s = np.full(n + 1, int(INT_MIN), dtype=np.int64)
    mark_s = np.full(n + 1, -1, dtype=np.int64)
    nextcost = int(state["NextCost"][First])
    alpha = np.full((n, n), np.iinfo(np.int64).min, dtype=np.int64)
    col_quirk = []
    for frm in order:
        if frm != First:
            b0 = int(BIG)          # From->Beta = INT_MIN, low sentinel
            d_ = int(Dad[frm])
            beta_s[d_] = max(b0, int(Cost[frm]))
            mark_s[d_] = frm
        for To in order:
            if To == frm:
                continue
            d = int(W[frm, To])
            if frm == First:
                a = 0 if To == int(Dad[First]) else d - nextcost
            elif To == First:
                # To->Mark != From in general: this branch reads values that LKH
                # leaves behind; we flag it rather than guess.
                a = None
            else:
                if mark_s[To] != frm:
                    beta_s[To] = max(beta_s[int(Dad[To])], int(Cost[To]))
                    mark_s[To] = frm
                a = d - int(beta_s[To])
            if a is not None:
                alpha[frm, To] = a
            else:
                col_quirk.append((frm, To))
    return alpha, {"First": First, "NextCost": nextcost, "col_quirk": col_quirk}
