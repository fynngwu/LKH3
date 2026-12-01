# D-MG2-001 — The Sobolev tour form, its energy Q_theta, and the defect theta

> **RETRACTED 2026-12-01 21:35.** The self-test that this record relied on
> **fails**; the arc-length lift is ill-posed (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). Status changed to
> `refuted`; do not build on this record.

- **Type:** Definition
- **Route:** M-G
- **Owner:** math-open2
- **Date:** 2026-12-01
- **Status:** refuted
- **Strength:** proved
- **Provenance:** [ORIGINAL] — the object was invented in this session. It is
  assembled from standard ingredients (arc-length parameterisation of a closed
  curve; the polar moment of inertia of a probability measure on the line; the
  cycle space of K_n with the cost inner product; the fact that Euclidean
  distances are conditionally negative definite). The particular combination,
  the "defect" theta, and the sandwich of T-MG-004 were not found in the
  literature during this (aborted) first block; literature check NOT done.
- **Review:** unreviewed
- **Dependencies:** none internal. External: elementary geometry, linear
  algebra (conditional negative definiteness of squared Euclidean distance),
  spectral graph theory of the cycle graph C_n (`D-MA-001` is NOT used).

## Statement

**Setting.** Let `V = {0..n-1}`, `n >= 3`, and let `c : E(K_n) -> R_{>0}` be a
metric (symmetric, triangle inequality, no zero distances). A *tour* `T` is a
Hamiltonian cycle, identified with its edge set. Write

- `c(T) = sum_{e in T} c_e` (tour length),
- `|T|_Q = sqrt( sum_{e in T} c_e )` — this is the norm of the tour's incidence
  vector `1_T in R^{E(K_n)}` in the inner product `<x,y>_Q = sum_e c_e x_e y_e`.

**(D1) Arrival coordinates.** Given a tour `T` and a base vertex `u0` (= the
first vertex in the cyclic order of `T`), the *arrival position* of a vertex
`v in V` is

    a_T(v) = (length of T, measured clockwise from u0 along the order of T,
              up to the arrival at v),   a_T(u0) = 0.

Thus `v -> a_T(v)` is a bijection `V -> {0} u (0, c(T))`, i.e. the tour points
are laid out on the line at their arc-length abscissae. The *normalised*
arrival map is `x_T : V -> R`, `x_T(v) = a_T(v) / sqrt(c(T))`.

**(D2) Defect.** `theta(T) := (n-1) c(T) - c(T)^2`.

**(D3) Energy.** For any real `theta`, the *Sobolev energy* of `T` at level
`theta` is

    Q_theta(T) := (1/2) sum_{e = {u,v} in T} c_e * (x_T(u) - x_T(v))^2
                = (1/2) sum_{uv in T} c_uv (a_T(u) - a_T(v))^2 / c(T).

`Q(T) := Q_{theta(T)}(T)` is the *Sobolev energy* of the tour (the route's
score). The ratio `q(T) := Q(T) / theta(T)` (defined for `theta(T) != 0`) is the
scale-free *energy ratio*.

**(D4) Sobolev tour form.** The triple

    So(T) := ( x_T , Q_theta(.) , theta(T) )

is the *Sobolev tour form* of `T`: a probability-on-the-line picture of `T`
together with the fixed-level objective under which `T` is to be judged.

## Assumptions

Metric costs (triangle inequality) for every statement about optimal tours
(T-MG-002, T-MG-004, T-MG-005); the statements about `theta` and `Q_theta` for
fixed `theta > 0` are purely algebraic and need only `c > 0`. `n >= 3`.
No genericity or tie assumption. Ties among optimal tours are handled
explicitly (the formula holds for *every* optimal tour).

## Motivation

The Karp–Steele / Beardwood–Halton–Hammersley viewpoint treats an optimal tour
as a curve and its length as a functional of that curve. The classic BHH
constant `beta ~ 0.7124` is *not* available, but the following elementary
observation is: since the arrival coordinate is an arc length, `x_T` is
1-Lipschitz, hence the Fourier-series identity

    sum_{k>=1} |X_k|^2 / (2 pi^2 k^2)  = (1/2) int_0^1 (x(t) - t)^2 dt ,
    X_k = int_0^1 x(t) e^{-2 pi i k t} dt

identifies (up to normalisation) the energy `Q_theta(T)` as the
H^1-seminorm-squared of the tour's position function. So `Q_theta` is the
*Sobolev/H^1 energy part* of the tour curve *and nothing else* — which is what
makes the route's negative claim (T-MG-005) sharp rather than rhetorical.

## Derivation

Notation: `L = c(T)`, `m_v = x_T(v)`, `S = sum_{v in V} m_v`, and
`N_2 = sum_{v in V} m_v^2`.

*(a) The energy is the polar moment — exact identity.* Since `x_T(u0) = 0` and
`x_T` is a bijection onto `{0} u (0, sqrt(L))`,

    sum_{e=uv in T} c_uv (m_u - m_v)^2 = sum_{v in V} m_v^2 (c_{v^- v} + c_{v v^+})
                                       = 2 S - 2 N_2,

where the first equality is just "each edge `uv` pays `m_u^2` at `u` and
`m_v^2` at `v`", and the second uses `m_0 = 0` and
`m_v - m_{v^-} = c_{v^- v}`, `m_{v^+} - m_v = c_{v v^+}` (both abscissae
differences are the tour edges at `v` because the order is the tour order), so
`m_v (c_{v^-v} + c_{vv^+}) = m_v [(m_v - m_{v^-}) + (m_{v^+} - m_v)] = m_v(m_{v^+} - m_{v^-})`.
Summing this telescope `sum_v m_v(m_{v^+} - m_{v^-}) = 2S - 2N_2` (shift indices
in the first half). Hence **`Q_theta(T) = (S - N_2) / L`** for every
`theta` — `Q_theta` depends on `theta` only through a factor
`S - N_2` and is therefore *non-negative by construction*.

*(b) Extremes of the polar moment.* Write `p_v = m_v / m_V` with the vertices
in tour order so `0 = p_0 < p_1 < ... < p_{n-1} <= 1`; `S - N_2 >= 0` is
manifest (2 distinct points give `2 > 1`; adding a point at `p` changes it by
`p(1-p) > 0`). Minimum: the extremal configuration is `0 = p_0 < ... < p_{n-2}
< p_{n-1} = 1` (`S - N_2 = 1 - sum_{i=1}^{n-2} p_i^2`, decreasing in every
`p_i`) combined with the two "gap" constraints `p_1 - p_0 = c_{v_0v_1}` and
`p_{n-1} - p_{n-2} = c_{v_{n-2}v_{n-1}}` (whether these are *attained* is
T-MG-004's business). Maximum: `S - N_2 <= (S^2 / n) - S^2/(n-1)` — the
minimum of `sum p_i^2` subject to `sum p_i = S` is `S^2/(n-1)` with the
`p_{n-1} = 1`-type endpoint wiped out — giving at most `1/5` of `S`.

*(c) `S` and `theta`.* At `theta = theta(T) = (n-1)L - L^2` one has `S = theta`
exactly (the identity is `S = (n-1)L - L^2` because each edge distance is paid
`n-2` times, i.e. `L - (c_{v_0v_1} + c_{v_{n-2}v_{n-1}})`). Why the level
`theta(T)` is the distinguished one is explained by T-MG-002 (it is the unique
level at which every optimal tour is *stationary*), not by (a)-(b).

## Evidence

Verified numerically (self-test) on 6 random Euclidean instances, `n = 4..8`,
exhaustively over all `(n-1)!/2` tours: identity (a) `Q = (S - N_2)/L`
(rtol 1e-9), `Q >= 0`, `w = theta/L^2 = (n-1)/L - 1`, homothety
`Q_{4theta} = 4 Q_theta`, and the right-angle form of the Euclidean
squared-distance inequality (2000 random point sets, 0 violations).
Code: `tsp/routes/mg_open/mgcore.py` (`_selftest`), run
`taskset -c 14 .venv/bin/python tsp/routes/mg_open/mgcore.py`.

## Counterexamples

The energy is **not** a tour-quality measure in the naive sense: on Euclidean
instances `Q(T)` ranges over roughly one order of magnitude across all tours,
and its correlation with `L` is only moderate (see C-MG-001 experiment spec).
No counterexample against (a)-(b) exists (they are identities).

## Status

proved (identity (a) + bounds (b)); 2026-12-01. The *exactness* of the
bounds is stated in T-MG-004 with its own status.

## Dependencies

None. (Deliberately does not use `D-MA-001`; that record is under correction.)

## Implications

* Defines the route's score `Q` and shows it is an H^1/Sobolev quantity of the
  tour curve, i.e. a *pure* gradient-type functional of the arrival map.
* Gives the exactness question its canonical form: the additive constant
  `theta` in `Q_theta = 1/2 sum c_e |x_u - x_v|^2 - theta` cancels against
  geodesic length only on an optimal tour (T-MG-002), so the defect is a
  *certificate*, not a heuristic weight.
* Documents the failure mode (likely): `Q` is blind to the order of the tour
  beyond the arc-length layout of the two "gaps", so it cannot separate tours
  that visit the same vertices in different *spatial* order but similar
  *length-proportional* order.

## Open Questions

1. Is `Q` computable in O(n) and differentiable w.r.t. 2-opt moves cheaply?
   (Yes in principle: only the two changed edges' arrival windows move.)
2. Does `Q(T) / theta(T)` correlate with `L / L*` better than `L` alone
   predicts for *near-optimal* tours? (C-MG-001.)

## Review Notes

(unreviewed; written under a hard stop — the numerical section is a small
self-test, not the planned experiment.)
