> **ID COLLISION (2026-12-02).** `C-MG-001` is also used by the *current* M-G block
> ("A": certification / integrality). This file is the *old* Sobolev line ("B").

# C-MG-001 — The Sobolev energy ratio predicts tour quality

> **RETRACTED 2026-12-01 21:35.** The self-test that this record relied on
> **fails**; the arc-length lift is ill-posed (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). Status changed to
> `refuted`; do not build on this record.

- **Type:** Conjecture
- **Route:** M-G
- **Owner:** math-open2
- **Date:** 2026-12-01
- **Status:** refuted
- **Strength:** speculative
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MG2-001, T-MG-004 (normalisation), C-MG2-002

## Statement

For Euclidean point sets with `n` in `5..12`, define over the full tour space
`X_n` the *energy ratio* `q(T) = Q(T)/theta(T)` (D-MG2-001) and the *quality*
`g(T) = L*/c(T)`. Conjecture:

> **(C1)** `q` is an improving function on `X_n`: for every instance and every
> 2-opt move `T -> T'` with `c(T') < c(T)` **and** `n <= 8`, we have
> `q(T') > q(T)` — i.e. `1 - q` is a Lyapunov function for 2-opt descent.
>
> **(C2, weaker, the one to test first)** Across all tours,
> `Spearman(q, g) > Spearman(1/L, g)`… — vacuous: `q` and `1/L` are
> **algebraically related** by `q = Q/theta` and (D-MG2-001(c)) `w = theta/L^2`,
> so `q = Q L^2 / theta^2`... **CONFUSION TO RESOLVE**: `w = theta/L^2` and
> `q = Q/theta`, hence `q = Q/(w L^2)`, i.e. `q` and `Q/L^2` are proportional
> with the tour-dependent factor `1/w`. The conjecture must be stated on `w`
> (the scale-free energy per unit squared length), NOT on `q`. **CORRECTED
> STATEMENT BELOW.**

**(C1')** `w(T) = theta(T)/L^2 = (n-1)/L - 1` is a *strictly monotone
increasing function of `1/L`*, hence **exactly** rank-equivalent to `L`: it
carries **zero** information beyond the tour length. Any score built purely on
`theta` is therefore a re-parametrisation of `L` and cannot be a separate
predictor. This is a *proved* negative statement about that particular
combination (`Q` alone is not implied to be so).

**(C2')** The genuinely new quantity is `Q` itself (via the identity
`Q = (S - N_2)/L`): conjecture: for tours in the near-optimal band
`L <= 1.05 L*`, `Q(T)` explains improvement directions of 2-opt that `L` does
not, i.e. `P(worse L, better Q) > 0` in that band, and a `Q`-guided
2-opt preference order reaches `L*` in fewer improving moves than `L`-greedy.

## Assumptions

Euclidean point sets, `n <= 12` exhaustive, no ties.

## Motivation

The only way a scale-free energy can be more than `L` in disguise is if the
`Q`-dependence survives: `q = Q/theta` and `Q = (S - N_2)/L` make this a
question about the polar moment `S - N_2` of the arrival map.

## Derivation

Algebra above: `w = theta/L^2 = (n-1)/L - 1` is injective in `L`, so any
functional of the form `f(w)` is a monotone function of `L`. This is why (C1')
is a theorem, not a conjecture (it is D-MG2-001(c) restated) — it is recorded
here because it **kills** the natural hope "an energy restricted to the
optimal level distinguishes good tours" for the `theta`-part.

## Evidence

**None yet.** The designed experiment (`tsq/routes/mg_open/exp1_sobolev.py`,
file exists but was never run to completion; long job stopped per instruction)
computes on n = 5..12, 3 seeds, exhaustive tour spaces: `Spearman(L,Q)`,
`Spearman(L, q)` and `Spearman(L, Q/L)` — predicting the last to be the only
non-degenerate one.  Expected runtime: n=11 approx 1.8e6 tours x 3 seeds
(exhaustive) — reduce to n<=10 plus sampled for n=11,12.

## Counterexamples

None searched.

## Status

(C1') proved (algebra). (C2') conjecture with a stated experiment whose result
does not exist yet. 2026-12-01.

## Dependencies

D-MG2-001, T-MG-004.

## Implications

If (C2') holds, `Q` is a *geometric* 2-opt priority score: cheap (O(1) update
per move) and independent of cost-only heuristics. If it fails, M-G's negative
result is: **the Sobolev representation of a tour explains length and nothing
else** — a clean and useful "what this fails to explain" paragraph.

## Open Questions

1. Run `exp1_sobolev.py` (reduce to n<=10 + sampled n=11,12) and fill Evidence.
2. Does (C2') hold with `Q` replaced by the *tour's* polar moment `S - N_2`?
   (These differ by the factor `1/L`; same experiment answers both.)

## Review Notes

(unreviewed.)
