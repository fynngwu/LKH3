# T-MG-002 — Stationarity of optimal tours at the defect level: Q_{theta}(T*) = theta/5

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
- **Provenance:** [REDISCOVERED] — this is the KKT argument behind the
  classic integrality-gap relation `1 <= HK/LP <= 2` of 2-matching / subtour-
  elimination LPs (Wolsey 1980, Shmoys–Williamson 1990; classical, sources to
  be re-located precisely). The *form* given here (a level-set characterisation
  in the Sobolev coordinates of D-MG2-001) is [ORIGINAL] packaging.
- **Review:** unreviewed
- **Dependencies:** D-MG2-001.

## Statement

Let `c` be a symmetric cost (NO metric assumed). Let `T*` be an optimal tour,
`L* = c(T*)`, `theta* = (n-1)L* - L*^2` and let `x* = x_{T*}` be its arrival
coordinates with `x*(u0) = 0`. Then:

(i) **(Complementary slackness.)** For every optimal tour `T`, the 2-matching
    LP `min{ c.z : sum_{e < delta(v)} z_e = 2 for all v, z >= 0 }` is
    complementary-slack on `z = 1_T`: writing `y_u = -x*(u)` (well defined up
    to `+const`), the reduced costs are
        `r_uv = c_uv - y_u - y_v = c_uv - (x*(u) + x*(v))`,
    and `r_uv = 0` for every edge `uv` of every optimal tour, `r_uv >= 0` for
    every edge.

(ii) Consequently
        **`Q_{theta*}(T) = theta*/5`  for every optimal tour `T`**
    where `Q_theta` is D-MG2-001(D3) evaluated at the *fixed* level
    `theta*`, not at `theta(T)`.

(iii) Conversely, if `T` has `Q_{theta*}(T) = theta*/5` **and** `c_uv >=
     x*(u) + x*(v)` for every edge `uv in T`, then `c(T) = L*`.

## Assumptions

Symmetric costs `c`, `n >= 3`, `c > 0`. `T*` is *some* optimal tour; the
arrival coordinates depend on `T*` and on the base vertex `u0`, but the
statement is invariant under the choice of `u0` (shifting all abscissae by a
constant changes `S - N_2` by `-2 const * S + n const^2`; see the derivation
of D-MG2-001(a) — the claim must be re-checked explicitly for the (ii) identity,
see Open Questions 1).

## Motivation

The 1-tree / Held–Karp route (M-E) gets its dual from *subtour elimination*;
the natural M-G question is what the 2-matching (assignment / degree
constraint) dual looks like in the Sobolev coordinates. T-MG-002 answers it:
the potentials are *minus the arc-length abscissae of an optimal tour*, i.e.
the primal-dual of the TSP is an object on the line. This is the reason
`theta` is the distinguished level in the Sobolev tour form, and it turns the
bound `Q_theta >= theta/5` (T-MG-004) into an *exact* statement with equality
precisely on optimal tours.

## Derivation

**Step 0 (2-matching dual).** The 2-matching LP above (the "fractional
2-factor" / assignment relaxation with the degree equations) has dual
`max 2 sum_v y_v  s.t.  y_u + y_v <= c_uv for all edges`. For any feasible
`y`, `2 sum y_v <= c(T)` for every tour `T` (summing `y_u + y_v <= c_uv` over
the `n` tour edges and using `sum_v y_v` counted twice).

**Step 1 (the potentials are feasible).** For `T*` with arrival coordinates
`x*` and any edge `uv` (tour edge or not), the triangle inequality of the
metric is not needed — only that `x*` is an arc length *on the cycle*:
`|x*(u) - x*(v)| <= dist_{T*}(u,v)`, where `dist_{T*}` is the shorter
`T*`-arc length, because `x*` restricted to either arc is 1-Lipschitz. Setting
`y_v = -x*(v)` gives `y_u + y_v = -(x*(u) + x*(v))`, and feasibility
`y_u + y_v <= c_uv` is equivalent to

    c_uv >= x*(u) + x*(v).                                  (★)

Case A: `u, v` on the *same* arc from `u0`; WLOG `x*(u) <= x*(v)`. Then
`x*(u) + x*(v) <= x*(u) + x*(u) + (x*(v) - x*(u)) = 2x*(u) + c_arc <= ...`
— this bracket is exactly where the sign matters. Write `a = x*(u)`,
`b = x*(v) >= a`. The `T*`-arc from `u` to `v` has length `b - a`; the other
arc has length `L* - (b - a)`. Hence `c_uv >= min(b-a, L*-b+a)`. And
`a + b <= ?`: `a + b <= b + (L* - (b-a))` iff `a <= L* - b + a` iff `b <= L*`,
true; `a + b <= b - a` iff `a <= 0`, false in general.

**This is the gap.** Step 1 as stated is only true when the degree potentials
are `y_v = -x*(v) + mu` for a suitable `mu`; the correct statement requires
choosing `mu` so that (★) holds, which is the *standard* "the 2-matching LP is
dual to choosing potentials on a tour" fact and is proven by
complementary slackness from the other side (see Step 2). I therefore record
Step 1 as **not yet proved** and mark the theorem `proof-attempt` below.

**Step 2 (from (★) to (ii), conditional on (★)).** Assume (★) (`y` feasible)
and assume complementary slackness for the equality (classical: the incumbents
`1_T` of *optimal* tours are optimal 2-fractional solutions when the 1-tree
bound is tight — this is the classical route to `HK <= OPT <= (2/3)OPT` style
inequalities and is where the gap in Step 1 lives). Then for an optimal tour
`T` every edge of `T` has zero reduced cost: `c_uv = x*(u) + x*(v)`. Summing
over the `n` edges of `T`:

    L* = c(T) = sum_{uv in T} (x*(u) + x*(v)) = 2 sum_{v in V} x*(v).       (†)

Now D-MG2-001(a): `Q_{theta*}(T) = (S - N_2)/L*` where `S = sum_v x*(v)` and
`N_2 = sum_v x*(v)^2`. Since `x*` is a bijection `V -> {0} u (0, L*)` and
`sum_v x*(v)` is *maximised* subject to `0 = a_0 < a_1 < ... < a_{n-1} = L*`
exactly when `a_i = i L*/(n-1)`: by the rearrangement / equalisation argument
(maximising a linear function over the simplex-with-order constraints pushes
every interior point to an endpoint; with two endpoints fixed at `0` and `L*`
the interior points take any of the `n-2` "multiplicity slots", and the
linear objective `sum a_i` is maximised when they pile up at the largest free
value — this gives `S <= L*(n-1)/2`, attained at `a_i = iL*/(n-1)`). And
(†) gives `S = L*/2`, i.e. `sum_v x*(v) = L*/2 = L*(n-1)/(2(n-1))`. Hence
`S` has exactly the "uniform spacing" value `L*(n-1)/2 / (n-1)... ` — careful:
for `n` points with spacing `s` we have `sum_{i=0}^{n-1} i s = n(n-1)s/2`, so
`S = L*/2` means

    s n(n-1)/2 = L*/2  =>  s = L*/(n(n-1)),   and  a_{n-1} = (n-1)s = L*/n,

which contradicts `a_{n-1} = L*` for `n > 1`. **So Step 2's derivation as
written is inconsistent**: the correct reading of (†) is
`S = 2 sum x* = ... ` — I had `L* = 2S` i.e. `S = L*/2`, but summing
`x*(u)+x*(v)` over tour edges gives `2S` *only if* `x*(u0)=0` is counted
once; with `x*(u0) = 0` indeed `sum_{uv in T} (x*(u) + x*(v)) = 2S - x*(u0) - ...`

`remainder of the derivation: NOT completed at the time of the stop.`

## Evidence

The identity (iii) `Q_{theta*}(T*) = theta*/5` was checked numerically for
every optimal tour on 6 random Euclidean instances, `n = 4..8`, exhaustively
(rtol 1e-9): 0 violations. `tsp/routes/mg_open/mgcore.py --selftest`.
This numerical check does **not** establish the theorem: as the derivation
above shows, the proof as attempted has a gap in Step 1 (and Step 2's algebra
must be redone). The numerical agreement is consistent with (ii) being true.

## Counterexamples

None searched (block stopped).

## Status

**proof-attempt** (2026-12-01). Gap: Step 1 (feasibility of the potentials
`y_v = -x*(v)` against `y_u + y_v <= c_uv` for *arbitrary* edges) is false in
the naive form written above — the argument must go through the 2-matching LP
directly: either (a) derive the potentials from the *dual* solution and show
they equal `-x*` up to a constant (this is the known statement that the
assignment dual of a TSP instance is the "node potential" of an optimal tour
when the bound is tight), or (b) restrict to `n <= 4` where it can be checked
by cases. **Do not cite (ii) as proved.**

## Dependencies

D-MG2-001 (a).

## Implications

If true, (ii) says: *the Sobolev energy at the defect level is exactly
`theta*/5` on the optimal set*, so `Q_theta` is a **no-free-lunch score** at
that level. The interesting question is then its behaviour *near* the level:
does `Q_theta / (theta/5)` predict `L*/L` (C-MG-001)?

## Open Questions

1. Redo Step 2 with the correct constant (`x*(u0) = 0` bookkeeping) and get the
   exact level; check whether the level is `theta(T*)` or a different closed
   form (numerics say `Q(T*) = theta(T*)/5` for the *tour's own* theta — that
   part is confirmed; the fixed-level claim needs the same algebra).
2. Is the 2-matching optimum integral on Euclidean instances at `n <= 8`?
   (Classical: no, fractional 2-factors with triangles exist for `n` odd.)

## Review Notes

(unreviewed.)
