"""R7 shared foundation: instances, tours, fragments (path fragments with ports).

Owner: Lead.  Every Round-7 route imports from here and **no route edits this
file**.  If a route needs a helper it either adds it to its own module or asks
the Lead, so that one contract exists for the fragment representation that
Prototypes A, B, C and D exchange.

The fragment representation
---------------------------
A *fragment system* is a partition of ``{1..n}`` into ``m`` ordered node
sequences ("fragments").  A fragment with ``k >= 2`` nodes is a path whose two
endpoints (``head``, ``tail``) are its **ports**; a one-node fragment is a
degenerate path whose single node is both ports.

An *arrangement* is a cyclic order of the fragments plus an orientation
``+1`` (traverse nodes head->tail) or ``-1`` (traverse tail->head) for each.
Expanding it concatenates the oriented fragments and closes the cycle.  The
central identity, which every route may rely on and which
``selftest()`` checks against ``tsp.harness.Instance.tour_length``:

    cost(expansion) == sum_i internal(frag_i) + sum_k conn(frag is SAME as
                       position k -> position k+1)

i.e. compression is *exact* w.r.t. the frozen internal paths: the only thing
the compressed problem decides is order and orientation.

Consequence (route A1 must state it, route A5 must use it): if the fragments
are cut from a tour T, then T's own order and orientation is a feasible
arrangement, so the fragment-system optimum is <= c(T).  A Prototype-B run on
fragments cut from an incumbent therefore cannot improve on the incumbent by
construction -- this is the mechanism behind the closed R2 0-ppm result.  The
open question is which *fragment source* (incumbent-contiguous, consensus of
several solutions, dispersed local optima, partition) yields a class that
contains a cheaper tour.
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tsp.harness as H  # noqa: E402  (package import after sys.path fix)

GEN_DIR = ROOT / "tsp" / "instances" / "generated"
TSPLIB_DIR = ROOT / "data" / "raw" / "instances"
RUNS = ROOT / "tsp" / "runs" / "r7"


# ---------------------------------------------------------------------------
# instances
# ---------------------------------------------------------------------------
_DMAT_CACHE: dict[tuple[str, int], np.ndarray] = {}
_MAX_DENSE_N = 4000


def tsplib_path(name: str) -> Path:
    return TSPLIB_DIR / f"TSP-{name}" / f"{name}.tsp"


def load_instance(name: str, optimum: int | None = None) -> H.Instance:
    """Load a suite instance by name (TSPLIB first, then generated)."""
    p = tsplib_path(name)
    if p.exists():
        if optimum is None:
            try:
                opts = json.load(open(ROOT / "data" / "raw" / "tsplib" / "published_optima.json"))
                optimum = int(opts.get(name)) if isinstance(opts, dict) and name in opts else None
            except Exception:
                optimum = None
        return H.parse_tsplib(p, optimum=optimum)
    g = GEN_DIR / f"{name}.tsp"
    if g.exists():
        return H.parse_tsplib(g)
    raise FileNotFoundError(f"no instance named {name!r} (looked at {p} and {g})")


def small_instance(n: int, kind: str = "uniform", seed: int = 0) -> H.Instance:
    """Deterministic small instance (n <= 4000) under ``tsp/instances/generated``."""
    name = f"r7_{kind}_{n}_s{seed}"
    return H.ensure_instance(name, kind, n, seed)


def dmat(inst: H.Instance) -> np.ndarray:
    """Dense int32 distance matrix, row/col 0-based.  Cached per (name, n)."""
    key = (inst.name, inst.n)
    if key in _DMAT_CACHE:
        return _DMAT_CACHE[key]
    n = inst.n
    if n > _MAX_DENSE_N:
        raise ValueError(
            f"{inst.name}: dense matrix for n={n} exceeds the {_MAX_DENSE_N} guard; "
            "use inst.distances() or raise the guard deliberately")
    if inst.matrix is not None:
        D = np.asarray(inst.matrix, dtype=np.int32)
        _DMAT_CACHE[key] = D
        return D
    xy = np.asarray(inst.coords, dtype=np.float64)
    D = np.zeros((n, n), dtype=np.int32)
    step = 512
    for i in range(0, n, step):
        a = xy[i:i + step]
        dx = a[:, None, 0] - xy[None, :, 0]
        dy = a[:, None, 1] - xy[None, :, 1]
        h = np.hypot(dx, dy)
        if inst.dist_type == "EUC_2D":
            D[i:i + step] = np.floor(h + 0.5).astype(np.int32)
        elif inst.dist_type == "CEIL_2D":
            D[i:i + step] = np.ceil(h).astype(np.int32)
        elif inst.dist_type == "ATT":
            r = np.sqrt(h * h / 10.0)
            t = np.floor(r + 0.5)
            D[i:i + step] = (t + (t < r)).astype(np.int32)
        else:
            raise ValueError(f"no vectorised matrix for {inst.dist_type}")
    if not np.array_equal(D, D.T):
        raise AssertionError(f"{inst.name}: distance matrix not symmetric")
    _DMAT_CACHE[key] = D
    return D


# ---------------------------------------------------------------------------
# tours
# ---------------------------------------------------------------------------
def tour_cost(inst: H.Instance, tour) -> int:
    return int(inst.tour_length(list(tour)))


def canonical(tour) -> tuple[int, ...]:
    """Rotation-invariant, direction-invariant canonical form of a tour."""
    t = list(tour)
    i = t.index(min(t))
    fwd = tuple(t[i:] + t[:i])
    rev = (fwd[0],) + tuple(reversed(fwd[1:]))
    return min(fwd, rev)


def edges_of(tour) -> frozenset:
    """Undirected edge set (frozenset of 2-frozensets) of a tour or path."""
    t = list(tour)
    return frozenset(frozenset((t[i], t[(i + 1) % len(t)])) for i in range(len(t)))


def path_edges(nodes) -> frozenset:
    t = list(nodes)
    return frozenset(frozenset((t[i], t[i + 1])) for i in range(len(t) - 1))


# ---------------------------------------------------------------------------
# fragments
# ---------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class Fragment:
    """An ordered node sequence.  ``nodes[0]`` is the head port, ``nodes[-1]``
    the tail port; the internal path is fixed."""

    nodes: tuple[int, ...]

    def __post_init__(self):
        if len(self.nodes) < 1:
            raise ValueError("empty fragment")
        if len(set(self.nodes)) != len(self.nodes):
            raise ValueError(f"fragment repeats a node: {self.nodes}")
        if any(int(v) < 1 for v in self.nodes):
            raise ValueError("node ids are 1-based and must be >= 1")

    # -- ports ------------------------------------------------------------
    @property
    def head(self) -> int:
        return self.nodes[0]

    @property
    def tail(self) -> int:
        return self.nodes[-1]

    def ports(self, orient: int = +1) -> tuple[int, int]:
        if orient > 0:
            return self.nodes[0], self.nodes[-1]
        return self.nodes[-1], self.nodes[0]

    def oriented(self, orient: int = +1) -> tuple[int, ...]:
        return self.nodes if orient > 0 else tuple(reversed(self.nodes))

    def __len__(self) -> int:
        return len(self.nodes)

    def __repr__(self) -> str:  # compact
        return f"F[{len(self.nodes)}:{self.head}..{self.tail}]"


def check_system(n: int, frags: list[Fragment]) -> None:
    """A fragment system must partition 1..n exactly."""
    seen: list[int] = []
    for f in frags:
        seen.extend(f.nodes)
    if sorted(seen) != list(range(1, n + 1)):
        missing = sorted(set(range(1, n + 1)) - set(seen))
        dups = sorted({v for v in seen if seen.count(v) > 1})
        raise ValueError(f"fragment system does not partition 1..{n} "
                         f"(missing={missing[:8]}, repeated={dups[:8]})")


def internal_costs(inst: H.Instance, frags: list[Fragment], D: np.ndarray | None = None) -> np.ndarray:
    D = dmat(inst) if D is None else D
    out = np.zeros(len(frags), dtype=np.int64)
    for i, f in enumerate(frags):
        if len(f.nodes) >= 2:
            a = np.asarray(f.nodes, dtype=np.int64) - 1
            out[i] = int(D[a[:-1], a[1:]].sum())
    return out


def conn_matrix(inst: H.Instance, frags: list[Fragment],
                D: np.ndarray | None = None) -> np.ndarray:
    """``C[i, oi, j, oj]`` = distance from tail of fragment i (orientation oi)
    to head of fragment j (orientation oj).

    Orientation index 0 means ``+1`` (nodes in stored order), 1 means ``-1``.
    """
    D = dmat(inst) if D is None else D
    m = len(frags)
    C = np.zeros((m, 2, m, 2), dtype=np.int32)
    for i, fi in enumerate(frags):
        for oi in (0, 1):
            ti = fi.tail if oi == 0 else fi.head
            for j, fj in enumerate(frags):
                for oj in (0, 1):
                    hj = fj.head if oj == 0 else fj.tail
                    C[i, oi, j, oj] = D[ti - 1, hj - 1]
    return C


def expand(frags: list[Fragment], order, orient) -> list[int]:
    """Concatenate the oriented fragments in ``order`` into one tour."""
    tour: list[int] = []
    for pos, i in enumerate(order):
        o = 1 if int(orient[pos]) > 0 else -1
        tour.extend(frags[int(i)].oriented(o))
    return tour


def arrangement_cost(inst: H.Instance, frags: list[Fragment], order, orient,
                     D: np.ndarray | None = None) -> int:
    """Exact cost of an arrangement, by expanding it and measuring it."""
    return tour_cost(inst, expand(frags, order, orient))


def arrangement_cost_identity(inst: H.Instance, frags: list[Fragment], order, orient,
                              D: np.ndarray | None = None) -> int:
    """Same quantity computed from the compression algebra (no expansion)."""
    D = dmat(inst) if D is None else D
    m = len(frags)
    total = int(internal_costs(inst, frags, D).sum())
    for k in range(m):
        i, j = int(order[k]), int(order[(k + 1) % m])
        oi = 1 if int(orient[k]) > 0 else -1
        oj = 1 if int(orient[(k + 1) % m]) > 0 else -1
        _, tail_i = frags[i].ports(oi)
        head_j, _ = frags[j].ports(oj)
        total += int(D[tail_i - 1, head_j - 1])
    return total


def arrangement_is_valid(inst: H.Instance, frags: list[Fragment], order, orient) -> tuple[bool, str]:
    m = len(frags)
    if sorted(int(i) for i in order) != list(range(m)):
        return False, "order is not a permutation of fragment indices"
    if len(orient) != m:
        return False, "orient length mismatch"
    tour = expand(frags, order, orient)
    ok, _, note = H.check_tour(inst, tour)
    return ok, note


# ---------------------------------------------------------------------------
# arrangement from a tour (used by every prototype's baseline arm)
# ---------------------------------------------------------------------------
def arrangement_of_tour(frags: list[Fragment], tour) -> tuple[list[int], list[int]]:
    """Read off the (order, orient) with which ``tour`` traverses ``frags``."""
    node_to_frag: dict[int, int] = {}
    for i, f in enumerate(frags):
        for v in f.nodes:
            node_to_frag[v] = i
    seq: list[int] = []
    for v in tour:
        fi = node_to_frag[v]
        if not seq or seq[-1] != fi:
            seq.append(fi)
    if len(seq) > 1 and seq[0] == seq[-1]:
        seq.pop()
    if sorted(seq) != list(range(len(frags))):
        raise ValueError("tour does not visit every fragment exactly once as a block")
    order: list[int] = []
    orient: list[int] = []
    for fi in seq:
        f = frags[fi]
        start = tour.index(f.nodes[0])
        nxt = tour[(start + 1) % len(tour)]
        forward = len(f.nodes) == 1 or nxt == f.nodes[1]
        order.append(fi)
        orient.append(1 if forward else -1)
    return order, orient


# ---------------------------------------------------------------------------
# selftest -- the contract every route may assume
# ---------------------------------------------------------------------------
def selftest(verbose: bool = False) -> int:
    """Independent checks of the fragment algebra against the harness.

    Returns the number of failures (0 = pass).
    """
    fails = 0

    def chk(cond: bool, msg: str) -> None:
        nonlocal fails
        if not cond:
            fails += 1
            print(f"FAIL: {msg}")
        elif verbose:
            print(f"ok: {msg}")

    rng = np.random.default_rng(20261207)
    for n, kind in [(12, "uniform"), (30, "uniform"), (60, "clustered")]:
        inst = small_instance(n, kind, seed=7)
        D = dmat(inst)
        chk(D.shape == (n, n), f"{inst.name}: matrix shape")
        chk(np.array_equal(D, D.T), f"{inst.name}: symmetric")
        # distance function vs matrix on a sample
        bad = 0
        for _ in range(50):
            i, j = rng.integers(1, n + 1, size=2)
            if inst.distances(int(i), int(j)) != int(D[i - 1, j - 1]):
                bad += 1
        chk(bad == 0, f"{inst.name}: matrix == Instance.distances (50 draws, {bad} bad)")
        # a random tour cut into contiguous fragments
        tour = list(rng.permutation(n) + 1)
        tour = [int(v) for v in tour]
        sizes = [4, 3, 1, 5, 2, 6, 9]
        frags = []
        pos = 0
        for s in sizes:
            if pos >= n:
                break
            s = min(s, n - pos)
            frags.append(Fragment(tuple(tour[pos:pos + s])))
            pos += s
        if pos < n:
            frags.append(Fragment(tuple(tour[pos:])))
        # merge trailing singletons is unnecessary: partition holds
        chk(sum(len(f) for f in frags) == n, f"{inst.name}: partition covers all nodes")
        order, orient = arrangement_of_tour(frags, tour)
        chk(arrangement_is_valid(inst, frags, order, orient)[0], f"{inst.name}: expansion valid")
        c_id = arrangement_cost_identity(inst, frags, order, orient, D)
        c_exp = arrangement_cost(inst, frags, order, orient, D)
        chk(c_id == c_exp, f"{inst.name}: identity {c_id} == expanded {c_exp}")
        chk(c_exp == tour_cost(inst, tour), f"{inst.name}: rotation preserves cost")
        # a random arrangement must also satisfy the identity
        perm = [int(v) for v in rng.permutation(len(frags))]
        ori = [int(v) for v in rng.choice([-1, 1], size=len(frags))]
        chk(arrangement_is_valid(inst, frags, perm, ori)[0], f"{inst.name}: random arrangement valid")
        chk(arrangement_cost_identity(inst, frags, perm, ori, D) ==
            arrangement_cost(inst, frags, perm, ori, D),
            f"{inst.name}: identity holds for a random arrangement")
        # canonical form
        chk(canonical(tour) == canonical(list(reversed(tour))), f"{inst.name}: canonical is direction-free")

    # duplicate / partition guards must fire
    try:
        Fragment((1, 1))
        chk(False, "Fragment with a repeated node must raise")
    except ValueError:
        chk(True, "Fragment with a repeated node raises")
    try:
        check_system(5, [Fragment((1, 2)), Fragment((2, 3))])
        chk(False, "non-partition must raise")
    except ValueError:
        chk(True, "non-partition raises")

    print(f"tourlib selftest: {fails} failure(s)")
    return fails


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv or not argv:
        return 1 if selftest(verbose="--verbose" in argv) else 0
    print("usage: python -m tsp.routes.r7_common.tourlib --selftest [--verbose]")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
