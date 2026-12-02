# D-MA-002 — Distance, simple-cycle and cyclic-trail neighbourhoods

- **ID:** D-MA-002 (retained)
- **Type:** Definition
- **Route:** M-A
- **Owner:** MA Round 3; originally math-graph
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] (explicit conventions for classical moves; no priority claim)
- **Review:** unreviewed
- **Dependencies:** [D-MA-001](D-MA-001-alternating-cycle-decomposition.md), [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md) for connectivity and sequential order

## Statement

At a base tour `T`, for any other Hamiltonian cycle `U`, let `D_U=T△U`, `j(U)=|T\U|=|D_U|/2`. The older symbol `N_k` denotes *at most* `k`; here use explicit notation:

| Family | Membership of `U≠T` |
|---|---|
| `N_{≤k}` | `j(U)≤k` (can contain smaller and disconnected-support changes) |
| `N_{=k}` | `j(U)=k`, without any restriction on `D_U` |
| `N^{simp}_{=k}` | `j(U)=k` and `D_U` is one simple alternating cycle (no repeated vertex) |
| `N_cyc` | `D_U` is one simple alternating cycle of any length |
| `N_trail` | `D_U` admits one cyclic alternating closed trail with distinct edges, visits to vertices may repeat |
| `N_trail,≤k` | intersection of `N_trail` with `N_{≤k}` |

A raw single **sequential order** is an ordered alternation of deleted and added edges, closing back to its start cyclically and using each changed edge once, with a tour after the full exchange. With vertices allowed to repeat its possible supports give `N_trail` at the corresponding size; with distinct vertices except closure they give `N^{simp}_{=k}`. Extra search predicates (fixed start, candidate edges, intermediate feasibility, or gain criteria) must be stated separately. A *sequence of separate executable tour moves* is not this single ordering.

`X`-local means `c(U)≥c(T)` for every `U∈X(T)`; ties are allowed. Use “strict simple-cycle” or “one-trail” in place of ambiguous “CE”.

## Assumptions

Hamiltonian cycles on simple undirected complete graphs, `n≥3`; costs symmetric real, no geometric assumptions. For this use in a cone theorem, a neighbourhood is chosen without regard to the tested costs.

## Motivation

Only the at-most radius is inherently nested in `k`; exact-radius membership and search reachability are different. Exchange support connectivity is not Hamiltonicity of a putative flip.

## Derivation

A nonempty balanced difference is a union of cyclic alternating closed trails of length at least 4. Hence distance 1 is impossible and distance 2 is exactly a simple alternating 4-cycle: a closed trail of length 4 in a simple graph cannot revisit a vertex other than closure, since each repeated-vertex split would require a segment of length less than 3. Thus `N_{≤2}=N_{=2}=N^{simp}_{=2}`. At most three deletions force a single trail by total length; `N_{≤3}⊆N_trail`, but *not* `N_{≤3}⊆N_cyc`. Example `T=01234,U=01342` is a 6-edge trail revisiting vertex 2 (X-MA-001); it is in `N_{=3}` but not `N^{simp}_{=3}`. A simple cycle is a trail, so always `N^{simp}_{=k}⊆N_{=k}⊆N_{≤k}` and `N_cyc⊆N_trail`. At `n≤7`, the unbounded `N_trail` contains all other tours (L-MA-005), so in particular it equals `N_{≤n}` there. At `n=8` the coupled example in L-MA-005 is in `N_{=4}` but not `N_trail`. Only non-isolated support connectivity matters for one-trail existence.

The tour graph under legal 2-opt is connected: adjacent non-root vertices in a cyclic permutation can be swapped by reversing their length-two segment via its flanking edges; such transpositions sort any oriented listing with fixed first vertex for `n≥4`. Thus the `N_cyc` graph is also connected; this does not imply exactness of its local optima.

## Evidence

The complete `n=4..7` distance and simple-cycle histograms and the `n=8` witness check are in [exactlp output](../../tsp/routes/ma_graph/exactlp.json), with rerun command in [L-MA-003](../lemmas/L-MA-003-exact-thresholds-delta-star.md). [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) gives an exactly-3-local but not at-most-3-local metric at `n=5`, and a size-four repeated-vertex trail at `n=6`.

## Counterexamples

[X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md), X-MA-002, and the double-subtour exchange in L-MA-005 distinguish the families. Membership of `T△D` as a *tour* must be checked independently of whether `D` is one trail or simple.

## Status

`proof-attempt` (2026-12-02): definitions and elementary relations written explicitly, awaiting V.

## Dependencies

D-MA-001 (balance, lengths), [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md) (cost-blind locality), L-MA-005 (cyclic closure and unrestricted interpretation).

## Implications

Do not imply that a proof for at-most-4 covers exactly-4 or any smaller family. Nor infer an implemented LKH test from abstract ordered alternating moves; see the limits in L-MA-005.

## Correction history

> N_2(T) (2-opt neighbours) = {T△C : C connected-type, |C| = 4} ⊆
> N_3(T) (3-opt neighbours) = {T△C : C connected-type, |C| in {4,6}} ⊆ N_cyc(T).

> **`N_3(T) ⊄ N_cyc(T)`**, and `N^3_strict(T) ⊄ N_cyc(T)`

> it is not
> `N_k(T)` for any `k` (take `T'` with `z(T,T') > 0` and large `k`).

The first inclusion into `N_cyc` and the second non-inclusion for its own simple-cycle subfamily were both false. Degree-4 vertices are lawful under the repeated-vertex convention. The blanket non-equality is false already on K5–K7. See [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) and [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md) for the replacement distinctions.

## Open Questions

Count `N_cyc` and `N_trail` for general `n` or supply a useful comparison of their generated cones on `K_8` and beyond.

## Review Notes

V: verify that any proposed usage of “sequential”, “CE” or “k-opt” states which predicates are applied.
