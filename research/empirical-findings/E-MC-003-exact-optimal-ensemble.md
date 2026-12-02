# E-MC-003 — Exact uniform optimum ensemble statistics (n = 6..12)

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (historical); agent-7 (Round 3 correction)
- **Date:** 2026-12-02
- **Status:** numerically-supported (exhaustive reported rows; specific derived fields withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] legacy measurement with Round 3 artifact readback
- **Review:** unreviewed
- **Dependencies:** D-MC-001; E-MC-004 (bands); E-MC-008 (recheck)

## Statement

A finite synthetic design of 111 active rows enumerates uniform OPT (A) on
rounded integer Euclidean matrices. At $\epsilon=0$, $m=1$ on 21/21 uniform,
21/21 convex, 21/21 circle, and 3/3 jittered-grid rows. The three 3×3 grid rows
have $m=8$ each; clustered has $m\le4$. The 21 active `tie_rich` rows (three
per $n=6,\ldots,12$) have $m$ values $1,1,1,8,1,9,\{1,2\}$ by size. These
are sample counts, not a uniqueness or scaling law for generic Euclidean TSP.

## Assumptions

Tour = undirected edge set. Nearest-integer Euclidean cost; no claim that
rounding preserves ties or triangle inequalities. Exact completion DP + DFS;
all active rows report untruncated. Grid/jittered-grid use $n=9$ only.

## Motivation

Finite-sample ground truth for distinct optimum tours, edge support, and
entropy. Separate true iid overlap from the conditional distinct-pair mean.

## Derivation

The enumerator gives equal weight to each enumerated tour. Let $p_e$ be the
fraction containing $e$. For iid (A), $E O=\sum_ep_e^2$ (L-MC-002). For $m>1$,
the archive's `pair_mean_overlap` is the distinct-pair mean, not iid; the two
satisfy $E O=[n+(m-1)E(O\mid T\ne U)]/m$. At $m=1$ the archive's zero is an
undefined-case placeholder; iid overlap is $n$. For the marginal Bernoulli
proxy $H_{\rm marg}=\sum_e h_2(p_e)$ (nats), the joint entropy is $\ln m$
and is bounded above by $H_{\rm marg}$ by subadditivity.

## Evidence

Active [E3 artifacts](../routes/MC/artifacts/) and [Round 3 recount](../routes/MC/artifacts/round3-mc-exact.json).
Original code [mc_ensemble.py](../../tsp/analysis/struct/mc_ensemble.py).
Current bounded example (one grid case, no output files):

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 10 .venv/bin/python -B tsp/analysis/struct/mc_ensemble.py --families grid --n 9 --seeds 1
```

Legacy `phi_*` used sample covariance divided by population Bernoulli standard
deviations, biasing magnitudes by $m/(m-1)$. Do not quote those legacy fields
as population phi. Legacy `pair_selfcheck_abs` and `m2_overlap_minus_sump2`
compared two different pair laws. The active artifacts are preserved as history,
not republished as corrected fields. Only E-MC-008 independently reruns the
listed three testbeds, not all 111 E3 rows.

## Counterexamples

A fixed reference tour (C) is a point mass and has iid overlap $n$; that value
need not equal the overlap **under (A)**. [L-MC-003](../lemmas/L-MC-003-exact-collinear-ensemble.md)
shows why the old exponential `att532` result says nothing about 2-D lattices.

## Status

Numerically-supported finite design, 2026-12-02 (Round 3 scope correction).

## Dependencies

[D-MC-001](../definitions/D-MC-001-optimal-tour-ensemble.md);
[L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md);
[E-MC-004](E-MC-004-epsilon-ensemble-vs-optimum-set.md);
[E-MC-008](E-MC-008-round3-overlap-recheck.md).

## Implications

Use uniform optimal support for exact small-n candidate coverage, not a single
chosen optimum. M-F's $-\sum p_e\ln p_e$ and MC's $\sum h_2(p_e)$ are different
marginal proxies, neither the joint entropy itself.

## Open Questions

Independently rerun archived `tie_rich` and clustered rows with corrected phi;
separately test multiplicity on a predeclared continuous Euclidean design.

## Correction history

- **Round 3, 2026-12-02.** Remove “Multiplicity is a measure-zero phenomenon in
  generic families” as an inference from these rounded finite rows; no
  population law is established. Delete the live `att532` references from
  the statement, entropy trend, implications and open questions, including
  “Δ ≈ n·1.18”, “20 with p_e ∈ {1/4, 1/2, 3/4}”, and “m ∈ {1, 3} for n = 6..12”.
  The first two concern/misstate the old collinear rows; the third mismatches
  active `tie_rich`. Replacements: [L-MC-003](../lemmas/L-MC-003-exact-collinear-ensemble.md)
  and [E-MC-008](E-MC-008-round3-overlap-recheck.md).
- **Round 3.** Retract “pair-overlap 0 by definition”, “+1/4 for e ≠ f both in D”
  and the reported “co-occurrence term” in the mean. The instrument compared iid
  and distinct-pair means; that alone gives the entire $d/4$ difference at
  $m=2$, not a dependence term. Use [L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md)
  for mean and class signs. Legacy phi normalization is also withdrawn as above.
- **Prior correction (c), retained.** “m = 2^(n−3) on the att532-like lattice”
  was a mislabeled 1-D result. A 38×14 grid sliced via `P[:n]` returned one
  column; [21 old E3 rows](../routes/MC/artifacts/void/E3-att532.COLLINEAR-BUG.json)
  are void as 2-D evidence. Active replacement is [E3-tie_rich](../routes/MC/artifacts/E3-tie_rich.json),
  not the stale-name archive or TSPLIB att532.
- **Prior correction (b), retained.** “E|T1∩T2| = Σp_e² − |D|/4” was retracted
  as an iid identity; see [L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md).
  The older C enumerator's directed/undirected count bug is documented by
  [D-MC-001](../definitions/D-MC-001-optimal-tour-ensemble.md); these E3 rows instead
  used the Python canonical enumerator, with one orientation per tour.

## Review Notes

Pending V.
