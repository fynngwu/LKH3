# F4-QV-001 — Kick-closure separation `Q - realised` (future value left after the first descent step)

- **Type:** Feature
- **Route:** QV
- **Date:** 2026-12-02
- **Status:** measured; predictive value undetermined at n >= 300
- **Record:** E4-QV-002

## Definition

For a trial starting at `s` whose post-kick tour is `a` and whose descent is
`a = x_0, x_1, ..., x_L`:

    sep(H) = Q(a) - (c(x_0) - min_{0<=t<H} c(x_t)),  Q(a) = c(x_0) - c(x_L).

`sep(1)` = value that a one-step-descent solver would leave on the table;
`sep(H)` for larger `H` measures the "ridge" structure of the kick.

## Measured values (exact)

n=7 (12 instances): sep(1) = 0.06-0.36 mean 0.17, sep(2) mean 0.011, sep(3) 0.0002.
n=8 (8 instances): sep(1) = 0.16-0.48 mean 0.295, sep(2) mean 0.040, sep(3) 0.003.
Decay factor per step ~7-14; relative to tour cost this is O(1/n) of the cost.

## Cost in the inner loop

An *exact* form needs the full descent (which the trial runs anyway); an
*online* proxy would need `c(x_1)` (one extra descent step, ~ cost of one move).

## Why it may matter

It is the only quantity where the future value of an action is not already
determined by its gain (T4-QV-001(iv)); a kick that lands on a ridge whose first
descent step is not the greedy one is worth more than its realised gain.  At the
measured sizes greedy always took that step (X4-QV-001), so the feature is inert
there; its status at n >= 300 is untested.
