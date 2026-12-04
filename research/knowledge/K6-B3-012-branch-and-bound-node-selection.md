# K6-B3-012 — Best-first vs DFS branch-and-bound with strong branching

- **Domain:** operations research
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** production
- **Modules:** GLOBAL
- **Scores:** gain=1 match=1 scope=3 overhead=4 difficulty=4 maturity=5 novelty=2 cheap=2 → priority=3
  (1+3+5+2+2−1−... — the honest sum is 1+1+5+2+2−4−4 = 3)
- **Sources:**
  - Concorde source tree 03.12.19 at `/tmp/b3conc/concorde`: `TSP/branch.c:371-440`
    (`CCtsp_find_branch` with `nwant` tentative branches), `branch.c:2293-2400`
    (`CCtsp_find_branch_edge`: "middle" = edge with x closest to 0.5 among unfixed,
    unbranched; `CCtsp_BRANCH_STRONG` calls `find_strong_branch`), `concorde.c` usage text
    (`-d` dfs branching, `-J` tentative branches, `-B` do not branch).
  - `https://www.math.uwaterloo.ca/tsp/concorde/benchmarks/bench.html` — supported: per
    instance B&B node counts (most = 1).
  - `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` — supported: licence scope.

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

Branch-and-bound node selection (best-first / depth-first / best-estimate) and the
branching variable choice (fractional edge near 0.5, strong branching, clique branching) are
the classic MIP controls [LIT-UNVERIFIED: Achterberg 2007]. Concorde supplies both.

## 2. Core mechanism and data structure

[DOMAIN] `CCtsp_find_branch_edge` walks the LP support, skips `fixed`/`branch` edges, and
takes the edge with x closest to 0.5 (`maxdiff = min(1 − x, x)` maximised); strong branching
is available; tentative branches (`-J #`) probe several and take the best. Node selection is
selected by `-d` (DFS) vs default.

## 3. Why it wins

A fractional edge is the only genuinely undecided decision; branching on it halves the
space with certainty of progress. Strong branching costs LP solves per candidate.

## 4. Complexity

Strong branching: one LP re-solve per tested edge per node. Best-first: memory for open
nodes.

## 5. Implementations

Concorde (academic-use licence per README [LIT]). SCIP/Gurobi branch rules not fetched.

## 6. Preconditions and known limitations — why screened out

Branch-and-bound is meaningful only inside an exact search with a bound and open nodes.
LKH's trial search is a heuristic without a branch tree, and the programme's anytime regime
never reaches the node counts where branching choices differ (the benchmark table shows
most instances at one node). Additionally, any equal-budget branching comparison is a
timing comparison, which the block forbids.

## 7. TSP sub-problem match

`GLOBAL` only in the exact-solver sense. Nothing to compute on a heuristic tour.

## 8. Transfer

`analogy-only`. The one idea worth keeping is the *middle-edge* principle (branch on the
most undecided thing) — LKH has no undecided thing.

## 9. Target families

n/a.

## 10. Integration

None.

## 11. Expected gain

0. Screening on precondition failure, not on a measurement.

## 12. Expected cost

n/a.

## 13. Minimal falsifiable experiment

None proposed; the screen is the precondition ("no LP, no tree").

## 14. Prior TSP attempts

Not applicable to LKH.

## 15. Risks and kill criteria

Screened out. Re-open only if the programme ever builds an exact solver at n ≤ 300, where
Concorde's node counts (fetched table) show most instances solve at the root.
