# X5-A4-001 — The lock certificate is vacuous where it matters, and unsound-looking at ties

- **Type:** Counterexample / Negative Result
- **Route:** A4
- **Owner:** a4 (Round-5 route lab A4)
- **Date:** 2026-12-03
- **Status:** refuted (two separate claims, see below)
- **Strength:** proved (items 1 and 2 are exhaustive finite statements) + numerical (item 3)
- **Provenance:** [REDISCOVERED] The tie non-monotonicity is forced by the existence
  of several optimal tours; the measured vacuity at `μ = 0` is new measurement for
  this programme.
- **Review:** unreviewed
- **Dependencies:** L5-A4-001, E5-A4-001, DR-FUSION-001 §2

## What is refuted

**Claim A ("a lock gives a positive lower bound").** False. Take any instance with two
distinct optimal tours `T`, `T'`. Every edge `e ∈ E(T) \ E(T')` satisfies
`L(X_e) ≥ c(T)` (`X_e ⊆ E(T')` is extendable, so a valid bound may equal `c(T)`), yet
`T'` is an *optimal* tour that does **not** contain `e`. So a non-strict lock
certificate does not even imply "e is in every optimum". The strict version
(`L(X_e) > c(T)`, or `L(X_e) + 1 ≤ c(T)` in integer arithmetic) gives only the weaker
true statement "e is in every tour strictly better than `T`", which at an optimal
incumbent is the empty statement.

Concrete smallest witness (**computed**, n = 4; regenerate with
`.venv/bin/python -m tsp.routes.r5_a4.experiment --tie`):

Matrix `c01 = c23 = a = 2`, all other `c = 3`. The three tours and their lengths:

| tour | length | contains `(0,2)` |
|---|---|---|
| `T = (0,1,2,3)` | 10 | yes |
| `(0,1,3,2)` | 10 | no |
| `(0,2,1,3)` | 12 | yes |

`OPT = c(T) = 10`, two optimal tours. At the subgradient prices (which reach
`L(∅) = 10`):

| edge | `c_e` | in `n_opt` | `L_without` | non-strict lock `L_without ≥ c(T)` | strict `+1 ≤ c(T)` |
|---|---|---|---|---|---|
| `(0,1)` | 2 | 2/2 | 11.0 | true | false |
| `(0,3)` | 3 | 1/2 | 10.0 | **true** | false |
| `(1,2)` | 3 | 1/2 | 10.0 | **true** | false |
| `(2,3)` | 2 | 2/2 | 11.0 | true | false |

So the **non-strict** lock `L_without ≥ c(T)` holds even for edges that another
**optimal** tour omits (`(0,3)`, `(1,2)`). It is not false as stated in L5-A4-001 —
the theorem's conclusion is about tours *strictly* below `c(T)`, and there are
none — but it is *misleading* if read as "e is in every optimum". At this tie
instance the strict margin refuses **every** edge including `(0,1)`, which is in
all optima: with several optima at `T = OPT` the strict certificate is empty by
construction. The pair of rows is the point: **the certificate cannot distinguish
"in all optima" from "in some optima"** — it only ever speaks about the strictly
better set.

**Claim B ("the certificate is informative on mature tours").** False on the
measured grid. Running `experiment --run` on Euclid matrices n = 6..10, the LKH-3
incumbent is **exactly optimal on every instance** (10/10, n = 6..10 × 2 seeds, five LKH seeds per instance),
hence `μ = c(T) − L(∅) = 0`. With `μ = 0` the lock side reduces to "e lies in the
incumbent's minimum 1-tree" and the ban side to "e lies in *no* minimum 1-tree";
both are statements about the incumbent that were already known before the bound
was computed. In the grid: `sure_lock` 66/80 = 82.5 % of incumbent edges,
`sure_ban` 79/80 = 98.75 %, and **100 % of them have true `R(e) = 0`** (soundness
25/25 in the n=6..7 pilot: 0 violations of "certified lock ⇒ no improving tour
without e" and "certified ban ⇒ no improving tour uses e"). The reason is not a
proof failure: at an optimal `T` there *is* no improving tour, so every edge is
certifies-or-bans **vacuously**. A "coverage" of 82.5 % at 0 % decision-relevant
edges is the definition of a vacuous certificate.

**Claim C ("per-edge / per-set exclusion certificates can be non-vacuous").** False
for the exact separation value too: `sep_lock` and `sep_ban` are **0/80**, because the
exact separation value of the lock side at the optimum equals `OPT + R(e) = OPT` for
every edge with `R(e) = 0`. That is the same statement as "a true maximum over `π` can
never exceed what a perfect tour already attains", i.e. the bound is tight exactly
where the incumbent is optimal.

## Why this is the expected outcome (and therefore not an alarm)

If `T` is optimal and every edge of `T` lies in some optimal tour, then for the
*exact* bound `OPT(e; π) ≤ OPT`, so the certificate threshold `c(T) = OPT` can be
reached only with equality. Improvement is only possible by two routes, neither of
which is a "coverage" gain:

1. make the incumbent **non-optimal** (`μ > 0`, e.g. a deliberately truncated
   incumbent or an exact-window result) — then some edges are certifiable, but on
   those instances the true `R` distribution is also non-degenerate and the
   *useful* fraction is what E5-A4-001 measures;
2. use the *tie-safe* form and accept that the statement shrinks to "no improving
   tour", which is the intended domain of the certificate anyway.

## Relation

DR-FUSION-001 §2 already uses exactly this form (prune at `LB ≥ UB`); that paper's
`L(∅)+δ` geometry floor is where a *positive* margin comes from. X5-A4-001 makes
explicit that the 1-tree *certificate* alone has no such margin at a mature
incumbent: the "tight dual on mature tours" finding of Round 4 is exactly the
vacuity of this certificate, not a defect of the implementation.

## Next

The only place this can change is a bound that is *strictly* better than the
incumbent on some part of the instance (e.g. non-optimal incumbent), or a bound
that is not a 1-tree relaxation. Any future route claiming a forced-edge
certificate should report the fraction of certified edges **with `c(T) > OPT`**, not
the raw fraction.
