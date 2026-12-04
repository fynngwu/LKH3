# B3 — operations research, exact algorithms and mathematical programming

- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Technique profiles:** 15 (K6-B3-001…015; 6 deep-dive, 6 profiled, 3 screened-out)
- **Hypotheses:** H6-B3-001, H6-B3-002, H6-B3-003; probe: `E6-B3-PROBE`
- **Probes run:** one (≈175 s, one process): `OMP_NUM_THREADS=1 B3_ROUNDS=1 B3_REPAIR=0
  B3_DESIGN_ROOTS=4 .venv/bin/python -m tsp.routes.r6_b3.probe_intermediate` on eil101,
  pr1002, u1k. No LKH run, no timing comparison. Results §3.1; `E6-B3-PROBE`.

## 0. Scope and boundary

This report covers the OR/exact-methods mechanisms named in the B3 brief: cutting planes
and separation (Concorde's root pulse), the 1-tree relaxation and its fixing certificates,
Lagrangian decomposition, set partitioning and column generation, constraint-programming
propagation on `circuit`, Dantzig–Wolfe/Benders, and reduced-cost fixing.

Left to other routes: SAT/CP *conflict learning* (B8 owns learning; B3 owns propagation
strength), graph partitioning for decomposition (B2), multilevel/multiscale numerics (B4),
statistical-physics search (B9), and every equal-budget speed comparison (out of scope for
the whole block by charter §6). The LNS family that B3's brief lists (ruin-and-recreate,
Shaw removal, local branching, RINS, feasibility pump) is treated only in so far as it is
a *reduced-cost* rule; the destroy/repair mechanism itself is closed for this programme
(`research/notes/r2-block-lns.md`, 0 ppm) and is not re-opened here.

Out of reach this block: no LP run, no Concorde build, no CP model; statements about those
are `[LIT]` (fetched page), `[DOMAIN]` (fetched origin source / repository) or `[HYP]`.

## 1. Why this field matters for the TSP

(a) **OR shares the TSP's bound structure, not its search structure.** A good tour rarely
has a direct improving move; a good *relaxation* almost always has a witness (a degree-3
vertex, a violated comb, a fractional edge), and every OR mechanism is "find the witness,
act on it". The TSP analogue of a witness must therefore be a deviation of the tour from a
relaxed object. Testable claim, measured in §3.1: incumbent edges with strictly positive
reduced cost number exactly 2 of n at reference quality on all three dev instances — an
`O(1)` non-vacuity signal, not a payoff.

(b) **The binding resource is the number of separating/pricing calls, not arithmetic.**
Concorde's pulse is a cascade of separators at decreasing cost, each followed by an LP
re-solve, ended by the cheapest test (pricing), with a full price at most every
`LOOP_FULL = 25` inner iterations (`TSP/control.c:465`). In LKH the analogous unit is the
trial; the pulse would be "separate → re-optimise → price" between trials. Testable claim
(H6-B3-003): inserting it changes the early slope of cost-vs-time and nothing at maturity.

(c) **Exactness is a by-product of scaling a relaxation.** The fetched README states the
solver has solved all TSPLIB instances up to 15,112 cities and needs an LP solver; the
fetched benchmark table lists B&B nodes next to time, and most entries are at one node —
one node means the LP, separated to completion, equals the integer optimum. What
transfers is "the relaxation is worth more than the search", not any inequality.

## 2. Technique inventory

| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B3-001 | Concorde root cut-pulse (cascade separation + pricing) | cheap→expensive separator cascade, LP re-solve per stage, evidence check then price | production | DECOMP/SUBSOLVE/LOCAL | 9 | deep-dive |
| K6-B3-002 | Subtour/comb separation family (exact subtour, GH fast blossom, block combs, tightens) | find minimal violated SEC/blossom/comb at current LP x | production | SUBSOLVE/CAND | 4 | deep-dive |
| K6-B3-003 | Cut pool / tentative-cut management | keep non-binding cuts, re-test at later LPs, tighten pool cuts | production | MEMORY/SUBSOLVE | 14 | deep-dive |
| K6-B3-004 | Concorde edge elimination + fixed-edge LP (MIP-style reduced-cost fixing) | eliminate edge on UB−LB reduced-cost test, branch on fixed edges | production | CAND/SUBSOLVE | 13 | deep-dive |
| K6-B3-005 | Chained LK primal start (greedy → LK → kicks → from best) | interval search around the incumbent quality, fixed kick count schedule | production | INIT/LOCAL/PERTURB | 14 | profiled |
| K6-B3-006 | Separate-and-price oracles / sparse LP revalidation | sparsify LP, price only to prove no violated edge remains | production | SUBSOLVE | 12 | profiled |
| K6-B3-007 | Held–Karp 1-tree ascent (subgradient, root formation) | max over π of 1-tree bound; degree-2 witness | textbook | BUDGET/INIT | 12 | profiled |
| K6-B3-008 | Lagrangian decomposition + fixing ratios | price through the partition; ratio/degree-3 fixing | textbook | DECOMP/SUBSOLVE | 7 | profiled |
| K6-B3-009 | Set partitioning / column generation pool | generate disjoint path columns by pricing, recombine by set-covering | production | CAND/MERGE | 6 | profiled |
| K6-B3-010 | `circuit` / `alldifferent` cost-based propagation | arc-consistency + cost-variable bounds prune literals | production | CAND/SUBSOLVE | 6 | profiled |
| K6-B3-011 | Dantzig–Wolfe / Benders with tour subproblems | master over block order/ports; subproblem = exact CONTIG tour per block | research | DECOMP | 8 | profiled |
| K6-B3-012 | Best-first vs DFS B&B with strong branching | node selection, strong branching on fractional edge | production | GLOBAL | 3 | screened-out |
| K6-B3-013 | Feasibility pump / RINS / local branching (MIP heuristics) | alternate rounding and LP feasibility; fix most-variable set | production | RESTORE/LOCAL | 6 | screened-out |
| K6-B3-014 | Cost-class close-node LNS with incremental path filters (OR-tools routing) | cost-aggregated closeness; remove node+sibling; rebuild; validate touched paths | production | CAND/MEMORY | 13 | deep-dive |
| K6-B3-015 | Reduced-cost fixing + toehold count at intermediate maturity | r_e > UB − Q bans; Σ_{e∈T} r_e = c(T) − Q toehold | production | CAND/SUBSOLVE | 16 | deep-dive |

## 3. Deep dives

### 3.1 Reduced-cost fixing at intermediate maturity — the one measurement

[MEASURED] Command: `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b3.probe_intermediate`
with `B3_ROUNDS=1 B3_REPAIR=0 B3_DESIGN_ROOTS=4` (the round-0 / pure-Lagrangian setting of
Round 5 — the cheapest available dual, i.e. the *favourable* case for fixing: a weak dual
leaves the same prices LKH uses at π = 0). Code `tsp/routes/r6_b3/probe_intermediate.py`;
raw `tsp/routes/r6_b3/data/probe_summary.json` (git-ignored). Instances: eil101, pr1002,
u1k (dev). Reference tours: the LKH tours on disk (`tsp/runs/lkh/*/best.tour`,
`data/raw/tsplib/tours/*.tour`) used **only** as the quality yardstick UB; the prices come
from a tour-free subgradient master that never sees a tour; the guarantee values are
computed a-priori by the solver and compared with the final cost afterwards. No LKH run,
no timing comparison. Wall: ≤ 175 s total, one process, loaded host.

| instance | tour | c(T)/UB − 1 | gap % | toehold | dominated | cap-extension max |
|---|---|---|---|---|---|---|
| eil101 (n=101) | LKH / 2-opt / NN | 0 / +8.3–12.2 / +27.7 | 11.3 / 17.8–21.0 / 30.5 | 2 / 2 / 2 | n / n / n | −7.4 / −17.0…−20.3 / −27.8 |
| pr1002 (n=1002) | LKH / NN | 0 / +27.8 | 12.8 / 31.8 | 2 / 2 | n / n | −12.6 / −31.6 |
| u1k (n=1000) | LKH / 2-opt / NN | 0 / +8.6 / +28.3 | 9.7 / 16.8 / 29.6 | 2 / 2 / 2 | n / n / n | −9.6 / −16.7 / −29.5 |

Columns: gap = root-0 Lagrangian gap μ/c(T); toehold = #{e∈T : r_e > 0}; dominated = edges
e of T whose replacement by a nearest-neighbour shortcut already has a 1-tree cheaper than
c(T); cap-extension = max over e∈T of L(T\{e}) − c(T) in % of c(T) (L5-A4-001 bounds every
tour containing T\{e}). Reading:

1. **Nothing is lockable at any quality.** The capped-extension value is 7–32 % below c(T)
   at every e; the coefficient (design) bound locks 0 edges in every row. The Round-5
   vacuity is a property of the ~10 % 1-tree gap, not of the tour's optimality.
2. **Everything is dominated.** The shortcut dominance test fires on n of n edges, so
   stronger dominated-set members (T′-optimality, dominance pruning) can only
   add edges — no certificate can lock a tour edge on these instances.
3. **Toehold = 2 everywhere** (consistent with earlier 40–60-round masters and LKH-style
   prices). `Σ_{e∈T} r_e = c(T) − Q` makes it a sound "not provably optimal" marker and
   shapes H6-B3-001's pre-registration.

### 3.2 Concorde's root pulse — what is architectural, and what it would cost

`[DOMAIN]` Source: `/tmp/b3conc/concorde` (release 03.12.19, fetched URL list below).
`CCtsp_cutting_loop` (`TSP/control.c:468`) is one loop body with a fixed order of
separators: file cuts → cut pool search (repeated until dry) → connectivity → segments →
fast blossoms → Grötschel–Holland fast blossoms → remote pool → block combs → grown combs
→ PR cliquetrees → exact subtours → (domino cuts, compiled out by default) → exact
blossoms → tighten_lp (on the LP's cuts, then on the "close" x) → double decker → star →
handling (only if `no_tighten` says x is not "tight") → cliquetree → teething (same guard)
→ pool tighten/decker/star/handling/teething (only when `newval < oldval + nexttol`) →
consecutive-ones → necklace → local cuts (chunk sizes 8..maxchunksize). Every separator
is followed by `call_add_cuts` and an LP re-solve. The inner loop repeats while
`newval > oldval + roundtol` or the *priced* value is below `newval`, at most
`LOOP_FULL = 25` times (`control.c:2066-2068`), with a global stop when
`lp->lowerbound >= lp->upperbound - 0.9`. [DOMAIN]

Three architectural facts that are *not* theorems and transfer as design:

1. **Evidence before effort.** The cheap `no_tighten` test (fraction of x at or above
   0.20) gates the two most expensive comb families; pool families only run when the LP
   stopped moving by more than `nexttol`. The cost gradient is used to decide *whether*
   to pay, not just in what order.
2. **A separate "price" step whose only job is to falsify the restriction.** After the
   inner loop, `sparse_edge_check` calls `CCtsp_addbad_variables` with thresholds
   `CCtsp_PRICE_RCTHRESH = −1e-5` and `CCtsp_PRICE_MAXPENALTY = 0.10` (`INCLUDE/tsp.h`),
   and the raw LP value plus the penalty is used as a *bound update* while the full edge
   set is not yet validated. This is the mechanism that makes a restricted LP safe: cheap
   bound, then a cheap proof of no violation.
3. **Separator budgets are constants, not tuned knobs.** `tighten_lp` is called with
   `(0.5, 500)` and `double_decker` with `(10.0, 500)` — a severity threshold and a count
   cap per call: a template, not a claim.

Transfer cost at n = 1k–10k `[HYP]`: the LP re-solve dominates; the cascade is cheap
given x. The minimal port is the skeleton — SEC → blossom → comb → price — over any
fractional point.

### 3.3 Cut-pool management — why it is a memory mechanism, not a solver

`[DOMAIN]` `TSP/cutpool.c`: a hash table of cuts with `CCtsp_search_cutpool` (test stored
cuts against a new x), `CCtsp_tighten_lp` on the pool at a lower severity floor (0.1 vs 0.5
on the LP), and `CCtsp_branch_cutpool_cliques`. The pool is searched *before* any generator
and pool families run only when the LP stopped moving. Why: a round produces hundreds of
cuts, most non-binding then; the LP support keeps moving, so the same cuts bind two rounds
later. Regenerating costs a separator call, re-testing a dot product. `[HYP]` TSP analogue:
a pool of valid *certificates* re-tested against a changing incumbent — not of rejected
moves (a rejected move is not a statement about other tours). Not the closed
static-candidate line: the pool is re-evaluated against a changing object.

### 3.4 Edge elimination and fixed edges — forward fixing in a solver

`[DOMAIN]` Edge elimination before branching ("No need for elimination, bounds are
optimal" when `exact_lowerbound > UB − 1`, `tsp_lp.c:2769`), per-edge `fixed`/`branch`
flags, user UB (`-u`), warm tour (`-t`), and pricing with `CCtsp_PRICE_RCTHRESH = -1e-5`
and penalty budget `CCtsp_PRICE_MAXPENALTY = 0.10`. Transferable discipline: *scope before
effort* — fix relative to a certificate, before the expensive phase. **[MEASURED §3.1]** at
a 1-tree certificate of LKH quality nothing is fixable, so scoping is what transfers
(H6-B3-003), not fixing.

### 3.5 Lagrangian decomposition and the tour-free price master

`[MEASURED §3.1]` A pure-Lagrangian master at a fixed root (no tour term, σ = λ|Q|/max|π|)
reaches a 9.7–12.8 % gap at reference quality and 16.8–31.8 % above it. Decomposition over a
partition [LIT-UNVERIFIED] adds constraint multipliers but inherits the measured
*restriction* loss of block machines (`E5-A3-001`, `E5-A5-003`). The degree-3 "middle edge"
fixing rule [LIT-UNVERIFIED] has zero candidates at a tour root: the root-0 limit tree has
every degree ≤ 2, so the rule only applies when a vertex's limit tree is mixed (a
preprocessing, not a tour, situation).

### 3.6 Set partitioning, column generation and a certified candidate pool

A covering LP over disjoint path columns prices paths by `c_P − Σ_{v∈P} y_v`
[LIT-UNVERIFIED]. The edge certificate `c_e > y_i + y_j` concerns *columns* of a relaxation
weaker than the subtour LP, so it is weaker than the 1-tree certificate measured vacuous in
§3.1; the recombination half is the closed 0-ppm line (`r2-block-lns.md`). OR-tools routing
(fetched) supplies the incremental *recombination* filter
(`FilteredHeuristicCloseNodesLNSOperator`, `BasePathFilter::Accept` on touched paths with
precomputed ranks), which has no analogue in a constraint-free solver. Verdict: the
generator is closed by argument, not by a run.

## 4. Prior TSP work

Tried and helped: LP cutting planes (Concorde, fetched README + benchmark table + source);
Held–Karp 1-tree bounds (this programme, `research/notes/me-dual.md`: LKH's α is MST forcing
sensitivity). Tried and helped only as an ordering device: joint rooted forcing is sound but
paid nothing (`T-ME-003`); exact segment re-optimisation on mature tours is 0 ppm
(`research/notes/r2-block-lns.md`); coarse re-ordering 0/17 (`E5-A5-001`). Never tried here:
column generation on a set-partitioning relaxation, CP `circuit` propagation,
intermediate-quality reduced-cost fixing (this report is the first measurement), and
Concorde's pulse as a control flow inside an anytime solver.

## 5. Cross-links to Rounds 1–5

- `L5-A4-001`/`E5-A4-001`/`X5-A4-001`: §3.1 extends the vacuity from `c(T)=OPT` to
  "1-tree bound at ~10 % gap", which persists at 28 % above quality. Sharpens, not
  contradicts, Round 5.
- `T-ME-003`/`DR-FUSION-001`: the pulse + pool (K6-B3-003) fix nothing; they re-test
  valid structures across time — a different mechanism from joint rooted forcing.
- `research/notes/lead-round4-candidates.md`: LKH's α ascent is the price source; §3.5 shows
  a tour-free master is no worse for fixing purposes, so "a better dual" is not an axis.
- `E4-RE-002`: the residual is a few alternating cycles; a pool of rejected exchanges
  (K6-B3-003 §3) targets exactly that object, with the known risk that nothing rejected
  later becomes good.

## 6. Top-3 nominations

1. **H6-B3-001 — dual toehold as a price, not a size.** The probe shows the toehold is
   always exactly 2 edges in the Round-5 setting; the question becomes whether those edges
   are *priced* by the tour rather than by the root (system-level domination). Cheapest
   decisive experiment: on 3 dev instances, 5 incumbents each, count how often each toehold
   edge lies in the improvement cycle of one LKH round, against both a random-tour-edge
   baseline and an LKH-ascent (α) toehold baseline. Cost ≈ 10 CPU-min, no solver change.
   Reason: it is the only place where the measured vacuity leaves a sound O(1) object, and
   the experiment discriminates "root effect" from "tour effect" in one run.
2. **H6-B3-003 — evidence-gated kicks (Concorde's pulse skeleton transposed).** The one
   architectural idea that survives the analysis without needing an LP: never spend a
   kick's descent on a region the cheap witness has already declared tight. Decisive test:
   a 6-cell (3 instances × 2 budgets) paired ablation, ≈ 10 CPU-min of LKH runs with the
   instrumented binary and a patch. Reason: the programme's "organisation of computation"
   thesis in its cheapest form; a zero is as informative as a win, and the gate-firing
   rate is measurable separately from the effect.
3. **H6-B3-002 — certificate pool persistence.** Before asking whether a pool pays, ask
   whether it survives: the survival rate of DR-FUSION certificates after 10 trials is a
   one-afternoon measurement from the existing per-trial CSV. Reason: it decides the
   MEMORY module for the whole round with data rather than intuition, and it is cheap
   enough to run even if block 2 funds nothing else from B3.

Not nominated, with reasons: K6-B3-009 (column-generation pool) — the dual certificate it
would give is strictly weaker than the 1-tree certificate that the probe measured
vacuous, and the recombination half is the closed block-LNS line; K6-B3-001 alone (pulse)
— superseded by H6-B3-003, which is its cheapest operable piece; K6-B3-006 (price to
certify a restricted graph) — the in-repo DELAUNAY evidence already shows the restricted
bound matches α within 0.001 %, so the penalty would be ~0.

## 7. Rejected candidates

- **Best-first/DFS/strong branching** (K6-B3-012): meaningful only inside an exact search
  with open nodes; LKH has neither, and the fetched benchmark table shows most instances
  at one node.
- **Feasibility pump / RINS / local branching** (K6-B3-013): "fix where the relaxation and
  the incumbent agree"; the 1-tree relaxation agrees nowhere (§3.1), and the repair loop is
  the closed block-LNS line.
- **Re-pricing around the incumbent**: closed by E5-A4-001 and re-confirmed at 28–30 % above
  quality in §3.1.
- **Exact branch-and-cut over a candidate graph** at n = 10k: a rebuild of a production
  system, not a mechanism.
- **Dantzig–Wolfe/Benders block masters** (K6-B3-011): the pairing state is not closed
  (`T5-A2-002`) and the block optimum is far from OPT (measured repeatedly).

## 8. Sources fetched

All 200 OK and content read unless marked. Consultation of each:

- **Concorde**: `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` (release
  03.12.19; "all TSPLIB instances having up to 15,112 cities"; LP solver required —
  QSopt/CPLEX; academic-use licence; executables and the callable library),
  `.../benchmarks/bench.html` (2003 table: machine, CPLEX 6.5, per-instance seconds and B&B
  nodes), `.../DOC/index.html`, `.../DOC/concorde_org.html` (module organisation),
  `https://www.math.uwaterloo.ca/tsp/concorde.html` (navigation only).
  Not retrieved: `.../DOC/concorde.pdf`, `.../DOC/bb.html`, `.../tutorial/tutorial.html`,
  `.../downloads/codes/src/co031219/README` → **403**; no content cited from them.
  Source tree used: local `co031219` copy at `/tmp/b3conc/concorde` (not a network fetch;
  its README matches the fetched README).
- **OR-tools** (Apache 2.0, `.../stable/LICENSE` read): `routing_insertion_lns.cc`
  (close-node LNS operator), `routing_filters.h` / `routing_filters.cc`
  (`BasePathFilter::Accept`), `routing.cc` (cost classes, operator registration),
  `routing_constraints.cc` (path/dimension constraints only).
- **Licences read**: OR-tools Apache 2.0; METIS (`KarypisLab/METIS/master/LICENSE`)
  Apache 2.0 ("Copyright 1995-2013, Regents of the University of Minnesota"); SCIP Apache
  2.0; Clp EPL-2.0 (`coin-or/Clp/master/{README.md,LICENSE}`).
- **SCIP**: `scipopt/scip/master/README.md` (constraint integer programming /
  branch-cut-and-price framework; git.zib.de origin, GitHub mirror). Doc pages
  `scipopt.org/doc/html/cons_circuit.php`, `prop_circuit.c`, `cons_circuit_8c.php`,
  `group__CONS.php` → **404**; no circuit-propagator claim is sourced.
- **Gurobi**: `gurobi.com/documentation/current/refman/heuristics_dividing_cuts.html`
  redirected to the manual index, `docs.gurobi.com/.../concepts/methods.html` is a nav
  page — **no content used**. No Gurobi licence or heuristic rule is quoted.

## 9. Unverified background
- [LIT-UNVERIFIED] Held–Karp (1970, 1971); Volgenant–Jonker (1982, α-nearness);
  Padberg–Rinaldi (1991, comb/connected separation); Applegate–Bixby–Chvátal–Cook (2006,
  Concorde in prose); Achterberg (2007, reduced-cost fixing and branching). No page numbers
  or values quoted.
- [LIT-UNVERIFIED] MIP bucket ("ascending piecewise-linear") data structures for
  reduced-cost fixing; set-partitioning/column-generation surveys (Desrosiers–Lübbecke);
  Maschler–Johnson bounded knapsack, dominated multi-class knapsack and SSS*'s dominates
  relation (the "seed domination" test used here is our own shortcut version, not cited);
  CP `circuit`/`alldifferent` propagation (SCIP/Gecode) — doc pages 404 this session.
- [LIT-UNVERIFIED] The asymptotic claim LP ≈ OPT for uniform Euclidean TSP while the
  1-tree bound is a constant fraction below — no numbers adopted here; the report only
  quotes its own measured 9.7–12.8 % root-0 gaps at a weak dual.

