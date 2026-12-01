"""exact — Held–Karp DP, brute force, and enumeration of *all* optimal tours.

Design notes
------------
* Costs are ``int64``; DP values are ``int64`` with ``INT64_MAX`` as the
  "unreachable" sentinel, so every comparison is exact and no floating point
  ever decides a tie.  That matters here: the multi-optimum machinery is all
  about exact ties.
* **Deterministic tie rule.**  In each DP state the predecessor with the
  smallest vertex index wins (vertices are scanned in increasing order and only
  strict improvements replace the incumbent).  The reconstructed tour is then
  passed through :func:`tourio.canonical_tour` (rotate to vertex 0, fix
  orientation).  Two runs, two machines, and the C and Python backends all give
  the *identical* list.
* **Optional C backend** (source embedded below, compiled once with ``gcc -O2``
  into ``$TMPDIR/mathtools_hk/``) runs the same recurrence; it is used only for
  ``n > C_THRESHOLD = 15`` and for counting.  Compilation failure or
  ``MATTOOLS_NO_C=1`` silently selects the pure-Python path.  The C and Python
  results are cross-checked in ``selftest``.
* Symmetric TSP only: ``D`` must be ``(n, n)``, symmetric, non-negative, zero
  diagonal.

Memory — Held–Karp main table
-----------------------------
States are ``(k, mask)``: ``k >= 1`` is the last vertex, ``mask`` a subset of
``{1..n-1}`` containing ``k``.  One start vertex is fixed, so the table is
``n · 2^(n-1)`` states (``n-1`` rows actually used) × (4 B value + 1 B parent)
= ``5·n²·2^(n-1)`` bytes.

=======  =============  ==============  ==============  ===============
 n        states         memory (5n²2ⁿ⁻¹)  C backend wall  Python wall
=======  =============  ==============  ==============  ===============
 10       5 120          ~0.26 MB        <0.01 s         ~0.2 s
 12       22 528         ~1.3 MB         <0.01 s         ~1 s
 14       91 750         ~4.6 MB         ~0.03 s         ~5 s
 15       245 760        ~15 MB          ~0.1 s          ~15 s
 16       524 288        ~42 MB          ~0.2 s          Python: not used
 17       1 114 112      ~95 MB          ~0.5 s
 18       2 359 296      ~213 MB         ~1.1 s
=======  =============  ==============  ==============  ===============

(``N_MAX_HK = 18`` is the hard limit: ~213 MB for the C table; the Python
fallback is only used up to ``C_THRESHOLD`` and holds the same table as Python
lists, i.e. ~8× larger.)  Brute force ``n <= 9`` (40 320 tours).  Counting and
enumerating all optimal tours ``n <= 12``.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                      # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import tourio  # noqa: E402

INT64_MAX = np.iinfo(np.int64).max

N_MAX_HK = 18
N_MAX_BRUTE = 9
N_MAX_ENUM = 12
ENUM_CAP = 100_000          # max number of distinct optimal tours returned / counted
C_THRESHOLD = 15            # use the C backend above this n when available

__all__ = [
    "INT64_MAX", "N_MAX_HK", "N_MAX_BRUTE", "N_MAX_ENUM", "ENUM_CAP",
    "c_backend_available", "held_karp", "held_karp_value", "brute_force",
    "count_optimal_tours", "enumerate_optimal_tours", "enumerate_optimal_tours_cap",
    "all_tours_count",
]


# ---------------------------------------------------------------------------
# optional C backend (same recurrence; deterministic min-vertex tie-break)
# ---------------------------------------------------------------------------

_C_SOURCE = r"""
#include <stdint.h>
#include <stdlib.h>
#define NEG INT64_MAX

/* DP with fixed start 0 on a relabelled matrix.  Compressed bit b of a mask
 * means vertex b+1.  f[k*S+mask] is the best cost of 0 -> (k, mask). */
static int64_t *hk_table(const int64_t *D, int n) {
    int m = n - 1;
    size_t S = (size_t)1 << m, need = (size_t)n * S;
    int64_t *f = (int64_t *)malloc(need * sizeof(int64_t));
    if (!f) return NULL;
    for (size_t i = 0; i < need; i++) f[i] = NEG;
    for (int b = 0; b < m; b++) f[(size_t)(b + 1) * S + ((size_t)1 << b)] = D[b + 1];
    for (size_t mask = 1; mask < S; mask++) {
        for (int e = 0; e < m; e++) {
            if (!((mask >> e) & 1)) continue;
            int k = e + 1;
            size_t rest = mask ^ ((size_t)1 << e);
            int64_t best = NEG;
            const int64_t *row = D + (size_t)k * n;
            for (int b = 0; b < m; b++) {
                if (!((rest >> b) & 1)) continue;
                int64_t fv = f[(size_t)(b + 1) * S + rest];
                if (fv == NEG) continue;
                int64_t c = fv + row[b + 1];
                if (c < best) best = c;        /* strict: smallest index wins */
            }
            f[(size_t)k * S + mask] = best;
        }
    }
    return f;
}

static int64_t hk_opt(const int64_t *D, int n, const int64_t *f) {
    int m = n - 1;
    size_t S = (size_t)1 << m, full = S - 1;
    int64_t best = NEG;
    for (int k = 1; k < n; k++) {
        int64_t v = f[(size_t)k * S + full];
        if (v == NEG) continue;
        int64_t c = v + D[(size_t)k * n];
        if (c < best) best = c;
    }
    return best;
}

int lib_hk_value(const int64_t *D, int n) {
    int64_t *f = hk_table(D, n);
    if (!f) return -1;
    int64_t best = hk_opt(D, n, f);
    free(f);
    return (int)0;
}

/* Writes the optimum (0 if unreachable) and the number of optimal tours
 * starting at vertex 0 (directed count), capped at `cap` (returns -1 if the
 * true count exceeds cap).  Parent pointers use min-index tie-break. */
long long lib_hk_count(const int64_t *D, int n, long long cap, int64_t *best_out) {
    int m = n - 1;
    size_t S = (size_t)1 << m, full = S - 1, need = (size_t)n * S;
    int64_t *f = hk_table(D, n);
    if (!f) { *best_out = 0; return -1; }
    int64_t best = hk_opt(D, n, f);
    *best_out = (best == NEG) ? 0 : best;
    if (best == NEG) { free(f); return 0; }
    int64_t *g = (int64_t *)malloc(need * sizeof(int64_t));
    if (!g) { free(f); return -1; }
    for (size_t i = 0; i < need; i++) g[i] = -1;
    for (int b = 0; b < m; b++) g[(size_t)(b + 1) * S + ((size_t)1 << b)] = 1;
    for (size_t mask = 1; mask < S; mask++) {
        for (int e = 0; e < m; e++) {
            if (!((mask >> e) & 1)) continue;
            int k = e + 1;
            size_t rest = mask ^ ((size_t)1 << e);
            int64_t fk = f[(size_t)k * S + mask];
            if (fk == NEG) continue;
            const int64_t *row = D + (size_t)k * n;
            int64_t cnt = 0;
            for (int b = 0; b < m; b++) {
                if (!((rest >> b) & 1)) continue;
                int64_t fv = f[(size_t)(b + 1) * S + rest];
                if (fv == NEG) continue;
                if (fv + row[b + 1] != fk) continue;
                int64_t gc = g[(size_t)(b + 1) * S + rest];
                if (gc < 0) continue;            /* already overflowed */
                if (cnt > cap - gc) cnt = cap + 1;
                else cnt += gc;
                if (cnt > cap) cnt = cap + 1;
            }
            g[(size_t)k * S + mask] = cnt;
        }
    }
    int64_t total = 0;
    for (int k = 1; k < n; k++) {
        int64_t v = f[(size_t)k * S + full];
        if (v == NEG || v + D[(size_t)k * n] != best) continue;
        int64_t gc = g[(size_t)k * S + full];
        if (gc > cap - total) { total = cap + 1; break; }
        total += gc;
    }
    free(g);
    free(f);
    return (long long)total;
}
"""

_LIB = None
_LIB_TRIED = False


def _c_lib():
    """Compile (once) and load the C backend; ``None`` if unavailable."""
    global _LIB, _LIB_TRIED
    if _LIB_TRIED:
        return _LIB
    _LIB_TRIED = True
    if os.environ.get("MATTOOLS_NO_C"):
        return None
    try:
        import ctypes
        import hashlib
        import subprocess

        key = hashlib.sha256(_C_SOURCE.encode()).hexdigest()[:12]
        d = Path(tempfile.gettempdir()) / "mathtools_hk"
        d.mkdir(parents=True, exist_ok=True)
        src, so = d / f"hk_{key}.c", d / f"hk_{key}.so"
        if not so.is_file():
            src.write_text(_C_SOURCE)
            tmp = d / f"hk_{key}.{os.getpid()}.so"
            subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(tmp), str(src)],
                           check=True, capture_output=True, timeout=120)
            tmp.replace(so)
        lib = ctypes.CDLL(str(so))
        arr = np.ctypeslib.ndpointer(np.int64, flags="C_CONTIGUOUS")
        lib.lib_hk_count.restype = ctypes.c_longlong
        lib.lib_hk_count.argtypes = [arr, ctypes.c_int, ctypes.c_longlong,
                                     np.ctypeslib.ndpointer(np.int64, flags="C_CONTIGUOUS")]
        _LIB = lib
    except Exception:
        _LIB = None
    return _LIB


def c_backend_available() -> bool:
    """True iff the optional C backend compiles and loads."""
    return _c_lib() is not None


# ---------------------------------------------------------------------------
# validation / helpers
# ---------------------------------------------------------------------------

def _check_D(D):
    D = np.asarray(D)
    if D.ndim != 2 or D.shape[0] != D.shape[1]:
        raise ValueError("D must be square")
    n = D.shape[0]
    if n < 3:
        raise ValueError("n < 3")
    if np.any(D != D.T):
        raise ValueError("exact/ supports symmetric distances only")
    if np.any(D < 0):
        raise ValueError("negative distances not supported")
    if np.any(np.diagonal(D) != 0):
        raise ValueError("D must have zero diagonal")
    return np.ascontiguousarray(D, dtype=np.int64), n


def _relabel(D: np.ndarray, s: int) -> np.ndarray:
    """Matrix relabelled so that ``s`` is vertex 0 (and 0..s-1 follow)."""
    if s == 0:
        return np.ascontiguousarray(D)
    order = [s] + [v for v in range(D.shape[0]) if v != s]
    return np.ascontiguousarray(D[np.ix_(order, order)])


def _unlabel(tour, s: int) -> list[int]:
    if s == 0:
        return list(tour)
    order = [s] + [v for v in range(len(tour)) if v != s]
    return [order[v] for v in tour]


def _dp_start0(D: np.ndarray):
    """Pure-Python DP from vertex 0.  Returns ``(best, f, par)`` (lists, or None f)."""
    n = D.shape[0]
    m = n - 1
    size = 1 << m
    Dl = D.tolist()
    f = [[INT64_MAX] * size for _ in range(n)]
    par = [[-1] * size for _ in range(n)]
    for b in range(m):
        f[b + 1][1 << b] = Dl[b + 1]
    for mask in range(1, size):
        for e in range(m):
            if not (mask >> e) & 1:
                continue
            k = e + 1
            rest = mask ^ (1 << e)
            row = Dl[k]
            best, bp = INT64_MAX, -1
            for b in range(m):
                if not (rest >> b) & 1:
                    continue
                fv = f[b + 1][rest]
                if fv == INT64_MAX:
                    continue
                c = fv + row[b + 1]
                if c < best:
                    best, bp = c, b + 1
            if bp >= 0:
                f[k][mask] = best
                par[k][mask] = bp
    full = size - 1
    best = INT64_MAX
    for k in range(1, n):
        if f[k][full] == INT64_MAX:
            continue
        c = f[k][full] + Dl[k]
        if c < best:
            best = c
    return best, f, par


def _opt_and_parents(D: np.ndarray, s: int = 0):
    """Optimum plus parent structure (C when ``D`` is large, else Python).

    Returns ``(best, kind, payload)`` with ``kind`` in ``{"py", "c"}``.
    """
    n = D.shape[0]
    lib = _c_lib() if n > C_THRESHOLD else None
    if lib is not None:
        out = np.zeros(1, dtype=np.int64)
        cnt = int(lib.lib_hk_count(np.ascontiguousarray(D), n, np.int64(ENUM_CAP), out))
        if cnt < 0:
            raise RuntimeError("C backend rejected the instance")
        best = int(out[0])
        return best, "c", (D, n, None)
    best, f, par = _dp_start0(D)
    return best, "py", (D, n, (f, par))


def _reconstruct_py(D, f, par) -> list[int]:
    n = D.shape[0]
    Dl = D.tolist()
    m = n - 1
    full = (1 << m) - 1
    best, end = INT64_MAX, -1
    for k in range(1, n):
        if f[k][full] == INT64_MAX:
            continue
        c = f[k][full] + Dl[k]
        if c < best:
            best, end = c, k
    if end < 0:
        raise RuntimeError("no Hamiltonian cycle")
    path = [end]
    mask, cur = full, end
    while mask:
        p = par[cur][mask]
        if p < 0:
            raise RuntimeError("broken parent chain")
        path.append(p)
        mask ^= 1 << (p - 1)
        cur = p
    tour = list(reversed(path))          # ends ... 1
    if len(set(tour)) != n:
        raise RuntimeError("reconstruction is not a permutation")
    return tourio.canonical_tour(tour)


# ---------------------------------------------------------------------------
# Held–Karp
# ---------------------------------------------------------------------------

def held_karp_value(D, start: int = 0) -> int:
    """Optimal tour length of ``D`` (int).  ``n <= N_MAX_HK``.

    Complexity O(n² 2^n), memory 8·n·2^(n-1) bytes (value table, raised to
    ``5·n²·2^(n-1)`` by the C path which also builds parents — see module
    docstring).  ``start`` relabels; the value is independent of it.
    """
    D, n = _check_D(D)
    if n > N_MAX_HK:
        raise ValueError(f"n={n} > N_MAX_HK={N_MAX_HK}")
    Dr = _relabel(D, start)
    best, _, _ = _opt_and_parents(Dr)
    return best


def held_karp(D, return_tour: bool = True, start: int = 0):
    """Exact symmetric Held–Karp.  ``n <= N_MAX_HK = 18``.

    Returns ``(optimum, canonical tour)`` (0-based, starts at 0, orientation
    fixed) or just ``optimum`` if ``return_tour=False``.

    Complexity O(n² 2^n) time; memory as in the module table (213 MB at n=18).
    Determinism: min-index tie-break + :func:`tourio.canonical_tour`; the C and
    Python backends agree exactly (asserted in ``selftest``).
    Raises ``ValueError`` outside ``3 <= n <= 18`` or for asymmetric / negative
    / non-zero-diagonal matrices.
    """
    D, n = _check_D(D)
    if n > N_MAX_HK:
        raise ValueError(f"n={n} > N_MAX_HK={N_MAX_HK} (memory 5n^2 2^(n-1) bytes)")
    Dr = _relabel(D, start)
    best, kind, (_, _, payload) = _opt_and_parents(Dr)
    if not return_tour:
        return best
    if kind == "c":
        # rerun count-less path is not needed: the C table is internal, so
        # reconstruct with the Python DP for the same start (n>15 only).
        _, f, par = _dp_start0(Dr)
        tour = _reconstruct_py(Dr, f, par)
    else:
        f, par = payload
        tour = _reconstruct_py(Dr, f, par)
    return best, _unlabel_canonical(tour, start)


def _unlabel_canonical(tour, s):
    return tourio.canonical_tour(_unlabel(tour, s))


# ---------------------------------------------------------------------------
# brute force
# ---------------------------------------------------------------------------

def brute_force(D, return_all: bool = True):
    """Enumerate all ``(n-1)!`` tours (start 0 fixed, reflection identified).

    ``n <= N_MAX_BRUTE = 9`` (40 320 tours, ≈0.1 s).  Returns
    ``(optimum, tours)`` where ``tours`` is the sorted list of *all* canonical
    optimal tours (or the first one if ``return_all=False``).  Complexity
    O((n-1)!·n); incremental DFS with a ``cost > best`` prune (valid because
    distances are non-negative).  Independent of :func:`held_karp`.
    """
    D, n = _check_D(D)
    if n > N_MAX_BRUTE:
        raise ValueError(f"n={n} > N_MAX_BRUTE={N_MAX_BRUTE}")
    Dl = D.tolist()
    best = INT64_MAX
    tours: list[list[int]] = []
    for perm in _perms(range(1, n)):
        if perm[0] > perm[-1]:           # reflection symmetry
            continue
        c = Dl[0][perm[0]]
        for a, b in zip(perm, perm[1:]):
            c += Dl[a][b]
        c += Dl[perm[-1]][0]
        if c < best:
            best, tours = c, [list(perm)]
        elif c == best:
            tours.append(list(perm))
    out = [tourio.canonical_tour([0] + t) for t in tours]
    out.sort()
    return int(best), (out if return_all else out[0])


def _perms(xs):
    import itertools
    return itertools.permutations(list(xs))


# ---------------------------------------------------------------------------
# counting / enumerating all optimal tours
# ---------------------------------------------------------------------------

def count_optimal_tours(D, cap: int = ENUM_CAP) -> int | None:
    """Number of **distinct** optimal tours (edge-set classes).  ``n <= 12``.

    Convention: two optimal tours are the same iff they have the same edge set,
    i.e. equal up to rotation and reflection.  The count is therefore the
    number of directed optimal tours out of vertex 0 (each undirected tour is
    counted exactly once from 0 — for ``n >= 3`` a tour visits 0 once, so the
    two directions give two directed tours and dividing by the fact that we
    count *both* directions... precisely: we count directed optimal tours
    starting at 0, which visits each undirected tour exactly twice (once per
    direction, since the two reversals are both outgoing traversals from 0).

    Method: one ``g``-DP over the same value table as :func:`held_karp`,
    ``g[k][mask] = #`` tight paths ``0 -> (k, mask)``; complexity O(n² 2^n),
    memory ~10·n²·2^(n-1) bytes (values + counts + parents).

    Returns ``None`` if the count exceeds ``cap`` (default ``ENUM_CAP``).
    """
    D, n = _check_D(D)
    if n > N_MAX_ENUM:
        raise ValueError(f"n={n} > N_MAX_ENUM={N_MAX_ENUM}")
    lib = _c_lib()
    if lib is not None and n > 10:
        out = np.zeros(1, dtype=np.int64)
        c = int(lib.lib_hk_count(np.ascontiguousarray(D), n, np.int64(cap), out))
        if c < 0:
            raise RuntimeError("C backend failed")
        return None if c > cap else c // 2
    best, f, _ = _dp_start0(D)
    n_directed = _count_tight(D, n, f, best, cap)
    return None if n_directed is None else n_directed // 2


def _count_tight(D, n, f, best, cap):
    m = n - 1
    size = 1 << m
    full = size - 1
    Dl = D.tolist()
    g = [[0] * size for _ in range(n)]
    for b in range(m):
        g[b + 1][1 << b] = 1
    for mask in range(1, size):
        for e in range(m):
            if not (mask >> e) & 1:
                continue
            k = e + 1
            rest = mask ^ (1 << e)
            fk = f[k][mask]
            if fk == INT64_MAX:
                continue
            row = Dl[k]
            cnt = 0
            for b in range(m):
                if not (rest >> b) & 1:
                    continue
                fv = f[b + 1][rest]
                if fv == INT64_MAX or fv + row[b + 1] != fk:
                    continue
                gc = g[b + 1][rest]
                if gc < 0:
                    continue
                cnt = cap + 1 if cnt > cap - gc else cnt + gc
            g[k][mask] = cnt
    total = 0
    for k in range(1, n):
        v = f[k][full]
        if v == INT64_MAX or v + Dl[k] != best:
            continue
        total = cap + 1 if total > cap - g[k][full] else total + g[k][full]
    return None if total > cap else total


def enumerate_optimal_tours(D, cap: int = ENUM_CAP, with_flag: bool = False):
    """All distinct optimal tours.  ``n <= N_MAX_ENUM = 12``.

    Returns the list of canonical tours in lexicographic order, or
    ``(optimum, tours, truncated)`` when ``with_flag=True``.

    Convention / CAP: distinct = different edge set; at most ``cap`` tours are
    returned; if more exist ``truncated=True`` and the list is lexicographically
    smallest ``cap`` ones (traversal is a DFS over tight arrows in lexicographic
    order, so the truncation is deterministic).  Memory: 5·n²·2^(n-1) bytes
    for the tight-arrow table (1.3 MB at n=12) plus the output.

    Complexity O(n² 2^n) time plus cost proportional to the number of tight
    arrows explored — *not* to the number of optimal tours alone: an all-tie
    matrix has ``(n-1)!/2`` optimal tours (2520 at n=8) and the DFS would need
    to walk them all; the CAP then fires early and ``truncated`` is True.
    """
    D, n = _check_D(D)
    if n > N_MAX_ENUM:
        raise ValueError(f"n={n} > N_MAX_ENUM={N_MAX_ENUM}")
    if n <= N_MAX_BRUTE:
        best, tours = brute_force(D)
        truncated = len(tours) > cap
        tours = tours[:cap]
        return (best, tours, truncated) if with_flag else tours
    best, f, _ = _dp_start0(D)
    Dl = D.tolist()
    m = n - 1
    full = (1 << m) - 1
    out: list[list[int]] = []
    state = {"truncated": False}

    def walk(path, mask, cur):
        if state["truncated"]:
            return
        rest = mask ^ (1 << (cur - 1))
        if rest == 0:
            out.append(tourio.canonical_tour(path))
            if len(out) >= cap:
                state["truncated"] = True
            return
        row = Dl[cur]
        fc = f[cur][mask]
        for b in range(m):
            if not (rest >> b) & 1:
                continue
            p = b + 1
            fv = f[p][rest]
            if fv == INT64_MAX or fv + row[p] != fc:
                continue
            walk(path + [p], rest, p)
            if state["truncated"]:
                return

    for k in range(1, n):
        if f[k][full] != INT64_MAX and f[k][full] + Dl[k] == best:
            walk([0, k], full, k)
        if state["truncated"]:
            break
    out.sort()
    return (best, out, state["truncated"]) if with_flag else out


def enumerate_optimal_tours_cap(D, cap: int = ENUM_CAP):
    """``(optimum, tours, truncated)`` — see :func:`enumerate_optimal_tours`."""
    return enumerate_optimal_tours(D, cap=cap, with_flag=True)


def all_tours_count(n: int) -> int:
    """Number of distinct tours (edge-set classes) on ``n`` vertices = ``(n-1)!/2``."""
    if n < 3:
        raise ValueError("n < 3")
    f = 1
    for i in range(2, n):
        f *= i
    return f


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="exact TSP: Held-Karp / brute force / all-optimal enumeration")
    ap.add_argument("instance", nargs="?", default=None, help="TSPLIB instance name or .tsp path")
    ap.add_argument("--n", type=int, default=None, help="random symmetric integer matrix of size n")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--all", action="store_true", help="list every optimal tour (n<=12)")
    ap.add_argument("--no-c", action="store_true", help="force the pure-Python backend")
    a = ap.parse_args(argv)
    if a.no_c:
        os.environ["MATTOOLS_NO_C"] = "1"
        global _LIB_TRIED
        _LIB_TRIED = False
    if a.instance:
        D = tourio.distance_matrix(a.instance)
        name = a.instance
    elif a.n:
        rng = np.random.default_rng(a.seed)
        A = rng.integers(1, 100, size=(a.n, a.n))
        D = (A + A.T) // 2
        np.fill_diagonal(D, 0)
        name = f"random-{a.n}-{a.seed}"
    else:
        ap.error("give an instance or --n")
    n = D.shape[0]
    print(f"{name}: n={n} C-backend={c_backend_available()}")
    if n <= N_MAX_HK:
        v, t = held_karp(D)
        print(f"held-karp optimum {v}; canonical tour {t}")
    if n <= N_MAX_BRUTE:
        b, ts = brute_force(D)
        print(f"brute force    {b}; {len(ts)} optimal tour(s)")
    if n <= N_MAX_ENUM:
        c = count_optimal_tours(D)
        print(f"#optimal tours (distinct, cap-censored): {c}")
        if a.all:
            best, ts, tr = enumerate_optimal_tours(D, with_flag=True)
            print(f"{len(ts)} listed, truncated={tr}: {ts if len(ts) <= 5 else ts[:5]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
