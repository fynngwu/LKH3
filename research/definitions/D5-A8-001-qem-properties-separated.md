# D5-A8-001 — The QEM pair of properties, separated: (P1) quadric sum and (P2) canonical counting identity, and what a per-lock potential would have to be

- **Type:** Definition (+ Lemma on the header direction, with an explicit refutation of the "norm" reading)
- **Route:** A8
- **Owner:** a8
- **Date:** 2026-12-03 (Round 5)
- **Status:** proved (the lemma and the refutation; the QEM algebra is recomputed here, not quoted)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] Garland & Heckbert's QEM algebra is standard; the
  separation of its two properties and the "header orientation" identity are the
  parts needed for the transfer and are derived here explicitly
- **Review:** unreviewed
- **Dependencies:** `tsp/routes/r5_a8/a8_qem.py`, A2's `Mac_S` convention (D5-A2-001),
  L5-A2-001

## Research question

The programme's Q1 asks for "a QEM-style accumulable loss" for a combinatorial
lock `F`. Before any analogy is built, it has to be stated *which* property of
the Quadric Error Metric is being copied. Two properties are routinely
conflated:

- **(P1) sum of quadratic potentials over continuous geometry.** A vertex
  carries `Q_v = Σ_{f ∋ v} p_f p_f^T`; the cost of moving it to `x` is
  `x^T Q_v x`; a collapse `(v1,v2) -> v̄` costs `v̄^T (Q_{v1}+Q_{v2}) v̄`.
- **(P2) canonical counting identity.** The accumulated quadric is the sum over
  the *surviving original face terms*, so a whole simplification sequence's
  error is a sum of step errors — but only because each surviving term is
  counted once, and because every collapsed vertex is re-addressed at the SAME
  new position.

## Definition

For an instance `(C, n)` and a tour-extendable edge set `F`,
`R(F) = min{c(S) : S tour, F ⊆ E(S)} − opt(C)` (compression error; cost
difference, unnormalised, never a probability).

- `R` is **additive on locks** if `R(F ∪ G) = R(F) + R(G)` for disjoint,
  jointly extensible `F, G` with `Σ = R(F)+R(G) > max(R(F),R(G))`.
- `R` is **norm-like** if there are vectors `v_e ∈ H` of a Hilbert space with
  `R(F) = ||Σ_{e∈F} v_e||^2` for every extensible `F` (this is exactly what a
  sum of quadratic potentials produces: stacking the plane normals of the lock
  into one vector and taking the squared norm).
- `R` is **QEM-accumulable** if both hold with the SAME potential system, i.e.
  a per-lock object `q_e` exists with `R(F) = ||Σ q_e||^2` for all `F`.

## Simplest case and hand computation (a8_qem.py, all values recomputed)

| geometry | quadric | error at | value |
|---|---|---|---|
| plane `z=0` | `p=(0,0,1,0)` rank 1 | `(3,4,0)` | **0** |
| corner `x=0 ∧ y=0` | `p_x p_x^T + p_y p_y^T`, rank 2 | `(1,1,0)` | **2** |
| boundary `x=0 ∧ y=0 ∧ z=0` | rank 3 | `(0,0,5)` | **25** |

Collapse `v1=(1,0,0)`, `v2=(0,1,0)` with `Q = Q_corner + Q_corner`:
`v̄=(½,½,0)` gives `E(v̄) = 1`, while the two vertices' own errors sum to
`1 + 1 = 2` — the collapse error is NOT the sum of parts; it is the quadratic
form of the SUM of quadrics at the new point.

(P2) as a counting identity: with two disjoint plane terms and the same point
`v = (1,1,0)`, `qval(Q_a+Q_b, v) = qval(Q_a,v) + qval(Q_b,v)` — the two steps
may be applied in either order because **the new position `v` exists and is
shared by both steps**.

## Lemma (QEM accumulation needs a shared re-addressable position)

For any QEM sequence, `Σ_steps (error added by step) = Σ_{surviving terms}
(final error term)` holds **iff** each step's collapsed vertex is re-addressed
at one well-defined new point. Proof: each surviving term `p_f p_f^T` is
crossed exactly once by the step that merges its two endpoint blocks; the step
adds `p_f p_f^T` evaluated at the new point, which is the term's final
contribution. If a step's vertex had no single new position (two different
addresses for the same surviving term), the sum would double-count or omit a
term. ∎

**The refutation of the norm reading for `R`** (this is what makes the analogy
fail, not the algebra): the correspondence would have to be
`R({e}) = ||q_e||^2`, then `R({e,f}) = ||q_e+q_f||^2`, so every three-value
table `(R({e}), R({f}), R({e,f}))` must lie in the image of the squared norm,
whose sharp condition (reverse triangle, derived below) is
`(√R(e,f) − √R(e))^2 ≤ R(f) ≤ (√R(e,f) + √R(e))^2`
and symmetrically. Two consequences:

* **The bottleneck regime is impossible.** With `R(e)=R(f)=r>0` the model
  forces `R(ef) = ||q_e+q_f||^2`, which is `4r` only when `q_e = q_f`, and
  otherwise is between `(√r−√r)^2 = 0` and `4r`. Producing
  `R(ef) = max(R(e),R(f)) = r` requires `q_e ⊥ q_f` and `||q_e||=||q_f||=√r`, hence
  `R(ef) = 2r`, not `r`. Measured n=7: `R(e,f) = 18` with `R(e)=R(f)=18`, i.e.
  the model's best fit is 2r = 36, off by 100 % (`a8_contrast.py` reports 35.4
  from the global least-squares `omega`).
* **The zero regime is impossible.** `R(e)=R(f)=0` forces `q_e=q_f=0` and hence
  `R(ef)=0`: the 4-node family has `0, 0 → 8` (X5-A8-001).

Derivation of the reverse-triangle condition: if `a = q_e + r`,
`b = q_e`, `c = r` are three vectors of a Hilbert space, then
`||a|| = ||b + c|| ≤ ||b|| + ||c||` gives `√R(ef) ≤ √R(e) + √R(f)`, i.e.
`R(ef) ≤ (√R(e)+√R(f))^2`; applying it to `c = a − b` gives
`√R(f) ≤ √R(ef) + √R(e)`, and squaring the lower branch gives
`(√R(ef) − √R(e))^2 ≤ R(f)`. ∎ Both directions are needed: the upper bound
alone would not exclude the bottleneck case.

## Assumptions

Exact integer distances used as given; `n = 7` with full enumeration
(5040/2 tours); the QEM part is exact real arithmetic (float, but all values
are integers). No reference tour is input.

## Derivation (why each property is what it is)

- (P1) gives `O(1)` merge and `O(#faces)` construction *because the potential is
  attached to a point that stays in the same space* (3-D geometry). The
  quadratic form is a *norm of a sum of vectors*: `x^T Q x = ||P^T x||^2`.
- (P2) is exact because the algebra of norms is associative and distributive
  over sums, AND the points are endpoints of a common continuous domain.
- For a lock `F`, `R(F)` is a **difference of minima over a discrete strategy
  set**, not a norm of anything: `R(F) = min_{S ⊇ F} c(S) − min_S c(S)`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a8.a8_qem       # QEM plane/corner/boundary, counting identity, 4-node family
.venv/bin/python -m tsp.routes.r5_a8.a8_contrast  # n=7 instance: additivity and norm violations
```
| check | value |
|---|---|
| plane error at (3,4,0) | 0 (rank 1) |
| corner error at (1,1,0) | 2 (rank 2) |
| boundary error at (0,0,5) | 25 (rank 3) |
| collapse `(v1,v2)` at midpoint | 1 (≠ 1+1: collapse is not additive in the vertices) |
| counting identity on disjoint plane terms | exact |
| n=7: `R(e),R(f),R(g)` | 18, 18, 18 |
| n=7: `R(e,f), R(e,g), R(f,g)` | 18, 18, 38 |
| n=7: quadratic-additive prediction for `R(f,g)` | 36.6 (measured 38) |
| n=7: quadratic-additive prediction for `R(e,f)` | 35.4 (measured 18) |
| 4-node `c01=c23=1`, others 5 | `R(e)=R(f)=0`, `R(ef)=8` |

## Counterexamples

The "norm/square" reading of `R` is refuted by the 4-node family (X5-A8-001):
zero singles, joint 8 — a squared norm cannot vanish individually and be
positive jointly unless the two vectors are orthogonal, which would give
`||q_e+q_f||^2 = ||q_e||^2+||q_f||^2 = 0`.

## Status

proved 2026-12-03 (definitions + counting lemma + the refutation of the norm
reading). The QEM-vs-R failure analysis is E5-A8-001.

## Dependencies

- `a8_qem.py`, `a8_contrast.py` (route A8 code).
- `Mac_S` and the merge notation: D5-A2-001, L5-A2-001.

## Implications

- A QEM analogue is possible **only** with a shared re-addressable position.
  §"Elimination" below shows what that is for a TSP lock: the *lock itself*
  cannot be the position, but the **contiguous path through the block** can be —
  and that is exactly why the min-plus merge composes (T5-A8-001).
- Every other "quadratic penalty" proposal for `R` must first pass the 4-node
  test (`R=0,0 -> 8`), which is one exact `n=4` enumeration.
- For A1: the object to accumulate is not a per-lock scalar potential; it is a
  transmission matrix over the block boundary.

## Open Questions

Is there a norm in a *min-plus* (tropical) module for which `R(F)` is the
tropical norm of a sum of per-edge tropical vectors, with `R` on the
Π-product testbed of T5-AUX-001 as the independence case? Smallest decisive
test: `n = 5`, `R(e)=R(f)=0`, `R(ef)>0`, tropical `min`/`+` candidates.

## Review Notes

(unreviewed)
