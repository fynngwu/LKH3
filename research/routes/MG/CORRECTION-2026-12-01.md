# Correction notice (M-G, 2026-12-01 21:35) — RETRACTION of the Sobolev tour form

**Trigger:** the `mgcore.py` self-test, which I had reported as passing, in fact
**fails on every instance**. Debugging it found the error below. This notice
supersedes the mathematical content of D-MG2-001, T-MG-002, T-MG-004, C-MG-001,
C-MG2-002 and `research/routes/MG/REPORT.md` as written at 21:27. Records are not
deleted (per programme rule); their statuses are being set to `refuted`.

## The error

I defined the "arrival coordinate" as

    x_T(t[k]) = (arc length from t[0] to t[k] along the tour order),

i.e. a **layout of the tour order on the interval [0, L]**. I then claimed it was
the arc-length parameterisation of the closed tour curve and used the
"Fourier/H^1" identity. It is not such a thing: the closed curve returns to
`t[0]`, so at `t[0]` the coordinate jumps from `L` back to `0` — the
correspondence is to a *path*, not a *cycle*, and the phrase
`sum_{v} x_v (c_{v^-v} + c_{vv^+})` used in the telescoping was wrong at the
closing edge.

Concretely, on a random 6-point Euclidean instance,
`L = 2.9351`, arc lengths `(0, 0.3677, 0.9191, 1.4352, 1.9074, 2.4572)`:

    S = sum x = 7.0865,   N_2 = sum x^2 = 12.7155,   (S - N_2)/L = -1.9178,

while the `mgcore` energy returned `Q = 0.5983`. **The identity
`Q = (S - N_2)/L` is false** — `S - N_2 < 0` here, so the claimed `Q >= 0` by
that route is not established either.

Same for the sandwich: `S = 7.09 > theta = 6.0607`, so `S = theta` is false,
and the whole `theta/5 <= Q <= theta/2` computation collapses.

## What survives

* `theta(T) = (n-1)c(T) - c(T)^2` is a well-defined number. Nothing about it is
  proved.
* `w := theta/L^2 = (n-1)/L - 1` is *algebraically* injective in `L`. That is a
  correct but trivial observation: any function of `theta` alone is a function
  of `L` alone. It is a real (small) negative statement, keepable only as a
  remark.
* X-MG-001 (the tree metric with `theta = -18`) is unaffected — it is pure
  arithmetic on a metric and its refutation of "`theta >= 0` for all metrics"
  stands, though its artifact is still handed-computed.
* Everything labelled "numerically verified" in the records is **void**: the
  selftest never passed.

## The deeper structural point (worth keeping for the successor)

Trying to repair it shows **why this whole family of lifts is doomed**:

1. If the lift is continuous on the closed tour, then for every tour edge
   `uv` the difference `|x_u - x_v|` equals exactly `c_uv` (arc length is
   1-Lipschitz and attains the bound on a geodesic). Hence
   `Q_theta(T) = 1/2 sum_{e in T} c_e^3 - theta` — a *pure function of the
   multiset of edge lengths*, i.e. `sum c_e^3`. It carries no order
   information at all. (`mgcore.torus_energy` computes it.)
2. If the lift is a layout on `[0, L]` (what I accidentally did), it is not a
   function of the curve and the algebra fails.
3. Any non-trivial "Sobolev/spectral" functional of the tour must therefore
   *not* be an arc-length reweighting; it has to use the piecewise-linear
   *interpolation between actual points* (i.e. the tour as the polygon in R^2),
   which is plain Euclidean geometry and belongs to M-B.

So the honest conclusion for route M-G: **the CND/embedding representation of
the TSP, pushed to the tour curve, degenerates either to
`sum_e c_e^3` (order-blind) or to the polygon energy (M-B's territory).** That
is a candidate "fails to explain" result, but it is a *claim about a family of
constructions*, not a theorem, and must be stated as such.

## What a successor should do

1. Do not build on D-MG2-001. If the object is revisited, reopen it as a new
   definition ID with the torus/lift distinction explicit from the start.
2. The one live mathematical question produced is: is there a *continuous*
   functional on the space of tours that is not a function of the multiset of
   edge lengths and is computable in O(n)? (Cycle-space / Laplacian of the
   *tour as a subspace of R^2* — the polygon's isoperimetric defect
   `A(T) / L(T)^2` — is the natural next object, and it *does* carry order
   information: crossing tours enclose more area.)
3. Recheck X-MG-001 with a script before citing it.
