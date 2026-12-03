# X5-A1-004 — A genuine third-order lock interaction with ALL pairwise interactions zero

- **Type:** Counterexample
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** proved (explicit 8-vertex integer metric instance, exact locked optima,
  cross-checked by full enumeration)
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E5-A1-002 (the question this answers)

## Statement

BRIEF item 1 asks whether `m(U) ≠ 0` is possible for `|U| = 3` when **all pairwise**
interaction coefficients vanish — a genuine third-order effect that is not a sum of
pairwise ones.

**Yes.** Take the 8-vertex integer matrix (metric, i.e. triangle-satisfying):

```
      0   1   2   3   4   5   6   7
0  [  0  12  12  12   5  12  12   6 ]
1  [ 12   0  12  12  12  12   2  12 ]
2  [ 12  12   0   2  12  12  12  12 ]
3  [ 12  12   2   0  12  12  12  12 ]
4  [  5  12  12  12   0  12  12   2 ]
5  [ 12  12  12  12  12   0  12  12 ]
6  [ 12   2  12  12  12  12   0  12 ]
7  [  6  12  12  12   2  12  12   0 ]
```

`opt = 59`, `24` optimal tours. With

    e = {0,1}   f = {2,6}   g = {3,7}

we have

| quantity | value |
|---|---|
| `R(e)`, `R(f)`, `R(g)` | `0, 0, 0` |
| `R(ef)`, `R(eg)`, `R(fg)` | `0, 0, 0` |
| `R(efg)` | **`7`** |
| `m(e) = m(f) = m(g)` | `0` |
| `m(ef) = m(eg) = m(fg)` | `0` |
| `m(efg)` | **`7`** |

Hence `m(U) = 7 ≠ 0` for `|U| = 3` while every coefficient of order `≤ 2` vanishes:
a **pure** third-order effect. Any rank-2 reconstruction of `R` reports `0` for this
lock set; the true loss is `7`.

## Assumptions

Symmetric integer matrix, zero diagonal, **metric** (verified: all triangle
inequalities hold; entries are in `{2,5,6,12}`), distances used exactly as given.
Undirected counting; no factor 2. Locked optima computed with
`tsp.mathtools.coarsen.locked_min_ports` and independently with full tour
enumeration (`5040` tours): both give `R(efg) = 7`.

## Motivation

E5-A1-002 established that pairs do not determine triples (C3 instance, where a
*pair* interaction is nonzero). This record answers the sharper question: is the
failure genuinely of **order 3**, i.e. invisible to every pairwise statistic? It is,
which rules out any surrogate `R(F) ≈ Σ R(e) + Σ_{pairs} m_2` globally, and it makes
the "minimal blocking hyperedge" algebra of `C5-A1-001` structurally necessary
(minimal blockers of size 3 exist).

## Derivation

The structure of the instance: each of the four "cheap" edges
`01(12)`, `26(2)`, `37(2)`, `47(2)`, `04(5)`, `07(6)` are cheap among `12`-cost bulk
edges — actually the cheap edges form the path-6 object `1-6-2-3-7-4-0` plus `0-1`,
i.e. a Hamiltonian path of cost `12+2+2+2+2+5+6 = 31`? The exact structural reading is
in the measured table; what matters is that each of `e,f,g` is *usable* on its own
and in every pair (each pair is extendable to an optimal tour), but the three
together over-constrain the tour and cost `7`. No hand derivation is claimed.

## Evidence

```
.venv/bin/python - <<'PY'
import sys; sys.path[:0]=['.','tsp/routes']
import itertools
from r5_a1.compress_error import *
C = np.array([[0,12,12,12,5,12,12,6],[12,0,12,12,12,12,2,12],
              [12,12,0,2,12,12,12,12],[12,12,2,0,12,12,12,12],
              [5,12,12,12,0,12,12,2],[12,12,12,12,12,0,12,12],
              [12,2,12,12,12,12,0,12],[6,12,12,12,2,12,12,0]], dtype=np.int64)
print(is_metric(C), optimum_enum(C), len(optimal_tours(C)))
E=[frozenset((0,1)),frozenset((2,6)),frozenset((3,7))]
o=optimum_enum(C)
print([locked_min_enum(C,[e])-o for e in E],
      [locked_min_enum(C,[e,f])-o for e,f in itertools.combinations(E,2)],
      locked_min_enum(C,E)-o)
PY
```
prints `True 59 24`, `[0, 0, 0] [0, 0, 0] 7`.

Searched for it with: 200 random 8-vertex bulk matrices with 5 cheap edges
(seeds from `np.random.RandomState(11)`), scanning all triples of edges with
`R = 0`; the first hit is trial 110.

## Counterexamples

This record **is** the counterexample to "pairs determine the loss" in its strongest
form (all pairwise data zero, loss 7).

## Status

`proved` (2026-12-03).

## Dependencies

E5-A1-002 (context), C5-A1-001 (consequence).

## Implications

* Rank-2 / Moebius truncation of any fixed order fails; blockers of size 3 are
  necessary.
* For QEM: a compression step that stores pairwise compatibility only will accept
  this lock set as free (predicted loss 0) while the true loss is 7 — an *unsafe*
  lock set, i.e. the exact failure mode the BRIEF warns about.

## Open Questions

1. Smallest `n` for which this occurs. Here `n = 8` with `|U| = 3` (needs 6 distinct
   vertices), so `n = 6` is the only smaller possibility; the 6-vertex three-block
   family gave `R(efg) = 0` in all 5 tested parameter pairs (see HANDOFF §2).
2. Is the effect stable under `n` growing (does it survive as a "bulk path" gadget)?
3. What is the largest `m(U)` at order 3 relative to the local costs (`7` vs bulk
   `12` here)?

## Review Notes

(reviewer: the one-command snippet is the artefact; check `is_metric(C) is True` and
`R(efg) = 7` from both engines.)
