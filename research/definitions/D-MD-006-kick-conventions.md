# D-MD-006 — Connected four-edge exchanges, alternating 8-cycles, and ILS double bridges

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md (Round 3)
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [LITERATURE: Lourenço, Martin & Stützle, *Iterated Local Search*, §3.2.1, Fig. 4, https://arxiv.org/abs/math/0102188] for the two-bridge construction; [REDISCOVERED] separation and counting for the exact conventions below, no novelty assertion.
- **Review:** unreviewed
- **Dependencies:** [D-MD-001](../definitions/D-MD-001-tour-state-space-and-2opt-move-graph.md); replaces [D-MD-003](../definitions/D-MD-003-double-bridge-kick-and-transition-graph.md)'s identification of the operators

## Statement

Take canonical **undirected** tours `t,u`. Write `D=E(t)\E(u)` (deleted), `A=E(u)\E(t)` (added), and let `J` have edge set `D∪A` and only its incident vertices. Define three distinct kick sets:

- `K_conn(t)`: `|D|=|A|=4` and `J` is **connected**. This is precisely Round 2's `is_double_bridge` test; degree-four vertices are allowed.
- `K_simple(t)`: `J` is a simple alternating 8-cycle under the old/new edge colouring. This is a subset of `K_conn(t)`, necessarily empty for `n<8`.
- `K_DB(t)`: cut four pairwise vertex-disjoint tour edges, take the resulting paths `A₀,B₀,C₀,D₀` in tour order, then reconnect as `A₀,D₀,C₀,B₀` keeping each path's direction. This is the two-bridge ILS move with an **explicit disjoint-cut restriction** (not a claim that every ILS program uses that sampling support). It is disjoint from `K_conn(t)`.

At fixed `n≥5`, all three counts are independent of `t`; let `b_j=C(n−5,j)` with out-of-range coefficients zero. Then `|K_conn|=(n/4)(10 b₁+32 b₂+20 b₃)`, `|K_simple|=(n/4)20 b₃`, `|K_DB|=(n/4)b₃`. The sampling measure used later is uniform over distinct **resulting tours** unless stated otherwise, not uniform over an arbitrary list of reconnection encodings.

## Assumptions

Simple labelled complete graph, no costs for these counts, and no oriented-tour duplication. For the comparison with ILS, all four paths have at least two vertices; software allowing singleton paths or nonuniform cut selection has separately specified support/weights.

## Motivation

Correct the meaning of the archived tables without rerunning them. A support-connected exchange graph is neither a claim of a simple alternating cycle nor a faithful sampler of classical double bridges.

## Derivation

At each vertex the deleted and added degrees are equal (both tours have degree 2). Thus on eight changed edges, connected with eight incident vertices implies degree exactly two everywhere and alternating colours. Fewer vertices can have degree four. For a disjoint-cut segment exchange let `s_P,e_P` be endpoints of path `P` in its original orientation. One bridge swaps the successors `s_B,s_D` of `e_A,e_C`; the other swaps `s_C,s_A` of `e_B,e_D`. Since the eight endpoints are distinct, the changed support consists of **two disjoint alternating squares**. Each individual swap, keeping the other old bridges, splits the cycle into two subtours; doing both is tour preserving. Thus these are not two independent legal 2-opt moves. Rotation or reversal of the original tour just rotates or reverses this construction.

Each target tour that changes exactly four edges has exactly one deleted cut `D`, not several nested four-subsets. Fix that cut. Its retained components are four paths including possible singleton vertices. Any tour retaining all path edges traverses each as one block (its internal vertices already have degree two). Enumerate the six orders with the first path anchored and the sixteen orientations; quotient by canonical undirected tour and require the removed set *equal* the cut. Compress each non-singleton path to two endpoints, keeping singleton paths; interior length is immaterial to equality of connector edges or changed-support degrees/connectivity, and tours lift uniquely. Thus only the cyclic binary pattern of non-singleton paths matters. Exhausting those 96 oriented encodings per mask gives the following finite counting step (enumeration is in the checker):

| Non-singleton paths | masks | exact four-edge targets per cut | connected | simple | segment exchange |
|---|---:|---:|---:|---:|---:|
| 1 | 4 | 0 | 0 | 0 | 0 |
| 2 adjacent | 4 | 1 | 1 | 0 | 0 |
| 2 opposite | 2 | 3 | 3 | 0 | 0 |
| 3 | 4 | 8 | 8 | 0 | 0 |
| 4 | 1 | 25 | 20 | 20 | 1 |

For a marked starting cut (choose one of `n` positions), its four subsequent retained-edge counts sum to `n−4`; for a fixed mask with `r` positive entries there are `C(n−5,r−1)` positive compositions. Dividing by four unmarks cuts: each deleted set was encountered four times. Sum the mask counts to obtain the formulas. Independence of source also follows immediately by relabelling any tour to another.

## Evidence

[Independent reconnection enumeration](../../tsp/routes/md_dyn/round3_checks.py) builds cut completions and compares full `K_conn` sets with the old sweep engine for identity tours `n=6…10` (`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 11 .venv/bin/python -B tsp/routes/md_dyn/round3_checks.py kicks --compare-engine`). Counts:

| n | exact four-edge | connected (archived) | simple | segment |
|---:|---:|---:|---:|---:|
| 6 | 15 | 15 | 0 | 0 |
| 7 | 91 | 91 | 0 | 0 |
| 8 | 302 | 292 | 40 | 2 |
| 9 | 747 | 702 | 180 | 9 |
| 10 | 1550 | 1425 | 500 | 25 |

## Counterexamples

At `t=012345`, `u=013542` is accepted by the archived code and has changed-support degrees `(2,2,2,2,4,4)`, so cannot be a simple 8-cycle. At `t=01234567`, `u=01325476` is a simple 8-cycle exchange but not the segment kick. Every disjoint-cut segment kick itself refutes the reverse identification with `K_conn`.

## Status

Proof-attempt / proof-sketch, 2026-12-02. Counting argument is complete conditional on the explicit finite mask enumeration (reproduced independently of exhaustive-tour scanning); V should check proofs and that table. Old CSVs are retained solely for `K_conn`.

## Dependencies

D-MD-001 fixes tour and edge conventions; [Round 3 literature note](../routes/MD/LITERATURE-ROUND3.md) documents the primary ILS source and distinction from sampled LONs. No verified Rivest attribution was needed for any argument.

## Implications

Relabel Round 2 as a connected-four-edge proposal graph; do not interpret it as LKH, classical ILS, or exact simple-cycle exchanges. Equal per-source counts justify uniform-source aggregation for that proposal but do not make its return probability a function of global basin volume.

## Open Questions

On frozen tiny instances, compute separate outgoing distributions for the three operators and check whether a scalar raw-gain control carries conditional information (not success or speed benchmarking). Use a disjoint-cut construction as the independent reference for `K_DB`.

## Review Notes

Awaiting V.
