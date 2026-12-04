# K6-B12-007 — Step-wise optimal search + variance estimation: spending plan-time on measurement instead of on a bigger exact solver

- **Domain:** databases / AI search — planning under a noisy cost model
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** research-frontier (published; not in production optimisers)
- **Modules:** BUDGET, SELECT, CLASSIFY
- **Scores:** gain=3 match=3 scope=4 overhead=2 difficulty=2 maturity=2 novelty=4 cheap=4 → priority=3+3+2+4+4−2−2=**12**
- **Sources:**
  - https://www.postgresql.org/docs/current/runtime-config-query.html — `geqo_effort` "Controls the trade-off between planning time and query plan quality … Larger values increase the time spent doing query planning, but also increase the likelihood that an efficient query plan will be chosen." `[LIT]` — the *existence* of an effort dial as an explicit design object.
  - https://www.duckdb.org/2024/11/14/optimizers.html — "the Join Order Optimizer will be able to inspect the statistics of the table during the optimization process and produce a new plan according to the new state of the data"; tables show optimized vs unoptimized execution as table sizes grow 1K → 100M `[LIT]` (the *direction*: the plan must track changing data; numbers are the origin benchmark's and are not a TSP claim).
  - https://api.crossref.org/works?query.bibliographic=dynamic+programming+join+order+Leis — returned DOI **10.1145/1376616.1376672** (Moerkotte & Neumann, "Dynamic programming strikes back", SIGMOD 2008) — metadata only. The step-wise optimal search / variance-estimation paper (attributed, `[LIT-UNVERIFIED]`, to Leis, Gubichev, Kemper, Neumann, VLDB 2015) was **not** fetched; nothing in this record's mechanism section is quoted from it.

## 0. Why this record exists

This is the second half of Q1 (join ordering): after DP stops scaling, the DB field has
a fourth tier beyond greedy and GEQO — **spend a little planning time to *estimate* the
quality of a greedy plan, and only pay for DP when the estimate says it pays**. That
is a mechanism about *when to use an exact solver*, which is exactly the programme's
open question around its `k ≤ 16` exact-DP horizon. Marked as a DB-tier mechanism,
not claimed as a proven result.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` (attribution only, not fetched) Leis et al. 2015 observed that
bushy DP-over-subsets had become affordable again for medium joins, and proposed
*step-wise optimal search*: a greedy plan that is optimal **within the class of plans
of a given height h** (h = 1 left-deep, h = n bushy), found by a small DP with `h`
levels, plus *variance estimation*: run a handful of search variants and, if their
estimated costs agree, a greedy plan is defensible; if they disagree, escalate to the
full DP. The engineering insight is that the *decision* (greedy vs DP) can itself be
made from cheap statistics.

## 2. Core mechanism and data structure

Two objects:

1. **Step-wise optimal search at height h**: DP over *sets of relations* still, but only
   up to `h` join-tree levels; `h = 1` is left-deep, growing `h` expands the plan class
   monotonically toward bushy. Cost: `O(2^n · n · h)` ≈ the DP itself for `h = n` but
   with a much smaller state count for small `h` (level-1 plans are `n!`-free, level-2
   costs `O(2^n)` splits in the worst case — `[LIT-UNVERIFIED]`).
2. **Variance estimation**: evaluate ≥ 2 *different* cheap planners (e.g. greedy with two
   tie-breaking rules, or greedy at h=1 and h=2); if their chosen plans' costs agree
   within a tolerance, stop; else escalate.

The decision variable is *planning effort*, the information is the *disagreement* of
cheap planners. No new data structure: an array of plan costs per height.

## 3. Why it wins

It turns a *hard* threshold (PostgreSQL's `geqo_threshold = 12`, `[LIT]`) into a
*measured* one: instead of "n ≥ 12 ⇒ stop being exact", it is "when cheap planners
disagree beyond τ ⇒ be exact". The invariant: for the classes where all cheap planners
agree, exhaustively searching cannot find much (the cost landscape is flat); where they
disagree, the landscape has structure worth searching. This is a *statistical*
argument, not a worst-case one.

## 4. Complexity

Cheap-plan runs: `O(n²)` to `O(2^n)` for h=2; variance estimate = k cheap runs, k = 2–4.
Memory: `O(2^n·h)` plan costs at height h — at n=16, h=2 this is the `2^16·16` = 1 M
states problem again unless restricted to two-set joins of subsets, which is `O(3^n)`.
So the "cheap" tier must be h ≤ 2 *with connectivity pruning*, else memory is the DP.

## 5. Implementations

Only research code (of the unfetched authors). No production database uses it as far
as the fetched PostgreSQL/DuckDB docs show (DuckDB fetched docs describe the Join Order
Optimizer without mentioning step-wise search). Not vendorable.

## 6. Preconditions and known limitations

1. Requires *several cheap planners whose disagreement is informative*. In TSP the
   analogues are: two different block partitions of the same tour; the same block
   solved exactly vs. by 2-opt; different kick sets. Whether their disagreement
   predicts the value of exact solving is an empirical question (see §13) and the r2
   data (0 improvable windows) says the landscape there is **flat everywhere**, i.e.
   "all cheap planners agree" — which is exactly the gate's stop condition.
2. The "variance" must be of *plan quality*, not of execution time; TSP top-quality
   variance across cheap planners on mature tours is zero.

## 7. TSP sub-problem match

`BUDGET` (should this block get the exact DP?), `SELECT` (which cheap block solver to
trust), `CLASSIFY` (instances/regions where cheap planners disagree). Concretely: run
2-opt-only and 3-opt-only one pass on a block; if the resulting block costs differ by
more than τ, pay for exact DP on that block; else skip. This is testable entirely on
existing segment CSVs.

## 8. Transfer: whole algorithm or mechanism only

**mechanism** (the disagreement gate). The step-wise optimal search itself is a DP
variant that the programme already has (it *is* the exact block DP); the transferable
innovation is using cheap-plan disagreement as a gate.

## 9. Target instance families

Clustered/mixed where different move sets find different local optima within a block;
near-mature tours everywhere (the gate would fire nowhere = the r2 result, predicted).

## 10. Integration with LKH or our stack

`tsp/mathtools/coarsen.py` gate: `should_solve_exactly(block)` computed from the
disagreement of one 2-opt pass and one 3-opt pass (both in `tsp/mathtools/local.py` —
with the known `three_opt` completeness alarm X5-A5-002 and the `or_opt` alarm I, so
those must be accounted for). No new dependency.

## 11. Expected gain and its source

`[HYP]` Quality: 0 (r2 says no improvable blocks). Cost: exact-DP CPU saved where the
gate does not fire; the *gain* is budget, not ppm. Magnitude: if the gate fires on
< 5 % of blocks on mature tours (r2 measured improvable fraction 0.0–0.47 % on kicked
tours), the saving is ≥ 90 % of block-DP time. Falsified if the gate's true-positive
rate on kicked tours (where improvements exist) < 50 %.

## 12. Expected cost

Cheap planners already exist. Per block, two local-search passes ≈ 10–50 µs at block
size ≤ 50, versus the exact DP's 0.13–88 ms (`r2-block-lns`). Gate overhead < 1 %.
Memory O(block). This is the most memory-friendly record of B12.

## 13. Minimal falsifiable experiment

Use `tsp/runs/blocklns/cells/*/segments.csv` (columns include initial/final cost and
improvement). For each window compute the disagreement of a 2-opt pass and a 3-opt pass
restricted to the window (or reuse recorded per-window stats if present); pre-register
AUC ≥ 0.6 for predicting "improvable" on the kick control (u5k kicked, seed 7). Control:
solve everything. Cost ≤ 10 CPU-min, memory trivial.

## 14. Prior TSP attempts

Searched knowledge base for "variance estimation", "planning time", "step-wise":
none. `[LIT-UNVERIFIED]` hyper-heuristics use "improvement measurement" in a similar
spirit (adaptive operator selection) without the exact-solver gate. No fetched source.

## 15. Risks and kill criteria

1. No positives to learn from (mature tours) — kill the gate on mature-tour data and
   restrict it to kicked pipelines.
2. The cheap planners are not independent (2-opt and 3-opt share the tour) — kill if
   the two disagreements at h=1 and h=2 are perfectly correlated.
3. Re-derives K6-B12-001's gating idea with more machinery — merge into that line if
   both survive the same artifact.
