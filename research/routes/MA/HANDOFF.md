# HANDOFF — MA (Graph theory and combinatorics of TSP tours)

- **Status:** Round 3 block complete. [AUD-V-002](../../audits/AUD-V-002-round-3-exchange-and-forcing.md) passed the scoped T-MA-001 and L-MA-003/004/005 proofs and finite checks.
- **Generation:** fresh MA lab / `agent-1` → successor; base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`
- **Last updated:** 2026-12-02, Asia/Shanghai
- **Context trigger:** bounded Round 3 handoff, not a continuation of the prior assertions.

## Current mathematical problem

For a fixed base tour `T`, determine whether all local gain inequalities of a named cost-blind family force a target `S` to be no cheaper. Keep the agreement edges, forbid extras, and solve the fractional exact cover on the coloured difference. The next unchecked at-most radius suggested by the finite block is `N_{≤n−2}` on `K_8`.

## Established definitions and results

- [D-MA-001](../../definitions/D-MA-001-alternating-cycle-decomposition.md): degree `4−2m(v)`, colour balance; transition systems and cyclic orders modulo rotation/reversal are in bijection (`2^z`), but **support partitions** can be fewer. X-MA-001 has 2 cyclic orders, 1 support partition; a K7 `z=1` pair has 2 support partitions.
- [D-MA-002](../../definitions/D-MA-002-cycle-exchange-neighborhood.md): distinguish at-most `k`, exactly `k`, simple-cycle, cyclic one-trail, and the raw ordered delete/add convention vs actual sequential search. [L-MA-001](../../lemmas/L-MA-001-alternating-cycle-gain-identity.md): an improving target has at least one negative piece in *every* partition, not necessarily a legal move.
- [T-MA-001](../../theorems/T-MA-001-neighbour-cone-overlay.md): with `a_U=v_U−v_T`, universal forcing is `a_S=Σλ_U a_U`, `λ≥0`. No positive-weight move changes agreement or uses extras. On support it is an exact fractional cover; clearing denominators is a multiset overlay, not necessarily a partition. Off-diagonal shifting gives a strict metric separator for every missing direction (not the same normalized gap).
- [L-MA-003](../../lemmas/L-MA-003-exact-thresholds-delta-star.md): at-most-3 exact on K5 via weighted 2-opt cover of the unique far complement (not vacuous). K6 counts `9,20,15,12,3` at distances 2–6. All 30 at-most-3 far targets checked; 18 have integral overlays, 12 distance-4 targets have an uncovered blue edge and explicit strict metric separators. All 15 at-most-4 far targets forced. K7 at-most-4 fails, at-most-5 forces all 93 far targets by checked integral covers. At-most-2/3/4 first fail at `5/6/7` and persist; strict simple cycles first fail at 5. Verified normalized distance results and formal witness booleans are in the same table in L-MA-003.
- [L-MA-004](../../lemmas/L-MA-004-padding-locality.md): old all-spokes-big padding fails (250 vs 240, both old projections the same tour); force chosen shared-edge subdivision, or use a metric leaf with distance contraction and ≥`2ε` cost drop (at-most only).
- [L-MA-005](../../lemmas/L-MA-005-cyclic-trail-threshold.md): pairing switches merge intersecting trails, so unbounded one-trail iff active support connected. All tours visible on K≤7. First failure K8 via two separated 4-circuits, both gains `−2`, each subtours on its own, together unique optimum `104` vs base `108`; all other tours `≥109`. Shared-edge padding yields failure for all `n≥8`. Positive cumulative savings of a raw improving trail can be obtained by cyclic rotation, but no implemented-search reachability is inferred.
- [X-MA-001](../../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md) retains `60→50` metric and now has exact non-Euclidean certificate. [X-MA-002](../../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) distinguishes fractional-only forcing at K5, exactly-3 locality (`7→5` by a 2-opt move), and a single compatible move without a cover at K6 (`38→37`, missing `02`). The lab submitted new/rewritten proofs as `proof-attempt / proof-sketch`: the arguments are complete as written, with the separate V scope noted below.

## Unproven conjectures

[O-MA-001](../../open-problems/O-MA-001-minimal-counterexample-thresholds.md) is scoped open, including all-`n` at-most-`n−2`, Euclidean realizations and cover characterizations beyond small cases. Do not cite historical DR/C as proof of an eight-vertex threshold for *simple cycles*.

## Exact position of current proof/derivation

At-most threshold and padding claims have written proofs/checked cases. In LP notation `d=v_T−v_S`, constraints `G=[−A; triangles]`, certificates satisfy `d−Gᵀy≤β1`, `y≥0`. Both `Σc≤1` and `Σc=1` give the same optimum for homogeneous constraints with a zero-gain constant vector; empty far sets do not have a maximum. The K6 at-most-2 closed-triangle bound does not attain on positive metrics: each maximizing far target has a certified forced-zero edge. K7 results are bounded finite checks, not a larger theorem. No exact normalized extrema published here for the exact-radius or simple-cycle-only families.

## Known counterexamples and failed methods

Old contrary signs, “K5 at-most-3 is all tours”, “25 K6 at-most-4 far”, “support partitions are ordered trails”, and “all big spokes preserve locality” were not trusted. The corrections quote these claims in the KB. `lpthresh` now forwards to the bounded exact CLI; its original JSON is an archival float record, not proof. The old `repro_ext1` output counted false length-5 walks; the independent stdlib DFS now enforces closure and last/first alternation. The old predecessor `STATE` is historical.

## Main mathematical obstacle

Coincidence of exchange supports is only a necessary filter. A target can lack a disjoint partition but have a fractional cover; absence of an uncovered coordinate is not itself evidence that the fractional system is feasible. General bounds need control over compatible Hamiltonicity and simultaneous cover constraints.

## Next concrete mathematical questions

1. [AUD-V-002](../../audits/AUD-V-002-round-3-exchange-and-forcing.md) already records proof passes for T-MA-001 and L-MA-004/005 on its snapshot. L-MA-003's finite-case audit remains partial there; independently enumerate all K6 far targets and check the K6/K7 exact upper bounds before promoting the repaired threshold record.
2. Test `K_8` at-most-6 by supported fractional covers with rational dual/primal checks; do not infer failure from a failed integer search. Classify disconnected two-component K8 differences by Hamiltonicity of their switches.
3. Coordinate with M-E on the exact positive-cost dual scope (same undirected vectors, no assumption of a rooted 1-tree dual here); M-B for true Euclidean realizability; M-D for the difference between static locality and executable transition paths. No cross-route performance claim.

## Must-read files and knowledge IDs

[L-MA-003](../../lemmas/L-MA-003-exact-thresholds-delta-star.md), [T-MA-001](../../theorems/T-MA-001-neighbour-cone-overlay.md), [L-MA-004](../../lemmas/L-MA-004-padding-locality.md), [L-MA-005](../../lemmas/L-MA-005-cyclic-trail-threshold.md), [X-MA-002](../../counterexamples/X-MA-002-neighbour-cone-distinguishers.md), and the latest entry in [MA notebook](../../notes/ma-graph.md).

## Running experiments and how to resume

None. From the workspace:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --all
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altcycle.py --selftest
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altstruct.py --selftest
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/repro_ext1.py --repro
```

[Exact code](../../../tsp/routes/ma_graph/exactlp.py), [compact output](../../../tsp/routes/ma_graph/exactlp.json), [independent K5 output](../../../tsp/routes/ma_graph/repro_ext1.json). Add `--certificates` to `exactlp` for sparse per-target rational primal/dual checks on stdout; `--write` regenerates the respective compact artifact. No seed, raw tours, reference tours or benchmark.

## Resource / coordination notes

One assigned CPU (8); max LP grid `n=7`; only exhaustive `n=8` work was checking one written witness by enumerating 2,520 tours. Shared worktree; MA-only edits, no staging or commits. The registry/indices and any audit records are Lead/V responsibilities.

## Recommendation to successor

Send the threshold table, T-MA-001 and L-MA-005 first to V; then extend the agreement-preserving exact-cover test, not the obsolete all-spokes or one-target arguments.
