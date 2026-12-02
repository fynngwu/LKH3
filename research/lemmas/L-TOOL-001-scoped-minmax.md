# L-TOOL-001 — Exact, scoped tour-to-tour bottlenecks and flip feasibility

- **Type:** Lemma (instrument correctness)
- **Route:** TOOL
- **Owner:** toolsmith (Round 3 recovery)
- **Date:** 2026-12-02 (Asia/Shanghai)
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] elementary circuit-partition and bottleneck-graph arguments, adapted to this instrument; no novelty claim.
- **Review:** reviewed-by-AUD-V-004 (PASS mathematical scope and bounded checks)
- **Dependencies:** D-MA-001 (only corrected structural conventions as in AUD-V-001), L-MA-001 (total additivity, opposite sign here), D-MD-001 (2-opt graph), AUD-V-001 §A/E (ordered vs unordered, fixed-endpoint minimax).

## Statement

For completed undirected tours `T,R`, call `d(A,B)=|A\B|` the **edge exchange size**, not the shortest 2-opt path length. For fixed integer `K≥2`, use arcs between distinct Hamilton cycles with `2≤d(A,B)≤K`. Let `G_all` contain all tours, `G_union` the induced graph on tours contained in `T∪R` (common edges need not be retained), and `G_P` the induced graph on tours `T △ (⋃_{i∈I} C_i)` for subsets `I` of one selected partition `P=(C_i)` of `T△R` into cyclically alternating closed trail edge sets. `G_P` keeps common edges; toggles are reversible, not a monotone order. All three include both endpoints.

In a named graph `G`, set `B_G(T,R)=min_{T→R paths} max_{A on path} c(A)`, with `+∞` when no path exists. Excess is `B_G−max(c(T),c(R))` when finite. Then `B_all≤B_union≤B_P`. The minmax search in [refdiff.py](../../tsp/mathtools/refdiff.py) returns an exact height with a feasible cost profile or proves disconnection **in that graph** when its candidate enumeration is complete. A capped scope has no such verdict. `d` is not a transient flip size: an arc is an atomic change between two feasible tours.

The number of opposite-colour transition systems is `2^z`, where `z` is the count of degree-4 vertices in `T△R`. There are at most `2^z` distinct partitions into trail edge sets. A subset of trails flips `T` to a spanning simple 2-factor, not necessarily one tour. Its arithmetic gain is the sum of its trail gains with the convention `c(old)−c(new)`; nonpositive individual arithmetic gains cannot sum to a positive total.

## Assumptions

Complete simple undirected graph, `n≥3`, finite symmetric edge costs (the code uses a symmetric integer matrix and exact integer sums). No metric, coordinate, optimum, uniqueness, solver trajectory, dual potential or LP-normalisation assumption. Canonical tours start at 0 and quotient reversal. In cross-route terms this is D-MD-001 adjacency for `K=2`, with **fixed** endpoints and unnormalised cost excess above the **higher** endpoint, not kick distance or a trace of LKH. It makes no claim about candidate-restricted LKH moves.

## Motivation

A lower-cost parent edge overlay or alternating exchange can be descriptive without being feasible at each step. A decomposition bottleneck reported as global would mis-diagnose why a given tour is hard to leave. The arithmetic sign of a disconnected cover and the cost of a feasible arc/path are different objects.

## Derivation

1. At `v`, both colours of `T△R` have degree `2−m(v)`, where `m(v)` counts common incident edges. Pair each old edge end with a new one at that vertex; two choices iff the total degree is 4, one otherwise. The auxiliary graph whose vertices are difference edges and whose links are their pairings at their endpoints is 2-regular. Each auxiliary cycle traces a cyclically alternating trail in the original graph, using its edges once. The walk representation modulo rotation and reversal determines all its pairing links again. Forgetting walk order keeps only the edge pieces, so two systems may coalesce. Conversely any cyclically alternating edge-disjoint trail partition yields pairings at its successive incidences and is thus found by the mask loop. A closed alternating trail has even length, at least 4 in a simple graph, regardless of repeated vertices.
2. At every original vertex each trail removes as many old incident edges as it adds new ones: every occurrence of that vertex pairs opposite colours. The colour classes used in a subset are disjoint edge sets, so the resulting graph is simple of degree 2 everywhere and has `n` edges. It is a Hamilton cycle iff it is connected. Each removed/added edge contributes once to the gain, so the subset gains add, and the total over every trail is `c(T)−c(R)`. For minimal compound replacements, any feasible nonempty proper submask contains a minimal feasible proper submask (finite descent by removal). All such smaller masks have already been classified in cardinality order, with singletons tested separately; skipping supersets of an earlier minimal feasible mask is sound, even for a capped prefix.
3. The global graph enumeration is all permutations fixing 0 and keeping the orientation with smaller second than last label. In the overlay graph, both edges incident to any overlay-degree-2 vertex must belong to every supported tour; choose the remaining `n−f` edges from the other `|T∪R|−f` edges and keep exactly the Hamiltonian sets. The partition enumeration tries each subset of the selected disjoint nonempty pieces; distinct masks have distinct XOR edge sets. The three enumerations thus find exactly their stated vertices when allowed to finish. `G_P⊆G_union⊆G_all`, and each uses the same adjacency; every narrower walk is a wider walk of identical height. This proves the inequality including disconnection.
4. For a threshold `h` a walk of height ≤`h` exists iff the endpoints are connected in the subgraph on `c≤h`. The implementation uses min-label Dijkstra instead of repeated thresholds: initialise the start label to its cost, extend a settled label `d` to a neighbour `U` with `max(d,c(U))`, and update only on strict improvement. Each finite label is attained by a known predecessor walk. If the smallest popped current label exceeded the true height to that vertex, follow an optimal path to the first not-yet-settled vertex; the relaxation from its settled predecessor gives a current label no larger than that path's height, contradicting the minimum. The first popped target is therefore optimal; exhaustion without it proves disconnection. Exhaustiveness requires the candidate gate to pass, before any graph search; a feasible returned profile alone does not prove minimality. The proof is for this abstract search, not a formal verification of parser or code.

## Evidence

[X-TOOL-001](../counterexamples/X-TOOL-001-support-is-not-global.md) distinguishes all three scopes with an independent `n=5` threshold BFS. [Tests](../../tsp/mathtools/tests/test_refdiff.py) also pin two different edge-set partitions (four systems) at `n=6`, one singleton cover with two triangles, and the n=9 joint `+5` case. The [README](../../tsp/mathtools/README.md#refdiff--offline-comparison-of-completed-tours-ext1-09) gives candidate caps, reproduction, and exit semantics. Global enumeration cap `n=8` is a tool limit, not the validation size of the independent threshold BFS.

## Counterexamples

See [X-TOOL-001](../counterexamples/X-TOOL-001-support-is-not-global.md) for strict inequality and restricted disconnection. The n=5 six-edge difference gives two transition systems but one edge-set partition, because each alternating piece has ≥4 edges. The n=9 [composite fixture](../../tsp/mathtools/selftest.py) has favourable additive gains +2 and +3 but disconnected singleton covers; the combined change is a feasible 4-edge arc, not an executable 2-opt ordering.

## Status

Round 3 — `proved` for the stated finite graphs; [AUD-V-004](../audits/AUD-V-004-round-3-fusion-and-tool.md) separately passed the mathematical derivation and bounded implementation checks.

## Dependencies

[AUD-V-001](../audits/AUD-V-001-round-2-baseline.md#derivation) supplies the audited correction to the D-MA-001 ordered/unordered convention and D-MD-005 barrier baseline. [L-MA-001](./L-MA-001-alternating-cycle-gain-identity.md) uses new minus old, the negation of the tool's total gain; this record relies on the edge-partition proof of additivity, not on the baseline's individual signs or matching assertions. [D-MD-001](../definitions/D-MD-001-tour-state-space-and-2opt-move-graph.md) gives the undirected distance-2 state graph. No dual score or certificate is used.

## Implications

A finite restricted path upper-bounds the wider bottleneck, but restricted disconnection says nothing positive about a wider barrier; a capped result gives neither. These are retrospective instruments, not solver steering, candidate filters, or comparative evaluation.

## Open Questions

Ask V to reproduce all 12 canonical tours and both threshold crossings in [X-TOOL-001](../counterexamples/X-TOOL-001-support-is-not-global.md), then check the cap/status handling and selected-partition reversible adjacency. Next concrete test: independent threshold BFS across all distinct pairs on one tie-heavy `n=6` matrix, including reverse endpoints, to test invariance and scope inequalities beyond the chosen fixture.

## Review Notes

[AUD-V-004](../audits/AUD-V-004-round-3-fusion-and-tool.md) passes partition counts, the induced graphs, minmax correctness and bounded cap/threshold controls. It does not certify a universal parser or support coverage.
