# K6-B10-003 — Contextual bandits / dynamic algorithm selection for mid-run switching

- **Domain:** online learning / reinforcement learning (bandit algorithm selection)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive (design); not measured this block
- **Maturity:** research-frontier (in solver control) / textbook (the bandit object)
- **Modules:** SELECT, BUDGET, RESTART
- **Scores:** gain=3 match=3 scope=3 overhead=3 difficulty=4 maturity=3 novelty=3 cheap=3 → priority=8
  (gain 3 + match 3 + maturity 3 + cheap 3 + novelty 3 = 15; − overhead 3 − difficulty 4 = 8)
- **Sources:**
  - `https://raw.githubusercontent.com/hyperopt/hyperopt/master/hyperopt/tpe.py` — the only fetched
    code that gives us a *concrete, copyable* exploration mechanism: the linear-forgetting weights
    (`linear_forgetting_weights`, `DEFAULT_LF = 25`) — recent trials weigh more than old ones; and
    the gamma split `n_below = min(ceil(gamma*sqrt(n)), gamma_cap)` with `_default_gamma = 0.25`.
    This is the "explore/exploit by shrinking the weight of old evidence" device a mid-run
    switcher would reuse.
  - `https://raw.githubusercontent.com/hyperopt/hyperopt/master/README.md` — lists Random Search and
    TPE as the implemented algorithms; TPE link to a NeurIPS paper (not fetched).
  - `[LIT-UNVERIFIED]` Auer et al. 2002 (EXP3, EXP3.P — adversarial bandits), Auer, Cesa-Bianchi,
    Fischer 2002 (UCB1), Thompson 1933 (sampling), Slivkins 2019 (bandits survey). No page numbers,
    no constant claims.
  - `research/algorithm_eval_protocol.md` §A.2 (matched-budget control, random-control schedule with
    same operation counts) — the control this record requires.
  - **Trial-stream instrument reality (read this session):** `vendor/builds/r4-src/SRC/FindTour.c:86-96`
    writes one CSV row per completed trial with the header
    `trial,time_s,cost,penalty,improved,prec`. Those six fields are the **whole** of the instrument's
    trial record; there is **no** candidate-set, move-mix, kick or acceptance field. Any mid-run
    switching policy that needs trial *content* (what the trial changed, which moves it used) requires
    an instrument extension **before** the data exists — not a re-analysis of existing logs.

## 1. Origin problem and history

Online advertising and A/B testing needed algorithms that trade exploration against exploitation
without a model. EXP3 solves this in the adversarial setting; UCB1 in the stochastic setting;
Thompson sampling in between. Mid-run algorithm switching (allocate trials to solvers while the run
is in progress) is the transposition to solver portfolios; it is theorised as "restless" or
"non-stationary" bandits, which this route did not fetch.

## 2. Core mechanism and data structure

State per library entry `a`: cumulative reward `w_a` (a transformed trial gain), counts `n_a`,
and a forgetting factor `LF` so that the last `LF` observations weigh 1 and older ones less
(hyperopt `linear_forgetting_weights`).

- **EXP3-style update** (from memory, `[LIT-UNVERIFIED]`): sample `a ~ p` with
  `p_a = (1−γ) w_a / Σ w + γ/k`; reward `r` scaled by `p_a`; `w_a ← w_a exp(η r / p_a)`.
- **UCB1-style**: `a = argmax_a (mean_a + c √(ln N / n_a))`.
- **Thompson sampling**: sample θ_a from a posterior over entry quality, pick the best.
- **Switching rule**: at checkpoints `t = B/4, B/2, 3B/4` in a 60 s budget, compare the *observed*
  gain per second of the current entry in the last window with the competing entry's last window
  (warm-started), and switch if the expected improvement exceeds the switch cost.

Data structure: one small table (k ≤ 10 × 3 fields), updated once per trial — negligible cost.

## 3. Why it wins

The decision is made *many times* instead of once: a static selector commits on instance features
before any solver has run; a bandit observes real mid-run outcomes and can recover from a wrong
initial pick. The invariant it exploits: **trial gains are informative across trials within one
run**, so the selector's information arrives for free, and the only price is the trials spent on the
wrong entry.

## 4. Complexity

`O(1)` per trial update; `O(k)` per decision. The real cost is the *exploration cost*: any trial run
on entry `a` while `b` would have been better is lost. If entry `b` is better by `δ` ppm and `b` is
run for a fraction `ε` of the budget, the loss is approximately `ε·B·δ` until the switch; the
bandit's own overhead is this quantity, not its arithmetic.

## 5. Implementations

hyperopt (BSD-3-Clause, `pyproject.toml` read: `license = "BSD-3-Clause"`) has TPE with linear
forgetting — the only *fetched* implementation whose massaging of old evidence is directly
copyable. Optuna (MIT, LICENSE fetched) implements TPE and pruning (successive halving); its
pruners are the closest production analogue of "stop a losing arm mid-run".

## 6. Preconditions and known limitations

1. **Stationarity**: within one LKH run, trial quality is non-stationary (ascent then local search),
   which the adversarial bandit bound does not cover.
2. **Reward comparability**: a trial's gain depends on the candidate set and on incumbent quality, so
   rewards from different entries are not exchangeable.
3. **Budget granularity**: 60 s at ~8–13 ms per trial is thousands of trials — enough arm pulls; at
   1 s the number of decisions is small and the bandit's regret term dominates.
4. **Interaction with the closed line**: this is *not* candidate ranking; the arms are
   configurations of the search schedule, not edges.

## 7. TSP sub-problem match

`SELECT` + `BUDGET` + `RESTART`: choose which schedule (e.g. `INITIAL_PERIOD`, `CANDIDATE_SET_TYPE`,
kick strength — Round-1 `r1sched`'s own axis) owns the next window of time.

## 8. Transfer: whole algorithm or mechanism only

`mechanism`: the forgetting-weighted, window-based comparison. The formal guarantees do not
transfer; the engineering discipline (log every arm pull, compare last-window gains) does.

## 9. Target instance families

n ≥ 5k, budgets ≥ 10 s, where windows contain ≥ 200 trials. At 60 s/`u5k` the Round-1 data shows
configs differing by ~1 500 ppm (`p3_nn` vs `p3_delau_ip0`: 1 483 vs 1 019 ppm gap, A2 slice of
`K6-B10-001`) — that spread is the arm payoff that a switcher could capture.

## 10. Integration with LKH or our stack

A wrapper around the LKH binary that starts it with a config, parses the trial stream
(`vendor/builds/r4-src/LKH` with `R4_TRIAL_FILE` gives per-trial CSV), and at a checkpoint kills and
restarts with another config, *passing the current best tour* as the initial tour. Interface:
`tsp/libsel/bandit.py` + `--tour-file`/`--initial-tour` on restart.

## 11. Expected gain and its source

`[HYP]` 0.5–2 % improvement over the best fixed config on `u5k`-like instances at 60 s, if (and only
if) the arm payoff between configs is stable across windows. Source: fewer trials spent on a
config whose schedule is wrong for the instance; the physical quantity is *wasted trials*, not
better tours.

## 12. Expected cost

Restart loses the current search state (except the incumbent tour): one full ascent may be re-run
at every switch. With 3 checkpoints, up to 3× ascent cost — which the Round-1 data shows is *not*
free (`preproc_s` dominates at 1 s budgets; the four `u5k` 1 s cells hit the time limit before their
first trial — `n_trials = 0`, `tle = 1` — and the completed `u5k` 1 s cells record `preproc_s =
15.9–16.0 s`, i.e. the budget is smaller than the preprocessing).

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | u5k, pr2392, pcb3038 (dev; all have `r1sched` config data) |
| control | best fixed config from `r1sched` at the same budget, same seeds (matched-budget) + random-switch schedule with the same number of switches |
| budget | 10 s and 60 s, wall |
| seeds | 3 |
| success threshold | bandit ≥ 0.5 % better than best fixed in ≥ 4 of 6 cells, and never worse than the random-switch control |
| cost estimate | ~1.5 CPU-hours |
| artifact | `tsp/routes/r6_b10/data/bandit_switch.json` |

## 14. Prior TSP attempts

Round 1 built an *offline* per-instance schedule grid (`tsp/runs/r1sched`) but there is no adaptive
schedule. Searched `research/` for "bandit", "UCB", "Thompson", "EXP3": none. The closest
programme-negative is "zero-gain exits are worse than kicks" (E5-A7-002, cited in the Round-6 B3
brief), which warns that mid-run restarts can waste the incumbent.

## 15. Risks and kill criteria

1. Restart cost ≥ arm payoff → the switcher loses everywhere; stop.
2. Non-stationarity inside a run makes the last-window comparison meaningless (window gain ≈ noise,
   see `K6-B10-011`'s seed-noise note) → stop.
3. The `algorithm_eval_protocol.md` random-control schedule already matches the bandit → the bandit
   is a complicated way to randomise.

## Correction history

Correction 2026-12-04 (AUD-V-6-001 follow-up; Lead note on the trial instruments).

- *Quoted as first written (§12):* "`preproc_s` dominates at 1 s budgets; `r1sched` p1 cells record
  `preproc_s ≈ 15.89 s` at `u5k` 1 s — the budget is smaller than the preprocessing." — over-general:
  only completed cells record a `preproc_s`; the time-limited ones record `n_trials = 0`. Replaced by
  the both-facts version.
- **Added:** the instrument constraint above. The host has **1 371 `trials.csv`** files, but
  `FindTour.c` writes only `trial,time_s,cost,penalty,improved,prec`, so no existing log supports a
  policy conditioned on trial content; the record's §13 experiment uses only the cost/time columns and
  therefore does not need the extension, whereas anything richer (which the restart-and-hand-off policy
  would ideally use) needs one.
