# E4-GE-001 — Lune occupancy orders tour edges but is not a Delaunay proxy

- **Type:** Empirical Finding
- **Route:** GE
- **Owner:** ge (Round 4)
- **Date:** 2026-12-02
- **Status:** numerically-supported (EMPIRICAL)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] measurement; conventions in [D4-GE-001](../definitions/D4-GE-001-lune-indicators.md).
- **Review:** unreviewed
- **Dependencies:** [D4-GE-001](../definitions/D4-GE-001-lune-indicators.md), [X-MC-001](../counterexamples/X-MC-001-non-delaunay-optimal-tour-edge.md) (optimal tours are not contained in DT), LKH `CreateCandidateSet.c` / `GenerateCandidates.c` / `OrderCandidateSet.c` (α candidate order and the transitive NN augmentation that the kNN step is built on).

## Statement

Let the **candidate net** be the 10-nearest-neighbour undirected graph $G_{10}$
united with the Delaunay graph. On the nine dev instances of the Round-4 suite
(two with verified optimum tours, seven with reference tours, §Assumptions):

1. **Binary lune occupancy is not a Delaunay test.** The fraction of Delaunay
   edges that are $\beta$-lune-*blocked* (i.e. not lune-empty) in the double-disk
   convention of D4-GE-001 is 26–41 % for $\beta=1$, 41–50 % for $\beta=\sqrt2$ and
   42–60 % for $\beta=2$. Among non-Delaunay pairs of $G_{10}$, the fraction that
   is $\beta=1$-lune-empty is exactly 0 on pr1002/d1291/fl1400/nrw1379/d1655 (checked),
   which is consistent with RNG $\subseteq$ Gabriel $\subseteq$ DT (D4-GE-001
   nesting at $\beta\le2$). Hence the lune indicator is a *necessary but very
   weak* proxy; it can neither replace nor certify Delaunay membership.
2. **Non-monotone in $\beta$.** The empty-lune sets are monotone in $\beta$ by
   D4-GE-001, so a tour edge with a non-empty $L_2$ lune also has a non-empty
   $L_1$ lune — yet empirically the *AUC* of the indicator is not monotone
   (pr1002: 0.881 at $\beta=1$, 0.882 at $\sqrt2$, 0.865 at 2). Since the
   *edge sets are* nested, this is the trivial subset-aggregate effect: if a
   subset $S$ of a class has indicator 1 more often, then the class-AUC of the
   indicator on the union $S$ can be non-monotone because the false-positive mass
   grows with $|S|$; a monotone refinement of a sound-within-$S$ indicator is not
   a monotone refinement of the classifier. (Recorded so the non-monotonicity
   is not mistaken for a flaw in the nesting.)

## Assumptions

TSPLIB EUC_2D instances; Euclidean plane float geometry for lunes and Delaunay
(scipy Qhull, general position assumed; no cocircular correction), integer
TSPLIB weights for the labels. Reference tours: pr1002 and d1291 are the TSPLIB
optimum tours; nrw1379 (56643), fl1400 (20164), d1655 (62128), pr2392 (378032)
are LKH-3.0.6 runs (`RUNS=1 SEED=1 TIME_LIMIT=20`); u1k/c1k/g1k are generated
dev instances with LKH tours; three seeds per generated instance give the same
length, so the reference is a fixed point with respect to seeds — but it is
**not** an optimum and is labelled so throughout. Reference tours are used for
offline structure study only.

## Motivation

Round 3 left "which geometric predicate is *sound* for candidate sets" open;
the Round-4 charter asks whether a **cheap scoring term** can replace or augment
distance rank. Before any such term can be proposed, its relation to the two
known geometric structures (Delaunay, lune families) must be measured, because a
lune predicate that merely re-derives Delaunay would be redundant with the
$G_{10}$ net.

## Derivation

Definitions and the two nesting statements are elementary (D4-GE-001). The
statements here are descriptive: no model is fitted; the numbers are the
frequencies of the specific events described.

## Evidence

Code: `tsp/routes/r4_ge/features.py` (`_lune_closed` — per-pair vectorised float
test, cross-checked against an independent O(n) brute force loop on 200 random
pairs per instance and per $\beta$, 0 mismatches), `geomlib.py`
(`delaunay_edges`, `knn`), `make_dataset.py`. Raw data:
`tsp/routes/r4_ge/data/ds_*.npz`. Commands (repo root):

```sh
.venv/bin/python tsp/routes/r4_ge/make_dataset.py --instance pr1002 \
  --tour data/raw/tsplib/tours/pr1002.tour --out tsp/routes/r4_ge/data/ds_pr1002.npz
PYTHONPATH=. .venv/bin/python tsp/routes/r4_ge/analyse.py tsp/routes/r4_ge/data/ds_*.npz
```

Table (Delaunay edges = scipy triangulation, restricted to $G_{10}\cup$DT):

| instance | #DT | DT blocked β=1 | DT blocked β=√2 | DT blocked β=2 | non-DT pairs lune1-empty |
|---|---|---|---|---|---|
| pr1002 | 2972 | 0.409 | 0.501 | 0.595 | 0.000 |
| d1291 | 3845 | 0.394 | 0.406 | 0.423 | 0.000 |
| fl1400 | 4138 | 0.306 | 0.459 | 0.483 | 0.000 |
| nrw1379 | 4115 | 0.263 | 0.424 | 0.546 | 0.000 |
| d1655 | 4890 | 0.378 | 0.429 | 0.492 | 0.000 |

(Values from the `_hi`/`_lo` edge features: `lune1_hi` = 1 iff *both* endpoint
views are empty, which equals the edge-level lune-empty indicator.)

## Counterexamples

n/a (measurement). The object that is *not* claimed: "lune-empty ⇒ in optimum"
is false already for $\beta\le2$ in the data (E4-GE-002).

## Status

2026-12-02: numeric, single-lab measurement, unreviewed by V; REPLICATION
pending (RK route has the same instruments).

## Dependencies

D4-GE-001, X-MC-001.

## Implications

- The lune family is **not** a cheap proxy for Delaunay membership. Any
  argument that LKH's kNN/Q-quadrant step "should" use Delaunay information has
  to say explicitly *how* the lune test would add DT content, because on this
  data it does not.
- Lune indicators should be treated as general geometric descriptors in a
  learned score (E4-GE-002), never as sound predicates.

## Open Questions

Does the *Delaunay*-membership test itself (not lune) carry conditional signal
beyond α? (Not measured: it is near-deterministic in the near bands already —
see E4-GE-002, where α and rank dominate.)

## Review Notes

Pending V.
