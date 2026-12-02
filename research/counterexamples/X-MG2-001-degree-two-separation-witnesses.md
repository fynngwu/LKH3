# X-MG2-001 — Exact separation witnesses for degree-two models and audit fields

- **Type:** Counterexample
- **Route:** M-G
- **Owner:** math-open (Round 3, agent-12)
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] elementary finite examples and the classical Petersen graph obstruction. No novelty claim.
- **Review:** unreviewed (complete written value/counterexample proofs, pending V)
- **Dependencies:** model conventions of [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md); its conclusions are not needed for the elementary value proofs below.

## Statement

There are integer metrics with: (a) LP equality to TSP but nonbinary and even fractional optima; (b) an uncapped gap already on four vertices and a *tight* capped audit field with negative residuals; (c) a unique binary capped optimum but a subtour gap; (d) a strict fractional gap `C=S<I`; and (e) no tour at the SEC optimum even though the union of supports of **all** SEC optima is 3-edge-connected. The exact values, scored once per undirected edge, are:

| Fixture | `n` | Uncapped `U` | Capped `C` | Binary 2-factor `I` | SEC `S` | TSP `T` | # optimum 2-factors / # optimum tours |
|---|---:|---:|---:|---:|---:|---:|---:|
| `uniform4` | 4 | 4 | 4 | 4 | 4 | 4 | 3 / 3 |
| `matching4` | 4 | 4 | 6 | 6 | 6 | 6 | 2 / 2 |
| `bridged_triangles6` | 6 | 6 | 6 | 6 | 7 | 7 | 1 / 4 |
| `prism6` | 6 | 6 | 9 | 10 | 9 | 10 | 9 / 9 |
| `petersen10` | 10 | 10 | 10 | 10 | 10 | 11 | 6 / 120 |

The two six-point fixtures have opposite strict order between `I` and `S`.

## Assumptions

Complete simple symmetric graph on vertices labeled `0,…,n−1`; diagonal 0. All edge costs are 1 or 2 except in `prism6`, where costs 1 form a matching and the other costs are 2 or 3. These are metrics: for distinct endpoints and intermediate vertex, the sum of two edge costs is at least the largest cost (in `prism6` they cannot both be 1). No Euclidean realization is claimed. Ties are included.

## Motivation

Distinguish the different gaps using explicit witnesses rather than approximate solutions of an ambiguously specified LP. A bound equal to the tour value, a binary degree-two point, the support of an arbitrary optimum, and connectivity of the exact optimal face are inequivalent notions.

## Derivation

Write `ij` for the edge `{i,j}`. At each degree-two point `Σ_e x_e = n` because the degree sum counts each edge twice.

**`uniform4`.** All costs 1. Every feasible point at any level has cost 4. In the uncapped optimum, `x_01=x_23=2` with other entries zero is integral but not binary. In all three LPs, the midpoint of the distinct tours `(0,1,2,3)` and `(0,1,3,2)` is fractional and optimal. This refutes *every optimum is integral*, even for capped/SEC equality to TSP.

**`matching4`.** Only `01` and `23` cost 1; the other costs are 2. Doubling both cheap edges meets degree constraints at the universal lower bound 4. The capped cost is `8−x_01−x_23≥6`. Exactly two tours use both cheap edges and have cost 6; the other has cost 8. The field `y_v=1` gives `r=-1` on those two edges and `r=0` elsewhere; `B=8−2=6=T`, certifying *both* tours and requiring both negative edges. It is capped-dual optimal and not even feasible uncapped. Conversely the full field `y_v=1/2` is uncapped-dual optimal with `B=4` and certifies no tour. With the tight `y=1`, the erroneous rule ‘exclude all negative edges’ would retain only the cost-8 tour if used alone to filter by sign.

**`bridged_triangles6`.** Costs 1 on the two triangles `A={0,1,2}`, `B={3,4,5}` and the bridge `03`; all other costs are 2. The two triangles realize cost 6, the universal lower bound for `U,C,I`. An SEC point must send mass at least 2 across `δ(A)`, of which at most 1 can be cheap, so its cost is at least 7. Tour `(0,3,4,5,2,1)` attains 7. If a capped point has cost 6 it uses only cheap edges. With `t=x_03`, the degree equations at `0,1,2` imply `x_12=1+t/2`, so the cap forces `t=0`; both triangles then have edge values 1. Thus the capped face is one binary but disconnected point. The optimal dual `y=1/2` has residual 0 on all cheap edges, including the impossible bridge; it exposes 8 forbidden edges and no mandatory edges. The alternative `y_0=y_3=3/8`, all others `3/4`, has negative residual on the six triangle edges and positive residual on all other edges. The displayed point attains this bound, so this dual exposes all 6 mandatory and all 9 forbidden edges. In particular the allowed-graph connectivity diagnosis depends on whether implicit fixings were recovered, even though the weak dual already defines the same face together with feasibility.

**`prism6`.** Keep the same two triples. Let `M={03,14,25}` cost 1; within-triple edges cost 2; all remaining cross edges cost 3. Uncapped, doubling `M` gives cost 6. The capped cost is `12−x(M)+x(other cross)≥9`. Take 1 on `M`, `1/2` on each triangle edge and 0 elsewhere. It realizes cost 9 and satisfies all SEC: use the smaller side of each cut and the identity `x(δ(S))=2|S|−2x(E(S))`. For sizes 1,2 the degrees and cap suffice. A triple has internal mass at most `3/2`, whether all three vertices lie in one layer or the split is 2+1 (at most one matching and one half edge). A binary point cannot cost 9: it would have to use all three matching edges and no other cross edge, leaving a unit matching of each odd triangle, impossible. Integral costs then give `I≥10`; tour `(0,1,2,5,4,3)` costs 10. In fact the capped optimum is the displayed half-integral point (the three matching edges and six zeroes fix the remaining triangle equations).

**`petersen10`.** Put `a_i=i`, `b_i=5+i` for `i` modulo 5. Cost 1 on outer cycle `a_i a_{i+1}`, inner cycle `b_i b_{i+2}`, and the five matching spokes `a_i b_i`; cost 2 elsewhere. The two cycles realize the universal bound 10 for `U,C,I`. On cheap edges take `x_e=2/3` and elsewhere zero: the degree equations hold, and every cut has at least 3 cheap edges. To see the latter, the cheap graph is cubic and has girth 5: each layer is a 5-cycle, and a cycle with spokes uses a positive even number; a cycle of length ≤4 could only use two spokes with both an inner and an outer edge joining the same indices, incompatible with the differences `±1` and `±2` modulo 5. A smaller cut side of size ≤4 induces a forest with at most `|S|−1` edges; size 5 induces at most 5 edges because a cycle must span all five and any chord creates a shorter cycle. Thus `3|S|−2|E(S)|≥3` in every case. This gives `S=10` and the exact LP allowed graph on the 15 cheap edges (by positivity of the witness and cost ≥1 on every edge).

A Hamiltonian cycle on the cheap graph would use 2 or 4 spokes (zero does not connect the layers). With two, each layer would be a spanning path between the two spoke indices, so the endpoints would be adjacent in its layer cycle; impossible in both layers. With four, rotate indices to make 0 the unused spoke. In each layer, both same-layer edges at index 0 are forced and the other two vertices not yet meeting their required same-layer degree must be joined to each other. In the outer layer these three edges are `a_0a_1`, `a_0a_4`, `a_2a_3`; in the inner layer they are `b_0b_2`, `b_0b_3`, `b_1b_4`. With spokes 1 and 4 this forms the proper cycle `a_0,a_1,b_1,b_4,a_4,a_0`, a contradiction. So `T≥11`; the tour `(0,1,2,3,4,9,6,8,5,7)` costs 11 (its closing edge `07` is the sole expensive edge).

## Evidence

[Checker](../../tsp/routes/mg_open/round3_exact_faces.py) and [compact output](../../tsp/routes/mg_open/data/round3-exact-faces.json). All five fixtures are deterministic, no seeds. Exact `Fraction` primal/dual verification checks degrees/bounds/cuts and matching objectives; a separate binary enumeration computes all 2-factor and tour costs on each fixture, checking dual classifications against those costs. Per `n=4,6,10` fixture it exhausts 3, 70, 286,884 binary 2-factors (3, 60, 181,440 tours respectively); counts for varying cost fixtures are not combined. No reference data, timing, or evaluated solvers. Reproduce from the repository root:

```sh
set -o pipefail
taskset -c 13 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 tsp/routes/mg_open/round3_exact_faces.py | diff -u tsp/routes/mg_open/data/round3-exact-faces.json -
```

## Counterexamples

The fixtures jointly refute the erroneous claims in [T-MG2-001](../theorems/T-MG2-001-segment-lp-first-order-optimality.md), the three-way equivalence in [C-MG2-001b](../conjectures/C-MG2-001b-once-tight-full-audit-field.md), and the binary implication in [C-MG2-002](../conjectures/C-MG2-002-integral-lp-is-a-tour.md). A purported example of a nonoptimal tour achieving a bound *equal to the optimal value* is logically impossible, not supplied by these witnesses.

## Status

2026-12-02: proof-attempt / proof-sketch pending V. Counterexamples have complete value arguments and exact finite checks; no open step in those arguments known.

## Dependencies

The named LP/2-factor conventions come from T-MG2-002. The per-vertex sum, cut checks, and values above are elementary; verification does not use the old uncapped instrument or reported optima.

## Implications

The capped and SEC fixings are not generally TSP fixings absent a matching tour. A connected, even 3-edge-connected, exact allowed graph can leave the gap open. Zero residual alone does not guarantee that an edge is usable even by a fractional optimum.

## Open Questions

V can independently regenerate the costs and reproduce the cut and tour counts. For a connectivity-focused follow-up, find the smallest `n` with an SEC optimum supported on a connected graph but no tour at its cost, or prove a smaller-size obstruction is impossible.

## Review Notes

Unreviewed. Check the Petersen four-spoke argument, prism cut bounds, and all inequalities' directions.
