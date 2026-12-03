# A4 NOTES — working derivations, hand computations, bugs found

Route A4, Round 5. 2026-12-03. Companion to [REPORT](REPORT.md).

## 1. The certificate as a two-line proof (hand check)

Complete graph, costs as given, `T` a tour. For any valid full-graph bound `L`:
`L(F) ≤ c(S)` for every tour `S ⊇ F`. Take `S` with `c(S) < c(T)`.

* if `e ∉ E(S)` then `E(T)\{e} ⊆ E(S)`, so `L(E(T)\{e}) ≤ c(S) < c(T)`. Contrapositive:
  `L(E(T)\{e}) ≥ c(T)` ⇒ `e ∈ E(S)`.
* if `e ∈ E(S)` then `E(T) ∪ {e} ⊆ E(S)`, so `L(E(T) ∪ {e}) ≤ c(S) < c(T)`.

Both are one-liners because the hypothesis is *closed under the quantifier*: the
tests are "some tour avoids e" and "some tour uses e", and the bound is over all
tours. In a candidate-restricted universe the second line does not start: `S ⊄ H`.

**Hand instance n = 6**, `enumerate.random_instance(6, 100)`, `T` = LKH tour,
`c(T) = 2622`, `L(∅) = 2622`, `μ = 0`. Edge `(0,4) ∈ T`: `L_without = 2656 > 2622`
(lock), true `R(0,4) = 0`. Both true; no improvement exists to protect.

## 2. What `μ = 0` means

`μ := c(T) − L(∅)`. Because every tour is a 1-tree, `L(∅) ≤ OPT ≤ c(T)`, so `μ ≥ 0`.
At a mature incumbent LKH hits `OPT`, so `μ = 0` and `L(∅) = c(T)`: the bound *is* the
incumbent. Any edge the minimum 1-tree can avoid is not "certified" in a meaningful
sense; it is merely "the incumbent has an alternative minimum 1-tree". That is why
the measured coverage (82.5 % / 98.75 %) is not progress.

## 3. The set / path extension: direction and non-monotonicity

For `A ⊆ E(T)`, the analogue of the lock statement is
`L(E(T)\A) ≥ c(T)` ⇒ `min{c(S) : A ⊆ S} ≥ c(T)` — a **correction-type** bound: the
locked segment cannot be repaired below the incumbent. It is **not** "some improving
tour contains A" and not "every improving tour contains A".

Non-monotonicity of `L` in the *excluded* set. `F ⊆ F' ⇒ L(F) ≤ L(F')` (monotone in
the FORCED set, because the feasible set shrinks). Exchanging quantifiers flips the
sign: excluding more edges enlarges the candidate set of 1-trees, so
`e ∈ F' \ F` gives `L_{avoid F'} ≤ L_{avoid F}` — the *opposite* inequality. So
`L(E(T)\A)` DECREASES with `A`: excluding a longer segment leaves a *smaller* number
to which the "dead end" threshold can be compared. Concretely: a dead-end for a
longer segment does not follow from dead-ends of its sub-segments, and vice versa.
Checked directly on the n = 6 non-optimal instance above (`L` values for `A` of
size 1 vs size 2 that contains it: `L` drops).

**Measured segment table** (same instance, `c(T) = 3910`, `OPT = 2622`):

| segment shape | segments | some improving tour contains the whole segment | `L(E(T)\A) ≥ c(T)` |
|---|---|---|---|
| single edges of `T` | 6 | 6 | 0 |
| adjacent pairs | 6 | 6 | 0 |

So the segment certificate is silent exactly where a refinement would need it.

## 4. Pagh's identity (why re-pricing cannot help)

At root `v ∈ e`, the forced-1-tree objective
`f(π) = w(e) + MST(G − {v, e}) + (second-cheapest slot at v) − 2Σπ` is concave in `π`
(min of linear functions minus a linear term). Its maximum over `π` equals
`OPT + R(e)` — the degree-2 (Pagh) separation identity. Selftest check 6 measures
max residual `3.18e-12` over n = 6..7, 8 edges each. Consequence: with
`c(T) = OPT`, `max_π f = OPT ≤ c(T)`, so **ban certificates at the optimum need
`max_π f ≥ c(T)`, i.e. equality, i.e. `R(e) = 0`**, which is the incumbent's own
information. `sep_ban = 0/80` in the grid is therefore structural, not an artifact of
the ascent.

## 5. Bugs found by the exact check (carry these forward)

The exact `Fraction` check recomputes `L` from scratch and caught three real bugs
that the float code alone would have hidden:

1. **Root-slot mis-assignment**: when the root's two cheapest edges are interior
   edges, the one-tree needs an *exchange*; the first version silently dropped the
   root's degree to 1 (degree vector `[1,2,2,2,2,1]`), producing `L = ∞` or a wrong
   value. Symptom: `L0` disagreeing with the sum of `W` over an enumerated tree.
2. **Exact offset**: with `p_i = π_i − p₀`, a 1-tree on n vertices shifts by
   `n·p₀`, *not* by `2·p₀` — but only for trees on the full vertex set. The right
   form, verified against the float path, is `L = FloatSum(w) − 2Σπ` directly
   (no shift needed) or the shifted form with the `n·p₀` term. Getting this wrong
   changed `L` by hundreds.
3. **Stall counter**: `stall = 0` was reset whenever the best value improved, so λ
   never halved and the ascent stalled at a stationary-looking point; also the
   forced-edge subgradient included the non-separation constant edge. After the fix,
   the ascent reaches little below `OPT + R(e)` and the Pagh check passes.

A fourth, structural bug: when `v`'s cheapest edges are interior edges, `L_lock(v)`
can *exceed* the global `L0`. Taking the min over roots is mandatory; taking the
`v = 0` root is not (same lesson as X-ME-003 for LKH's own root choice).

## 6. Model of the vacuity (why the answer was predictable, not measured)

At `T = OPT`, any edge with `R(e) = 0` has `L_without(e) ≥ c(T)` and
`L_with(e) ≥ c(T)` (both relaxations are at most `OPT`). So *every* `R = 0` edge is
both lockable and bannable, and no `R > 0` edge (which does not belong to the
incumbent) is even in the domain. The certificate's output on a mature incumbent is
entirely determined by `R(e) = 0`, which is the truth it was supposed to predict.
**Foundation of the negative result**, and the reason the coverage experiment must
use a non-optimal incumbent to say anything.

## 7. Numbers table (all from the pilot grid)

| quantity | value |
|---|---|
| instances / incumbent edges | 10 / 80 |
| incumbents with `c(T) = OPT` | 10 / 10 |
| `sure_lock` (`L_without+1 ≤ c(T)`) | 66 (82.5 %) |
| `sure_ban` (`L_with+1 ≤ c(T)`) | 79 (98.75 %) |
| `sep_lock` / `sep_ban` (exact per-edge prices) | 0 / 0 |
| soundness violations (exhaustive) | 0 |
| mean `μ / c(T)` | 1.1e-11 |

## 8. Open items for the successor (see HANDOFF)

* Non-optimal incumbent coverage: the only regime where the certificate can be
  non-vacuous. Protocol in HANDOFF §2.
* Correlation table on a pool with `R > 0` (needs the same non-optimal incumbents;
  every descriptor currently has zero variance because the target is constant).
* n = 11–12 exact (11,969,451 tours at n = 12) via `held_karp` DP for `OPT` and
  compression errors restricted to incumbent edges; only feasible with the Lead's
  compute queue.
