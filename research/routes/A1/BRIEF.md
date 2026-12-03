# A1 BRIEF — Compression-error theory for combinatorial optimisation (QEM analogue)

**Question (Q1):** is there a cheap, accumulable measure of the optimality loss
caused by *compressing* (locking) variables, in the sense of QEM?

Objects: `R(F) = min{c(S) : S tour, F ⊆ S} − opt`, `Ω(F)`, and the exact
interaction coefficients `m(U) = Σ_{V⊆U} (−1)^{|U\V|} R(V)` (Moebius), so
`R(F) = Σ_{U⊆F} m(U)` identically on enumerated ground truth. Define
`I(e,f) = R({e,f}) − R(e) − R(f)`.

**Already verified by the Lead** (`.venv/bin/python -m tsp.mathtools.coarsen`;
reproduce it yourself before building on it):
- Manhattan rectangle A(0,0) B(a,0) C(a,b) D(0,b): `opt = 2a+2b`, all four sides
  `R = 0`, and `R(AC) = R(BD) = 2·min(a,b)` exactly for a,b ∈ 1..5. So the naive
  bound `R ≤ 2c(e)` is loose by a factor up to 2 in this family.
- Symmetric matrix `c01 = c23 = a`, others `b` (3 tours: `2a+2b, 2a+2b, 4b`):
  every single edge has `R = 0`; for `{e,f}` inside the all-`b` tour,
  `R(ef) = 2(b−a)⁺`, so `I > 0` **iff** `b > a`, and then `I = 2(b−a)`.

**Mandatory next steps**
1. Find an integer/triangle-satisfying matrix with `I(e,f) < 0`. Characterise
   geometrically or structurally when each sign occurs. Then find whether
   `m(U) ≠ 0` is possible for `|U| = 3` when all pairwise `I` vanish
   (a genuine third-order effect, not a sum of pairwise ones). Exhaustive search
   over small integer matrices is the expected tool; enumerate *all* tours.
2. Test submodularity/supermodularity of `R` on the family `{R(F)}`. Report the
   smallest witness of each violation, or a proof of a restricted case.
3. Prove or refute the "single-edge insertion" bound with the sharp constant:
   for symmetric triangle-satisfying `c`, is `R({e}) ≤ min over the two legal
   2-opt reconnections`? The charter's `2c(u,v)` claim: prove it, then improve
   it (the rectangle family suggests the truth is much smaller). Try to prove
   the *sharp* statement `R({uv}) ≤ min_{(a,b) legal} [c(ua)+c(vb) − c(ab)]`
   under an explicit non-crossing/legality hypothesis, and find where it fails.
4. **Cumulative locking:** the Lead's rectangle case shows per-edge bounds cannot
   be summed. Quantify: on n=5..7, compare `R(F)` with `Σ_{e∈F} R(e)` and with
   the exact Moebius sum; find the worst ratio and identify its structure.
5. Predictor study on n=6..9 with exact ground truth: compare candidate cheap
   predictors (edge length, rank, LKH-style α, frequency among optima, local
   geometry) against `R(e)` and against `R(F)`. Report rank correlation AND
   whether the predictor would cause an unsafe lock (i.e. lock an edge in every
   optimum). A predictor that ranks well but is unsafe is a negative result.

**Deliverables:** records `L5-A1-*`/`T5-A1-*` (bounds), `X5-A1-*`
(counterexamples), `E5-A1-*` (predictor tables), `C5-A1-*` (the QEM analogue
conjecture, if it survives), plus `tsp/routes/r5_a1/` code with selftests.
`REPORT.md`, `NOTES.md`, `HANDOFF.md`.
