# C-MD-001 — Basins are connected induced subgraphs of the 2-opt move graph

- **Type:** Conjecture
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** numerically-supported (exact for `n <= 10`, no proof)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] (the connectivity question was posed as a "conjecture to
  attack, not assume" in the M-D handoff; the exact test and the result are from this
  route). The analogous question for NK / QAP landscapes is folklore in the
  landscape literature (classical, source to locate).
- **Review:** unreviewed
- **Dependencies:** D-MD-001, D-MD-002, E-MD-001 (F6)

## Statement

Let `B` be the best- or first-improvement 2-opt descent map on `X_n` (D-MD-002), `a` an
attractor, and `Bas(a)` its basin. Then the subgraph of the 2-opt move graph `G_n`
induced on `Bas(a)` is **connected**, for every Euclidean instance and every `n`.

Equivalently: for any two tours `S, S'` in the same basin there is a path
`S = T_0, T_1, …, T_k = S'` in `G_n` with every `T_i` in `Bas(a)`.

## Assumptions

Euclidean costs; the descent maps of D-MD-002 with `TIE_EPS = 1e-12`; the full 2-opt
neighbourhood `M = C(n,2) - n` (D-MD-001) — **not** a candidate-list-restricted
neighbourhood, for which the statement may well fail because the move graph itself
changes. Verified for `n <= 10`.

## Motivation

This decides a property that bump-and-restart and basin-hopping mechanics depend on: if
basins are connected, a perturbation that stays inside a basin never needs to escape a
cost barrier to return, so *intra-basin* perturbation is free and all barriers are
*inter-basin*. If basins were disconnected, no such separation would hold and the
barrier picture of D-MD-005 would be incomplete (a walk could not reach part of its
own basin without leaving it).

## Derivation

**Why it is not obvious (and why the obvious argument fails).** The descent path from
`S` to its attractor is *not* a path in `Bas(a)` in any direct sense: descent steps are
constrained to *strictly decrease* cost, so the descent orbit is a directed path, and
`G_n` edges between basin members are not restricted to that direction. A basin could
in principle consist of several "descent trees" joined only through states downhill of
each of them, which would be outside the basin.

**What a proof would need.** A canonical way to move between two basin members along
`G_n` without leaving the basin. A natural attempt — "coordinatewise 2-opt moves that
decrease the symmetric difference to the attractor" — is not obviously closed under the
basin operation: a tour `S` with `B(S) = a` and a neighbour `S'` of `S` need not have
`B(S') = a`. No proof is offered; the statement is recorded as a conjecture with an
exhaustive small-`n` certificate.

## Evidence

**Exhaustive certificate.** `basin_connectivity` (label propagation over the
same-basin edges of `G_n`) is run for every instance of E-MD-001: 60 instance cells at
`n <= 9` × 2 operators = 120 (plus `n = 10`), giving
`n_multi_component_basins = 0` and `basin_connected_frac = 1.0` in **all 240 rows** of
`data/descent_stats.csv`. The affected landscapes include the highly multi-basin ones
(`collinear`, `K = 2^(n-3)` up to 128 attractors; `clustered`, `K` up to 4), so the test
is not vacuous on K = 1 instances.

**Reproduction.**

```
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9,10
# then:  grep -c ',0$' data/descent_stats.csv  vs total rows
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py
```

Artifact: `data/descent_stats.csv`, columns `n_multi_component_basins`,
`basin_connected_frac`.

## Counterexamples

Counterexample search run and **failed**: all 240 instance cells at `n <= 10`, all
families, both operators. No disconnected basin found. The nearest miss: basins of size
1 exist (`n_size1_basins > 0` on clustered/collinear instances, e.g. 4 singleton basins
at `collinear_n9_s0`), but a singleton is trivially connected.

## Status

Conjecture, numerically supported and exact for `n <= 10`; 2026-12-02. Kept as a
conjecture (not upgraded) because no proof exists and the exhaustive range is small.

## Dependencies

D-MD-001, D-MD-002; evidence E-MD-001 (F6).

## Implications

* Justifies separating "intra-basin" (free) from "inter-basin" (barrier-limited) motion
  in the analysis of D-MD-005, which is what makes `beta(a,b)` the right object.
* If it holds for all `n`, then any perturbation that lands in a *new* basin has
  necessarily crossed a cost level above the old basin's floor, so basin identity is a
  meaningful state variable for adaptive perturbation design.

## Open Questions

* **Smallest decisive test:** find an instance at `n = 11` (exhaustive,
  `|X_11| = 1.8e6`) whose basin is disconnected; or prove the statement for general
  `n`.
* Does it survive with a candidate-list neighbourhood (e.g. the 8-nearest-neighbour 2-opt
  graph)? That is the version that matters for LKH-style search and is a *different*
  statement, because the move graph is no longer `G_n`.

## Review Notes

*(awaiting V review)*
