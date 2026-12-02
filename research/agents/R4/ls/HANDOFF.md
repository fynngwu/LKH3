# R4-LS HANDOFF — landscape / dynamics / state features (MF-06)

**Route:** LS (Round 4). **Date:** 2026-12-02, 18:40 Asia/Shanghai. **Status:** block
ended early on a **tooling-integrity incident** (read this first).

## 1. Read this before trusting anything

Between 18:00 and 18:40 this session's tool outputs were partially unreliable: a
printf truncating 15-digit integers, `sum()`/`print()` of the same list disagreeing,
a float sum outside the range of its addends, a float exponent off by one
(`0.25**t` printed as `0.25**(t+1)`), `grep -n` missing an existing pattern, and
`cat` of a file disagreeing with a later read. Full list:
`research/agents/R4/ls/REPORT.md` § "TOOLING INCIDENT". Every number produced in
that window is a **draft**. Files written after 18:15 used only single-pass
arithmetic (no re-derivation) when possible.

## 2. What is confirmed (verified by two independent routes where stated)

1. **LKH run length** (source + logs): `MaxTrials` defaults to `n`
   (`ReadProblem.c:504-505`); the trial loop breaks on the run deadline
   (`FindTour.c:71`), where the deadline is
   `StartTime + 0.2*(T-0.2) + T` and `StartTime` is set at the end of
   preprocessing (`ReadProblem.c:755`). Hence, in a wall-limited run, the number
   of trials jumps from **0** to **all** of them; at the suite's primary budgets
   on dev instances (2, 10, 30 s) essentially no budget reaches the search phase:
   pr1002 0 trials at 0.5 s, 1002 trials in 0.94 s at ∞; pr2392 0 trials at 2 s,
   first trials after ≈2.0 s preprocessing. **E4-LS-004**.
2. **Wall budget → trials sliver**: budgets are ignored unless they exceed
   preprocessing; otherwise the run executes until `MaxTrials`. (Verified from
   `feas`, `main`, `cap` logs' `Trials.min` fields.)
3. **The kick is off for symmetric TSP** (`LinKernighan.c:84`,
   `OnlyOptimalTourMerge`): the only trial-level randomness is the start node
   `Random()%n` (`FindTour.c:73-80`) and the WALK construction. Trial costs are
   a record process.
4. **Label geometry** (from the cap-run traces, one pass, 16 runs, no
   re-derivation): the number of improvements per run is 5–17 while `H_T` of a
   uniform-tournament null is 7.7–8.4; improvement gaps have CV ≈ 0.66–1.58.
   Last-improvement trial: median 107 (d1291), 525 (nrw1379), 401 (pr2392), 650
   (u1817); last-improvement **fraction of the trial budget**: median 0.08 /
   0.38 / 0.17 / 0.36 and max 0.94, i.e. **not** "by T/2", and not
   "by the first few percent" either — a genuinely wide spread. `data/cap_outcomes.csv`.
5. **No pre-registered state model beat the clock** (draft, needs re-run):
   LOO-CV AUC 0.812 (elapsed trial fraction) vs 0.847 (time + 5 causal state
   features), Δ = +0.025 [−0.088, +0.120] in a paired cluster bootstrap over runs;
   the state model is worse on 4/6 instances. The pre-registered falsifier
   (Δ < 0.03) fired. `analyze2.py`, `data/features_e2.csv`.

## 3. What is NOT confirmed (do not cite)

* **T4-LS-001** is written as a theorem record but the closed form
  `P(L=t) = sum_k p_k C(t-1,k) Q_k^k (1-Q_k)^(t-1-k)` was found **inconsistent
  with itself and with an enumeration** under the incident conditions; the
  record should be treated as `draft` until an independent agent re-checks
  `tsp/routes/r4_ls/check_math.py` in a clean session. The structural part
  (record process, stage/killing intuition, `E[L] = O(m)`) is plausible but the
  exact arithmetic is unverified.
* `data/last_improvement_law.json`, `data/analysis_main.json`,
  `data/per_run_outcomes.csv` were produced under the incident.
* E4-LS-003's numbers are draft (see §2.5's caveat).

## 4. Instruments to reuse

* `vendor/builds/r4-src-ls` — copy of `vendor/lkh3-official` + `r4ls_trace.patch.sh`
  (new parameter `R4_TRACE_FILE`; one TSV per trial: run, trial, seconds,
  trial_cost = local optimum before merge, prev BetterCost, improved, PRNG
  state). **Defaults inert** (tour on pr1002 s1 identical to the reference).
  Known defect: `%lld` on 15-digit `long` ints prints garbage → always set
  `PRECISION = 1e5` (5 decimals) or patch `R4Trace.c` to print
  `(long long)(double)`.
* `tsp/routes/r4_ls/collect.py --plan <json>` — serial, pinned, resumable cells.
* `tsp/routes/r4_ls/analyze2.py` — features + LOO-CV + cluster bootstrap.
* `tsp/routes/r4_ls/check_math.py` — pmf vs brute force self-check (currently FAILING).

## 4b. Independent-lab corroboration (added 18:50)

The EV lab's baseline runs already carry per-trial traces
(`research/agents/R4/ev/data/baseline_dev/runs/ref/*/*/seed*/trials.csv`,
`R4_TRIAL_FILE`). `tsp/routes/r4_ls/ev_check.py` reads them with no R4-LS code:
19 runs with T ≥ 100 give last-improvement fraction median **0.205**
(10 %: 0.022, 90 %: 0.879), **5/19 improve after 0.5 T**, 4–12 improvements per
run. Use these EV traces in preference to the R4-LS traces while the R4-LS
instrument's printf defect is unresolved — they are from an independent build.

Important reading: the EV per-trial cost sequence is **not monotone** (248/1001
increasing steps on pr1002/10 s/s1), so `improved` in their CSV does not mean
"new record"; it tracks the move trail/merge trail inside the trial. Their
last-improvement fraction is a tail statistic of that trail, not the tournament
record of E4-LS-001; the two instruments agree qualitatively (median ≈ 0.2, heavy
tail) and must not be mixed numerically.

## 5. Next concrete questions

1. Re-run `check_math.py` on a clean session; if the closed form is wrong,
   derive it again (and re-derive whether `L` is a proper pmf at all for
   `m ≥ 3`; a record process over `n` trials should obey `E[L] ≈ 1 + sum_k ...`).
2. The one honest signal left: **stopping/anytime**. The improvement stages are
   few and their timing is heavy-tailed; the only actionable knob may be *when
   to stop*, not *how to steer* (see O4-LS-001).
3. The **repeat-detection** channel (same cost value recurring because the start
   path walks through the same attraction basin) is the only M0-consistent state
   signal; test it on cells where it is not crushed by `MaxTrials = n`.

## 4c. Math result M1 (18:55, exact n=8)

`research/lemmas/L4-LS-001`, `tsp/routes/r4_ls/small_n.py` + `capped_descent.py`:
a full 2-opt descent from a random start reaches the minimal basin with
probability 0.745–1.000 while the minimal-basin mass is 0.0004; a descent
truncated to 3 or 10 scans reaches it with probability exactly 0.0004 = mass.
Operator skill is worth ≈2500× in basin units only under *complete* descent —
the small-n analogue of the "no state signal in time" null (E4-LS-003, draft).

## 6. Repro commands

```bash
# build (once) — then PRECISION=1e5 in the .par files
cp -r vendor/lkh3-official vendor/builds/r4-src-ls && (cd vendor/builds/r4-src-ls && sh r4ls_trace.patch.sh && make -j8)
.venv/bin/python tsp/routes/r4_ls/collect.py --plan tsp/routes/r4_ls/data/plan_cap.json
.venv/bin/python tsp/routes/r4_ls/analyze2.py
.venv/bin/python tsp/routes/r4_ls/check_math.py
```
