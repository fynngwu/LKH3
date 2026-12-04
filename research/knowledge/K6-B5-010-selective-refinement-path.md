# K6-B5-010 — Selective-refinement example path and the closing-space fix

- **Domain:** computer graphics (incremental view-dependent LOD)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** screened-out (the mechanism is a *bookkeeping* trick; its TSP form is already in the records)
- **Maturity:** research-frontier
- **Modules:** `SUBSOLVE`, `LOCAL`
- **Scores:** gain=1 match=2 scope=2 overhead=1 difficulty=3 maturity=3 novelty=2 cheap=4 → priority=+8
  (1+2+3+2+4−1−3)
- **Sources:**
  - https://hhoppe.com/proj/pm/ — the PM abstract names "selective refinement" as one of the
    four applications of the representation (fetched 2026-12-04); the vertex split/collapse pair is
    the operation whose inverse direction the example path optimises.
  - https://en.wikipedia.org/wiki/Progressive_meshes — ecol removes two triangles, vsplit restores
    them (the bookkeeping the path must track).

## 1. Origin problem and history

View-dependent LOD from a PM: given a target set of areas (a "focus"), keep the detail there and
coarsen elsewhere; the *example path* is a bracket of adjacent PM states such that the change
between them is small. The hard part is the *bookkeeping* of which collapses are legal given the
focus. [LIT] the PM abstract lists selective refinement as an application.

## 2. Core mechanism and data structure

Active-vertex bookkeeping: a state is a set of active vertices; collapses whose target vertices are
in the focus are forbidden; the example path is the maximal sequence of legal swaps to a new state.

## 3. Why it wins

It makes the cost of "change the resolution here" proportional to the *changed region*, not to the
mesh size. This is amortisation, not a loss model — which is precisely why the QEM refutation did
not touch it.

## 4. Complexity

`O(Δ)` per swap where `Δ` is the set of affected vertices (the "neighbourhood" of the changed
detail); the path is `O(|path|·Δ)`; total `O(n)` over a sweep.

## 5. Implementations

`hhoppe/Mesh-processing-library` (MIT, licence text fetched at
https://raw.githubusercontent.com/hhoppe/Mesh-processing-library/master/LICENSE, "Copyright (c)
Microsoft Corporation"); not vendored, no tour analog.

## 6. Preconditions and known limitations

Requires a *vertex count that can change*. Rounds 5 closed this: `E5-A8-002` ("vertex count is
invariant") — a TSP instance has fixed `n`; split/collapse do not exist. The bookkeeping
analogue is a `min(|Δ|)` delta maintained across **block** substitutions; that is exactly
`RESTORE`, already in `L5-A2-001`/`L5-A2-003` and `D5-AUX-001` (path substitution with exact
inverse). So the mechanism's TSP form is a record the programme already owns.

## 7. TSP sub-problem match

`RESTORE`: exact restoration of path substitution (`D5-AUX-001` Lemma 1: contiguity ⇔
spanning-path membership). Nothing new after the mapping.

## 8. Transfer: `analogy-only`

The exact-inverse-of-a-local-change idea; the data structure is subsumed.

## 9. Target instance families

n/a.

## 10. Integration with LKH or our stack

None — `RESTORE` already covers it.

## 11. Expected gain and its source

[HYP] None over the existing `T5-A8-001` / `D5-AUX-001` machinery; any gain would be in bookkeeping
overhead, which is not the programme's bottleneck (documented as such in the Round-5 state).

## 12. Expected cost

n/a

## 13. Minimal falsifiable experiment

Not worth one; the decision is made by the structural argument in §6.

## 14. Prior TSP attempts

`E5-A8-002` (split/collapse has no tour analogue), `D5-AUX-001` (exact inverse = path
substitution), `L5-A2-003` (error propagation across merges). This profile is filed to make
that mapping explicit, so a successor does not rediscover it.

## 15. Risks and kill criteria

1. If a proposal uses "progressive tour" language, check `E5-A8-002` first; if it rests on
   vertex count changes, kill.
2. If it rests on path substitution, it is `D5-AUX-001`; cite, do not re-derive.
3. Score inflation: the priority formula gives 8 for a closed idea; S2 must apply the prior-coverage
   gate before the score.

## Cross-links

- `E5-A8-002`, `D5-AUX-001`, `L5-A2-001`, `T5-A8-001`.
