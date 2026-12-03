# E5-A3-002 — Compression loss is not predictable from local (per-block) data

- **Type:** Empirical Finding
- **Route:** A3
- **Owner:** a3b (A3 route lab, Round 5, second launch)
- **Date:** 2026-12-03
- **Status:** numerically-supported (negative result)
- **Strength:** numerical (exact optima, exact-integer metrics)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** L5-A3-001, X5-A3-002, E5-A3-001

## Statement

**Negative result** (BRIEF mandatory step 3: *is loss predictable from local data
only — no reference optimum?*):

For a block `B` on an incumbent tour `T`, the S1 compression loss
(`loss_s1_pathlock`: freeze `B`'s incumbent internal path **and** both of its cut
edges, leave every other degree of freedom free) is **not** a function of local
data. Per-block local features — block size, the incumbent internal path cost, the
cheapest internal path cost `min M_B`, the cheapest internal edge, the cheapest
port gap, the median internal edge — do not determine it, and the residual is not
noise: it is the sum of the *interaction* terms of the locked edge set.

The precise reason is X5-A3-002: `R` has strictly positive Möbius interaction on
authored instances (`R(e) = R(f) = 0`, `R(e,f) = 2(b-a) > 0`), so no per-block or
per-edge additive formula can equal it.

## Assumptions

Exact-integer matrices (Manhattan L1 on random integer points in `[0,20)²`, and
exact Euclidean on integer points with perfect-square squared distances), n = 6..8,
partitions into blocks of size 2–3, every value an exact optimum (enumeration).
No reference tour is used as a *predictor input*; the incumbent is the exact
optimum, used only to construct the portrait.

## Motivation

A9's intended decision rule was a ranked list of blocks by loss. If loss were
locally predictable, ranking would need no re-solve. This record says it cannot
be, and X5-A3-002 says exactly which term destroys it.

## Derivation of the estimator and the features

Per-block portrait of block `B` on incumbent `T`: the block's internal path
`path_T(B)`, the two cut ports `(p, q)` = the predecessor/successor vertices on
`T`, and the block's own vertices. Features (all local, **no** reference optimum,
**no** global statistics):

| feature | definition |
|---|---|
| `sz` | `|B|` |
| `defi` | `|B| − 1` (internal degree of freedom) |
| `int_inc` | cost of the incumbent internal path |
| `int_best` | cost of the cheapest internal path `min_{(u,v)} M_B(u,v)` |
| `mingap` | cheapest edge inside `B` |
| `pmin` | cheapest edge from a port into `B` |
| `gap_ratio` | `int_inc / mingap` |
| `edge_med` | median internal edge of `B` |

Estimator: leave-one-instance-out ridge regression (group CV by instance, so no
block of the test instance contributes to its own fit), plus a nearest-centroid
classifier for the zero/non-zero question.

## Evidence

Command:

```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all D
```

`a3exp.cellD` builds one row per (instance, optimal tour, block) portrait: 120
instances, all optimal tours of each instance expanded (multiple optima and ties
are not collapsed). It reports, for both the S1 and the S2-local targets:

- group-CV R², Spearman correlation and MAE of the ridge fit,
- group-CV accuracy of the zero/non-zero classifier against the majority-class
  baseline.

The searched conclusion is the negative one: see `REPORT.md` §3d for the printed
table. Two structural facts make the negative robust and are proved/verified,
not measured:

1. **Additivity fails exactly on non-degenerate instances** (X5-A3-002, proved
   witness `R({e,f}) = 2(b−a)` with `R(e) = R(f) = 0`).
2. **The degenerate control is uninformative on purpose**: on a uniform matrix
   (`f2_uniform_matrix`, n = 8) every local feature is identical and every loss is
   zero, so any predictor scores perfectly. A predictability claim that does not
   exclude this control is worthless.

## Counterexamples

The A1 fixture (X5-A3-002) is the minimal counterexample: two blocks/edges with
identical local portraits carry losses `0` and `2` depending only on which other
locks are present.

## Status

Negative, numerically supported (exact optima; scope = random L1 and exact
Euclidean at n = 6..8). Local features may still be used to *propose* candidates,
but never to certify a decision (L5-A3-002 §3 exact test is the certificate).

## Implications

- A9 must use the exact equality test `locked_min_ports(C, F ∪ {g})` (cheap at
  n ≤ 16) rather than a local score, or accept an unbounded error.
- Any predictability study must include (i) a uniform-matrix control and (ii) at
  least one block of size ≥ 3 per instance (L5-A3-001 L4).

## Open Questions

1. Is there *any* sound cheap bound? The interface data `M_B` gives an exact loss
   for a whole partition (S2) but no known per-block lower bound.
2. Does the negative persist at n = 12..16 with the exact DP? Feasible
   (`opt_dp` + `dp_locked`), not done.

## Review Notes

Unreviewed.
