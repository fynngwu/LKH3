"""enumerate — exhaustive tour enumeration, index maps, and all local optima.

What is enumerated, and exactly how far
---------------------------------------
* :func:`all_tours` — every distinct tour (edge-set class) on ``n`` vertices,
  ``n <= 10`` (181 440 tours at n=10) as a list, ``n <= 12`` by an iterator.
* :func:`tour_index` / :func:`index_tour` — a bijection between tours and
  ``0 .. (n-1)!/2 - 1`` (factoradic rank of the canonical tour), so statistics
  can be stored in dense arrays indexed by tour.
* :func:`all_local_optima` — every tour that has no improving 2-opt **and** no
  improving Or-opt move, by exhaustive scan.  Cost ``O(#tours · n²)``;
  ``n <= 9`` in seconds, ``n = 10`` in minutes.
* :func:`descent_targets` — the image of the descent map from a start set
  (or all tours), i.e. the basins' attractors; ``n <= 10``.
* :func:`random_instances` are generated from a seed, so every experiment is
  reproducible.

Determinism: everything is enumerative or seeded; the ordering of results is
lexicographic on the canonical tour unless stated otherwise.

Memory: ``all_tours(n)`` at n=10 holds 181 440 lists ≈ 40 MB; use the iterator
for anything larger.

Public API
----------
all_tours(n)                       -> list[list[int]]
iter_tours(n)                      -> iterator of tours (n <= 12)
tour_index(tour)                   -> int   (factoradic rank among canonical tours)
index_tour(n, idx)                 -> list[int]
num_tours(n)                       -> (n-1)!/2
all_local_optima(D, families=...)  -> list of (cost, tour) for every local optimum
descent_targets(D, starts=None)    -> dict {cost: [tours]} of attractors
basin_sizes(D, starts=None)        -> dict {attractor: count}
is_local_optimum_exhaustive(D,T)   -> bool (2-opt and Or-opt, exact)
random_instance(n, seed, kind)     -> int64 matrix
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                       # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import local, tourio  # noqa: E402

__all__ = [
    "all_tours", "iter_tours", "tour_index", "index_tour", "num_tours",
    "all_local_optima", "descent_targets", "basin_sizes",
    "is_local_optimum_exhaustive", "random_instance",
]


# ---------------------------------------------------------------------------
# tour enumeration and ranking
# ---------------------------------------------------------------------------

def num_tours(n: int) -> int:
    """Number of distinct tours on ``n`` vertices: ``(n-1)!/2``."""
    if n < 3:
        raise ValueError("n < 3")
    f = 1
    for i in range(1, n):
        f *= i
    return f // 2


def iter_tours(n: int):
    """Iterate over distinct tours in lexicographic canonical order.  ``n <= 12``."""
    if n < 3:
        raise ValueError("n < 3")
    if n > 12:
        raise ValueError("iter_tours: n > 12 is not enumerable")
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            yield [0] + list(p)


def all_tours(n: int) -> list[list[int]]:
    """All distinct tours, lexicographic canonical.  ``n <= 10`` (40 MB)."""
    if n > 10:
        raise ValueError("all_tours: use iter_tours for n > 10")
    return list(iter_tours(n))


def _factoradic_rank(tail, m: int) -> int:
    """Rank of permutation ``tail`` of ``0..m-1`` among all ``m!`` permutations."""
    fact = [1] * (m + 1)
    for i in range(1, m + 1):
        fact[i] = fact[i - 1] * i
    avail = list(range(m))
    rank = 0
    for pos, v in enumerate(tail):
        k = avail.index(v)
        rank += k * fact[m - 1 - pos]
        avail.pop(k)
    return rank


def _factoradic_unrank(rank: int, m: int) -> list[int]:
    fact = [1] * (m + 1)
    for i in range(1, m + 1):
        fact[i] = fact[i - 1] * i
    avail = list(range(m))
    out = []
    for pos in range(m):
        f = fact[m - 1 - pos]
        k, rank = divmod(rank, f)
        out.append(avail.pop(k))
    return out


def _count_filtered(n: int, prefix: list[int], fact) -> int:
    """Number of admissible completions (``tail[0] < tail[-1]``) of ``prefix``.

    ``tail`` is a permutation of ``1..n-1`` of length ``m = n-1``; the filter
    only involves the first and last elements, both of which are fixed once
    the prefix reaches length ``m``.  For ``k = len(prefix)``:

    * ``k == m``: 1 if ``prefix[0] < prefix[-1]`` else 0;
    * ``k == m-1``: 1 if the single remaining value ``> prefix[0]`` else 0;
    * ``1 <= k <= m-2``: the last slot ranges over the ``m-k`` remaining
      values in any order, and ``(m-k-1)!`` orders of the middle slots are
      free for each choice of the last value's index, so the count is
      ``#{remaining values > prefix[0]} · (m-k-1)!``;
    * ``k == 0``: cannot happen (the first prefix element is always chosen
      from a non-empty candidate list at k=0, so counting starts at k>=1).
    """
    m = n - 1
    k = len(prefix)
    used = set(prefix)
    rem = [v for v in range(1, n) if v not in used]
    if k == m:
        return 1 if prefix[0] < prefix[-1] else 0
    if k == m - 1:
        return 1 if rem[0] > prefix[0] else 0
    if k >= 1:
        return sum(1 for v in rem if v > prefix[0]) * fact[m - k - 1]
    raise ValueError("prefix of length 0 has no admissible completion count")


def tour_index(tour) -> int:
    """Dense index of a tour in :func:`all_tours` order, in ``0 .. (n-1)!/2 - 1``.

    Order = ``itertools.permutations(1..n-1)`` filtered by
    ``tail[0] < tail[-1]`` (lexicographic on the tail).  The rank is computed by
    summing, at each prefix position, the admissible completions of every
    smaller candidate value.  Round-trips with :func:`index_tour`.  O(n³) worst
    case, O(n²) typical.
    """
    t = tourio.canonical_tour(tour)
    n = len(t)
    if n < 3:
        raise ValueError("n < 3")
    tail = list(t[1:])
    m = len(tail)
    fact = [1] * (m + 2)
    for i in range(1, m + 2):
        fact[i] = fact[i - 1] * i
    rank = 0
    prefix: list[int] = []
    for k in range(m):
        rest = sorted(set(range(1, n)) - set(prefix))
        for v in rest:
            if v >= tail[k]:
                break
            rank += _count_filtered(n, prefix + [v], fact)
        prefix.append(tail[k])
    return rank


def index_tour(n: int, idx: int) -> list[int]:
    """:func:`tour_index` inverse: the ``idx``-th canonical tour.  O(n³)."""
    total = num_tours(n)
    if not 0 <= idx < total:
        raise IndexError(f"idx must be in 0..{total - 1}")
    m = n - 1
    fact = [1] * (m + 2)
    for i in range(1, m + 2):
        fact[i] = fact[i - 1] * i
    prefix: list[int] = []
    for k in range(m):
        rest = sorted(set(range(1, n)) - set(prefix))
        for v in rest:
            cnt = _count_filtered(n, prefix + [v], fact)
            if idx < cnt:
                prefix.append(v)
                break
            idx -= cnt
        else:
            raise RuntimeError(f"rank {idx} unranking failed (bug)")
    return [0] + prefix


# ---------------------------------------------------------------------------
# local optima
# ---------------------------------------------------------------------------

def is_local_optimum_exhaustive(D, T, families=("2opt", "oropt"), max_seg: int = 3) -> bool:
    """True iff no improving move exists in the given families (exhaustive).  O(n²)."""
    return local.best_improving_move(D, T, families, max_seg) is None


def all_local_optima(D, families=("2opt", "oropt"), max_seg: int = 3, n=None,
                     progress=False):
    """Every tour with no improving move in ``families``.  Exhaustive.

    Returns ``[(cost, tour), ...]`` sorted by ``(cost, tour)``.  Cost
    ``O(num_tours(n) · n²)`` for the 2-opt check plus the Or-opt check;
    ``n <= 9`` in seconds, ``n = 10`` in a few minutes.  Do not use above
    ``n = 10`` — it is an enumeration, not a search.
    """
    n = D.shape[0] if n is None else n
    if n > 10:
        raise ValueError("all_local_optima is exhaustive; n > 10 is not tractable")
    out = []
    for k, T in enumerate(iter_tours(n)):
        if progress and k % 20000 == 0:
            print(f"  {k}/{num_tours(n)}", file=sys.stderr)
        if local.best_improving_move(D, T, families, max_seg) is None:
            out.append((int(tourio.tour_cost(D, T)), list(T)))
    out.sort()
    return out


def descent_targets(D, starts=None, families=("2opt", "oropt"), max_seg: int = 3):
    """Descent from each start tour; returns ``{cost: [distinct attractor tours]}``.

    ``starts=None`` uses all tours (``n <= 10``).  Deterministic: descent is
    deterministic and the attractor list is sorted.
    """
    n = D.shape[0]
    src = all_tours(n) if starts is None else starts
    seen: dict[int, list] = {}
    for s in src:
        t, c, _ = local.descend(D, s, families, max_seg=max_seg)
        bucket = seen.setdefault(c, [])
        e = tourio.edges(t)
        if not any(tourio.edges(x) == e for x in bucket):
            bucket.append(list(t))
    for c in seen:
        seen[c].sort()
    return seen


def basin_sizes(D, starts=None, families=("2opt", "oropt"), max_seg: int = 3):
    """``{(cost, tour): #starts descending into it}`` — the basins of attraction."""
    n = D.shape[0]
    src = all_tours(n) if starts is None else starts
    counts: dict = {}
    for s in src:
        t, c, _ = local.descend(D, s, families, max_seg=max_seg)
        key = (c, tuple(t))
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))


# ---------------------------------------------------------------------------
# instance generation
# ---------------------------------------------------------------------------

def random_instance(n: int, seed: int = 0, kind: str = "euclid", scale: int = 1000) -> np.ndarray:
    """Seeded int64 instance matrix.  ``kind``: ``euclid`` | ``random`` | ``constant``.

    ``euclid``: points uniform in ``[0, scale)²``, rounded Euclidean distances
    (a metric).  ``random``: i.i.d. symmetric integers in ``[0, scale)`` (not a
    metric).  ``constant``: all off-diagonal entries equal (maximal ties).
    """
    rng = np.random.default_rng(seed)
    if kind == "euclid":
        p = rng.integers(0, scale, size=(n, 2)).astype(float)
        d = np.sqrt(((p[:, None, :] - p[None, :, :]) ** 2).sum(-1))
        D = np.rint(d).astype(np.int64)
    elif kind == "random":
        A = rng.integers(0, scale, size=(n, n))
        D = (A + A.T).astype(np.int64)
    elif kind == "constant":
        D = np.full((n, n), scale, dtype=np.int64)
    else:
        raise ValueError(f"unknown kind {kind!r}")
    np.fill_diagonal(D, 0)
    return D


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="enumerate tours / local optima on a small instance")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--kind", default="euclid")
    ap.add_argument("--local-optima", action="store_true")
    ap.add_argument("--basins", action="store_true")
    ap.add_argument("--index", action="store_true", help="check the rank bijection")
    a = ap.parse_args(argv)
    D = random_instance(a.n, a.seed, a.kind)
    if a.index:
        tot = num_tours(a.n)
        ok = all(index_tour(a.n, i) == t for i, t in enumerate(iter_tours(a.n)))
        ok2 = all(tour_index(t) == i for i, t in enumerate(iter_tours(a.n)))
        print(f"rank round-trip: forward={ok} inverse={ok2} num_tours={tot}")
    if a.local_optima:
        lo = all_local_optima(D)
        print(f"{len(lo)} local optima; best={lo[0][0] if lo else None} "
              f"worst={lo[-1][0] if lo else None}")
        for c, t in lo[:10]:
            print(f"  {c} {t}")
    if a.basins:
        bs = basin_sizes(D)
        print(f"{len(bs)} basins")
        for (c, t), k in list(bs.items())[:10]:
            print(f"  {c} {k} {list(t)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
