# T4-DU-001 — What a distance-monotone α surrogate can and cannot reproduce

- **Type:** Theorem
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** proof-attempt (complete proof; V review pending)
- **Strength:** proof
- **Provenance:** [REDISCOVERED] (1)–(2) are the MST cycle/cut exchange property
  (classical); (3)–(5) are elementary counting statements about the set
  `α` selects; no novelty claim for the components, the useful part is (5) —
  the exact headroom of any length-monotone admission rule.
- **Review:** unreviewed
- **Dependencies:** [L4-DU-001](../lemmas/L4-DU-001-alpha-is-leaf-of-tree-not-length.md),
  [D-ME-001](../../definitions/D-ME-001.md); LKH source
  `vendor/lkh3-official/SRC/GenerateCandidates.c:56-141`.

## Statement

Fix an instance `(K_n, c)` and prices `π`.  Let `S` be any minimum spanning tree
of `r^π` and `α` the holding-forest α of L4-DU-001.  Write `E_R(θ) = {e : α(e) ≤ θ}`.

1. **(Value range at `π = 0`.)** With `S` a minimum spanning tree of `c`:
   `0 ≤ α(e) ≤ c_e` for every pair `e`, the left equality holding exactly when
   the path maximum equals `c_e` (in particular for every tree edge).  The map
   `e ↦ α(e)` is **not** monotone in `c` on all pairs (item 2); on the
   sub-family of pairs with a common path maximum `b`, `α = c − b` is monotone.
2. **(Inversions with prices.)** For `π ≠ λ·1`, α is not monotone in `c`
   in the strong sense: cheaper pairs can have larger α (witnesses in X4-DU-001);
   at `π = 0` the range constraint of item 1 holds but inversions across
   different path maxima still occur (X4-DU-001 (a'')).
2. **(Inversions with prices.)** For `π ≠ λ·1`, α is not monotone in `c`
   (explicit witnesses: X4-DU-001).
3. **(Necessity of the tree.)** `E_R(θ)` is the set of pairs `(i,j)` such that
   every tree edge on the `i–j` path is "covered": `r^π_{ij} − θ ≤ b^π(i,j)`.
   Consequently `E_R(θ)` depends on `S` (hence on `π`) only through the
   quantity `b^π(i,j)`, which is a *path maximum*, i.e. a quantity of **one
   level higher** in the "max–plus" algebra than the sum `c`: no function of the
   pair `(c_{ij}, c_{ik}, c_{kj}, …)` can compute it without `S`.
4. **(A length-monotone rule is a ball.)** Let `ρ: E → ℝ` be any rule with
   `ρ(e) ≤ ρ(f)` whenever `c_e ≤ c_f` (a "distance-monotone surrogate", e.g.
   distance, k-NN rank, or distance with a length-linear penalty).  Then for
   any threshold `θ` the set `{e : ρ(e) ≤ θ}` equals `{e : c_e ≤ t}` for
   `t = sup{c_e : ρ(e) ≤ θ}` — a **metric ball**.  A rule that increases with
   `c` (`ρ(e) ≤ ρ(f)` iff `c_e ≤ c_f`) likewise selects balls.
5. **(Exact headroom.)** At `π = 0`, for a threshold `θ`, deviate from a ball
   only on pairs that lie **on a tree path of maximum weight at most `c_e − θ`**:
   `E_R(θ) \ Ball(t)` is contained in `{e ∉ S : b^π(i,j) ≤ c_e − θ}`.  This is
   strictly nonempty in general (X4-DU-001 (a'')) but the *count* of such pairs
   decides whether a length-monotone rule can reproduce LKH's list.  In
   particular, if `θ = 0` and `S` has `n−1` edges with path maxima all equal to
   `M`, then `E_R(0)` is the ball of radius `M` — no more, no less.

## Assumptions

Complete undirected graph, finite real costs and prices, `S` a minimum spanning
tree under `r^π`, exact arithmetic.  No metric assumption in (1)–(3); (5) also
does not need one.  Ties allowed (the statements are about fixed numbers).

## Motivation

`research/notes/lead-round4-candidates.md` (Finding 2) shows QUADRANT candidates
(= distance/k-NN based, no ascent) beat α candidates at short budgets on some
dev families, and Route RK's E4-RK-001 shows admission is saturated by distance
rank at `k ≥ 5`.  Route GE's E4-GE-002 measures the residual signal after
conditioning on α-deciles.  The question shared by all three is: **what does α
add over distance, exactly?**  This theorem answers it in set terms.

## Derivation

**(1)** `b(i,j)` is the weight of some tree edge on the `i–j` path, so
`α(i,j) = c_{ij} − b(i,j)`.  If `α(i,j) < 0` then `b(i,j) > c_{ij}`; adding
`{i,j}` to `S` and removing the heaviest path edge `b` yields a spanning tree of
weight `w(S) − b + c_{ij} < w(S)`, contradicting minimality.  Hence
`α(i,j) ≥ 0` and `b ≤ c_{ij}` at `π = 0`, giving `α ≤ c_e`.  `α = 0` iff some
path edge has `c = c_{ij}` (then `b = c_{ij}`), and every tree edge has
`α = 0` by definition.  Fixing a pair family whose path maxima all equal `b`,
`α = c − b` is affine in `c`, hence monotone.  Across different `b` neither
direction holds: with `b(e) < b(f)` one can have `c_e < c_f` yet
`c_e − b(e) > c_f − b(f)` (the case realised in X4-DU-001 (a'')), and with
`b(e) > b(f)` the opposite.  This proves the corrected item 1.

**(2)** [X4-DU-001](../counterexamples/X4-DU-001-alpha-order-inversion-witnesses.md):
an explicit 5-point metric with `π = (0,3,0,0,0)` on which
`c(1,2) = 5 < 7 = c(3,4)` while `α(1,2) = 3 > 1 = α(3,4)`.

**(3)** `α(i,j) ≤ θ ⇔ r^π_{ij} − θ ≤ b^π(i,j)`.  `b^π` is computed from the
tree; two instances with the same `(c, π)` cannot have different `E_R` because
`S` is determined by `r^π` up to ties, but two instances with **different `c`**
and the same "local geometry" can.  The structural point is the algebraic one:
`b^π` is a max over a path, and max–plus products do not distribute over
sums, so no additive edge feature can subsume it.

**(4)** If `ρ` is non-decreasing in `c` then `{ρ ≤ θ}` is a down-set of the
`c`-order; every down-set of a total order (after sorting all edges by `c`) is
an initial segment, i.e. all edges with `c ≤ t`.  If `ρ` is order-reflecting the
set is exactly a ball.  (Ties: break arbitrarily, same conclusion.)

**(5)** Take `π = 0` and `θ ≥ 0`.  `α(e) ≤ θ` means `c_e − b(e) ≤ θ`.  For an
edge outside the MST with `e` *not* in any max-weight path of the tree, this can
hold with `c_e > t` only if every tree edge on its path is `≤ c_e − θ`.  In the
uniform case (all tree edges equal `M`), `b(e) = M` for every pair, so
`E_R(θ) = {e : c_e ≤ M + θ}`: a ball, exactly.  The uniform case is realised by
any instance whose MST is an equal-weight star or Path, e.g. grid-like instances
(dev `g_r4_dev1`).  Conversely if `S` is a "star of cheap edges plus one heavy
edge", pairs whose path avoids the heavy edge have small `b` and can sit outside
the ball.

## Evidence

X4-DU-001 (exact integer witnesses, `check_alpha_inversion.py`);
E4-DU-001 (measured ordering statistics and the recall of the distance rule
against LKH's own list, dev instances).

## Counterexamples

X4-DU-001 (a), (a'').

## Status

proof-attempt 2026-12-02.  (1) as first drafted was too strong (see Correction
history); the corrected form is what is relied on downstream.

## Dependencies

MST cycle property (items 1, 5).

## Implications

- **Why distance beats α at short budgets is not a modelling accident**: on
  clustered/circle instances the distance ball reproduces most of LKH's α list
  (E4-DU-001: recall 0.80–0.89).  α's list differs from the ball only on pairs
  whose tree path is unusually light or heavy.
- **A "learned α from geometry" is structurally capped by (4)**: it can only
  produce balls, i.e. it reproduces exactly the QUADRANT candidate structure the
  Lead measured, and it can never reproduce the tree-path corrections.  This is
  a *no-go* for feature family MF-01-with-duals as a way of getting α for free.
- **What survives**: any cheap proxy must carry a spanning-tree state (O(n)
  memory, O(n) updates) to be α-shaped.  That is the basis of the restricted-α
  proposal (F4-DU-001) and the anti-1-tree dual (L4-DU-002).

## Open Questions

Is the *observed* difference between LKH's α list and the distance ball
concentrated on pairs below rank `k`?  (Measured, E4-DU-001: only 11–20 % of
LKH's entries are outside the 8-NN ball, and the ones outside are concentrated
at high α.)

## Correction history

- 2026-12-02: statement (1) first read "at `π = 0` the α-map is non-decreasing
  in `c` on every pair set".  That is **false** (two path maxima need not be
  ordered with the edge costs; X4-DU-001 (a'') realises an inversion at `π = 0`
  on a metric).  The corrected statements are `0 ≤ α(e) ≤ c_e` at `π = 0`,
  monotonicity only within an equal-path-maximum class, and the ball form
  (4)–(5).  The same correction applies to
  [X4-DU-001](../counterexamples/X4-DU-001-alpha-order-inversion-witnesses.md)
  item (b), which carried the same overstatement.
