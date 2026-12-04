# K6-B3-001 — Concorde root cut-pulse: cascade separation, evidence gating, price-to-certify

- **Domain:** operations research (exact TSP solving)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** DECOMP, SUBSOLVE, LOCAL
- **Scores:** gain=3 match=3 scope=3 overhead=4 difficulty=4 maturity=5 novelty=3 cheap=3 →
  priority=9 (3+3+5+3+3−4−4 = 9; an earlier draft of the domain-report row said 12, corrected
  there — the row is generated from this number).
- **Sources:**
  - Concorde source tree, release 03.12.19, `/tmp/b3conc/concorde` (local copy of `co031219`;
    the download page `https://www.math.uwaterloo.ca/tsp/concorde/downloads/downloads.htm`
    was fetched and points at `../DOC/README.html`, which was fetched) —
    `TSP/control.c:417-2075`, `INCLUDE/tsp.h:40-45`, `TSP/tsp_lp.c:266-286`, `TSP/tsp_lp.c:2429-2570`.
  - `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` — supported: release identity,
    LP-solver dependency (QSopt/CPLEX), "all TSPLIB instances up to 15,112 cities",
    academic-use licence, callable library of 700+ functions.
  - `https://www.math.uwaterloo.ca/tsp/concorde/benchmarks/bench.html` — supported: the
    2003 benchmark table (parameters of the machine and CPLEX version, per-instance
    seconds and B&B nodes).

> **Evidence tags.** `[DOMAIN]` = read from the fetched Concorde source tree (the origin
> implementation); `[LIT]` = supported by a fetched page; `[HYP]` = our conjecture with a
> falsification condition; `[MEASURED]` = our run (command and artefact named).
> `[LIT-UNVERIFIED]` appears only in §14/survey text and carries no numbers.

## 1. Origin problem and history

Concorde solves the symmetric TSP to proven optimality by branch-and-cut over the subtour
LP relaxation. Its bottleneck is not the local search (Lin–Kernighan supplies tours in
seconds) but the root LP: the relaxation must be separated until its optimum equals the
integer optimum before branching is even cheap. The "cutting loop" is the piece of
software that does this separation, and its control flow was tuned over more than a
decade of TSPLIB experiments [LIT] (README: solver has solved all TSPLIB instances up to
15,112 cities; the benchmark table reports instances solved at one branch-and-bound node,
i.e. entirely by the separated LP).

## 2. Core mechanism and data structure

`CCtsp_cutting_loop(lp, sel, savelp, silent, rstate)` [DOMAIN, `TSP/control.c:468`]:

1. Open an edge generator `eginside` — either the full graph or the 50-nearest sparse
   graph (`CC_NO_NEAREST = 50`).
2. Inner loop, repeated while `newval > oldval + sel->roundtol` **or**
   `priceval < newval - sel->roundtol`, and `loopcount < LOOP_FULL = 25`
   (`control.c:2066-2068`), with an early exit if `lp->lowerbound >= lp->upperbound - 0.9`:
   a. `CCtsp_resparsify_lp` (drop columns not needed), read `x`, check integral.
   b. Fixed separator order, each followed by `call_add_cuts` (LP re-solve) and an
      integrality check that exits the loop: file cuts → cut pool (repeat while cutcount
      > 0) → connectivity → segments → fast blossom → Grötschel–Holland fast blossom →
      remote pool → block combs → grown combs → PR cliquetrees → exact subtours →
      exact blossoms → `tighten_lp` on the LP's cuts (severity 0.5, cap 500) and on the
      "close" x → double decker (10.0, 500) → star → handling (gated by `no_tighten`
      at 0.20) → cliquetree → teething (same gate) → pool tighten (0.1, 1000)/decker
      (2.0, 1000)/star/handling/teething (gated by `newval < oldval + nexttol`) →
      consecutive-ones → necklace → local cuts (chunk sizes 8..`maxchunksize`, default 16,
      several variants).
   c. `sparse_edge_check` → `CCtsp_addbad_variables`: price the sparse graph, add bad
      columns, update `lp->lowerbound = val + penalty` while `full_edges_valid`.
3. On inner-loop exit: `full_edge_check` (price at full precision), possible
   extra-connectivity pass, re-price.

The data structures that matter: the LP column graph (`CCtsp_lpgraph` with per-edge
`fixed` / `branch` flags), the cut pool hash table (`CCtsp_lpcuts`), the `tightcuts`
cut tree used by consecutive-ones/necklace, and the pricing chunk numbers
(`PRICE_GEN = 20000`, `PRICE_POOL = 1000`, `PRICE_ADD = 100`, [DOMAIN, `tsp_lp.c:286-292`]).

## 3. Why it wins

Three mechanisms, each a removal of redundancy:

- **Cost gradient.** Expensive separators (star, handling, teething, local cuts, pool
  tighten) run only after their *cheap witness tests* say the LP is not yet tight
  (`no_tighten`, `nexttol`). One LP re-solve is more expensive than any separator, so each
  separator activation must be justified by expected LP movement.
- **Evidence, then effort.** Cheap separators whose yield is zero cost a pass over the LP's
  support and nothing else; the expensive ones are gated.
- **Certify the restriction.** The LP is solved on a sparse edge set. The only thing that
  makes the sparse bound usable as a full-graph bound is the price step, which either finds
  a violated column (add it) or measures a *bounded* penalty (add the bound). `[DOMAIN]`
  `CCtsp_addbad_variables` keeps a penalty budget `CCtsp_PRICE_MAXPENALTY = 0.10` and adds
  columns with `rc < CCtsp_PRICE_RCTHRESH = −1e-5`. Volume: chunks of `PRICE_GEN =
  20000` candidate columns, up to the `PRICE_ADD = 100` most negative per LP round.

## 4. Complexity

Not polynomial and not claimed as such: each LP re-solve is the cost unit; the pulse does
a bounded number of re-solves per separator activation (at most a handful, because pool
search repeats only while cuts are found). Constants that matter on this host `[HYP]`:
LP re-solve on a sparse n-edge graph is the dominant term; separator pass is O(edges in
x + cuts in pool). `LOOP_FULL = 25` caps the inner iterations. Measured wall times for
Concorde are in the fetched benchmark page (one Xeon 2.8 GHz, CPLEX 6.5, 2003) — those are
the origin system's numbers, not ours, and are not transferable to this host.

## 5. Implementations

Concorde (source above) — academic-use licence per README [LIT]
("available for academic research use; for other uses, contact … for licensing options").
LP solvers used by Concorde: QSopt (free) or ILOG CPLEX (commercial) [LIT, README].
Whether a current free LP solver (Clp/GLPK) can be dropped in is not established here; the
build instructions in the fetched README only describe `--with-qsopt` and `--with-cplex`.
Concorde is not vendored in this repository and building it was out of scope this block.

## 6. Preconditions and known limitations

- Needs a fractional point and an LP. Every gate above is written in LP terms
  (`x`, `newval`, `priceval`, `penalty`). Without an LP there is nothing to gate.
- The pricing correctness argument needs *all* columns (or a separation oracle) at the
  end; the sparse check is a certified-never-exact shortcut. Any port must keep the
  full-edge check.
- Euclidean coordinates are assumed by the k-d-tree generator; MATRIX norms fall back to
  dense pricing which the README/source makes clear is the slow path.

## 7. TSP sub-problem match

`DECOMP` (which relaxation, on which edge set), `SUBSOLVE` (the LP / the separation
subproblem), `LOCAL` only in the weak sense that the separators are local operators on x.
What exactly it would compute on our side: a *witness* for a trial's failure that is not a
move — e.g. the degree-3 vertices of the 1-tree at trial end, or the violated SECs of the
fractional part of an edge-frequency vector. Nothing in the exact loop transfers directly to
a heuristic; only the *skeleton* (cheap test → expensive action → certify the restriction)
does.

## 8. Transfer: whole algorithm or mechanism only

`mechanism`. Survives: the gate + cascade + certify pattern, the ordering by cost, the
bounded-price certification idea. Does not survive: the LP itself (LKH has none), the
cut families (they are LP-space objects), the branch-and-cut termination logic.

## 9. Target instance families

Any Euclidean family; the pulse is matter-of-fact on uniform (u1k/u5k) and hardest on
clustered and line/grid-like families where comb separation has to work harder — not
measured here, and not implied by anything fetched.

## 10. Integration with LKH or our stack

Standalone stage around LKH: `vendor/builds/r4-src/LKH` with per-trial CSV (already
instrumented). A pulse would run between trials, reading the trial trace and writing a
candidate/lock file. The concrete interface that exists today: `CandidateFile` / `PiFile`
in LKH. A "scoping" pulse needs no file interface if implemented as a patch to
`LinKernighan.c`/`ReadParameters.c` (e.g. `PULSE_GATE`).

## 11. Expected gain and its source

[HYP] Gain would come from *less wasted budget* (kicks that start from a hopeless region are
suppressed). Predicted 0.3–1.5 % fewer trials-to-target at fixed wall time on clustered and
grid families; falsified if < 0.1 % on 6 dev instances, paired, at two budgets. The source
is the redundancy of re-exploring a region the relaxation has already declared tight.

## 12. Expected cost

[HYP] A witness extraction from a 1-tree is O(n); from an edge-frequency vector, O(edges).
An LP-based version at n = 1k is feasible with Clp, at 10k it is borderline on this host
(1–3 GB free); memory is the binding constraint per the charter. The pulse itself repeats
per trial, but the cheap witness test amortises.

## 13. Minimal falsifiable experiment

Gate-only ablation on 3 dev instances (u1k, c1k, g1k), 2 budgets, 5 seeds, control = same
binary with the gate disabled. Success: paired cost-at-budget improvement ≥ 0.1 % on at
least 2 of 3 instances at both budgets. Cost ≤ 90 min single-process. Command shape:
`OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b3.pulse_gate --instances u1k,c1k,g1k
--budgets 2,10 --seeds 5` (script not written; the experiment is pre-registered in
H6-B3-003).

## 14. Prior TSP attempts

Searched "Concorde cutting loop", "separate then price", `PRIOR_COVERAGE` B3,
`research/notes/*`. Found: the programme has never tried a relaxation-witness gating step
inside LKH. The nearest closed line is exact segment/window re-optimisation on mature tours
(`research/notes/r2-block-lns.md`, 0 ppm), which is a *repair* operator, not a gate — the
difference is that the gate decides *where* a kick starts and never re-optimises anything.

## 15. Risks and kill criteria

1. No LP ⇒ the gate reduces to a heuristic score that this programme has already measured
   as seed-noise (`E4-RK-001` static re-ranking; Round 5 §3 residual predictions).
2. The pulse needs a *tight* witness; the 1-tree witness is dense (every vertex is
   sometimes degree 3) and would gate everything or nothing.
3. Kick scoping may slow the search by preventing the broad diversification that makes
   LKH's kicks work.
Kill: gate fires on < 2 % or > 60 % of trials on all three instances, or gated and control
differ by < 0.05 % on all 3×2 cells.
