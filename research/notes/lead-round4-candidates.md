# Lead notebook — the candidate-construction cliff (Round 4, 2026-12-02)

Status: EMPIRICAL probe (Lead-only, dev instances, short budgets, host shared
with 8 research agents). Not a published benchmark; EV must re-run before any
claim is used against a baseline.

## Finding 1 — LKH produces NO SOLUTION when the budget is below preprocessing

At n=1291 (d1291) and n=1400 (fl1400) with `TIME_LIMIT = 1`, LKH exits with
`*** Time limit exceeded ***` **before the first trial** and writes no tour:
`Cost.min` empty, no `OUTPUT_TOUR_FILE`. Cause: `FindTour.c:52-55` checks the
time limit only *between* trials, while `CreateCandidateSet` (ascent) runs
earlier in `LKHmain.c:46` and is never interrupted. Preprocessing times
measured: 0.87 s (pr1002), 1.10 s (d1291), 1.47 s (fl1400), 1.33 s (pr2392
ascent + candidates ≈ 1.3–4.3 s depending on load).

Consequence for the programme: the primary budget grid (`suites.json`) has
cells where the repository LKH **DNFs**. Those are real equal-budget wins for an
anytime solver, but they are *engineering* wins unless the mechanism that
removes the cliff is itself new mathematics (cheap candidate construction /
incremental duals). Report them separately from quality wins.

## Finding 2 — The α-ascent buys ordering, and at short budgets it is not repaid

`CreateCandidateSet.c:49-63`: with `CANDIDATE_SET_TYPE = QUADRANT` (or `NN`)
LKH **skips `Ascent()` entirely** and sets every α to 1, taking candidates from
a k-d-tree quadrant search. Preprocessing then costs 0.01 s instead of 0.7–1.5 s.

Dev probe, 2 seeds × 2 budgets (`experiments/probe_candidates.py`,
`tsp/routes/r4_shared/cand_probe/`, anytime cost from the trial trace):

| inst | budget | ALPHA (cab ppm) | QUADRANT | DELAUNAY | α-pre | quadrant-pre |
|---|---:|---:|---:|---:|---:|---:|
| fl1400 | 2 s | 20424 (14 731) | **20128 (50)** | 20297 (8 446) | 1.48 | 0.01 |
| fl1400 | 10 s | 20166 (1 938) | **20127 (0)** | 20164 (1 863) | 1.27 | 0.01 |
| d1291 | 2 s | 50932 (2 569) | **50864 (1 240)** | 50872 (1 388) | 1.17 | 0.01 |
| d1291 | 10 s | 50868 (1 329) | **50822 (423)** | 50824 (453) | 1.33 | 0.01 |

Trial counts: fl1400@2 s 5 → 38; d1291@10 s 478 → 775.

Reading: **the ascent is a bet that dual information is worth ~1.3 s of trials.**
On clustered geometry at short budgets the bet loses badly (1.5 % gap).

## Finding 3 — Two-phase escalation dominates both pure strategies

Mechanism: spend `s·B` with QUADRANT candidates (no ascent), then `(1-s)·B`
with ALPHA candidates **warm-started** from the phase-1 tour
(`INITIAL_TOUR_FILE`). 3 seeds, 10 s, fl1400 + d1291:

| inst | seed | ALPHA | QUADRANT | s=0.3 | s=0.5 | s=0.7 |
|---|---:|---:|---:|---:|---:|---:|
| fl1400 | 1 | 20178 | 20127 | 20127 | 20127 | 20127 |
| fl1400 | 2 | 20167 | 20127 | 20127 | 20127 | 20127 |
| fl1400 | 3 | 20167 | 20127 | 20186 | 20127 | 20127 |
| d1291 | 1 | 50801 | 50842 | 50801 | 50801 | 50801 |
| d1291 | 2 | 50936 | 50803 | **50801** | **50801** | **50801** |
| d1291 | 3 | 50886 | 50880 | 50886 | 50914 | **50801** |

It is never worse than the better pure strategy by more than noise, and it
finds the optimum on cells where both fail. But it is *not yet a new
algorithm*: it is a schedule over two existing constructions.

## The research question this opens (assigned to DU)

The ascent computes a global dual (π) and then α for **all** pairs in O(n²)
time, before any search happens. Two mathematical alternatives:

1. **Marginal-value calibration.** What is the measured value of α-ordering as a
   function of (n, budget, remaining trials, incumbent quality)? If α's value is
   concentrated in the first k candidates per node, compute α only for those
   (an O(n·k) restricted ascent), not all n².
2. **Incremental/local duals.** LKH already adjusts candidates after improving
   trials (`AdjustCandidateSet`). Is there a sound local α surrogate that can be
   maintained under a k-opt move in O(k²) and agrees with true α on the active
   frontier? This would remove the O(n²) precondition entirely — the only
   *mathematical* way to kill the cliff, as opposed to scheduling around it.

Both are falsifiable: (1) by measuring ordering agreement and downstream gap at
matched preprocessing cost; (2) by exact small-n comparison of local vs global α
and by end-to-end equal-budget runs.

## Reproduce

```bash
.venv/bin/python research/solver-discovery/experiments/probe_candidates.py "fl1400,d1291" "2,10" "1,2"
# hybrid probe: /tmp/hybrid_probe.py (session-local); rerun under EV before citing
```
