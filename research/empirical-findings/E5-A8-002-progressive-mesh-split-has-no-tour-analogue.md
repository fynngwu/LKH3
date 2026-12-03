# E5-A8-002 — The PM split/collapse record has no tour analogue, and the exact statement of why

- **Type:** Empirical finding / structural analysis (computed core case)
- **Route:** A8
- **Owner:** a8
- **Date:** 2026-12-03 (Round 5)
- **Status:** numerically-supported (exact round-trip on 500 random splits; structural argument)
- **Strength:** numerical + proof of the algebraic identity
- **Provenance:** [REDISCOVERED] Hoppe's split pair / collapse inverse; the tour-side
  analysis is new
- **Review:** unreviewed
- **Dependencies:** D5-AUX-001 (S1/S2 and the 46 vs 38 witness), `tsp/routes/r5_a8/a8cases.py`

## The PM object (recomputed, not quoted)

Hoppe's vertex split of an interior vertex `v_s` with neighbours `v_a, v_b`:
with `d = v_b − v_s`, `α ∈ (0,1)`, `β ≥ 0` and `n` the component of the unit
normal orthogonal to `d`,

```
v_a' = v_s + α d + β n
v_b' = v_s + α d − β n
```

Collapse inverse: `(v_a' + v_b')/2 = v_s + α d` and `(v_a' − v_b')/2 = β n`, so
with `v_s` and the direction `d` stored, `α` and `β` are recovered exactly.
Measured: 500 random splits, worst round-trip error `2.2e-15`
(`a8cases.q2_split_pair_identity`). `β` is only constrained by
`β ≤ α|d|` so that the two split vertices do not cross; `α = 0` collapses the
direction information.

## The tour-side test

1. **Vertex count is invariant.** A TSP instance has a fixed `n`; `k → k−1`
   (collapse) and `k−1 → k` (split) are not admissible operations on a tour.
2. **What survives is path substitution.** The tour analogue of a collapse is:
   replace a block's internal path `P` by another spanning path `Q` of the same
   block. Restoration is the identity on the edge set (concatenating `Q` back is
   exact), and no interpolation is needed because the tour has no coordinates.
   This is A3's lemma and D5-AUX-001 Lemma 1 restated: *contiguity⇔
   spanning-path membership.*
3. **Restoration is exact, but the information content is not the same.**
   The PM does not store "the geometry"; it stores `(v_s, d, α, β)` — 5 numbers
   for one split. The tour stores `(path Q)`, a *discrete* object of size `|B|`,
   and the update is `Q → Q'` with no parameters. There is no `α,β` continuum
   to optimise; the "split" either exists in the stored path or not.

## The hand-computed core case: the PM round trip vs the S1/S2 round trip

| object | state | update | inverse | information to store |
|---|---|---|---|---|
| PM split `v_s` | `v_s` (3), `v_a`, `v_b` | `(α,β)` → 2 vertices | exact (α,β > 0) | 5 numbers + topology |
| tour block | spanning path `P` | `P → Q` | identity (re-install `P`) | the path (|B| vertices) |
| S1→S2 defect | S1 value 46 | free the internal order | **not** identity: S2 optimum 38 | the full interface matrix |

The D5-AUX-001 witness (matrix
`[[0,5,1,13,12,8],[5,0,4,14,13,9],[1,4,0,12,11,7],[13,14,12,0,7,5],[12,13,11,7,0,10],[8,9,7,5,10,0]]`,
blocks `{0,1,2}`, `{3,4,5}`): the S1 optimum (internal paths `0-1-2`, `3-4-5`
fixed) is **46**; the S2 optimum (free internal order) is **38** at
`0-1-4-3-5-2`, whose B-run `4-3-5` costs `c(4,3)+c(3,5) = 7+5 = 12 = Mac_B(4,5)`
but is neither `3-4-5` (17) nor its reverse (17). The "restoration" of the S1
state cannot produce that tour: it is a *different* discrete object, not a
perturbation of the stored one.

## Why the analogy breaks

PM's collapse error is meaningful because the mesh keeps a **continuous
embedding** of the surviving connectivity — the split vertices sit at new
positions that still describe the same surface. The tour keeps no such
embedding: `n` fixed, adjacency only. Hence the only loss a tour "collapse" can
have is the *discrete* loss of restricting the spanning-path set, and that loss
is not reversible by a parameter (the state is the path, not a point in a
parameter space).

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a8.a8cases        # Q2: 500-split round trip, 2.2e-15
.venv/bin/python -m tsp.routes.r5_a8.a8core         # mac tables on the AUD matrix
```
| check | value |
|---|---|
| PM split round trip, 500 random | max error 2.2e-15 |
| AUD matrix, `Mac_B(4,5)` | 12 |
| `c(3,4)+c(4,5)` and its reverse | 17, 17 |
| S1 (fixed paths) vs S2 (free) | 46 vs 38 |

## Scope and honesty

This is a *structural* finding, not a measurement over a population: the claim
is that the PM machinery has no admissible tour operation, which is decidable
by enumerating what operations a tour admits. The 46/38 numbers are the Lead's
verified witness; they are re-derived here by the independent mac-merge code
path.

## Dependencies

D5-AUX-001, D5-A2-001, `a8cases.py` (Q2), `a8core.py` (`mac`, `merge`).

## Implications

- Do not build a "progressive tour" with split/collapse records: there is
  nothing to interpolate, and the reversible part (path substitution) is
  already what S1 is.
- The real reversible object is the **interface matrix** (T5-A8-001): the block's
  state is a function on the boundary, which can be updated incrementally.

## Open Questions

Is there a *tour* operation whose state is (path, α, β)-like — e.g. a
one-parameter family of optimal spanning paths of a block, interpolating between
two local optima of `Mac_B`? If `Mac_B` has a "path graph" where adjacent paths
differ by a 2-opt move, then the *set* of optimal paths is the analogue of the
parameter, and the merge needs all of them (this is R5-A2's T-hull idea).

## Review Notes

(unreviewed)
