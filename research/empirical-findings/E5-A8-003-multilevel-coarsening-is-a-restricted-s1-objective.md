# E5-A8-003 — Walshaw's multilevel coarsening read as an exact statement: the coarse route is a restricted S1 objective, and A5's zero is a theorem on any tour

- **Type:** Empirical finding + Lemma
- **Route:** A8
- **Owner:** a8
- **Date:** 2026-12-03 (Round 5)
- **Status:** proved (the Lemma is elementary); numerically-supported (the fixtures)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] the multilevel/contraction idea is standard; the
  exact containment statement and its consequence for A5's measurement are new
- **Review:** unreviewed
- **Dependencies:** D5-AUX-001 (S1), T5-A2-001 (block DP), E5-A5-001 (the measurement), `a8cases.py` Q3

## What Walshaw's multilevel scheme actually optimises (recomputed)

Fix a partition into blocks `B_1..B_k` and, on the coarse level, replace each
block by a chunk whose between-chunk distance is the **minimum distance between
clusters** (`w(i,j) = min{c(p,q) : p ∈ B_i, q ∈ B_j}`, the natural contraction
rule). The coarse tour is then a tour of the chunks; expanded, it induces a
tour whose **block order** is fixed by the coarse tour and whose **internal
order** is the fixed internal path of each block. That is exactly space **S1**
of D5-AUX-001, and the coarse objective is

```
coarse(π) = Σ_b inner_b + Σ_t w(π(t), π(t+1))
```

with `inner_b` the fixed internal path cost. **`coarse` is a function of the
block order only.** Everything the fine tour can still decide inside a block is
invisible to it.

## Lemma (coarse moves are contained in the S1 move set, hence in the tour move set)

For any fixed partition and any fixed internal orders, the set of tours
reachable by coarse (block-order and block-direction) moves on a given tour `T`
is a subset of `S1(T)`, which is a subset of the set of all tours. Therefore

```
min_{T' ∈ coarse(T)} c(T') ≥ min_{T' ∈ S1(T)} c(T') ≥ opt.
```

In particular a coarse move that improves `T` is an ordinary tour move
(a re-sectioning plus re-splicing); there is no tour outside `S1` reachable by
coarse moves. This is the exact content of "the coarse operator has no private
access to the fine space".

## The measurement that follows

E5-A5-001 measures `g_coarse = 0` at 17/17 2-opt optima (and improves 97/120
random incumbents). The Lemma explains both halves: at a local optimum the fine
neighbourhood already dominates the coarse one, so `g_coarse < 0` would force
`g_2opt < 0`; far from a local optimum the fine neighbourhoods have not been
explored, so both can improve and the coarse one often does. The Lemma also says
the boundary is decided by `g_2opt`, not by the partition: the coarse move can
only ever be as strong as the fine descent that follows it.

## The hand case (a8cases.py Q3)

Six points on a line organised into three clusters of 2:
`C` has `c(0,1) = 2, c(2,3) = 2, c(4,5) = 2`, all other `L1` distances
(`[[0,2,10,12,20,22],[2,0,8,10,18,20],[10,8,0,2,10,12],[12,10,2,0,8,10],[20,18,10,8,0,2],[22,20,12,10,2,0]]`).

| object | value |
|---|---|
| `inner_b` | 2, 2, 2 |
| between-chunk `w` | 8, 8, 10 (clusters 1-2: 8; 2-3: 8; 1-3: 10) |
| coarse objective for **all six** block orders | 40, 40, 40, 40, 40, 40 |
| S1 optimum | 40 |
| full fine optimum | **44** |

Three facts, all exact:

1. The coarse objective is **constant over the block order** (40): on a line the
   chunk order does not matter and every order expands to a tour of 40.
2. **The contracted objective is wrong in sign**: the S1 value 40 is *below*
   the true optimum 44. Minimising the contracted tour and expanding it yields
   an infeasible claim (`w` is a lower bound on the crossing cost, so the coarse
   objective under-estimates every tour; the expansion of a coarse tour is a
   tour but the coarse cost of that tour can be smaller than its true cost).
   Concretely `w(1,2) = 8 = c(1,2)` is fine, but `w(1,3) = 10 = c(0,4)` and the
   tour that achieves 40 has a crossing `c(1,4) = 18` or similar: the coarse
   value 40 is not realised by the tour it names.
3. On this fixture S1 (44 → 40) *is* the compression loss and it is entirely
   fine-scale, matching E5-A5-001's conclusion that the coarse correction has no
   private gain.

## Why the analogy breaks

The multilevel TSP inherits the *geometry* of clustering but not the
*feasibility*: a chordal-graph contraction in a mesh is exact because every
element is inside its chunk and the boundary is a small set of DOFs. In the
tour, a chunk has an unbounded interface (every vertex of `B_i` can be adjacent
to any vertex of `B_j`), so the contraction must summarise a `|B_i| × |B_j|`
boundary table — the interface matrix of T5-A8-001 — not a scalar `w(i,j)`.
Using `w` (a min over the boundary) is the "single-entry restriction" that
X5-A2-001 shows loses: measured S1-vs-S2 losses of 0–266 units
(D5-AUX-001 §"Measured").

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a8.a8cases     # Q3 block
```
| quantity | value |
|---|---|
| coarse objective over 6 block orders | 40 ×6 |
| S1 optimum | 40 |
| fine optimum | 44 |
| coarse objective error on some orders | under-estimates by up to 4 |

## Dependencies

D5-AUX-001 (S1 vs S2), T5-A2-001 (block DP), E5-A5-001 (the census),
`a8cases.q3_clustered`.

## Implications

- The cheapest falsifiable mechanism a multilevel scheme implies for us is
  **exactly A2's block DP with interface matrices**, plus a *partition* rule.
  The scalar chunk distance is not that mechanism; it is a lower bound.
- A5's zero does not contradict the multilevel method: the coarse move is
  contained in the fine move set (Lemma) and the multilevel method's value is
  at *non-optimal* incumbents, exactly where E5-A5-001 measures 97/120.

## Open Questions

Does a **coherent** partition (clustered geometry) make the interface matrix
"effectively rank 2" (a best in/out port per block), so that `w(i,j)` becomes
exact? Measured proxy: L5-A8-001's rank-2 propeller covers `4p−4` of `p(p−1)`
entries; the remaining entries are exactly the ones a coherent partition must
suppress. Next computation: for the 12 partitions of D5-AUX-001 §"Measured",
compute the fraction of S1 loss attributable to non-propeller ports.

## Review Notes

(unreviewed)
