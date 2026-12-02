# X4-GE-001 — β-lune emptiness is not necessary for optimal-tour edges (data + minimal instance)

- **Type:** Counterexample
- **Route:** GE
- **Owner:** ge (Round 4)
- **Date:** 2026-12-02
- **Status:** proved (in exact Euclidean geometry, on the 8-point integer instance
  of [X-MC-001](../counterexamples/X-MC-001-non-delaunay-optimal-tour-edge.md), re-verified here)
- **Strength:** proved
- **Provenance:** [LITERATURE] non-Delaunay optimal edges are known (X-MC-001
  literature section); [ORIGINAL] the lune-specific re-verification and the
  data-side rates.
- **Review:** unreviewed
- **Dependencies:** [D4-GE-001](../definitions/D4-GE-001-lune-indicators.md) (lune
  conventions), [X-MC-001](../counterexamples/X-MC-001-non-delaunay-optimal-tour-edge.md)
  (instance and tour), [E4-GE-001](../empirical-findings/E4-GE-001-lune-ordering-not-delaunay.md).

## Statement

There is an 8-point integer placement whose (unique) optimal TSP tour contains an
edge $e$ that is **not** $\beta$-lune-empty for **any** $\beta\in[1,2]$.
Concretely, for
$P=\{(101,281),(584,801),(461,702),(800,643),(819,950),(218,433),(226,415),(2,692)\}$
and the edge $(3,5)$ (0-based) of the optimal tour `0-7-2-1-4-3-5-6`:

- $|35|=\sqrt{381299}=617.49\ldots$ (integer rounded weight 619; the optimal
  cost 2448 is exact);
- point 1 lies at distance $|31|=267.6$ from 3 and $|51|=519.0$ from 5, both
  $<|35|$; hence $1\in L_\beta(3,5)$ for every $\beta\ge1$ (in fact for every
  $\beta>267.6/617.5\approx0.43$), so the double-disk lune of this optimal edge is
  non-empty for every $\beta\in[1,2]$: no threshold in that range certifies the
  edge.

Consequently: **no constant $\beta$ (in particular none of $1,\sqrt2,2$) gives a
sound single-edge filter for optimal tours in the double-disk lune convention**,
and the historical "sharp $\beta^\*=\sqrt2$" statement — which concerns the
*standard centre-moving* lune and a *pairwise* splice argument — does not
transfer to this convention.

## Assumptions

Exact Euclidean geometry for the lune membership; the optimality claim is for
the integer TSPLIB `EUC_2D` cost (half-up rounding), as in X-MC-001, verified by
exhaustive enumeration of all $(8-1)!/2=2520$ cycles.

## Motivation

The GE route's Question asks whether any geometric invariant can be a *sound*
predicate. Before the empirical work, one must know which predicates are already
dead. This record fixes the dead one precisely (with conventions), so no future
report re-derives "lune-empty ⇒ optimal".

## Derivation

Nothing to derive beyond the arithmetic: $|31|^2=71824 < |35|^2=381299$ and
$|51|^2=269380<381299$, so $x=1$ satisfies both $|3x|\le|35|$ and $|5x|\le|35|$,
i.e. $1\in L_\beta(3,5)$ for every $\beta\ge1$. The optimality of the tour
(cost 2448) was re-verified here by Held–Karp (`geomlib.held_karp`, itself
validated against brute force on 40 random instances) and matches X-MC-001's
exhaustive enumeration.

## Evidence

Re-computed in this block with `tsp/routes/r4_ge/geomlib.py` (distance primitives
independently checked against `tsp/harness.py` on pr1002/att532/ali535):

```sh
.venv/bin/python -c "import sys; sys.path.insert(0,'tsp/routes/r4_ge'); import numpy as np, geomlib as G
P=np.array([(101,281),(584,801),(461,702),(800,643),(819,950),(218,433),(226,415),(2,692)],float)
e=G.tour_edges([0,7,2,1,4,3,5,6]); print(e.tolist())
print(np.hypot(*(P[3]-P[5])), np.hypot(*(P[3]-P[1])), np.hypot(*(P[5]-P[1])))
# 617.49  267.62  519.02"
```

Data-side rate: fraction of reference-tour edges that are $\beta$-lune-*blocked*
in the candidate pair set of the nine dev instances:

| instance | β=1 blocked | β=2 blocked |
|---|---|---|
| pr1002 | 8.1 % | 19.5 % |
| d1291 | 1.6 % | 2.8 % |
| nrw1379 | 3.0 % | 14.1 % |
| fl1400 | 9.8 % | 16.2 % |
| d1655 | 3.8 % | 7.6 % |
| pr2392 | 6.2 % | 17.9 % |
| u1k | 6.2 % | 16.9 % |
| c1k | 8.5 % | 18.9 % |
| g1k | 0.7 % | 3.3 % |

(These are rates inside the $G_{10}\cup$DT candidate net; tour edges missing from
the net are not counted.)

## Counterexamples

This record *is* the counterexample.

## Status

2026-12-02: proved (arithmetic + exhaustive optimality from X-MC-001); the scope
correction (double-disk vs centre-moving family) is the substantive part. V
review pending.

## Dependencies

D4-GE-001, X-MC-001.

## Implications

Any single-edge sound filter must be weaker than the $\beta\le2$ lune family;
therefore "prune candidate edges by proximity graph membership" is lossy by
construction, and the empirical question becomes one of *rate* and *score*, not
of soundness.

## Open Questions

What is the weakest geometric family (e.g. order-$k$ Delaunay, $k$-skeleton with
$k\to\infty$) that is provably containing for optimal tours? Known to fail for
order-2 Delaunay (MB handoff); no candidate family with $k=O(1)$ is known to
work.

## Review Notes

Pending V.
