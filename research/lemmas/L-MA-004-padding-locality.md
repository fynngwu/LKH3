# L-MA-004 — Padding by forced common subdivision or by a metric leaf

- **ID:** L-MA-004
- **Type:** Lemma
- **Route:** M-A
- **Owner:** MA Round 3
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (elementary constructions; no priority claim)
- **Review:** reviewed-by-AUD-V-002 (PASS)
- **Dependencies:** [D-MA-002](../definitions/D-MA-002-cycle-exchange-neighborhood.md), uniform metric shift in [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md)

## Statement

Let `T` be local and `S` cheaper on `K_n`, `n ≥ 4`.

1. If `ab ∈ T ∩ S`, a forced subdivision of `ab` at a new vertex `x` preserves the witness, including the gain, for each of at-most `k`, exactly `k`, simple alternating cycle (bounded or not) and one cyclic alternating closed trail (bounded or not). The costs can be made a strict metric by a common off-diagonal shift on `K_{n+1}`; this preserves every new tour-cost difference but not the old edge costs or the unit-sum normalization. Repeat using a subdivided common edge.
2. If the old costs are a positive metric and locality is **at most** `k`, no common edge is needed. The metric leaf `x` at any old vertex `a`, with `c⁺(x,v)=ε+c(a,v)` for `ε>0` (including `c(a,a)=0`), preserves all old distances, locality, and the strictly cheaper target when each is lifted by inserting `x` into an incident edge at `a`. It also works for arbitrary `k` simultaneously for which `T` was local.

## Assumptions

Simple undirected Hamiltonian cycles; costs symmetric, real in part 1. Local means no strict improvement. Part 2 uses old triangle inequalities and a positive `ε`. No claim for Euclidean metrics, operational sequential search, or preservation of an LP optimal ratio.

## Motivation

Uniformly expensive new spokes do not enforce which two spokes a tour uses. For a locality threshold to persist, the comparison after contraction needs both a neighbourhood argument and the correct cost offset.

## Derivation

**Forced common edge.** Keep old costs. Let `L=max_e|c_e|` and give `ax,xb` cost 0 and all other spokes cost `B>(2n−1)L` (e.g. `(2n+1)L+1`). A tour missing either cheap spoke must use a `B` spoke, since it has two distinct incident edges at `x`. Its cost is at least `B−nL`, strictly above `c⁺(T⁺) ≤ (n−1)L`. If both cheap spokes occur, `ab` cannot also occur (an isolated triangle). Contract the path to `ab` to obtain a Hamiltonian cycle `U` on the old vertices; insertion is the inverse. For such a tour `c⁺(U⁺)=c(U)−c(ab)` and `T⁺△U⁺=T△U` as coloured edge sets on old vertices. Thus each of the named families has exactly the old membership test on these possibly improving tours, and none improves `T⁺` by locality. Lifting `S` uses the same insertion and same offset. Metricize if needed as in T-MA-001 and apply again to a common edge of the lifted pair.

**Metric leaf.** The old triangle inequalities verify the new ones: `c⁺(x,u)≤c⁺(x,v)+c(u,v)` by the old `a,u,v` inequality (valid also if `u` or `v` equals `a`), and `c(u,v)≤c⁺(x,u)+c⁺(x,v)` by the old triangle through `a`. Let `ab` be the edge split in `T` and delete `x` from any `U⁺`, closing its neighbours `p,q` into an old tour `U`. The proper cycle `xpqx` cannot occur inside `U⁺`; `pq` is a new edge of `U` relative to the deletion. The **distance** inequality is `k(T,U)≤k(T⁺,U⁺)`: let `d0` count old edges of `T\{ab}` missing from `U⁺`. If both split spokes occur in `U⁺`, `ab` is restored and both distances equal `d0`. Otherwise the old distance is at most `d0+1` (deletion and closing may restore another old edge) and the new distance is at least `d0+1`. The **cost** inequality is

    c⁺(U⁺)−c(U) = 2ε + c(a,p)+c(a,q)−c(p,q) ≥ 2ε.

The base lift and the target lift each have a neighbour `a` of `x`, giving equality. Thus a new at-most-`k` neighbour collapses to the base or an old at-most-`k` neighbour; it cannot improve by the cost inequality. The target remains strictly cheaper. The distance inequality alone does not preserve *equality* of the exchange size or prevent merging two old active vertices under a support contraction; it is not a proof for exact-distance or simple-cycle locality.

## Evidence

[Exact instrument](../../tsp/routes/ma_graph/exactlp.py), `padding_examples`, checks the fixed-edge construction at `n=6` and the leaf inequality on all 360 tours of `K_7`; [summary](../../tsp/routes/ma_graph/exactlp.json). Rerun `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --all`.

## Counterexamples

**The old all-spokes-big construction fails even on a common edge.** Take [X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md), insert `5` on common `01`, and set every new spoke to 100. The lifted base `(0,5,1,2,3,4)` costs `60−10+200=250`. The 2-opt/simple-cycle neighbour `(0,1,2,3,4,5)` costs `60−20+200=240`; both collapse to the *same* original `T`. In general this construction gives `c⁺(U⁺)=c(U)−c(pq)+2B`, not a shared offset for all neighbours, no matter how large `B` is.

## Status

`proved` (2026-12-02): [AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently accepted both replacement proofs. The prior L-MA-003 §5 padding remains invalid.

## Dependencies

Tour contraction/subdivision, metric triangles, difference-only membership in D-MA-002, and off-diagonal shift from T-MA-001.

## Implications

The base witnesses with shared edges imply persistent at-most-2/3/4, simple-cycle and one-trail failure above their respective thresholds. Leaf cloning additionally preserves old metric distances for the at-most families.

## Open Questions

Find a metric-preserving extension of simple-cycle/trail locality under a useful assumption weaker than forced common-edge support; in particular check whether splitting clones can expose a formerly repeated-vertex trail as a simple cycle.

## Review Notes

[AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently passes cost offsets, all lifted-neighbour cases, and the restriction of the metric leaf to the at-most family.
