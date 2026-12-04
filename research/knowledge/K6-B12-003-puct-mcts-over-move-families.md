# K6-B12-003 — PUCT selection over move families (2-opt / 3-opt / or-opt / kicks) at fixed trial budget

- **Domain:** AI search — Monte Carlo tree search / bandit allocation
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier for this use; textbook for UCT/PUCT themselves
- **Modules:** BUDGET, GLOBAL
- **Scores:** gain=3 match=4 scope=5 overhead=1 difficulty=3 maturity=3 novelty=4 cheap=4 → priority=3+4+3+4+4−1−3=**14**
- **Sources:** none fetched that supports the MCTS transfer itself. The only fetched
  source touching allocation is https://www.postgresql.org/docs/current/runtime-config-query.html
  (`geqo_effort` "Controls the trade-off between planning time and query plan quality"),
  which supports only the *principle* of an effort dial, not MCTS.
  `UCT`/`PUCT` (`[LIT-UNVERIFIED]`: UCT/Auer et al.-style confidence bound, PUCT, AlphaZero-style tree search) are `[LIT-UNVERIFIED]` here —
  standard references not fetched this session. **This record therefore carries no
  `[LIT]` claim about MCTS and is not counted as a fetched-source deep dive.**

## 0. Why this record exists

Q3 of the brief: does PUCT over *move families* at fixed budget beat LKH's fixed move
schedule (5-opt with don't-look bits per trial, `LinKernighan.c`)? The control is
unusually clean because LKH's schedule is deterministic: the same number of candidate
tests with a *different allocation*. Everything below that is not a fetched fact is
labelled `[HYP]`; the mechanism is specified so someone can implement it without
reading MCTS papers.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` Monte Carlo tree search with UCT-style and PUCT-style selection
(`[LIT-UNVERIFIED]`, standard references) makes a *sequential* decision under a
simulation budget by balancing exploitation (`mean value / visits`) and exploration
(`c·prior·sqrt(total)/(1+visits)`). Its known advantage over fixed schedules is in
trees with heterogeneous branch value. `[HYP]` LKH's move selection is exactly such a
tree: a 2-opt move has a different success probability and payoff per node test than a
5-opt move depending on instance and phase.

## 2. Core mechanism and data structure

Keep one cumulative bandit over **move families**, not over individual moves:

```
for each family f in {2opt, 3opt, oropt1..3, segment2opt, kick}:
    wins[f], tests[f], value[f]           # per-trial counters (int32)
each trial t:
    f  = argmax_f  mean[f] + c * sqrt(2 ln(T) / tests[f])          # UCB1, T = total tests
    run family f from the current tour, with LKH's ordinary don't-look bits, capped
      at M_f node tests (M_f = the family's measured tests-per-trial in the schedule)
    rew = (cost_before - cost_after) / M_f_used,  clamped at 0          # gain per test
    wins[f] += rew, tests[f] += M_f_used
```
Two refinements matter and both have a clean control: (i) the reward must be
**normalised by tests spent**, otherwise large families dominate; (ii) hysteresis — a
family is not re-selected while it is still "productive" on the current tour (a switch
mid-descent wastes the don't-look state). The nested version (PUCT over *families* then
over *start nodes* inside a family) is the direct factual-PUCT analogue and needs a
per-node prior — that prior is the place where LKH's α (candidate ordering) would plug
in, i.e. this composes with `ALPHA` rather than replacing it.

## 3. Why it wins

`[LIT-UNVERIFIED]` UCB-style allocation has a log-regret guarantee against the best
fixed family **in hindsight**. `[HYP]` If LKH's fixed schedule is near-optimal on
average, the bandit converges to that schedule and loses nothing (regret ≈ O(log T/T));
the upside is on instances where the fixed schedule is badly chosen (grid instances:
or-opt vs 2-opt; clustered: kicks). The mechanism makes the *decision once per trial*,
cheap relative to a trial (8–13 ms at n=2.4k, `lead-round4-candidates.md`).

## 4. Complexity

Per trial: O(|families|) to choose + O(1) to update ⇒ negligible against a trial of
10³–10⁴ node tests. Memory O(|families|) — nothing. The cost is **variance**: with
families differing in tests-per-trial by 10×, mean estimates need hundreds of trials;
at 60 s the trial count at n=2.4k is at most 10⁴ in the best case (8–13 ms per trial,
`lead-round4-candidates.md`) and fewer when trials are expensive, so the sample is marginal; at n=2k with 8–13 ms it is fine.

## 5. Implementations

LKH has the move machinery already (5-opt = or-opt + 2-opt + 3-opt build). The bandit is
~50 lines in C inside `LinKernighan.c`'s trial loop; no external library. Mature
implementations of MCTS exist (open-source game engines) but they target games;
nothing is worth vendoring. Repo/licence: none read (nothing vendored).

## 6. Preconditions and known limitations

Precondition: families must be *comparable* in reward units — achieved by normalising on
node tests. Failure on TSP: (a) the reward is mostly **zero** for most trials on
near-mature tours (the same fact that killed restarts, `r1-anytime-scheduling.md`), so
the bandit sees almost no signal; (b) LKH's schedule already adapts per trial by the
don't-look bits and by `Kicks` (count and type), so part of the "adaptivity" is there;
(c) fixing the budget per family (`M_f`) changes semantics: LKH's 5-opt runs until no
improvement in a sub-family, not for a fixed number of tests.

## 7. TSP sub-problem match

`BUDGET` (how much of the trial goes to which move family) and `GLOBAL` (the outer
allocation across trials). Not `LOCAL`: the moves are LKH's.

## 8. Transfer: whole algorithm or mechanism only

**mechanism.** What survives is the *allocation rule* and its reward definition
(gain per node test). What does not survive is the tree: there is no simulated rollout —
the "value" is an actual local-search result, which makes it closer to
`successive halving` / `racing` over algorithms than MCTS.

## 9. Target instance families

Grid (`g1k`) and clustered (`c1k`/`c5k`) where the best family should differ; large n
(n≥5k) where a trial is expensive and each allocation decision is worth more; NOT
near-mature uniform tours (§6a).

## 10. Integration with LKH or our stack

Patch to `SRC/LinKernighan.c` trial loop; expose `R6_PUCT=1` and per-family caps in the
parameter file; log per-trial (family, tests, gain) with the existing `R4_TRIAL_FILE`
instrumented binary (`vendor/builds/r4-src/LKH`). Interface = parameter file + one CSV
column.

## 11. Expected gain and its source

`[HYP]` Gain comes from *fewer node tests for the same tour quality*, i.e. more trials at
fixed wall time — not from better tours per se. Under the r1 result (cheaper trials did
not buy quality: "cost-preserving exits worse than kicks", E5-A7-002 and the P3 entry in
`r1-anytime-scheduling.md`), the honest bracket is **−100…+200 ppm**; falsified if less
than +50 ppm at 10 s on ≥6/10 dev instances. The expected-positive case needs a
large-n, short-budget regime where trials are few and each allocation matters.

## 12. Expected cost

Negligible: ≤0.1 % of trial time, O(1) memory. Implementation 1–2 days.

## 13. Minimal falsifiable experiment

Instrumented binary, 6 dev instances (g1k, c1k, u1k, pr2392, pcb3038, fnl4461),
budget 10 s, 5 seeds, control = identical binary with PUCT disabled (fixed LKH
schedule), pre-registered threshold: ≥ +50 ppm mean on ≥6/10 dev instances at equal
wall, plus node-tests-per-ppm must not degrade. Cost ≈ 6 × 2 × 5 × 10 s = 10 CPU-min;
memory irrelevant. **No LKH run done this block** (knowledge-mining routes run none).

## 14. Prior TSP attempts

Searched `research/notes` and knowledge base for "MCTS", "UCT", "bandit", "PUCT" —
found none. `[LIT-UNVERIFIED]` There is a body of work on "MCTS for TSP" and on
adaptive operator selection in evolutionary TSP solvers (hyper-heuristics such as
adaptive large neighbourhood search, Ropke & Pisinger) — not fetched, not cited with
numbers. LKH itself uses a fixed 5-opt schedule plus `Kicks`/`MaxTrials`.

## 15. Risks and kill criteria

1. **No-signal risk (highest).** On near-mature tours most trials have zero reward ⇒
   the bandit is a random switch. Kill if median nonzero-reward fraction per trial is
   < 10 % on the instance set before running the end-to-end test.
2. **Prior-negative risk.** E5-A7-002: cheaper trials did not convert into quality at
   short horizons. Kill if PUCT's trial count gain does not convert to +50 ppm.
3. **Confound risk.** Changing `M_f` caps changes LKH's semantics; the control must
   be the *same caps* with round-robin allocation, otherwise the comparison measures
   the cap, not the allocation.
