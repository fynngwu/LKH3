# A8 REPORT — Cross-domain tool transfer: which analogies transfer, which fail, and the one case that decides it

**Route:** A8 (Round 5, ACC). **Date:** 2026-12-03. **Owner:** a8.
**Records:** [D5-A8-001](../definitions/D5-A8-001-qem-properties-separated.md),
[D5-A8-002](../definitions/D5-A8-002-discrete-schur-complement.md),
[X5-A8-001](../counterexamples/X5-A8-001-zero-singles-positive-joint.md),
[E5-A8-001](../empirical-findings/E5-A8-001-qem-analogy-fails-at-the-quadratic-structure.md),
[E5-A8-002](../empirical-findings/E5-A8-002-progressive-mesh-split-has-no-tour-analogue.md),
[E5-A8-003](../empirical-findings/E5-A8-003-multilevel-coarsening-is-a-restricted-s1-objective.md),
[L5-A8-001](../lemmas/L5-A8-001-interface-defect-is-a-routing-quantity.md),
[T5-A8-001](../theorems/T5-A8-001-min-plus-merge-is-the-path-schur-complement.md).
**Sources and the per-source four answers:** [SOURCES.md](SOURCES.md).
**Handoffs:** [TRANSFER.md](TRANSFER.md). **Working derivations:** [NOTES.md](NOTES.md).

---

## 0. Headline

1. **The QEM analogy fails at its quadratic half, not at its additive half.**
   A sum of quadratic potentials `R(F) = ||Σ_{e∈F} q_e||²` is a **squared norm**;
   it cannot produce the bottleneck regime (`R(ef) = max(R(e),R(f))` with both
   positive: the norm model's best case is `2r`, measured value is `r = 18` vs
   the model's 35.4) and it cannot produce `R(e) = R(f) = 0 ⇒ R(ef) = 8`
   (X5-A8-001). Additivity then fails only as a consequence of there being **no
   shared re-addressable position**: QEM's exact accumulation is a *counting
   identity over surviving terms* at one shared position (D5-A8-001 Lemma), and
   a lock has no position.
2. **Static condensation transfers — exactly — but to a different object.**
   The min-plus merge (A2's `Φ`) **is** the exact discrete Schur complement of
   the **path-strategy (transmission) operator**: elimination identity 48/48,
   composition `(A·B)·D = A·(B·D)` 24/24 on the A–D block, block-locality 0/4
   changes. It is **not** the Schur complement of the TSP operator: the condensed
   object is a restriction that differs from the true interface on 50/54 cross
   entries (excess up to +245). T5-A8-001.
3. **Progressive meshes do not transfer at all** (E5-A8-002): vertex count is
   invariant, there is no embedding to interpolate, and the only reversible
   tour operation (path substitution) has no parameters.
4. **Multilevel coarsening transfers as an exact *containment*:** the coarse
   objective is the S1 block-order objective, and every coarse move is a tour
   move (E5-A8-003 Lemma). This explains A5's 17/17 zero and its 97/120
   improvements in one statement.
5. **Tour merging transfers as the right exact method for a *pair*, and its
   information content is the parent-union excess, not the cycle count**
   (hand case `a8cases.q4_merge`; the union of a tour pair contains one
   alternating 4-cycle and the parent-union optimum is the incumbent, 25).

## 1. What was asked and what was delivered

| BRIEF item | delivered | evidence |
|---|---|---|
| 1 QEM: derive quadric/error/additivity, hand case plane / corner / boundary | §SOURCES 1; `a8_qem.py` (0 / 2 / 25), collapse 1 vs 2, counting identity | D5-A8-001, E5-A8-001 |
| 1 TSP translate: which property survives | (P1) dies, (P2) dies for lack of a position; the exact surviving composition is the min-plus Schur object | E5-A8-001 §1–2, T5-A8-001 |
| 2 Hoppe: collapse/split record, 5-vertex strip, exact inverse | `a8cases.py` Q2: 500 random splits, round trip 2.2e-15; tour has no split | E5-A8-002 |
| 3 Walshaw: which coarsening, what preserved, cheapest falsifiable mechanism | coarse = S1 block-order objective; scalar chunk distance is the single-entry restriction | E5-A8-003 |
| 4 Cook–Seymour: exact statement + hand merge of two 5-city tours | `a8cases.py` Q4: one alternating 4-cycle, parent-union 25, patch 29 | SOURCES §4 |
| 5 condensation/Schur: 2×2 elimination, why not TSP, **is the min-plus merge the exact discrete Schur complement?** | **Yes for the transmission operator** (S1–S4 exact), **no for the interface matrix** (S3: 50/54 differ) | D5-A8-002, T5-A8-001 |
| 6 RG / min-plus / matching / MOR: hand case | RG: product law only (T5-AUX-001); the "renormalised coupling" `Mac_B` is not a scalar (0/16 tropical rank 1) | L5-A8-001 |

## 2. The QEM-vs-`R` contrast (centre of gravity)

QEM's error is `x^T Q x` over a **continuous geometry**. Ours is an integer cost
difference over a **combinatorial commitment**. Two properties:

| property | QEM | `R` | why |
|---|---|---|---|
| **(P1)** quadratic / norm-like | `x^T Q x = ‖P^T x‖²` | **fails** | `R` is not a norm of anything: `R(e)=R(f)=0 ⇒ R(ef)=8` (n=4, X5-A8-001); bottleneck `R(ef)=max` impossible for a squared norm unless `r→2r` |
| **(P2)** additive + accumulable | exact, as a counting identity over surviving terms at one shared position | **fails** | no position: `R(efg)=40` vs `54` additive and `+20` rank-2 (E5-AUX-001); `R(ef)=18` vs 36 |

**Which property fails and why, in one sentence:** (P1) fails because a squared
norm is zero only on the zero vector, so it cannot make two locks individually
free and jointly expensive; (P2) fails because QEM's accumulation needs a shared
re-addressable position (the merged vertex), and a locked edge has none — the
only exact composition in the round is over a *block's ports*
(T5-A8-001), where a position does exist.

**Measured model fits** (`a8_experiment.py`, 15 instances × 3 families,
`n = 6..8`, 5400 feasible disjoint pairs, exact enumeration):

| family | additive exact | max exact | super-additive | quadratic-in-length exact | mean rel. error | R² of a quadratic in lengths |
|---|---|---|---|---|---|---|
| L1 random | 0.593 | 0.694 | 0.728 | **0.000** | **2.63** | 0.30 |
| Euclidean rounded | 0.570 | 0.655 | 0.751 | **0.000** | **2.27** | 0.45 |
| L1 clustered | 0.636 | 0.729 | 0.820 | **0.003** | **1.75** | 0.38 |

The `max` form is the **best single law** (0.65–0.73 exact) and still fails —
the data live in both tails (E5-AUX-001) and a max cannot produce the
super-additive pair.

## 3. The one computed core case that decides it

n = 7 L1 instance (E5-AUX-001 / AUD-V-5-001), `opt = 64`,
`C = [[0,10,9,19,12,22,20],[10,0,1,29,22,32,12],[9,1,0,28,21,31,11],
[19,29,28,0,7,3,17],[12,22,21,7,0,10,10],[22,32,31,3,10,0,20],
[20,12,11,17,10,20,0]]`, `e = 06`, `f = 13`, `g = 24`:

| F | `R(F)` | additive `Σ R(e)` | quadratic-additive fit | squared-norm model |
|---|---|---|---|---|
| `{e}` `{f}` `{g}` | 18, 18, 18 | 18 | 11.4 / 24.0 / 12.6 | fit |
| `{e,f}` | **18** | 36 | 35.4 | impossible (would be `2r = 36` at best) |
| `{e,g}` | **18** | 36 | 24.0 | impossible |
| `{f,g}` | **38** | 36 | 36.6 | 36 |
| `{e,f,g}` | **40** | 54 | – | – |

`{e,f}` decides it: measured 18; additive says 36; norm-type says ≥ 36 unless
the two vectors are orthogonal, and orthogonality gives `2r = 36`, not 18. The
bottleneck regime is *unrepresentable* by any quadratic accumulation. Its
complement, the 4-node family `c01=c23=1, others 5` (`R(e)=R(f)=0`,
`R(ef)=8`), closes the other direction: only a model that can be zero
individually and positive jointly survives — that is exactly the **min-plus**
(max/conflict) structure of T5-A8-001, not a quadratic one.

## 4. The Schur/min-plus elimination test (BRIEF item 5, checkable claim)

**Claim under test:** "A2's min-plus block composition is the exact discrete
Schur complement; elimination of interior blocks composes exactly."

| test | what it checks | result |
|---|---|---|
| S1 elimination identity | `min_m c(x,m)+Mac_S({m,u})` = exact path `x → S → u` | **48/48 exact** |
| S2 composition | `(A·B)·D = A·(B·D)` on the A–D block (undirected `mac` key) | **24/24 equal** |
| S2b vs contiguous 3-run truth | the two parenthesizations vs the path brute force | 0/24 — the merge omits the intra-block terms by design (differences 102–154 are exactly `Mac_A + Mac_B`) |
| S3 Schur vs true interface | `compose(Mac_A,Mac_B)` vs `Mac_{A∪B}` | **50/54 differ**; merge ≥ true on 54/54; excess ≤ +245 |
| S4 locality | perturb a vertex outside `A∪B∪D` | 0/4 entries change |
| S5 transmission alone | DP with transmissions but no `Mac` terms vs S1 | strictly below on 5/5 (gaps 103–233) |

**Verdict (T5-A8-001):** the claim is **true for the transmission operator**
and **false for the interface matrix**. Min-plus elimination is the exact Schur
complement of the *path-strategy* operator (which is what makes A2's merge
associative and local), and it is a *restriction* of the TSP operator (only
contiguous interleavings survive), so it cannot be the exact Schur complement
of the tour problem — no linear inverse exists in the min-plus semiring, and
the eliminated interior (a block's order) is a discrete choice, not an unknown
solvable by substitution (D5-A8-002).

## 5. What the round gains, positively

- **A composition law that is exact and checkable** for block states:
  `(Mac_S, transmission)` with `Φ` at the boundary; error propagates additively
  over the interface entries (L5-A2-003), which is the only "accumulable" object
  this round found.
- **A cheap state reduction with a measured price** (L5-A8-001): the two-centre
  propeller object (`4p−4` exact entries of `p(p−1)`) replaces `O(p²)` with
  `O(p)` for `p ≥ 6`, and the uncovered entries are exactly the routing
  decisions.
- **Three one-second refutation tests** that any future additive-loss proposal
  must pass (`TRANSFER.md` closing paragraph).

## 6. Honesty / what fails

- The QEM "should have all these" claim is not to be salvaged: the *only* QEM
  property that transfers is "a collapsed object costs its combined potential",
  and only where a shared position exists — which for a tour is the block, not
  the edge.
- The quadratic model fit is reported with its own least-squares constants; its
  0 % exact rate is not an artefact of a bad fit (the mean relative error is
  1.75–2.63, and the `R²` of the residual on lengths is ≤ 0.45).
- L5-A8-001's rank-2 support law is **measured**, not proved for arbitrary
  matrices; it is proved only for the propeller family (Brook's theorem
  argument on the two centres).
- The Cook–Seymour statement in SOURCES §4 is reconstructed from the method,
  not quoted; only its *consequences* (parent-union on a pair, one-cycle
  dominance) are computed here.

## 7. Regeneration

```
.venv/bin/python -m tsp.routes.r5_a8.a8core               # mac/merge/schur selftest (4 checks)
.venv/bin/python -m tsp.routes.r5_a8.a8cases              # six hand cases (6 checks)
.venv/bin/python -m tsp.routes.r5_a8.a8_qem               # QEM algebra + 4-node family
.venv/bin/python -m tsp.routes.r5_a8.a8_contrast          # the n=7 table, norm refutation
.venv/bin/python -m tsp.routes.r5_a8.a8_experiment        # model-fit table (5400 pairs)
.venv/bin/python -m tsp.routes.r5_a8.a8_rank2             # min-plus rank / propeller
.venv/bin/python -m tsp.routes.r5_a8.a8_schur             # S1-S5
.venv/bin/python -m tsp.routes.r5_a8.a8_transmission_only # transmission alone < S1 (5/5)
```
All of them are exact enumerations at `n ≤ 9`; total runtime under 3 minutes on
one core.
