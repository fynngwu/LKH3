# E-MF-008 — Re-scoring the historical age and gain controls

- **Type:** Empirical Finding
- **Route:** M-F
- **Owner:** MF (Round 3)
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL] Verification of existing archive measurements, not new solver-quality comparisons or literature novelty.
- **Review:** unreviewed
- **Dependencies:** E-MF-003 and C-MF-003 (withdrawn interpretations), E-MF-005 and E-MF-006 (scoped corrections), E-MF-007 (trace gate), D-MF-004 (causal features), L-MF-002 (iid null distinction).

## Statement

The archived [`hazard_causal2.py`](<../../tsp/routes/mf_info/src/hazard_causal2.py#L316-L369>) returns **log likelihood**, not negative log-loss; its contrasts and `runs_better` comparator were interpreted with the wrong sign. The actual split was lower seeds training, upper seeds evaluation (`1…8`/`9…16` for pr2392/c1k; `1…4`/`5…8` for u1k), not parity. Frozen parameters independently re-scored on raw traces recover the logged numerical scores with corrected signs. Differences below are in nats/trial, A−B for positive NLL, **negative favors A** (pr2392 / c1k / u1k):

| contrast | pr2392 | c1k | u1k |
|---|---:|---:|---:|
| `w−plaw-P` | −.01583772 | −.00375079 | −.01355823 |
| `w−t` | +.00114635 | +.00047407 | +.00018635 |
| `t,w−t` | +.00612367 | +.00683486 | +.00545419 |
| `plaw-P−const` | +.00056423 | −.00131916 | −.00191762 |
| `exp-P−const` | −.00980933 | −.00369229 | −.01219448 |
| `t−const` | −.01641984 | −.00554403 | −.01566219 |
| `plaw-P,W−plaw-P` | −.01606005 | −.00268920 | −.01352179 |

`w` wins vs the legacy `plaw-P` on 8/8, 8/8, 4/4 respectively, **not** versus both trial-index comparators simultaneously by the original criterion. For example the archival paired percentiles for pr2392 `w−plaw-P` reverse to `[−.01938323,−.01214357]`. All percentiles are in the compact output; they condition on the archival fit, not on instance selection, model uncertainty or a confirmation split. The `t,w` binned predictor multiplies separate marginal estimates (does not jointly fit nested effects); the `plaw-P,W` predictor composes separately fitted profiles. The smooth fits profile a **logit** model and predictions remap the scale and clip; treat the model names only as legacy labels. None of these tests establishes that age adds no information, that elapsed index suffices, or that either the power-law or exponential shape is the physical law. The historical conjunction `LL(w)<LL(t)` and `LL(w)<LL(plaw-P)` still fails on its first contrast, but its previously stated direction and state-variable conclusion do not survive.

## Assumptions

Archived scalar LKH `TRACE_LEVEL=2` data only: `pr2392` (16 runs, T=2392), generated two-clump `c1k` (16, T=2000), generated uniform `u1k` (8, T=1000). `RUNS=1`, DELAUNAY, IP100, 5 candidates. `STOP_AT_OPTIMUM=NO` on the 32 newer logs; the retained u1k headers used `YES` with no supplied optimum, and all reach T. No time cap hit in these 40; conditional empirical summaries do not justify extrapolation past T or across instances. Separate runs, not trials, are the nominal bootstrap units. No new fitting or inference on future unseen instances in this audit.

## Motivation

Get the sign, causal features and gain estimand right before comparing hazard models or assigning a search mechanism.

## Derivation

At trial t, `w_t` is the length of the trailing no-record streak in trials strictly **before** t; e.g. indicators `(1,0,1,0)` give ages `(0,0,1,0)`. Record at any age is possible; age 0 is not the same as `I_t=1`. If `τ<t` was the last record, then `G_t=t−τ=w_t+1`, a valid alternative indexing with relabeled bins; a deterministic shift cannot turn constant hazard into declining hazard by itself. The trial-1 event is definitional when `B₀=+∞` and not general evidence of initial-tour improvement. Independently reconstruct records from `X_t < B_{t−1}`, score saved run probabilities using `−y log p−(1−y)log(1−p)` with the same mixture/clipping, and negate/reverse the stored paired quantiles.

Gain audit: the original [`mechanisms.py`](<../../tsp/routes/mf_info/src/mechanisms.py#L116-L145>) appends `tn=log(record count including this record)` (not `log t`) to the design and uses the immediately preceding observed trial cost (not the incumbent), with flooring. Recompute pooled OLS of `log((B_{t−1}−X_t)/B_{t−1})` on `log t` for actual subsequent strict records with positive incumbent (all here). Results are descriptive, not least-square evidence for a universal scaling or model: −0.675374 (185 records) pr2392, −0.531584 (46) c1k, −0.561113 (33) u1k. No newly fit CI. The finite-support and extreme-value distinctions are in L-MF-002.

## Evidence

[`round3_trace_audit.py`](<../../tsp/routes/mf_info/src/round3_trace_audit.py>) → [compact data](<../../tsp/routes/mf_info/data/round3_trace_audit.json>), from root:

```
taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_trace_audit.py --archive
```

Without `--archive` the command audits the sign contrast in the tracked historical JSON; ignored original logs/tours are required for raw re-scoring. The audited total records including t=1 were **201/62/41** for pr2392/c1k/u1k, with max last event `397/233/561` and `0/16`, `0/16`, `1/8` runs whose last event was in the second half. A finite zero count does not bound per-trial hazard by `1/T` or rule out late improvements under another history, budget, or perturbation. No empirical conditional hazard tail or universal window follows. Causal gain regressions and the conditional-first-minimum development diagnostic are recorded separately in the compact data.

As a separate geometric check, across the locally retained delivered-tour files (pooled tags, not one fixed-T population), unique undirected edge sets/files were `1/9` u1k, `1/24` c1k, `16/17` pr2392. For pr2392 the distinct-*file-index* mean defect is `55/2`, max 40; all 17 files print the same length, not the same edge set. These are edge-set/file claims only; length labels were transcribed, not recertified. The small-n landscape Spearman code [`info_distance.py`](<../../tsp/routes/mf_info/src/info_distance.py#L56-L62>) arbitrarily orders tied values via double argsort, so prior claims about rank-correlation signs are not validated as tie-aware Spearman. The exact 3×3 within-optimum overlap comparison is independently checked in L-MF-001, with explicit pair and entropy conventions.

## Counterexamples

One u1k archived run first attains its final sampled minimum at t=561 (>500). In the archived plain symmetric config headers `KICK_TYPE=0`; the `KICKS` count alone does not establish application of uniform double-bridge kicks (`ChooseInitialTour.c` branches on positive kick type). Operator support cardinality is at most an entropy ceiling for a random choice, not injected predictive information. The backbone in earlier mechanism claims is unobserved (end-cost excess is neither an edge defect nor a per-trial measurement). M-b and M-c as mechanism tests are inconclusive, not rejected theories. A fixed finite-horizon curve match cannot establish asymptotics.

## Status

2026-12-02 — numerically-supported as an audit of these artifacts. No confirmation result for predictive age, dependence mechanism, or gain asymptotics.

## Dependencies

E-MF-007 checks actual trace ordinals/flags/max cap; D-MF-004 defines clocks and candidate prediction objects; T-MF-001 and L-MF-002 state distinct order and strict-record nulls. D-MC-001: retained tours are empirical output, not the uniform optimum ensemble.

## Implications

On a fixed trial sampling distribution, use a truly nested, matched-regularization comparison of `P(I_t|t)` vs `P(I_t|t,w_t)`, then of `P(I_t|t,B_{t−1})` vs `P(I_t|t,B_{t−1},w_t)`. Use causal costs already seen (normalize to first returned cost or an instance statistic computed independently of the run), not reference optima or an ex post best-known value from the test data. Bayes-optimal NLL reductions are conditional mutual information under the chosen trial/run sampling law; a fitted-model improvement is model/split-specific, not that population quantity. Such a score predicts events; it is not a causal effect of restarting.

## Open Questions

Use the dev/val/frozen-test split of T-MF-001 (independent generated instances and disjoint run seeds). Freeze model structure, regularization, event endpoint and a run-level paired NLL difference before viewing test results; report run/instance-level uncertainty and per-family effects, never trial-wise iid errors. Exclude the deterministic first event by design and freeze any warm-up cut. Verify per-trial tour hashes with versioned instrumentation before attempting a backbone mechanism test.

## Review Notes

V should independently verify the legacy archived model score sign and scale, the data split, and the two clocks of the gain regression.
