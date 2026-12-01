"""exact — Held–Karp DP, brute force, and enumeration of *all* optimal tours.

Design notes
------------
* Costs are ``int64``; DP values use ``INT64_MAX // 2`` as the "unreachable"
  sentinel, so ``value + cost`` never overflows and every comparison is exact.
  No floating point ever decides a tie — the multi-optimum machinery here is
  entirely about exact ties.
* **Deterministic tie rule.**  In each DP state the predecessor with the
  *smallest vertex index* wins (vertices are scanned in increasing order and
  only strict improvements replace the incumbent); the closing vertex is chosen
  the same way.  The reconstructed tour is then passed through
  :func:`tourio.canonical_tour` (rotate to vertex 0, fix orientation).  The
  Python and C backends give the *identical* list (asserted in ``selftest``).
* **Optional C backend** (source embedded below, compiled once with
  ``gcc -O2 -shared`` into ``$TMPDIR/mathtools_hk/hk_<hash>.so``).  It is used
  when ``n > C_THRESHOLD`` for values/tours and when ``n > 10`` for counting.
  Compilation failure or ``MATTOOLS_NO_C=1`` silently selects pure Python
  (results identical, just slower).  Check with :func:`c_backend_available`.
* Symmetric TSP only: ``D`` must be ``(n, n)``, symmetric, non-negative,
  zero diagonal.

Memory — Held–Karp main table
-----------------------------
States are ``(k, mask)``: ``k >= 1`` is the last vertex, ``mask ⊆ {1..n-1}``
contains ``k``.  One start vertex is fixed, so the table has ``n · 2^(n-1)``
entries at 8 B each (C: ``+ 1 B`` parent; Python fallback stores lists, ~8×).

=======  =============  ==============  ==============  =============
 n        states         table memory     C wall (est.)   Python wall
=======  =============  ==============  ==============  =============
 10       5 120          ~0.26 MB        <0.01 s         ~0.2 s
 12       22 528         ~1.3 MB         <0.01 s         ~1 s
 14       91 750         ~4.6 MB         ~0.03 s         ~5 s
 15       245 760        ~15 MB          ~0.1 s          ~15 s
 16       524 288        ~42 MB          ~0.2 s          not used
 17       1 114 112      ~95 MB          ~0.5 s          not used
 18       2 359 296      ~213 MB         ~1.1 s          not used
=======  =============  ==============  ==============  =============

Hard limits: ``N_MAX_HK = 18`` (both backends — the Python one is memory
bound, the C one is a policy bound), brute force ``n <= 9`` (40 320 tours),
counting / enumerating all optimal tours ``n <= 12``.

Public API (stable; see README.md)
----------------------------------
held_karp(D, return_tour=True, start=0)      -> (opt, tour) | opt
held_karp_value(D, start=0)                  -> opt
brute_force(D, return_all=True)              -> (opt, tours) | (opt, tour)
count_optimal_tours(D, cap=ENUM_CAP)         -> int | None (None = > cap)
enumerate_optimal_tours(D, cap, with_flag)   -> tours | (opt, tours, truncated)
all_tours_count(n)                           -> (n-1)!/2
c_backend_available()                        -> bool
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

_NEG = np.iinfo(np.int64).max // 2                   # unreachable sentinel
INT64_MAX = np.iinfo(np.int64).max

N_MAX_HK = 18
N_MAX_BRUTE = 9
N_MAX_ENUM = 12
ENUM_CAP = 100_000          # max number of distinct optimal tours returned / counted
C_THRESHOLD = 15            # use the C backend above this n when available
C_COUNT_THRESHOLD = 10      # use the C backend for counting above this n

__all__ = [
    "INT64_MAX", "N_MAX_HK", "N_MAX_BRUTE", "N_MAX_ENUM", "ENUM_CAP",
    "c_backend_available", "held_karp", "held_karp_value", "brute_force",
    "count_optimal_tours", "enumerate_optimal_tours", "enumerate_optimal_tours_cap",
    "all_tours_count",
]


# ---------------------------------------------------------------------------
# optional C backend (same recurrence, same tie rule, parent pointers)
# ---------------------------------------------------------------------------

_C_SOURCE = r"""
#include <stdint.h>
#include <stdlib.h>
#define NEG (INT64_MAX/2)

/* DP with fixed start 0 on a relabelled matrix.  Compressed bit b of a mask
 * means vertex b+1.  f[k*S+mask] = best cost of the path 0 -> (k, mask);
 * par[k*S+mask] = predecessor (vertex index) under the min-index tie rule. */
static int64_t *tbl_f(const int64_t *D, int n, size_t S, int8_t *par) {
    int m = n - 1;
    size_t need = (size_t)n * S;
    int64_t *f = (int64_t *)malloc(need * sizeof(int64_t));
    if (!f) return NULL;
    for (size_t i = 0; i < need; i++) f[i] = NEG;
    if (par) for (size_t i = 0; i < need; i++) par[i] = -1;
    for (int b = 0; b < m; b++) f[(size_t)(b + 1) * S + ((size_t)1 << b)] = D[b + 1];
    for (size_t mask = 1; mask < S; mask++) {
        for (int e = 0; e < m; e++) {
            if (!((mask >> e) & 1)) continue;
            int k = e + 1;
            size_t rest = mask ^ ((size_t)1 << e);
            if (rest == 0) continue;
            const int64_t *row = D + (size_t)k * n;
            int64_t best = NEG; int bp = -1;
            for (int b = 0; b < m; b++) {
                if (!((rest >> b) & 1)) continue;
                int64_t fv = f[(size_t)(b + 1) * S + rest];
                if (fv == NEG) continue;
                int64_t c = fv + row[b + 1];
                if (c < best) { best = c; bp = b + 1; }   /* strict: min index wins */
            }
            if (bp >= 0) {
                f[(size_t)k * S + mask] = best;
                if (par) par[(size_t)k * S + mask] = (int8_t)bp;
            }
        }
    }
    return f;
}

/* Optimal value and closing vertex (min index on ties); 0 if no cycle. */
static int64_t opt_of(const int64_t *D, int n, size_t S, const int64_t *f) {
    int64_t best = NEG;
    for (int k = 1; k < n; k++) {
        int64_t v = f[(size_t)k * S + (S - 1)];
        if (v == NEG) continue;
        int64_t c = v + D[(size_t)k * n];
        if (c < best) best = c;
    }
    return best;
}

/* Runs the DP and writes the reconstructed tour (start 0 last) into out
 * (capacity n).  Returns the optimum, or -1 on allocation failure. */
int64_t lib_hk_tour(const int64_t *D, int n, int64_t *out) {
    size_t S = (size_t)1 << (n - 1);
    int8_t *par = (int8_t *)malloc((size_t)n * S);
    if (!par) return -1;
    int64_t *f = tbl_f(D, n, S, par);
    if (!f) { free(par); return -1; }
    int64_t best = opt_of(D, n, S, f);
    if (best == NEG) { free(f); free(par); return -1; }
    size_t mask = S - 1; int cur = -1;
    for (int k = 1; k < n; k++) {
        int64_t v = f[(size_t)k * S + mask];
        if (v != NEG && v + D[(size_t)k * n] == best) { cur = k; break; }
    }
    int idx = n - 1;
    while (cur > 0) {
        out[idx--] = cur;
        int p = par[(size_t)cur * S + mask];
        mask ^= (size_t)1 << (cur - 1);
        cur = p;
        if (cur < 0 && mask != 0) { free(f); free(par); return -1; }
    }
    out[0] = 0;
    free(f); free(par);
    return best;
}

/* Counts optimal tours starting at vertex 0 (directed count), capped:
 * returns cap+1 if the true count exceeds cap. */
long long lib_hk_count(const int64_t *D, int n, long long cap, int64_t *best_out) {
    size_t S = (size_t)1 << (n - 1);
    int64_t *f = tbl_f(D, n, S, NULL);
    if (!f) { *best_out = -1; return -1; }
    int64_t best = opt_of(D, n, S, f);
    *best_out = best;
    if (best == NEG) { free(f); return 0; }
    size_t need = (size_t)n * S;
    int64_t *g = (int64_t *)malloc(need * sizeof(int64_t));
    if (!g) { free(f); return -1; }
    for (size_t i = 0; i < need; i++) g[i] = 0;
    for (int b = 0; b < n - 1; b++) g[(size_t)(b + 1) * S + ((size_t)1 << b)] = 1;
    for (size_t mask = 1; mask < S; mask++) {
        for (int e = 0; e < n - 1; e++) {
            if (!((mask >> e) & 1)) continue;
            int k = e + 1;
            size_t rest = mask ^ ((size_t)1 << e);
            if (rest == 0) continue;
            int64_t fk = f[(size_t)k * S + mask];
            if (fk == NEG) continue;
            const int64_t *row = D + (size_t)k * n;
            int64_t cnt = 0;
            for (int b = 0; b < n - 1; b++) {
                if (!((rest >> b) & 1)) continue;
                int64_t fv = f[(size_t)(b + 1) * S + rest];
                if (fv == NEG || fv + row[b + 1] != fk) continue;
                cnt += g[(size_t)(b + 1) * S + rest];
                if (cnt > cap) { cnt = cap + 1; break; }
            }
            g[(size_t)k * S + mask] = cnt;
        }
    }
    int64_t total = 0;
    for (int k = 1; k < n; k++) {
        int64_t v = f[(size_t)k * S + (S - 1)];
        if (v == NEG || v + D[(size_t)k * n] != best) continue;
        total += g[(size_t)k * S + (S - 1)];
        if (total > cap) { total = cap + 1; break; }
    }
    free(g); free(f);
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
        d = Path(tempfile.gettempdir()) / ("mathtools_hk_" + str(os.getuid()))
        d.mkdir(parents=True, exist_ok=True)
        src, so = d / f"hk_{key}.c", d / f"hk_{key}.so"
        if not so.is_file():
            src.write_text(_C_SOURCE)
            tmp = d / f"hk_{key}.{os.getpid()}.so"
            subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(tmp), str(src)],
                           check=True, capture_output=True, timeout=120)
            tmp.replace(so)
        lib = ctypes.CDLL(str(so))
        i64 = np.ctypeslib.ndpointer(np.int64, flags="C_CONTIGUOUS")
        lib.lib_hk_tour.restype = ctypes.c_int64
        lib.lib_hk_tour.argtypes = [i64, ctypes.c_int, i64]
        lib.lib_hk_count.restype = ctypes.c_longlong
        lib.lib_hk_count.argtypes = [i64, ctypes.c_int, ctypes.c_longlong, i64]
        _LIB = lib
    except Exception:                       # no gcc / no permission: stay Python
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
    D = np.ascontiguousarray(D, dtype=np.int64)
    if D.max() > _NEG // (n + 2):
        raise ValueError("costs too large for the int64 DP sentinel")
    return D, n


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
    """Pure-Python DP from vertex 0.  Returns ``(best, f, par)`` (2-D lists)."""
    n = D.shape[0]
    m = n - 1
    size = 1 << m
    Dl = D.tolist()
    f = [[_NEG] * size for _ in range(n)]
    par = [[-1] * size for _ in range(n)]
    for b in range(m):
        f[b + 1][1 << b] = Dl[0][b + 1]
    for mask in range(1, size):
        if mask & (mask - 1) == 0:          # singleton = DP base case
            continue
        for e in range(m):
            if not (mask >> e) & 1:
                continue
            rest = mask ^ (1 << e)
            k = e + 1
            row = Dl[k]
            best, bp = _NEG, -1
            for b in range(m):
                if not (rest >> b) & 1:
                    continue
                fv = f[b + 1][rest]
                if fv == _NEG:
                    continue
                c = fv + row[b + 1]
                if c < best:
                    best, bp = c, b + 1
            if bp >= 0:
                f[k][mask] = best
                par[k][mask] = rest << 8 | bp     # parent state mask, then vertex
    full = size - 1
    best = _NEG
    for k in range(1, n):
        v = f[k][full]
        if v != _NEG and v + Dl[k][0] < best:
            best = v + Dl[k][0]
    return best, f, par


def walk_path(D, f, par, end: int) -> list[int]:
    """Follow the parent chain from state ``(end, full)`` back to vertex 0.

    Returns ``[..., first_internal, 0]`` (last element is vertex 0).  The
    parent chain is the min-index tie-break path, so the result is unique and
    deterministic.  O(n).
    """
    m = D.shape[0] - 1
    mask, cur = (1 << m) - 1, end
    out: list[int] = []
    while True:
        prev_mask = mask ^ (1 << (cur - 1))
        if prev_mask == 0:
            out.append(0)
            return out
        pv = par[cur][mask]
        if pv < 0:
            raise RuntimeError("broken parent chain")
        p = pv & 0xFF
        if (pv >> 8) != prev_mask:
            raise RuntimeError("inconsistent parent state")
        out.append(p)
        mask, cur = prev_mask, p


def _reconstruct_py(D, f, par) -> list[int]:
    """Optimal tour ``0..n-1`` order (start 0) from the DP tables."""
    n = D.shape[0]
    Dl = D.tolist()
    m = n - 1
    full = (1 << m) - 1
    best, end = _NEG, -1
    for k in range(1, n):
        v = f[k][full]
        if v != _NEG and v + Dl[k][0] < best:
            best, end = v + Dl[k][0], k
    if end < 0:
        raise RuntimeError("no Hamiltonian cycle")
    prev = walk_path(D, f, par, end)            # [.., first internal, 0]
    tour = list(reversed([end] + prev))
    if len(tour) != n or len(set(tour)) != n:
        raise RuntimeError("reconstruction is not a permutation")
    return tour


# ---------------------------------------------------------------------------
# Held–Karp
# ---------------------------------------------------------------------------

def held_karp(D, return_tour: bool = True, start: int = 0):
    """Exact symmetric Held–Karp.  ``3 <= n <= N_MAX_HK = 18``.

    Returns ``(optimum, canonical tour)`` (0-based, starts at 0, orientation
    fixed by :func:`tourio.canonical_tour`) or just ``optimum`` when
    ``return_tour=False``.

    Complexity O(n² 2^n) time; memory as in the module table (213 MB at n=18;
    add ~half of that transiently when the C backend builds parents).
    Determinism: min-index tie-break + canonical form, identical across the C
    and Python backends and across runs.  ``start`` only relabels (value and
    canonical tour do not depend on it).
    Raises ``ValueError`` outside the limits or for asymmetric / negative /
    non-zero-diagonal / oversized entries.
    """
    D, n = _check_D(D)
    if n > N_MAX_HK:
        raise ValueError(f"n={n} > N_MAX_HK={N_MAX_HK} (memory 5n^2 2^(n-1) bytes)")
    if not 0 <= start < n:
        raise ValueError("bad start")
    Dr = _relabel(D, start)
    lib = _c_lib() if n > C_THRESHOLD else None
    if lib is not None:
        out = np.zeros(n, dtype=np.int64)
        best = int(lib.lib_hk_tour(Dr, n, out))
        if best < 0:
            raise RuntimeError("C backend failed")
        tour = [int(v) for v in out]
    else:
        best, f, par = _dp_start0(Dr)
        tour = _reconstruct_py(Dr, f, par)
    if not return_tour:
        return best
    return best, tourio.canonical_tour(_unlabel(tour, start))


def held_karp_value(D, start: int = 0) -> int:
    """Optimal tour length of ``D`` (int).  ``n <= N_MAX_HK``; see :func:`held_karp`."""
    return held_karp(D, return_tour=False, start=start)


# ---------------------------------------------------------------------------
# brute force
# ---------------------------------------------------------------------------

def brute_force(D, return_all: bool = True):
    """Enumerate all tours (start 0 fixed, reflection identified).  ``n <= 9``.

    Returns ``(optimum, tours)`` with ``tours`` the sorted list of all canonical
    optimal tours (or ``(optimum, tour)`` of the lexicographically first one when
    ``return_all=False``).  Complexity O((n-1)! · n), memory O(n).  Completely
    independent of :func:`held_karp` — this is the ground-truth checker.
    """
    D, n = _check_D(D)
    if n > N_MAX_BRUTE:
        raise ValueError(f"n={n} > N_MAX_BRUTE={N_MAX_BRUTE}")
    Dl = D.tolist()
    best = _NEG
    tours: list[list[int]] = []
    import itertools
    for perm in itertools.permutations(range(1, n)):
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
    out = sorted(tourio.canonical_tour([0] + t) for t in tours)
    return int(best), (out if return_all else out[0])


# ---------------------------------------------------------------------------
# counting / enumerating all optimal tours
# ---------------------------------------------------------------------------

def count_optimal_tours(D, cap: int = ENUM_CAP) -> int | None:
    """Number of **distinct** optimal tours (edge-set classes).  ``n <= 12``.

    Two tours are the same iff they have the same edge set (equal up to rotation
    and reflection).  The DP counts directed optimal tours starting at 0 and
    divides by 2 — valid for ``n >= 3`` because a cycle through 0 yields exactly
    two outgoing traversals from 0 (its two orientations) and no other cycle
    visits 0 twice.

    Complexity O(n² 2^n) time, ~16·n²·2^(n-1) bytes (values + counts).
    Returns ``None`` if the count exceeds ``cap`` (censored, never wrong).
    """
    D, n = _check_D(D)
    if n > N_MAX_ENUM:
        raise ValueError(f"n={n} > N_MAX_ENUM={N_MAX_ENUM}")
    cap = int(cap)
    if cap < 1:
        raise ValueError("cap must be >= 1")
    lib = _c_lib() if n > C_COUNT_THRESHOLD else None
    if lib is not None:
        out = np.zeros(1, dtype=np.int64)
        c = int(lib.lib_hk_count(D, n, np.int64(cap), out))
        if c < 0:
            raise RuntimeError("C backend failed")
        return None if c > cap else c // 2
    best, f, _ = _dp_start0(D)
    nd = _count_tight(D, n, f, best, cap)
    return None if nd is None else nd // 2


def _count_tight(D, n, f, best, cap):
    m = n - 1
    size = 1 << m
    full = size - 1
    Dl = D.tolist()
    g = [[0] * size for _ in range(n)]
    for b in range(m):
        g[b + 1][1 << b] = 1
    for mask in range(1, size):
        if mask & (mask - 1) == 0:
            continue
        for e in range(m):
            if not (mask >> e) & 1:
                continue
            rest = mask ^ (1 << e)
            k = e + 1
            fk = f[k][mask]
            if fk == _NEG:
                continue
            row = Dl[k]
            cnt = 0
            for b in range(m):
                if not (rest >> b) & 1:
                    continue
                fv = f[b + 1][rest]
                if fv == _NEG or fv + row[b + 1] != fk:
                    continue
                cnt += g[b + 1][rest]
                if cnt > cap:
                    cnt = cap + 1
                    break
            g[k][mask] = cnt
    total = 0
    for k in range(1, n):
        v = f[k][full]
        if v == _NEG or v + Dl[k][0] != best:
            continue
        total += g[k][full]
        if total > cap:
            return None
    return total


def enumerate_optimal_tours(D, cap: int = ENUM_CAP, with_flag: bool = False):
    """All distinct optimal tours (canonical, lexicographic).  ``n <= 12``.

    Returns the list, or ``(optimum, tours, truncated)`` when ``with_flag``.
    At most ``cap`` tours are returned; if more exist, ``truncated=True`` and the
    returned list is the *lexicographically smallest* ``cap`` tours (DFS over
    tight arrows in increasing index order, same tie rule as the DP).
    ``n <= 9`` uses :func:`brute_force` (independent verification path);
    ``10 <= n <= 12`` uses a DP tight-arrow walk guided by the exact count table
    ``g[k][mask]`` (so the walk never explores a non-tight arrow, memory
    ~16·n²·2^(n-1) bytes — 6 MB at n=12).
    """
    D, n = _check_D(D)
    if n > N_MAX_ENUM:
        raise ValueError(f"n={n} > N_MAX_ENUM={N_MAX_ENUM}")
    cap = int(cap)
    if cap < 1:
        raise ValueError("cap must be >= 1")
    if n <= N_MAX_BRUTE:
        best, tours = brute_force(D)
        truncated = len(tours) > cap
        tours = tours[:cap]
        return (best, tours, truncated) if with_flag else tours
    best, f, _ = _dp_start0(D)
    g = _count_table(D, n, f)
    Dl = D.tolist()
    m = n - 1
    full = (1 << m) - 1
    out: list[list[int]] = []
    state = {"truncated": False}

    seen: set[frozenset] = set()

    def walk(path, mask, cur):
        rest = mask ^ (1 << (cur - 1))
        if rest == 0:
            key = tourio.edges(path)          # directed walk: canonicalise by edge set
            if key in seen:
                return
            seen.add(key)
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
            if fv == _NEG or fv + row[p] != fc:
                continue
            nxt = rest ^ (1 << b)
            cnt = g[p][rest] if nxt else 1     # last step: the closing arrow exists by construction
            if cnt == 0:
                continue
            walk(path + [p], rest, p)
            if state["truncated"]:
                return

    for k in range(1, n):
        if f[k][full] != _NEG and f[k][full] + Dl[k][0] == best and g[k][full] > 0:
            walk([0, k], full, k)
        if state["truncated"]:
            break
    out.sort()
    return (best, out, state["truncated"]) if with_flag else out


def _count_table(D, n, f):
    """``g[k][mask]`` = number of tight (optimal) paths ``0 -> (k, mask)``.

    Exact Python integers, no capping; empty states have ``g == 0`` (the
    singleton base case is stored as ``g == 1``).  O(n² 2^n) time.
    """
    m = n - 1
    size = 1 << m
    Dl = D.tolist()
    g = [[0] * size for _ in range(n)]
    for b in range(m):
        g[b + 1][1 << b] = 1
    for mask in range(1, size):
        if mask & (mask - 1) == 0:
            continue
        for e in range(m):
            if not (mask >> e) & 1:
                continue
            rest = mask ^ (1 << e)
            k = e + 1
            fk = f[k][mask]
            if fk == _NEG:
                continue
            row = Dl[k]
            cnt = 0
            for b in range(m):
                if not (rest >> b) & 1:
                    continue
                fv = f[b + 1][rest]
                if fv == _NEG or fv + row[b + 1] != fk:
                    continue
                cnt += g[b + 1][rest]
            g[k][mask] = cnt
    return g


def enumerate_optimal_tours_cap(D, cap: int = ENUM_CAP):
    """``(optimum, tours, truncated)`` — see :func:`enumerate_optimal_tours`."""
    return enumerate_optimal_tours(D, cap=cap, with_flag=True)


def all_tours_count(n: int) -> int:
    """Number of distinct tours (edge-set classes) on ``n`` vertices = ``(n-1)!/2``."""
    if n < 3:
        raise ValueError("n < 3")
    f = 1
    for i in range(1, n):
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
