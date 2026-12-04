# K6-B12-001 — Join-order enumeration: DP over subsets → its cliff → greedy / interesting orders / genetic optimiser

- **Domain:** databases — query optimisation (join ordering)
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (every relational optimiser ships one of the three tiers)
- **Modules:** SUBSOLVE, DECOMP
- **Scores:** gain=2 match=5 scope=4 overhead=2 difficulty=2 maturity=5 novelty=3 cheap=4 → priority=2+5+5+4+3−2−2=**15**
- **Sources:**
  - https://www.postgresql.org/docs/current/explicit-joins.html — "Beyond ten or so input tables it's no longer practical to do an exhaustive search of all the possibilities, and even for six or seven tables planning might take an annoyingly long time. When there are too many input tables, the PostgreSQL planner will switch from exhaustive search to a genetic probabilistic search … (The switch-over threshold is set by the geqo_threshold run-time parameter.)" Supported: the *existence and placement* of the cliff and the tiered strategy.
  - https://www.postgresql.org/docs/current/runtime-config-query.html — `geqo_threshold` default **12**; `from_collapse_limit` default **8**; `join_collapse_limit` default 8; `geqo_pool_size` "useful values are typically 100 to 1000"; `geqo_selection_bias` 1.50–2.00, default 2.00; `geqo_generations` useful in the same range as the pool size. Supported: concrete production constants.
  - https://www.postgresql.org/docs/current/geqo-pg-intro.html — GEQO "approaches the query optimization problem as though it were the well-known traveling salesman problem (TSP)"; steady-state GA; **edge recombination crossover**; "Mutation as genetic operator is deprecated so that no repair mechanisms are needed to generate legal TSP tours"; adapted from Whitley's Genitor; plan is *nondeterministic* unless `geqo_seed` fixed. Supported: the direct TSP analogy and the operator choice.
  - https://www.postgresql.org/docs/current/geqo-intro2.html — generic GA description (population/fitness/chromosome/gene; recombination, mutation, selection).
  - https://www.sqlite.org/optoverview.html — SQLite: "Inner joins can be freely reordered. However outer joins are neither commutative nor associative and hence will not be reordered"; and (further in §7, **B** counterpart) the NGQP. Supported: the *constraint* layer (which joins are reorderable) exists in practice.
  - https://www.duckdb.org/2024/11/14/optimizers.html — DuckDB "Join Order Optimizer … is responsible for removing the cross products"; the optimizer exploits table statistics to choose the build side. Supported: the cost model is data-dependent and re-evaluated as statistics change.
  - https://raw.githubusercontent.com/duckdb/duckdb/master/LICENSE — MIT, "Copyright 2018-2026 Stichting DuckDB Foundation" (licence read verbatim).
  - https://api.crossref.org/works?query.bibliographic=join+order+optimization+dynamic+programming+graph+Moerkotte+Neumann — returned DOI **10.1145/1376616.1376672**, title "Dynamic programming strikes back", venue "Proceedings of the 2008 ACM SIGMOD international conference on Management of data". **Metadata only** (title/venue/DOI from the Crossref record); the paper text was not fetched — every algorithmic claim attributed to it below is `[LIT-UNVERIFIED]`.
  - Local, source reading: `tsp/mathtools/coarsen.py:668-669` raises for `k > 16` ("too many objects for the ports DP (%d); k<=16"). Supported: the programme's own exact-DP horizon.

## 1. Origin problem and history

A relational query with `n` relations can be executed by joining them in any order
compatible with the join graph; the number of *bushy* plans grows super-exponentially
and the cost of the best plan can differ from the worst by orders of magnitude
(`[LIT]` PostgreSQL §14.3: "these different join possibilities give semantically
equivalent results but might have hugely different execution costs").  The field's
answer evolved in three tiers: (i) DP over connected subsets — left-deep DP
(Selinger-style, `[LIT-UNVERIFIED]`), then *bushy* DP (the "DPccp"/"DPsub" style enumerators, with the retrieval-time
argument attributed to Moerkotte & Neumann 2008, `[LIT-UNVERIFIED]` text); (ii) when DP
is too expensive, **greedy** construction plus **interesting orders** (keep several
cheapest plans per subset because downstream operations — sort-merge joins, group-by —
prefer an order), and rule-based restrictions (`from_collapse_limit`,
`join_collapse_limit` = 8 stop large flat queries from ever being enumerated, `[LIT]`);
(iii) beyond the threshold, the production action is **not** a better exact search but
a randomised one: GEQO, a steady-state GA whose chromosome *is a join order* and whose
recombination operator is edge recombination — chosen precisely to keep edge losses low
for TSP-like sequencing (`[LIT]` geqo-pg-intro).

## 2. Core mechanism and data structure

**Tier 1 — DP over subsets.** State = an unordered set `S` of relations (connected in
the join graph, if connectivity pruning is used); the value is the cheapest plan for
`S` under a *parameterised* cost (left-deep: the outer relation / the interesting order
being the parameter). Transitions: `best(S, p) = min over split S = A ⊎ B (or
A ⊎ {b})`. Pruning that makes it work in practice is **connectivity** (only connected
subsets; csg-cmp pairs) and **interesting orders** (a handful of parameter values).

**The cliff.** The two quantities the DB field measures are not `n!` but
*number of subset-states* and *cost-model calls per state*. Production thresholds are
small: exhaustive only up to 11 FROM items (switch at `geqo_threshold` = 12), and flat
collapsing only up to 8 (`[LIT]`). So the cliff is reached at **n ≈ 12**, not at the
textbook's `n ≈ 20`.

**Tier 2 — greedy + interesting orders.** Greedy builds a plan left-to-right choosing
the next join whose *predicate-connectedness* and cardinality estimate are best; a
rule layer decides which joins are reorderable at all: outer joins are never reordered
(SQLite `[LIT]`, PostgreSQL `[LIT]`), so a query with `k` outer joins collapses to
`n − k` free relations. Interesting orders are a *tiny* parameter space (a few orders),
multiplying the DP by a constant, not by `n`.

**Tier 3 — GEQO.** Steady-state GA, pool 100–1000, generations ≈ pool size, selection
bias 2.0, **edge-recombination crossover**, no mutation because "no repair mechanisms
are needed to generate legal TSP tours" (`[LIT]`). Seeded (`geqo_seed`) so plans are
reproducible.

## 3. Why it wins

The DB field wins not by finding better plans than DP but by *bounding planning time*
relative to query execution cost (`[LIT]` geqo_threshold: "for queries with many tables
the exhaustive search takes too long, often longer than the penalty of executing a
suboptimal plan"). The invariant is **anytime-with-a-regret-budget**: planning is
allowed to be suboptimal provided the expected cost of a worse plan is smaller than
the planning time saved. DP over subsets has no such exit; greedy and GEQO do.

For TSP the lesson transfers as a *rule*, not an algorithm: an exact subproblem solver
should be gated on the measured cost of solving it relative to the expected gain, not
on a hard `n ≤ 16` constant. The programme's own hard constant is `k ≤ 16`
(`coarsen.py:668`) — where the DP's `k(m−1)2^{k-2}` … `2^k·k` state cost, not the
problem, set the number.

## 4. Complexity

- DP over all connected subsets, left-deep with `q` interesting orders: `O(2^n · n · q)`
  states × transitions `O(n)` ⇒ `O(2^n n² q)`; memory `O(2^n q)` plans. At `n` = 16,
  `2^16·16` = 1.0 M states; at `n` = 20, `2^20·20` = 21 M states × 4 B ≈ **84 MB** for a
  scalar value per state (3.4 GB at 20 bytes/state for full plans) — beyond the host's
  free RAM `[HYP by arithmetic]`.
- Busy DP (all subsets, arbitrary splits) is `O(3^n)`; the connectivity/DPhyp pruning
  reduces the base towards the size of the join graph but not on dense graphs
  (`[LIT-UNVERIFIED]` for the exact bases).
- GEQO: `geqo_pool_size × geqo_generations` cost-model calls, each `O(1)` given precomputed
  cardinality estimates; the production defaults put it in the 10⁴–10⁶ call range
  (`pool 100–1000`, `generations ≈ pool`, `[LIT]` PG config).
- Greedy: `O(n² )` with cardinality estimates.

## 5. Implementations

| system | tier | licence (read?) |
|---|---|---|
| PostgreSQL `geqo` module | tier 3 (GA, edge recombination) | PostgreSQL licence — not read this session |
| PostgreSQL `joinpath.c` (interest orders), `geqo_main.c` `gimme_pool_size` / `gimme_number_generations` | tiers 1–2 | as above |
| SQLite NGQP | tier 2 (nested-loop order + index choice, `[LIT]` optoverview §7) | SQLite is public domain (`[LIT-UNVERIFIED]`); licence not read this session |
| DuckDB Join Order Optimizer | tier 1 (DP-based) | **MIT** (`.../duckdb/master/LICENSE`, read) |

All three are mature, production, shipped. We would not vendor any of them; the
mechanism to steal is the *policy* (threshold + costing of planning itself).

## 6. Preconditions and known limitations

The mechanism needs (a) a **cost model that is cheap and monotone** — the DB cost model
is O(1) per candidate given precomputed statistics; TSP tour cost of a partial
sub-tour is `O(size)` to update but exact, so TSP is *better placed* than DB; (b) a
**prune-able constraint layer** (outer joins for DB; for TSP an analogue would be
forced edges/locks — `locked_min_ports` already computes the exact optimum *subject to*
locks, which is the analogue of `join_collapse_limit = 1`); (c) a **statistics**
surrogate for expected selectivity (DB estimates from histograms; TSP has nothing
equivalent — the geometry *is* the instance, so the analogue is exact sub-costs, which
removes the need for estimates).

Known limitations: DP memory is exponential in `n` with no memory-bounded variant in
the production systems surveyed; GEQO's nondeterminism is handled by seeding, i.e. by
becoming a *deterministic walk over a random generator* — a fact worth noting because
LKH's own per-trial randomness is the same construct.

## 7. TSP sub-problem match

`SUBSOLVE` — the exact solver over a *window* or *block* of `w` cities, and `DECOMP` —
the rule that decides when a block is worth solving exactly. Concretely: the
formulation `locked_min_ports(C, F)` (`coarsen.py:618`) is exactly "min tour cost of a
block with forced (locked) ports", and its `k ≤ 16` cap is exactly the DB cliff. A
transfer would replace the constant cap by a **measured internal cost/benefit rule**:
estimate the union of possible gain of the block (e.g. from the longest current edge in
the block, or from an upper bound) and skip the exact solve if the bound is below the
expected remaining budget's marginal return. Whether such a rule exists at all is
unproven; the DB field only sells the *policy*, not the estimator.

## 8. Transfer: whole algorithm or mechanism only

**mechanism.** What survives: (i) tiered exactness with a *costed* threshold rather
than a hard `n` cap; (ii) **interesting orders** — keep more than one plan per subset (ordered parameter)
when a downstream operator depends on the plan's parameters; (iii) edge recombination
as a *legal-by-construction* recombination on tours (no repair). What does not: the
DB cost model (estimate-based) because TSP costs are exact and the GEQO scale (1000-relation
queries) does not occur in TSP blocks, which stay small in *count* but large in *number*.

## 9. Target instance families

All families, `n` = 1k–50k, but only for the *block/window* usage; the DP tier itself
is limited by memory wherever it is used. Most relevant: clustered and holey
instances where a *sub-tour* has high internal gain potential, and large-n where
preprocessing dominates.

## 10. Integration with LKH or our stack

`tsp/mathtools/coarsen.py`: replace the `k > 16` raise by a *predictor-gated* solve
that estimates, per block, the exact-DP state count and the expected gain, and skips
blocks whose expected gain is below a threshold. Cost model of the planner itself:
DP transitions `k(k−1)2^{k−2}` (`r2-block-lns.md` §A) are known exactly before the
solve — the "planning cost vs. execution gain" rule is computable with *zero*
statistics, unlike the DB problem. The interface is a pure function
`should_solve_exactly(block, incumbent, budget_left) -> bool`.

## 11. Expected gain and its source

`[HYP]` **None in tour quality.** The evidence that exact block solve adds 0 ppm on
mature tours (9 571 windows, `r2-block-lns.md`) and 0–~40 ppm on kicked tours (3.4 %
of damage recovered) bounds any gain: you cannot skip blocks that contribute nothing
and come out ahead in quality. The measurable gain is **budget**: skip-cost = the
measured `ms/window` (0.13 ms at m=10 … 88 ms at m=18, `r2-block-lns.md`) × windows.
Magnitude bracket: the m=18 column costs 97 s over 1 101 windows; if the gain predictor
identifies the improvable windows (in the kick control, improvable windows had max edge
12–18× the non-improved mean), skipping the rest recovers *most of that 97 s* for
nothing. Prediction: ≥80 % of exact-window CPU removable at ≤40 ppm quality loss, on
kicked tours.

## 12. Expected cost

If precomputed from the tour alone (`O(n)` scan, one pass), planning cost is `O(n)` and
memory is `O(1)` per block — memory-negligible. The DP itself remains the memory
problem: `k(k−1)2^{k−2}` transitions and `2^{k−1}(k−1)` int32 dp + parent cells ≈
24 MB at `k` = 18 (`r2-block-lns.md`), which on this host is 1–2 % of free RAM per
worker — at most one exact block solver at a time, and none at `k` ≥ 22
(2^21×21×5 B ≈ 220 MB, = the whole budget).

## 13. Minimal falsifiable experiment

Data: the existing `tsp/runs/blocklns/cells/main60s_s1/` segments (no LKH runs
needed). Recompute, for each window, the cheap predictors (max internal edge ratio,
span, internal cost share); pre-register AUC ≥ 0.5 of predicting an improvable window
on the kick control (where improvements exist) — with an AUC ≤ 0.5 result retiring the
gate. Control: solve-everything (current behaviour). Cost: ≤10 CPU-min, no memory
issue. Falsified if the gate cannot beat "skip everything" on kicked tours.

## 14. Prior TSP attempts

Searched our knowledge base (`grep -i "join\|DP-over\|subset"` over `research/knowledge`,
`tsp/mathtools`) — found the exact-DP horizon (`coarsen.py`) and the block-LNS negative,
but **no record of the DB literature being consulted**. Externally: GEQO *is* a TSP
solver applied to join orders (`[LIT]`), the reverse direction; edge recombination as a
TSP operator originates in Whitley's Genitor `[LIT-UNVERIFIED]`. We hold no evidence
that TSP researchers have adopted the DB *gating policy*; the educated-search literature
uses thresholds but on node counts, not on expected plan gain `[LIT-UNVERIFIED]`.

## 15. Risks and kill criteria

1. The gate is trivially equivalent to "always solve" or "never solve" on mature tours
   (no improvable windows exist to learn from) — kill if the AUC test has no positives.
2. Interest orders have no TSP analogue: a sub-tour's "interesting order" is its set of
   ports, and holding `q` port-pairs per subset raises state count by ~`q`, which at
   `k` = 16 is 0.1–0.2 GB — kill if `q ≥ 4` is needed.
3. The DB threshold story is an *engineering* convention, and transferring it may only
   re-derive the r2 negative with extra machinery — kill after the ≤10 CPU-min test.
