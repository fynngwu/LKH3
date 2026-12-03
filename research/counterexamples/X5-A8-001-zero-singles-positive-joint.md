# X5-A8-001 — Zero singles, positive joint: a lock pair that no squared-norm / quadric model can represent

- **Type:** Counterexample
- **Route:** A8
- **Owner:** a8
- **Date:** 2026-12-03 (Round 5)
- **Status:** proved (explicit `n = 4` symmetric integer matrix, full tour enumeration)
- **Strength:** proved
- **Provenance:** [ORIGINAL] the instance is the Lead's verified `a/b` family
  (`tsp/mathtools/coarsen.py`, `_sym4`); the *use* of it as the refutation of the
  QEM "zero regime" is new
- **Review:** unreviewed
- **Dependencies:** D5-A8-001, E5-AUX-001 (the same phenomenon in the `α = ∞` corner)

## Statement

`C` on `{0,1,2,3}`: `c(0,1) = c(2,3) = 1`, every other off-diagonal entry `5`, so
the matrix is symmetric, integer, triangle-satisfying (it is the discrete metric
scaled and lowered on two pairs) and non-Euclidean. Tours and costs:

| tour | cost |
|---|---|
| `0-1-2-3` = {01,12,23,30} | 12 |
| `0-1-3-2` = {01,13,32,20} | 12 |
| `0-2-1-3` = {02,21,13,30} | 20 |

`opt = 12`. Two optimal tours, no unique optimum; the two cheap edges `01`, `23`
lie in both.

For `e = {1,2}` and `f = {0,2}` (two edges of the expensive tour):

| F | `R(F)` |
|---|---|
| `{e}` | **0** |
| `{f}` | **0** |
| `{e,f}` | **8** |

## Why this refutes the quadratic analogue

A QEM reading would give each lock a potential `q_e` with `R(F) = ||Σ_{e∈F} q_e||²`.
`R({e}) = 0` forces `q_e = 0`; `R({f}) = 0` forces `q_f = 0`; then
`R({e,f}) = 0 ≠ 8`. The refutation needs no geometry, no triangle argument and
no distributional assumptions, and it is decided by a 3-tour enumeration.

## Sign / orientation note

This is the `α = ∞` corner of E5-AUX-001: both optimal tours contain both
`a`-edges, so `{e}` and `{f}` are free in the sense "an optimum still
exists", yet the two `b`-edges together admit no tour at all (they would give
`01,23,12,02`: degree 3 at 0). The joint loss is a **discrete
infeasibility jump** from 12 to 20, not a penalty that can be split between
`e` and `f`. (For the opposite sign `a = 5, b = 1` the expensive edges are
`{01},{23}` themselves: `R = 8, 8`, joint `R = 8` — pure bottleneck, since
the `2a+2b` tour is excluded by either.)

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a8.a8_qem
.venv/bin/python -m tsp.routes.r5_a8.a8core       # sym4 profile, singles and pairs
```
`a8core.sym4_profile(1, 5)` returns singles all 0 and `R(ef) = 8` on
`e = (1,2)`, `f = (0,2)`; all pairs inside the all-`b` tour give `2(b−a)⁺`,
and pairs *across* the two cheap edges give 0 (they are simultaneously in the
optimum). The single-parameter law for the whole family is
`R({e,f}) = 2(b−a)⁺` for `e,f` both `b`-edges.

## Scope

Exact statements for this family; `a > b` flips which edges are locked
(`R = 2(a−b)` on the `a`-edges, per the correction history of E5-AUX-001). No
claim that every instance has this corner — E5-AUX-001 measures the corner
(36 % of clustered pairs at `α = 0`, 59 % at `α ≥ 1`).

## Review Notes

(unreviewed)
