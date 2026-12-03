# E5-AUX-001 — Compression-error interactions are bimodal on clustered geometry and spread on generic Euclidean data: joint locks are either redundant (bottleneck) or strictly super-additive, rarely in between

- **Type:** Empirical finding (exact computation, small n)
- **Route:** AUX (Lead)
- **Owner:** lead
- **Date:** 2026-12-03 (Round 5)
- **Status:** numerically-supported (preliminary; 4 instance families, n = 6..8)
- **Strength:** numerical (exact ground truth, but a small sample)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed (AUD-V-5-* candidate)
- **Dependencies:** D5-A1 (compression error, in flight), `tsp/mathtools/coarsen.py`

## Statement

Let `R(F) = min{c(S) : S tour, F ⊆ S} − opt` and, for two disjoint edges with
`Σ = R(e)+R(f) > max = max(R(e),R(f))`, define the *interaction position*

    α(e,f) = (R({e,f}) − max) / (Σ − max)  ∈ [0, ∞).

`α = 0` means the joint loss equals the larger single loss (pure **bottleneck**:
the two locks are redundant because one alternative optimum avoids both);
`α = 1` is additivity; `α > 1` means the joint lock costs **more than the sum**.
`α` is **bimodal**: most pairs sit at `α = 0` or `α ≥ 1`, with few in between.

| family | pairs | mean α | median α | `α = 0` | `0 < α < 1` | `α ≥ 1` | max α |
|---|---|---|---|---|---|---|---|
| exact-Euclidean integer | 777 | 0.708 | 0.533 | 27 % | 40 % | 32 % | 7.55 |
| L1 random points | 540 | 0.696 | 0.581 | 32 % | 34 % | 34 % | 13.50 |
| L1 clustered (3 clusters) | 351 | 3.142 | 1.000 | 36 % | 6 % | 59 % | 53.00 |
| random triangle-satisfying integer metric | 435 | 0.556 | 0.500 | 43 % | 19 % | 38 % | 3.00 |

**Honest reading.** The bimodality is strong on clustered L1 (95 % of pairs at an
endpoint, only 6 % strictly between) and clearly present on random integer
metrics (81 % at an endpoint), but **not** on generic Euclidean points, where the
distribution is spread (27 / 40 / 32). So the phenomenon is real and instance-
family-dependent: clustering sharpens it. The claim is *not* "compression error
is always bimodal"; it is "on clustered geometry the joint loss is either
redundant or super-additive, and the additive middle is nearly empty".

## Simplest exact case (all numbers checked against full enumeration)

Metric from an L1 point set, `n = 7`:

```
     0  10   9  19  12  22  20
    10   0   1  29  22  32  12
     9   1   0  28  21  31  11
    19  29  28   0   7   3  17
    12  22  21   7   0  10  10
    22  32  31   3  10   0  20
    20  12  11  17  10  20   0
```

`opt = 64`. With `e = 06`, `f = 13`, `g = 24`:

| F | optimum containing F | `R(F)` |
|---|---|---|
| ∅ | 64 | 0 |
| `{e}` | 82 | 18 |
| `{f}` | 82 | 18 |
| `{g}` | 82 | 18 |
| `{e,f}` | 82 | **18** (= max, α = 0) |
| `{e,g}` | 82 | **18** (α = 0) |
| `{f,g}` | 102 | **38** (α = 20/18 = 1.11, super-additive) |
| `{e,f,g}` | 104 | **40** (between max 18 and sum 54) |

The triple is instructive: two of its three pairs are pure bottleneck, one is
super-additive, and the triple itself is neither — so the pairwise table does
not determine the joint value.

**Exact Moebius coefficients of this instance** (all six edges + the triple,
computed by `locked_min_ports` and cross-checked by enumeration):
`m(e) = m(f) = m(g) = 18`, `m(ef) = m(eg) = −18`, `m(fg) = +2`, `m(efg) = +20`.
The third-order coefficient is **+20**, and the rank-2 truncation at `{e,f,g}`
gives `18+18+18−18−18+2 = 20`, which is *below* the already-observed pair loss
`R(f,g) = 38`. A rank-2 model is therefore not merely imprecise here: it
contradicts a measured value of order 2. (A single triple does not refute every
nonlinear rule on pairwise data — that needs two labelled triples with identical
singleton and pair tables and different triple losses. See the next steps.)

Cross-check: every value in the table above was recomputed by full tour
enumeration (`locked_min`) as well as by the ports DP (`locked_min_ports`);
all agree (7 values, `n = 7`, no exceptions).

Two earlier exact families (both verified in `tsp/mathtools/coarsen.py`):
Manhattan rectangle `R(diagonal) = 2·min(a,b)` with all sides free, and the
4-node family `c01 = c23 = a`, others `b`, where every single edge has `R = 0`
while `R(e,f) = 2(b−a)⁺` — there `α` is undefined (both singles are 0) but the
interaction is strictly positive, so "free individually, expensive jointly" is
the same phenomenon in its extreme form.

## Why this matters for Q1

A QEM-style answer needs an *accumulable* loss: a per-constraint quadratic form
whose sum is the joint loss. The data say the joint loss is usually **not** a
sum of parts: it is either a **max** (redundant locks, the common case on
clustered geometry) or **more than the sum** (the two locks are jointly
incompatible with every near-optimal structure). Both regimes appear in the same
instance at the same scale, so no single additive or max-plus form can be
globally correct; the interesting question is whether the *regime* is decidable
locally.

## Assumptions and scope

Exact integer costs as given; distances are not re-rounded; `n ≤ 8` with full
enumeration cross-checks, so the values are exact, not sampled. The rates are
from 12 instances per family — enough to see the shape, not enough for a
distributional claim. The `α` normalisation is undefined when both singles are
`0`; those pairs are excluded (they are the `R(e)=R(f)=0` case).

## Reproducing command

The measurement script is `tsp/routes/r5_aux/alpha_bimodality.py`
(`.venv/bin/python -m tsp.routes.r5_aux.alpha_bimodality`); it regenerates the
table above. The instance in the table is hard-coded in the same file and is
re-checked against full enumeration at import time.

## Next concrete steps

1. Triples: the same `α` on `|F| = 3` (mask too strict in the first run; use
   n = 10..14 with the ports DP and disjointness only on the edges of a fixed
   tour).
2. Decide whether the regime is locally decidable: for each pair, is `α = 0`
   predictable from the two alternatives that witness the individual losses
   (do they avoid both edges)? Test the predictor "R(ef) = max ⟺ some single
   tour realises both individual losses".
3. If the regime is decidable, the accumulable object is not a quadratic form
   but a **bottleneck/maximal-conflict structure** — hand this to A1 as the
   representation hypothesis worth testing.

## Correction history

- 2026-12-03 (same day, before any route used the number): the `{f,g}` row read
  "100"; the true best tour containing `{f,g}` is **102** with `R = 38`. Caught by
  the external advisor (consultation C1) via an independent hand computation and
  re-verified here by full enumeration. The quoted sentence was
  "| `{f,g}` | 100 | **38** (> 18+18−0, α = 1.11) |".
- 2026-12-03: the 4-node family's "every single edge has `R = 0`" was published
  without the sign condition; the correct statement requires `b > a`
  (`R = 2(a−b)` for the `a`-edges when `b < a`).
- 2026-12-03: an earlier draft claimed the Manhattan rectangle refutes additivity.
  It does not: for `0 < a < b`, `R(AB, AC) = 2a = R(AB) + R(AC)` is *value
  additive* even though no optimal tour contains neither. Additivity is refuted by
  the 4-node family and by the `{f,g}` pair above, not by the rectangle.

## Correction history (continued 2026-12-03, after AUD-V-5-001)

- Title narrowed: the audit noted "bimodal" overreached, since 40 % of generic
  Euclidean pairs fall strictly between the extremes. The file name is kept
  (IDs and paths are permanent); the H1 now states the scope.
- `R` was never defined in the earlier text as an *integer compression loss*;
  under a probability reading `R = 2·min(a,b)` is impossible. Definition added
  in the header of `E5-AUX-001`'s statement via D5-A1: `R` is an unnormalised
  additive cost difference, never a probability.
