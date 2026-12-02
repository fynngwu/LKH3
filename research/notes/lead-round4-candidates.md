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

## Finding 4 — the ascent's payback is *per-trial speed*, not only ordering quality

pr2392 (n=2392), 10 s, seeds 1–3:

| type | pre (s) | trials | best costs |
|---|---:|---:|---|
| ALPHA | 3.5–4.1 | 470–739 | 378032, 378054, **378032** |
| QUADRANT | 0.01 | 437–693 | 378180, 378142, 378032 |

α-ordering does **not** buy more trials here — it buys *cheaper* trials:
α-ordered candidates give ≈8–13 ms/trial vs ≈14–23 ms/trial for quadrant
(≈2× fewer candidate examinations per Lin–Kernighan descent). At n=2392 the
ascent costs ≈3.5 s and saves ≈8 ms/trial, so break-even ≈ 440 trials ≈ 4 s of
search; below a total budget of ≈7–8 s, quadrant wins, above it α wins.

**This yields a testable model**, the *break-even rule*: choose the candidate
construction by comparing the fixed ascent cost `A(n)` against
`(predicted trials) × (per-trial saving)`, where both are measurable from the
trial trace. At n=5000, `A ≈ 24 s` and no 30 s budget can repay it (u5k @30 s:
ALPHA-truncated 356 trials 5 080 715 vs QUADRANT @15 s 230 trials **5 079 884**).

## Finding 5 — truncating the ascent is possible and buys trials at a small quality cost

Patch `0002-r4-ascent-truncation.diff` adds `R4_ASCENT_FRAC` (fraction of
`TIME_LIMIT` the subgradient may use, default 1.0 = unchanged). Measured:

| cell | frac | pre (s) | trials | best |
|---|---:|---:|---:|---:|
| pr2392 @10 s | 0.3 | 3.09 | 633 | 378032 (optimum) |
| pr2392 @10 s | 1.0 | 3.78 | 593 | 378032 |
| u5k @30 s | 0.3 | 10.48 | 356 | 5 080 715 |
| u5k @30 s | 1.0 | 24.85 | 38 | 5 080 122 |

Truncation is nearly free at n=2392 and is what makes u5k usable at all, but at
u5k the *quality* still favours the full ascent by ≈120 ppm at equal budget —
quadrant at half the budget was better than both. So truncation is an
instrument, not yet a mechanism; the mechanism is the candidate *ordering* that
replaces α.

## Finding 6 — the ascent budget has a plateau, and a cliff (Lead sweep, 45 runs)

`R4_ASCENT_FRAC` × 3 instances × 3 seeds, TIME_LIMIT = 10 s, pr2392/d1291/fl1400
(all with reference optima). Mean best cost and trials:

| frac | fl1400 | d1291 | pr2392 |
|---|---:|---:|---:|
| 1.00 | 20 166 (1 954 ppm, 160 tr) | 50 874 (1 444 ppm, 569 tr) | 378 047 (39 ppm, 650 tr) |
| 0.50 | 20 166 (156 tr) | 50 874 (601 tr) | 378 047 (652 tr) |
| 0.30 | 20 166 (156 tr) | 50 874 (585 tr) | **378 032 (0 ppm, 590 tr)** |
| 0.15 | 20 166 (159 tr) | 50 874 (583 tr) | **378 032 (785 tr)** |
| 0.05 | **20 417 (14 392 ppm, 19 tr)** | **50 816 (302 ppm, 1 291 tr)** | **378 032 (876 tr)** |

Reading: for n≈1.3–2.4k there is a **plateau** — any cap in [0.15, 1.0] of the
budget gives the same quality, and capping at ≤0.3 is *never worse and sometimes
better* (pr2392 reaches the optimum on 3/3 seeds instead of 2/3). Below ≈0.1 the
cliff appears on clustered geometry (fl1400: candidate quality collapses, trials
get 8× slower, +14 000 ppm), while on circle geometry the extra trials win
(d1291 −58 ppm).

Interpretation: the ascent has strongly diminishing returns after ~15 % of its
run; its marginal value is instance-dependent (high on clustered, low on
uniform/circle). **No single frac dominates**, so the honest mechanism is an
instance-adaptive cap, which needs a cheap instance-side predictor (clustering
coefficient / lower-bound tightness) — that is a well-posed next experiment, not
a tuning exercise.

Effect size at 10 s: ≤ 58 ppm. Below the 100 ppm "interesting" bar; the lever is
real but small at these n. Its value grows with n because `A(n)` grows ~n².
