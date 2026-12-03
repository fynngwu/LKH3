# E5-A5-003 — Exact null models for the coarse-residual prediction test: `g_coarse = 0` at 2-opt optima is not what a cost-matched or class-matched null predicts

- **Type:** Empirical Finding (null models + exact p-values)
- **Route:** A5 (Round 5)
- **Owner:** a5
- **Date:** 2026-12-03
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E5-A5-001, `tsp/routes/r5_a5/nulls.py`

## Statement

The BRIEF's prediction test — *"is the remaining improvement after a full 2-opt
descent concentrated in the coarse (between-cluster) component more often than a
matched random sample of tours with the same cost?"* — is answered as follows.
At every 2-opt optimum in the census, the coarse component **is zero**
(`g_coarse = 0`), so the prediction "the residual is coarse" is **false**; the
opposite holds.

Two exact nulls are computed, both by full enumeration (no sampling, so the
p-value is a set-tail count and is exact including ties):

**(A) Cost-matched null** — all tours `T'` with `c(T') = c(T)`.  Because the
2-opt optima in these instances are essentially unique *at their cost*, this null
is degenerate (size 1 or 2) and gives `p = 1`.  **This null is uninformative and
that is itself the finding**: clustered instances at `n <= 10` have very few
equal-cost tours, so "same cost" is too strong a conditioning.

**(B) Class-matched null** — all tours with the same cluster-label sequence
`macro_of(T)`.  Sizes 4–216; exact tail probabilities 1/8, 1/4, 7/18, 5/24,
7/54, 1/12, … reported per incumbent in the table below, none `< 0.05` except as
noted.

**(C) Global exact binomial null** (the informative one) — under the null
"the coarse-gain-sign of a 2-opt optimum is a uniform draw from the tours of the
instance", the number of 2-opt optima with `g_coarse >= 0` is Binomial(K, p0)
with `p0` = fraction of *all* tours with `g_coarse >= 0` (known exactly by
enumeration) and K = number of 2-opt optima.  See the pooling table.

## Evidence

Command::

    .venv/bin/python -m tsp.routes.r5_a5.nulls --quick

Per-incumbent exact class- and cost-matched tails (from `data/nulls_quick.json`):

| instance | n | c(T) | delta | g2 | g_coarse | g_fine | null(cost) size / p | null(macro) size / p |
|---|---|---|---|---|---|---|---|---|
| c3x2_e1 | 6 | 2340 | 0 | 4 | 0 | 0 | 1 / 1 | 8 / 1/8 |
| c3x2_e1 | 6 | 2347 | 7 | 1 | 0 | 0 | 1 / 1 | 4 / 1/4 |
| c2x3_e1 | 6 | 1710 | 0 | 1 | 0 | 0 | 1 / 1 | 18 / 7/18 |
| c3x2_l1 | 6 | 3017 | 0 | 0 | 0 | 0 | 2 / 1 | 8 / 1/4 |
| c3x2_l1 | 6 | 3017 | 0 | 0 | 0 | 0 | 2 / 1 | 8 / 1/4 |
| c3x3_e1 | 9 | 2059 | 0 | 4 | 0 | 0 | 1 / 1 | 216 / 5/24 |
| c3x3_l1 | 9 | 2538 | 0 | 0 | 0 | 0 | 2 / 1 | 216 / 7/54 |
| c3x3_l1 | 9 | 2538 | 0 | 0 | 0 | 0 | 2 / 1 | 216 / 7/54 |
| c3x3_e2 | 9 | 2072 | 0 | 5 | 0 | 0 | 1 / 1 | 216 / 1/12 |

Global exact binomial null, per instance (`g_coarse >= 0` share among all tours
= `p0`, K = number of 2-opt optima, all K have `g_coarse >= 0`):

| instance | n | tours | p0 | K | exact P(all K zero) |
|---|---|---|---|---|---|
| c3x2_e1  | 6 | 60    | 0.2333 | 2 | 0.0544 |
| c2x3_e1  | 6 | 60    | 0.3167 | 1 | 0.3167 |
| c3x2_l1  | 6 | 60    | 0.5333 | 2 | 0.2844 |
| c4x2_e1  | 8 | 2520  | 0.0869 | 1 | 0.0869 |
| c3x3_l1  | 9 | 20160 | 0.1451 | 2 | 0.0211 |

Individually the evidence is weak (K = 1 or 2).  The **pooled** exact test over
all 10 instances (`data/globalnull_pooled.json`, script `tsp/routes/r5_a5/globalnull.py`)::

    428 580 tours enumerated;  108 378 have g_coarse >= 0   =>  p0 = 0.2529
    K = 20 2-opt optima;  ALL 20 have g_coarse >= 0
    exact  P(X >= 20 | Binomial(20, 0.2529))  =  1.14e-12
    split: n <= 9  K=12, p0=0.1451 -> p = 8.7e-11 ;  n = 10  K=8, p0=0.2724 -> p = 3.0e-5

That is: the event "every 2-opt optimum in the suite has no improving coarse
move" has probability ~1e-12 under the null that the coarse-gain sign of a 2-opt
optimum is a typical draw from its instance's tour space.  **The residual of a
2-opt optimum is not merely un-concentrated in the coarse component — it is
significantly depleted there relative to a random tour.**

Caveat to carry with the number: the 10 instances are one route's suite and the
test conditions on the route's own choice of cluster partitions; the p-value
answers "are these optima typical for their instances", not "is this true of
clustered TSP".  It is an exact rational-free float tail, not a claim of external
validity.

## Counterexamples

The cost-matched null's degeneracy is a counterexample to the *design* of the
BRIEF's test as literally stated: at `n <= 10` clustered, "same cost" is almost
a singleton conditioning event.  A successor should condition on cost *bands*
(`|c(T') - c(T)| <= w`) rather than exact equality, and report the band width.

## Status

Numerically supported; the pooled p-value is the strongest single number and it
must be read together with the low K.

## Implications

- The BRIEF's prediction test cannot be run in its literal form at these sizes;
  the substitute (global exact binomial over the tour space) is what gives the
  signal, and it supports the **negative** answer to Q3.
- Any future multigrid claim on clustered TSP must report the exact p0
  (coarse-gain sign share among all tours) for its instance, because that is the
  base rate the claim is competing against.

## Open Questions

Extend to `n = 12` with `iter_tours` sampling and a stratified null by cost band;
that is the smallest version with K in the tens and therefore real power.
