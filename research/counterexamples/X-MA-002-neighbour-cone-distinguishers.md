# X-MA-002 — Fractional-only forcing on K5 and an uncovered direction on K6

- **ID:** X-MA-002
- **Type:** Counterexample
- **Route:** M-A
- **Owner:** MA Round 3
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] (K5 cyclic symmetry; K6 explicit finite route computation followed by a hand certificate; no literature priority claim)
- **Review:** unreviewed
- **Dependencies:** [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md), [L-MA-003](../lemmas/L-MA-003-exact-thresholds-delta-star.md), neighbourhood notation [D-MA-002](../definitions/D-MA-002-cycle-exchange-neighborhood.md)

## Statement

1. On `K_5`, for `T=01234` and `S=02413` (the complementary 5-cycle), the direction `v_S−v_T` is forced by at-most-2 neighbours but has **no disjoint partition** into those legal 2-opt supports. A two-layer multiset overlay suffices.
2. On `K_6`, for `T=012345` and `S=013542`, there is a compatible legal 2-opt neighbour, but the direction is **not** forced by the at-most-3 cone. A strict metric makes `T` at-most-3-local and `S` its unique cheaper optimum. The difference is connected and not a simple cycle.
3. Exactly-3 locality differs from at-most-3 even on `K_5`: there is a positive metric with `T` exactly-3-local and a cheaper distance-2 neighbour, although at-most-3 is exact on `K_5`.

## Assumptions

Undirected simple symmetric TSP. Tours are cyclic vertex strings, closed back to their first vertex. Ties count as local. All claims are exact; costs in example 3 satisfy weak, not necessarily strict, triangles.

## Motivation

A possible exchange budget, one compatible intermediate, and a full fractional cover are distinct properties. These examples separate them without relying on cost sampling or a reference optimum.

## Derivation

**1. Fractional but not integral.** The five legal 2-opt tours are `01243, 01324, 01432, 02134, 03214`. In indices modulo 5 a 2-opt deletes `i(i+1), (i+2)(i+3)` and adds `i(i+2), (i+1)(i+3)`. As `i` runs through the five vertices, every red edge and every blue edge of `D=E(K_5)` occurs twice; weight each tour by `1/2`. Equivalently their sum of incidence vectors is `3v_T+2v_S`. Every legal 2-opt changes two red edges, so no disjoint partition covers five red edges. Any nonnegative integer overlay must have an even number of layers since `2 Σ p_U=5q`; `q=2` is minimal. This does not say `N_{≤2}` is exact on K5; it forces this particular target, not the five distance-3 targets.

**2. A compatible move without a cover.** Here `F={01,45}`, `R={05,12,23,34}`, `B={02,13,24,35}`. Write the two edge sets

    P={05,35,23,02},   Q={12,24,34,13}.

`T△P` consists of triangles `012` and `345`; `T△Q=013245` is a 2-opt tour. To check all compatible tours, fix `01,45`. The end vertices `0,5` force either `05` alone or both `02,35`. In the first case, `2,3` need four further incidences altogether. Only two can come from `1,4` (those vertices need one each), so `23` must occur. In the second case, `1,2,3,4` each need one more edge; `23` would leave `1,4` unmatched as `14` is not allowed. In either case the remaining two edges therefore form one of the two matchings `12,34` or `13,24` between `{1,4}` and `{2,3}`. These four choices give exactly `T`, `T△Q`, `T△P` and `S`. Only the first, second and fourth are tours. Thus `02` is uncovered by any compatible at-most-3 neighbour, though `013245` is compatible. This alone proves no compatible at-most-3 tour can use `02`.

Set `c_F=5`, `c_{02}=6`, `c_O=9` for extra edges, and all other costs to 7. Strict triangles hold since `2·5>9`. `T` and `013245` cost 38, `S` costs 37, and any incompatible tour costs at least 39 (a 2-unit penalty and at most a 1-unit discount). The above degree check proves the only compatible tour using the discount is `S`. Therefore the locality, uniqueness and missing direction are all exact. The gains of the pieces `P,Q` are `−1,0` (not two simultaneously negative legal moves). `D` also has one possible full cyclic trail `0-2-1-3-2-4-3-5-0`; it revisits vertices 2 and 3 and is length 8, so this move is visible to unrestricted one-trail but not to simple-cycle or bounded-at-3 trail.

**3. Exactly three versus at most three.** Give the lexicographic upper triangle `(01,02,03,04,12,13,14,23,24,34)` weights `(1,2,1,2,1,2,2,2,1,1)`. The five distance-3 tours `01342,01423,02143,02314,03124` cost `7,7,7,10,7` respectively; direct substitution gives `c(T)=7` and `c(01243)=5`. Costs are all 1 or 2, hence metric. The two local families must not be substituted for each other.

## Evidence

[Exact instrument](../../tsp/routes/ma_graph/exactlp.py) verifies overlay multiplicities, absence of an integral partition, and all tour costs on 12 and 60 undirected tours respectively. [Compact results](../../tsp/routes/ma_graph/exactlp.json). Rerun `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --all`. The complete list of compatible at-most-3 pieces for every K6 far tour is cross-checked by the structural pass.

## Counterexamples

These are the counterexamples: absence of an integral cover does not prove nonmembership; presence of a compatible generator does not prove membership; exactly-k and at-most-k locality are not interchangeable. The checked K6 obstruction is not a trap for unbounded single trails.

## Status

`proof-attempt` (2026-12-02): explicit finite certificates and exact enumeration, awaiting V.

## Dependencies

T-MA-001 gives the cone interpretation; L-MA-003 gives exhaustive small-n exactness and other K6 wiring types. [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md) provides two genuinely hidden negative pieces for the different unrestricted one-trail test, at `n=8`.

## Implications

A cone comparison can separate move sets even when a target is not immediately reachable and safe extrapolation from one wiring is impossible. A subtour-improving piece is not itself a legal neighbourhood move.

## Open Questions

For a target with *no uncovered coordinate* yet no fractional cover, find a smallest exact example and an explicit nontrivial rational separating weight vector. The uncovered-coordinate witness here does not answer that stronger question.

## Review Notes

V: check K5 cover multiplicities, K6 degree cases and K5 exactly-3 cost table directly.
