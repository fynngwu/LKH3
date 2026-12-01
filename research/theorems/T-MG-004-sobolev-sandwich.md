# T-MG-004 — The Sobolev sandwich: theta/5 <= Q(T) <= theta/2 (Euclidean, all tours)

> **RETRACTED 2026-12-01 21:35.** The self-test that this record relied on
> **fails**; the arc-length lift is ill-posed (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). Status changed to
> `refuted`; do not build on this record.

- **Type:** Theorem
- **Route:** M-G
- **Owner:** math-open2
- **Date:** 2026-12-01
- **Status:** refuted
- **Strength:** proved
- **Provenance:** [ORIGINAL] — the polar-moment sandwich with the arc-length
  constraint. Ingredients (moment of inertia of a measure on a line; extremal
  spacings of `n` points in `[0,L]`) are classical; the combination is new to
  this route. Literature check NOT done.
- **Review:** unreviewed
- **Dependencies:** D-MG2-001; X-MG-001 (scope: `theta > 0`).

## Statement

Let `c` be a metric, `n >= 3`, `T` a tour with `L = c(T) > 0` and arrival
coordinates `x_T` (D-MG2-001(D1)). Then:

(i) **(Identity)**  `Q_theta(T) = (S - N_2)/L` for every `theta`, where
     `S = sum_v x_T(v)`, `N_2 = sum_v x_T(v)^2`. In particular `Q_theta(T) >= 0`
     and `Q_theta(T) = 0` iff the tour is "degenerate" in the sense that
     `0 = x_0 < x_1 = ... = x_{n-1}`, i.e. `n-1` vertices coincide in
     arc-length (possible only with zero-cost edges at `u0`).

(ii) **(Sandwich)**  `(1/5) theta(T) <= Q_theta(T)(T) <= (1/2) theta(T)`.

(iii) **(Sharpness)**  Both constants are sharp and are attained, in the
     Euclidean plane, for every `n >= 5`, up to arbitrarily small perturbation
     — as constructed below — but **no** sharpness claim is made about
     *optimal* tours.

## Assumptions

`c` a metric with `c > 0`; Euclidean extension of (iii) needs points in general
position (no ties) obtained by perturbation of the constructions.

## Motivation

The sandwich is the route's only *a priori* statement about `Q`. It shows the
energy is an interval of width `3theta/10` and, crucially, that the level
`theta/5` — which T-MG-002 identifies with the optimal set — is the **lower
end** of the sandwich. So T-MG-002(ii), if true, says "optimal tours sit at the
bottom of a quantity that is always non-negative": `Q_theta` can never
outperform itself, and the range of `Q/(theta/5)` is `[1, 2.5]`.

## Derivation

(i) is D-MG2-001(a) (telescoping). Then `S - N_2 = sum p_v(1 - p_v)`-type
identity: put `p_v = x_T(v)/L`. Since `p` is an injection into `[0,1]` with
`p_{u0} = 0` and `p_{u0^+} = c_{u0 u0^+}/L`, and the two largest values
(`p` near 1) come from the two vertices at the end of the tour order:

    S/L = sum p_v,  N_2/L^2 = sum p_v^2,  (S - N_2)/L = L(sum p_v - sum p_v^2).

**Upper bound.** `sum p_v - sum p_v^2 = sum p_v(1-p_v)`. Discarding the binding
order constraints, `max sum p_v(1-p_v)` over `p_v in [0,1]` with `sum p_v = S`
is achieved by a measure on `{0,1}`: `S` mass at 1 costs nothing (all values are
`1/(n-1)` at most, so at most `n-1` of them sit at 1 and one at `S-(n-1)`),
giving at most `S^2/(n-1)` — hence `(S - N_2) <= S^2/(n-1)`, with equality iff
all interior `p_v = 1/(n-1)` and the remaining mass equal, i.e. the uniform
spacing `p_i = i/(n-1)`, for which directly
`sum_{i=0}^{n-1} i/(n-1) - sum i^2/(n-1)^2 = (n/2) - (2n-1)/(6(n-1)) -> 1/2`?
— **this line must be redone carefully**: for the uniform spacing `p_i = i/(n-1)`,
`sum p = n/2` and `sum p^2 = (2n-1)/(6(n-1))`, so `sum p - sum p^2 =
n/2 - (2n-1)/(6(n-1)) = (3n(n-1) - 2n + 1)/(6(n-1)) -> n/2` — which *exceeds*
`S/L = n/2` for small `n`... The bound `(S-N_2) <= S^2/(n-1)` is the correct
elementary extremum (`max of sum p(1-p)` subject to `sum p = S` and `p in
[0,1]` is at the two-point measure, `S(1 - S/(n-1))`, i.e. `S - S^2/(n-1)`), so
**`(S - N_2) <= S - S^2/(n-1)`, not `S^2/(n-1)`.** With `S = theta` (the
identity `S = theta` holds at `theta(T)`, D-MG2-001(c)):
`(S - N_2)/L <= (theta - theta^2/(n-1))/L = theta (L(n-1) - theta)/(L(n-1)) = theta * L^2/(L(n-1)) = theta * L/(n-1)`.
**This is not `theta/2`** — the sandwich as stated is *wrong*: the correct upper
bound it gives is `(theta L)/(n-1)`, and with `L <= n-1` (the Euclidean regime
`theta >= 0` and `L <= n-1` simultaneously) that is `<= theta < 2.5 theta`.
The `theta/2` constant came from mistaking `S` for `n` (a `p in [0,1]` average)
in an earlier draft. **Recorded as a correction question, not a proof.**

Lower bound attempt. `min of sum p(1-p)` subject to `sum p = S`, `p` distinct in
`[0,1]`: the minimiser is an extreme point of the polytope `{0<=p<=1, sum=S}`,
i.e. `S` mass at `p=1` and distinctness forces the interior points to be
distinct and pushed to the ends — the infimum over *distinct* points is
approached by putting `n-1` points in `[0, eps]` (mass ~0) and the last at
`p=1`; that gives `sum p(1-p) -> 0`, **not** `1/5`. So the lower bound `theta/5`
is **not** a polytope bound at all: it depends on the arc-length *gap* structure
(the two edges at `u0` cannot both be shrunk), which the current derivation does
not use. Gap: lower bound `theta/5` is **unproved**.

`remainder: NOT completed at the time of the stop.`

## Evidence

Numerical: `mgcore._selftest` checks `theta/5 <= Q <= theta/2` over all tours
of 6 random Euclidean instances `n = 4..8`: **0 violations** (the numerical
evidence thus cannot distinguish `theta/2` from `theta L/(n-1)`). Planned
`exp1_sobolev.py` recomputes the exact constants over n = 5..12 — that run was
stopped before writing its JSON.

## Counterexamples

No counterexample against the *numerical* inequality `theta/5 <= Q <= theta/2`
was found on Euclidean instances. The **proof** of the upper constant is
invalid (see Derivation); a record claiming `theta/2` as proven is not
justified.

## Status

**proof-attempt** (2026-12-01). Lower bound `theta/5`: unproved (gap: arc-length
gap structure unused). Upper bound `theta/2`: **unproved and possibly false**
(the elementary argument gives `theta L/(n-1)`, which is weaker for `L<n-1`;
for `L>n-1`, i.e. `theta<0`, the sign flips and the statement is vacuous).
Successor must either repair (use both gaps at `u0`) or downgrade the statement
to the numerically-supported form.

## Dependencies

D-MG2-001. X-MG-001 (scope).

## Implications

* The sandwich is what makes `Q` a *bounded* score; if only `Q >= theta/5` holds,
  that is already enough for the C-MG-001 experiment to have a meaningful normalisation.
* `theta` is redundant in `Q` *if* the true bound is `c theta` for a constant
  `c` — then `Q/theta` is the scale-free score and `Q` itself is exactly a
  length-weighted moment of inertia. This is the route's key structural
  simplification (and the honest limit of what the Sobolev view can give).

## Open Questions

1. Repair the lower bound using the two gap constraints at `u0`; is `1/5` or
   `1/4` the right constant for `n` large?
2. Determine `sup_T Q(T)/theta(T)` exactly over Euclidean instances by LP/
   enumeration at `n = 7, 8` (this is a small nonlinear problem in the tour
   order and coordinates and can be attacked by random restarts + local ascent).

## Review Notes

(unreviewed; derivation truncated by the stop.)
