# K6-B3-005 — Chained Lin–Kernighan primal start (greedy tour → LK → fixed kick count → restart from best)

- **Domain:** operations research / heuristic TSP
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** INIT, LOCAL, PERTURB
- **Scores:** gain=3 match=4 scope=4 overhead=2 difficulty=2 maturity=5 novelty=3 cheap=3 → priority=14
  (3+4+5+3+3−2−2 = 14)
- **Sources:**
  - Concorde source tree 03.12.19 at `/tmp/b3conc/concorde`: `TSP/tsp_call.c:520-600`
    (`find_good_tour`: greedy tour via `edgegen`, LK with `quadnearest = 2` edge set,
    kick count `100` for n > 400 else `n/4` by default and `500`/`n/2` with `trials`,
    `CC_LK_GEOMETRIC_KICK`, final LK run from best with `2 * kicks`), `TSP/tsp_call.c:681-684`
    (branch-node LK plan: `count = 10`, `quadnearest = 2`, `greedy_start = 0`,
    `nkicks = n/100 + 1`).
  - `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` — supported: `LINKERN/linkern`
    is a standalone executable in the release, and the TSP solver needs an LP solver.
  - `https://www.math.uwaterloo.ca/tsp/concorde/benchmarks/bench.html` — supported: the
    benchmark table; the fetched text mentions `-s 99 -k 100` in the README only (README),
    not a timing claim.

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

Branch-and-cut needs a good tour at every node to prune (upper bound) and to fix edges.
Chained LK — repeated LK descents separated by random kicks, keeping the best — was the
dominant heuristic for Euclidean TSP before LKH; Concorde embeds it as the primal engine.

## 2. Core mechanism and data structure

[DOMAIN] For the root: build the greedy tour from the candidate edge set
(quadrant-nearest with `quadnearest = 2`), run LK once (no kicks), then `trials` LK runs
from *prev-best* tours with fixed `kicks`, then one final LK from the best with `2*kicks`.
At branch nodes: 10 LK runs, `nkicks = n/100 + 1`, no greedy start (the LP-guided
neighbourhood is used instead — the branch node's edge set comes from the LP support).

Data: candidate edge lists per vertex (k-d tree quadrant search) + the tour as a
permutation; kicks are double-bridge style geometric kicks.

## 3. Why it wins

Concentration of effort around the best tour found, with a fixed, small number of kicks so
each run is bounded; and the "final run from best with doubled kicks" exploits that the
best tour has the most fruitful neighbourhoods. In LKH terms this is the `RUNS` structure
(one trial = one chained run; the best tour seeds the next).

## 4. Complexity

[LIT-UNVERIFIED] LK descent per trial is O(n·k) amortised; kicks add O(1) per kick. The
kick schedule above is the constant that matters: 100 kicks per run at n > 400.

## 5. Implementations

- Concorde's `LINKERN` (same tree; academic-use licence per README [LIT]).
- LKH-3 itself (`vendor/lkh3-official`) implements the successor heuristic with `RUNS`,
  `MAX_TRIALS`, `KICKS`, `KickType` — README of LKH not fetched this session, so the
  parameter names are quoted from the repository's `ReadParameters.c` usage only
  (`[DOMAIN]` local source, not a fetched URL).

## 6. Preconditions and known limitations

- Needs a candidate edge set; the quadrant generator is Euclidean.
- Fixed kick counts do not adapt to n; at n = 10k the schedule is still linear in n.
- Same line as LKH: the programme has already measured that time-budget scheduling of
  LKH trials and stall-triggered restarts are CLOSED (round-1 anytime scheduling).

## 7. TSP sub-module match

`INIT` (greedy tour + candidate edge set), `LOCAL` (LK), `PERTURB` (kick schedule). What it
would compute on our side: nothing new — it is LKH's own organisation. The *comparison*
value is that Concorde's numbers come with node counts, so the split "heuristic quality"
vs "bound quality" is visible.

## 8. Transfer

`whole` — but only as a baseline we already have. Not a new mechanism for LKH.

## 9. Target families

Uniform and clustered Euclidean; the LP-guided variant at branch nodes is not applicable.

## 10. Integration

`vendor/lkh3-official` with `RUNS`/`KICKS` is the existing interface; no change proposed.

## 11. Expected gain

[HYP] 0 % over LKH as a mechanism; value only as a reference for reproducibility (Concorde
prints `LK Initial Run` / `LK Run i` / `LK Run from best`, which can be compared against
LKH's trial trace). Any claim of gain is falsified by the closed scheduling line.

## 12. Expected cost

None beyond running an existing binary.

## 13. Minimal falsifiable experiment

Not proposed: this is a baseline, not a hypothesis. If someone wants the comparison, the
cheapest decisive test is running Concorde's `linkern` on 3 dev instances vs LKH `RUNS=1`
at equal trials — out of scope this block (no timing runs).

## 14. Prior TSP attempts

LKH is the direct descendant; the programme has measured equal-budget comparisons against
LKH-3.0.6 in Rounds 1–4 (0-for-5). Chained-LK itself was never compared to LKH here.

## 15. Risks and kill criteria

Killed by design: it is already LKH's mechanism. No further work unless a Concorde build
becomes available for a *bound-quality* comparison, which is a different question.
