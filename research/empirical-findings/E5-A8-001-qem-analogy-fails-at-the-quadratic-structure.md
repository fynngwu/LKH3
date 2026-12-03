# E5-A8-001 — Why the QEM analogy fails: the failure is (P1) the quadratic/norm structure, not (P2) additivity, and the measured instances say exactly where

- **Type:** Empirical finding + analysis (exact computations, small n)
- **Route:** A8
- **Owner:** a8
- **Date:** 2026-12-03 (Round 5)
- **Status:** numerically-supported (exact ground truth; the model fits are computed, the
  "no model" conclusion is a refutation at the level of the two named models, not of all models)
- **Strength:** numerical + proof of the impossibility of the squared-norm model (D5-A8-001 Lemma)
- **Provenance:** [ORIGINAL] transfer analysis; the underlying data are E5-AUX-001 (Lead)
- **Review:** unreviewed
- **Dependencies:** D5-A8-001, X5-A8-001, E5-AUX-001, D5-AUX-001, T5-AUX-001

## Statement

QEM's loss is `x^T Q x`, a **sum of quadratic potentials over a continuous
geometry**. The compression error `R(F)` is an **integer cost difference over a
combinatorial commitment**. Which of QEM's two properties survives, and why:

1. **(P1) quadratic / norm-like structure — FAILS, decisively.** It fails in
   both regimes the programme measured:
   - *bottleneck regime*: `R({e,f}) = max(R(e),R(f))`. A sum of squared
     quadratic terms gives `R({e,f}) = ||q_e + q_f||²`, which for
     `R(e) = R(f) = r` lies in `[0, 4r]` but equals `r` only for a specific
     pair of vectors that never arise; the model's own best case is `2r`
     (`q_e ⊥ q_f`). Measured on the n=7 instance: `R(e)=R(f)=18`,
     `R(e,f)=18` where the model predicts 35.4.
   - *super-additive / jump regime*: `R({e}) = R({f}) = 0` and
     `R({e,f}) = 8` (X5-A8-001). Zero squared norms force zero vectors, so the
     joint value is forced to 0. No redefinition of the "quadric" rescues this:
     the obstruction is algebraic (a squared norm is zero only on the zero
     vector).
   So the **quadratic form itself** is what fails, not merely its composition.
   This is the correct reading of the brief's "QEM collapses a continuous vertex
   with a quadratic potential; a TSP merge commits a combinatorial adjacency":
   the continuous vertex has a *position* whose displacement the quadratic
   measures; a locked edge has no position, only a yes/epsilon commitment.
2. **(P2) additivity + accumulability — FAILS, but only as a consequence.**
   QEM's exactness of accumulation is a *counting identity*: each surviving
   face term is crossed once and re-addressed at the merged vertex's new
   position (D5-A8-001 Lemma). Accumulability therefore requires a **shared
   re-addressable position**. For `R` there is none: when a second edge is
   locked, the first lock's optimal tour is replaced wholesale (the
   re-optimisation is a *discrete* switch between strategy sets), so the
   additive error on the n=7 triple is `-14` (40 vs 54) and the rank-2
   truncation is `+20` (E5-AUX-001), i.e. not additive and not
   "additive-minus-oversubtraction".
3. **A weaker structure does survive and is exact** — the *interface*
   (static-condensation) composition, T5-A8-001. There is a shared
   re-addressable position for a block, just not for an edge; it is the
   block's **ports**, and the exact description is a transmission matrix over
   them. Additivity of error is then exact and is *entrywise in the
   transmission matrix*, not in `R` (L5-A2-003; measured in TRANSFER.md §A2/A9).

## Measured model fits (a8_experiment.py)

Each instance: every feasible disjoint edge pair `(e,f)`, exact
`(R(e), R(f), R({e,f}))` by full enumeration (`n ≤ 8`, 5040 – 20160 tours).
`omega` = least-squares scalar of `R(e) ≈ omega c(e)^2`; the quadratic model is
`R(ef) = omega c(e)^2 + omega c(f)^2 + sigma c(e)c(f)` with `sigma` the
least-squares residual coefficient; "r2_len" is the `R²` of a quadratic fit of
`R(ef) − max(R(e),R(f))` on `(c(e), c(f))`.

| family | instances | pairs | additive exact | max exact | super-additive | quadratic exact | mean rel. error of quadratic | r2_len |
|---|---|---|---|---|---|---|---|---|
| L1 random | 15 | 1800 | 0.593 | 0.694 | 0.728 | **0.000** | **2.63** | 0.30 |
| Euclidean rounded | 15 | 1800 | 0.570 | 0.655 | 0.751 | **0.000** | **2.27** | 0.45 |
| L1 clustered | 15 | 1800 | 0.636 | 0.729 | 0.820 | **0.003** | **1.75** | 0.38 |

Reading: the quadratic-in-length model reproduces **0.0 – 0.3 %** of joint
values exactly and is off by a factor of ~2–2.6 on average. "Additive exact"
is high (57–64 %) but that is dominated by the both-zero pairs (both locks
free) and identical values; the additive *error* where it is not exact is
–18, +2, –14 on the n=7 instance — i.e. both signs occur, as A1 measured
(`I` negative generically, positive on the 4-node family). Neither sign law
holds. `r2_len ≤ 0.45`: edge length alone explains less than half the joint
interaction, so `c` is not the right coordinate for a potential.

## Simplest case with the real numbers (n = 7, L1, `opt = 64`)

```
 0 10  9 19 12 22 20
10  0  1 29 22 32 12
 9  1  0 28 21 31 11
19 29 28  0  7  3 17
12 22 21  7  0 10 10
22 32 31  3 10  0 20
20 12 11 17 10 20  0
```
`e = 06`, `f = 13`, `g = 24`.

| F | `R(F)` | additive prediction | norm-model prediction |
|---|---|---|---|
| `{e}` | 18 | 18 | 18 (fit) |
| `{f}` | 18 | 18 | 18 (fit) |
| `{e,f}` | 18 | 36 | ≥ 0, = 2r at best: 36 |
| `{f,g}` | 38 | 36 | 36 |
| `{e,g}` | 18 | 36 | 36 |
| `{e,f,g}` | 40 | 54 | – (no per-edge fit exists) |

The `{e,f}` row alone kills both models: it is 18, the additive model says 36,
the squared-norm model cannot produce `r` from two vectors of norm `√r`
except by a measure-zero coincidence.

## Why the analogy breaks — precise mechanism

`R(F) = min_{S ⊇ F} c(S) − min_S c(S)`. The min over a **discrete** strategy
set is not differentiable in the "position" of `F`, and there is no map from
`F` to a point in a space where "how much the optimum disagrees" is a
quadratic. Concretely, the feasible-tour family is a **union of locked
classes** `Ω(F) = {S : F ⊆ E(S)}`; locking shrinks the class by intersecting
it with a degree-2 constraint system. That operation is a **meet in a lattice
of subsets**, and the optimum over a meet is the min over an intersection —
`R` measures the depth of that intersection, which is a *max-like* or
*conflict-like* quantity, not a sum of potentials. This is the same mechanism
that E5-AUX-001 calls "a conflict of alternatives", and T5-AUX-001 makes exact
on independent blocks: there `R(F) = 0 ⟺ Π_b c_b(F_b) > 0`, a product of
survival indicators, not a sum.

## What was checked and did not rescue the analogy

| attempt | result |
|---|---|
| additive (`R(e)+R(f)`) | exact on 57–64 % of pairs, wrong by both signs elsewhere (–18 and +38 on individual pairs) |
| max / bottleneck (`max(R(e),R(f))`) | exact on 65–73 % of pairs — the best of the three but still fails on `{f,g}` (38) and the whole triple |
| quadratic in `c(e),c(f)` | 0 % exact, mean relative error ≥ 1.75 |
| rank-2 Moebius | contradicts the measured pair value 38 (rank-2 sum = 20) |
| interface composition (min-plus Schur) | **exact**, but for the *strategy* object, not for `R` (T5-A8-001) |

## Assumptions and scope

Exact integer matrices, distances as generated (L1 exact, Euclidean rounded
half-up), `n = 6..8` full enumeration; 15 instances per family. Family
generators are in `a8_experiment.instance`. No claim about n > 10 or about
LKH-vs-optimum residuals. The "additive exact" fractions are not an estimate
of additivity in the interesting regime — they are dominated by the trivial
pairs; the decisive evidence is the single n=7 table and the 4-node witness.

## Reproducing command

```
.venv/bin/python -m tsp.routes.r5_a8.a8_experiment    # model-fit table
.venv/bin/python -m tsp.routes.r5_a8.a8_contrast      # the n=7 table + norm refutation
.venv/bin/python -m tsp.routes.r5_a8.a8_qem           # QEM algebra + 4-node family
```

## Next concrete step

The failure of (P1) does not rule out an *accurate* (not exact) model with a
different geometry — the interface matrix. Measure whether the **max relative
error of the interface matrix** over a block predicts the loss `F* − opt`
better than edge lengths do (`a8_rank2.py` and A2's HANDOFF have the tooling).

## Review Notes

(unreviewed)
