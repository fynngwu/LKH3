# H6-B3-002 — A certificate pool recomputed per price update (Concorde's cut-pool pattern transposed to fixing certificates) stays valid across trials at a rate high enough to save a whole trial per certificate

- **Type:** transfer hypothesis
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B3-003, K6-B3-004, K6-B3-015
- **Target module(s):** MEMORY, CAND
- **Regime:** Euclidean instances n = 1k–5k, anytime budgets from the harness ladder, LKH
  with per-trial CSV instrumentation (`vendor/builds/r4-src/LKH`).
- **Priority:** gain=2 match=3 maturity=5 cheap=4 novelty=3 − overhead=1 − difficulty=2 = **14**

> **Evidence tag key.** `[HYP]` = this hypothesis (with its falsification
> condition); `[MEASURED]` = our probe (E6-B3-PROBE, §3.1 of the domain report);
> `[LIT]`/`[DOMAIN]` = fetched source (profile K6 IDs carry the citations).

## Statement

If the ban/joint-certificate pool produced at price update k is re-tested at price update
k+1 against the new incumbent `T'` and the new bound `Q'`, then (a) at least 5 % of the
pool entries remain valid after 10 trials, and (b) a valid entry, when applied, removes
enough of a trial's work to pay for its O(n) re-test (measured as a ≥ 1 % reduction of
trials-to-target at equal wall time on the dev split).

## Mechanism

A certificate is a statement about *all tours cheaper than the incumbent at its price*.
The proof that keeps it usable across a changing incumbent is the ReqCost argument of
DR-FUSION-001 §2: certificates are valid w.r.t. any prices, and invalidating a certificate
requires the bound or the incumbent to move *past* it. Concorde keeps non-binding cuts and
re-tests them because a separation round produces far more cuts than the LP can bind; the
same asymmetry — a certificate found cheaply, re-tested in microseconds — holds for any
valid tour-independent statement. The pool is the *memo*, the re-test is the filter.

To make (b) measurable without solver modification, the "application" is defined as: at
each trial, the pool supplies the set of locked edges for DR-FUSION-001's committed overlay
search of one small round; the saving is the branch nodes that are pruned immediately.

## Prediction (pre-registered)

(a) Survival: fraction of pool entries valid at trial t+10 ≥ 5 % on 3 of 3 dev instances;
(b) paired trials-to-target improvement ≥ 1 % at both budgets on 2 of 3 instances,
control = same binary without the pool (identical seeds).

## Falsification condition

Survival < 1 % on all instances (pool is churn), or the applying round's cost exceeds the
saving by a factor > 1.1 on all cells. Also falsified if the pool is dominated by entries
that are vacuous at the next price (i.e. valid because the price moved, not because the
statement carries content — measure by content: the certificate must exclude something at
the *old* price too).

## Known blockers from Rounds 1–5

- `T-ME-003` / `DR-FUSION-001`: joint rooted forcing is sound with *no measured
  computational payoff*. The pool does not claim payoff from the certificate itself; it
  claims a *persistence* property, which is untested and orthogonal (the fusion negative
  was about the payoff of one joint search, not about reuse across time).
- `E5-A4-001`: vacuity at maturity. The pool's entries must be judged by their content
  (see falsification), not only by validity. If at maturity all entries are vacuous, the
  survival test degenerates and (b) cannot be tested at maturity — the experiment must be
  run early in the budget (10–30 %).
- `research/notes/r1-anytime-scheduling.md`: stall-triggered restarts and budget scheduling
  are closed; the pool is not a restart policy.

## Minimal experiment

| item | value |
|---|---|
| instances | eil101, pr1002, u1k (dev) |
| control | identical binary and seeds, pool disabled (the r4-src binary already emits per-trial CSVs; the control is the same run with the pool never applied) |
| budget | 2 s (or 10 s) LKH wall per run |
| seeds | 5 |
| success threshold | survival ≥ 5 % (3/3) and paired improvement ≥ 1 % (2/3) |
| cost estimate | 6 runs × 3 instances × 2 configs ≈ 20 CPU-min |
| artifact path | `tsp/routes/r6_b3/pool_persistence.py` (to write) |

## Expected payoff if true

A time-stable cache of sound pruning that makes DR-FUSION's machinery (already built) pay
for the first time; 0.5–2 % trials-to-target if survival is high.

## Kill criteria

1. Survival < 1 % on all three instances.
2. The pool at intermediate maturity is < 5 entries on average (nothing to reuse).
3. The re-test cost at n = 5k exceeds 1 ms per trial without BLAS-level batching.

## Dependencies and links

Competes with: H6-B3-001 (3-edge locator, much cheaper). Composes with: H6-B3-003 (the
pulse decides *when* the pool is refreshed). Needs: per-trial CSV (exists).
S2 rows: MEMORY, CAND.
