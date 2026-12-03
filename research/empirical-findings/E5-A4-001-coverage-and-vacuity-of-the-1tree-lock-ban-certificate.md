# E5-A4-001 — Coverage of the 1-tree lock/ban certificate vs. the true R(e), n = 6..10

- **Type:** Empirical Finding
- **Route:** A4
- **Owner:** a4 (Round-5 route lab A4)
- **Date:** 2026-12-03
- **Status:** numerically-supported (pilot n = 6..10, 2 seeds per n, exhaustive ground truth)
- **Strength:** numerical (exact per instance; the *scope* is small)
- **Provenance:** [ORIGINAL] measurement of the A4 certificate; the bound is prior art.
- **Review:** unreviewed
- **Dependencies:** L5-A4-001, X5-A4-001, DR-FUSION-001, L-ME-002, Pagh degree-2 identity

## Research question

For every edge `e` of an LKH-3 incumbent `T` on n = 6..10 exact instances, is the
Held–Karp lock/ban certificate `L_without(e) ≥ c(T)` / `L_with(e) ≥ c(T)`
(a) **sound** (never certifies an edge that an improving tour contradicts), and
(b) **useful** (does it separate the true compression error `R(e) = min{c(S): e∈S}−OPT`
from the truly-bad edges, or is it vacuous)?

## Simplest case with real numbers (hand-checkable, n = 6)

`enumerate.random_instance(6, 100)` (nint Euclid, uniform in `[0,1000)²`):

| quantity | value |
|---|---|
| `c(T)` = `OPT` (LKH, 5 seeds) | 2622 |
| `L(∅)` at the best prices | 2622.0 → `μ = 0` |
| incumbent edges | 6 |
| `sure_lock` (`L_without(e)+1 ≤ c(T)`) | 3 |
| `sure_ban` (`L_with(e)+1 ≤ c(T)`) | 6 |
| `tie_lock` (`L_without(e) ≤ c(T)`) | 3 |
| `sep_lock` (exact per-edge separation value) | 0 |
| true `R(e)` for every incumbent edge | **0** |
| soundness violations | 0 |

Hand check of one edge: `e = (0,4)` with `L_without = 2656.0 > c(T) = 2622 ⇒ lock`.
`R((0,4)) = 0` (the optimum contains it). The statement is true and empty: the
incumbent *is* the optimum, so no strict improvement exists to protect against.
`L_without` being far above `c(T)` is the *positive* gap that makes the lock
"look strong" while carrying zero decision content.

## Method

`tsp/routes/r5_a4/experiment.py`. For each instance: full tour enumeration
(`coarsen.iter_tours`) gives `OPT`, every `R(e)` and every `n_opt(e)` — **the truth
never calls the bound**; the certificate uses the 1-tree bound — **it never reads the
truth**. Prices: deterministic subgradient ascent, 1500 iterations, no early stop on
any tour cost, one shared `π`. All decisions carry a +1 integer margin; each was
re-verified in exact `Fraction` arithmetic (`selfcheck_edge`, 0 mismatches).

Soundness test (exhaustive, per instance): for every certified lock,
`¬∃S : e∉S, c(S) < c(T)`; for every certified ban, `¬∃S : e∈S, c(S) < c(T)`.
Additional reported ceiling: "certified lock ⇒ e in **all** optima".

Regenerate:

```
.venv/bin/python -m tsp.routes.r5_a4.certify --selftest
.venv/bin/python -m tsp.routes.r5_a4.experiment --run --seeds 2
# raw summary: tsp/routes/r5_a4/data/summary.json (git-ignored)
```

## Results (full grid)

| level | certified / incumbent edges | fraction |
|---|---|---|
| `sure_lock` (`L_without + 1 ≤ c(T)`) | 66 / 80 | **82.5 %** |
| `sure_ban` (`L_with + 1 ≤ c(T)`) | 79 / 80 | **98.75 %** |
| `tie_lock` (`L_without ≤ c(T)`) | 66 / 80 | 82.5 % |
| `tie_ban` (`L_with ≤ c(T)`) | 79 / 80 | 98.75 % |
| `sep_lock` (exact per-edge prices) | 0 / 80 | 0 % |
| `sep_ban` (exact per-edge prices) | 0 / 80 | 0 % |
| soundness violations | **0** | — |
| certified locks that are in all optima | 66 / 66 | 100 % |
| mean `μ / c(T)` | 1.1e-11 | — |
| instances with `c(T) = OPT` | **10 / 10** | — |

**Interpretation (honest):** coverage is *vacuous*. Because LKH-3 reaches the exact
optimum on all ten instances, `μ = 0` and the certificate's entire content is
"e is / is not in the incumbent's minimum 1-tree". The 100 % "certified ⇒ in all
optima" rate is not evidence that the certificate is tight in a useful sense: with
`c(T) = OPT` there is no improving tour at all, so every edge is certifies-or-bans
for free. `sep_*` = 0 shows the ceiling: at an optimal incumbent the best possible
1-tree separation value equals `OPT + R(e) = OPT`, so **no price vector can certify
anything strictly**. See X5-A4-001.

### Non-tautological sub-claim (the only informative one)

`R(e) = 0` for **every** incumbent edge at an optimal `T` is not automatic for an
edge in *some* optimum when there are several optima; the grid contains only unique
optima in the pilot (`n_opt_tours = 1` everywhere), so this sub-claim is untested
here. Next block: instances with multiple optima and a deliberately non-optimal
incumbent (HANDOFF).

## Rank correlation (error indicators vs. true loss)

`spearman(indicator, R(e))` over the pooled incumbent edges; the ideal indicator for
"cheap to keep" would score `−1` (monotone increasing in R). **The grid produced
`R(e) = 0` for all 80 edges, so every correlation is `nan` (zero variance).** This
is reported as a measured null, not skipped: a correlation table on a constant
target is not a correlation table. Table placeholder (filled only when the pool
contains non-zero `R`):

| indicator | Spearman vs `R` (pool with `R>0` only) |
|---|---|
| exact `R` (sanity, should be +1) | — |
| `sep_with` (exact separation of the ban side) | — |
| `L_without(e)` | — |
| `L_with(e)` | — |
| α-nearness (fixed `π`) | — |
| best 2-opt gain through `e` | — |
| edge length `c_e` | — |
| frequency over optima `n_opt(e)` | — |

**A correlation is not a solver improvement** even when it is well defined; nothing
here claims one.

## Set / path-segment coverage (the exclusion direction is not monotone)

Measured on one non-optimal n = 6 incumbent (`enumerate.random_instance(6,100)`,
`T` = median-cost tour, `c(T) = 3910`, `OPT = 2622`), all 12 contiguous path
segments of size 1–2 of `T`:

| question | answer |
|---|---|
| segments for which some improving tour contains the **whole** segment | **12 / 12** |
| consequence | every inspected segment is part of *some* cheaper tour, so a lock on any of them would be false |

The per-segment dead-end test `L(E(T)\A) ≥ c(T)` is not yet a CLI sweep (HANDOFF §2);
what the exhaustive enumeration *does* prove here is that the false direction — "A is
in every improving tour" — fails on all 12.

So the segments one might want to exclude are exactly the ones where improvement
lives; the certificate has no segment to certify (it is not wrong, it is silent).
The structural point is L5-A4-001 §(7): `L(E(T)\A) ≥ c(T)` means "every tour
containing `A` costs ≥ `c(T)`", a **dead-end certificate**; the false direction is
"`A` is in every improving tour". `L` also need not be monotone in the excluded set,
so `A ⊆ A'` does not order `L(E(T)\A)`, `L(E(T)\A')` — checked on the same
instance by direct `L` comparisons in NOTES §3.

## Counterexamples / failure modes encountered

1. **Non-strict lock is unsound-looking at ties** (X5-A4-001, Claim A): using
   `≥` instead of the strict form lets a lock certify an edge omitted by another
   optimal tour. Fixed by the +1 integer margin everywhere.
2. **The bound must be on the full graph.** A restricted bound would "certify"
   edges on `c(T)`-equal tours outside the restriction; the implementation never
   restricts the ambient graph (`certify.py` header, L5-A4-001 §5).
3. **Implementation bugs that produced numbers before being caught** (honest
   record): a 1-tree routine that mis-assigned root slots, an exact-rational
   offset that forgot the `2p₀` shift term, and a subgradient stall counter that
   reset on every improvement. All were caught by the independent exact check
   (`selfcheck_edge`) — the selftest was the detector, which is why it is part of
   the deliverable.

## Status

Numerically supported, 2026-12-03. **The negative result is the finding**: on
mature LKH incumbents at n ≤ 10 the certificate is sound but vacuous. Needs
`AUD-V-5-*` review and a re-run on non-optimal incumbents before any general claim.

## Dependencies

L5-A4-001 (statement and rounding), X5-A4-001 (vacuity witness),
DR-FUSION-001 §2 (1-tree bound and full-graph requirement), Pagh's identity
(why the exact separation value is capped at `OPT + R(e)`).

## Implications

- A forced-edge/ban certificate **cannot** be the mechanism that localises error on
  a mature tour. Its information content is exhausted by the incumbent's own
  minimum 1-tree.
- Any route that wants forced edges must obtain a **strictly positive** margin
  somewhere: a non-optimal incumbent, a bound that is not a 1-tree relaxation, or
  an additional geometry floor (DR-FUSION-001 §3 `L(∅)+δ`), not the certificate alone.
- The 82.5 % / 98.75 % numbers must never be quoted as "the certificate covers X %
  of edges" without the qualifier `c(T) = OPT` on all instances.

## Open Questions

1. Same measurement with `c(T) > OPT` (truncated incumbent or exact-window stop):
   is *any* edge certifiable, and does the certified set correlate with `R`?
2. Multiple-optima instances at n = 6..8 (e.g. the `c01=c23=a` family and lattice
   instances): does the strict lock ever certify an edge that is not in *every*
   optimum? (Predicted no; the tie-safe form is what must be tested.)
3. Non-K_n ambient graph (the certificate's full-graph requirement is vacuous if the
   graph is already complete — testing it needs a restricted graph).
