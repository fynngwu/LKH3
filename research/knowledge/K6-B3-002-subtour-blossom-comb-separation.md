# K6-B3-002 — Subtour / blossom / comb separation family (exact subtour, fast blossoms, block combs, tightenings)

- **Domain:** operations research (polyhedral theory + separation heuristics)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** SUBSOLVE, CAND
- **Scores:** gain=2 match=2 scope=3 overhead=4 difficulty=5 maturity=5 novelty=2 cheap=2 →
  priority=2 (2+2+5+2+2−4−5 = 4; a first draft of the domain-report row said 9 before the
  arithmetic was done — the row there now reads 4, which is why this profile is not nominated
  and is listed as an analogy in the survey).
- **Sources:**
  - Concorde source tree 03.12.19 at `/tmp/b3conc/concorde`: `TSP/control.c:545-1190`
    (separator call sites and their parameters), `TSP/cutcall.c` (entry points),
    `TSP/growcomb.c`, `TSP/blkcomb.c`, `TSP/tighten.c`, `TSP/ex_price.c` (helper lists).
  - `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` — supported: the binaries
    and libraries (`EDGEGEN/edgegen`, `FMATCH/fmatch`, `LINKERN/linkern`, `TSP/concorde`) and
    the academic-use licence.
  - `https://www.math.uwaterloo.ca/tsp/concorde/benchmarks/bench.html` — supported: the
    benchmark table (instance sizes and node counts).

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

The subtour polytope (degree constraints + subtour elimination) is not integral; the
blossom and comb inequalities cut the fractional vertices away. Padberg–Rinaldi style
separation turned the TSP from an instance-by-instance curiosity into a general solver
[LIT-UNVERIFIED reference: Padberg & Rinaldi 1991; Applegate et al. 2006]. Concorde's
separation code is a *heuristic* family: no polynomial exact separation for combs is used,
only structured heuristics (fast blossoms, GH blossoms, block combs, grown combs) with an
exact subtour routine and a "tightening" operator that re-derives combs from existing
chains.

## 2. Core mechanism and data structure

[DOMAIN] Each separator takes `(ncount, xcount, xlist, x)` — the sparse support of the LP
point — and returns a list of `CCtsp_lpcut_in` cuts; `call_add_cuts` adds them, re-solves,
and re-reads x.

- **Exact subtours** (`CCtsp_exact_subtours`): min-cut based separation of the SECs; it is
  the only separator that repeats *inside* its own loop in the domino branch
  (`do { ... } while (cut_added > 0)`), because one SEC exposes another.
- **Fast blossom** (`CCtsp_fastblossom`) and **Grötschel–Holland fast blossom**
  (`CCtsp_ghfastblossom`): find a support graph among edges with x above a threshold, run
  a set of contractions, test the blossom inequality on each.
- **Block combs** (`CCtsp_block_combs`) and **grown combs** (`CCtsp_edge_comb_grower`):
  start from a violated SEC, grow teeth greedily.
- **Tightenings** (`CCtsp_tighten_lp`): given the current cut set and x, re-derive each cut
  by moving crossings; calls carry `(severity, cap)`: 0.5/500 on the LP and on the "close"
  x, 0.1/1000 on the pool.
- **Double decker / star / handling / teething / cliquetree / consecutive-ones / necklace**:
  further structured families, gated as in K6-B3-001.

Data structure: the cut is a small set of `CCtsp_lpclique` (vertex sets as interval
lists after the LP is re-ordered); testing a cut against x is a sum over its cliques'
crossings.

## 3. Why it wins

A violated inequality moves the LP bound by its violation, which is *the* quantity that
drives the gap. The construction is cheap relative to the LP re-solve, so a family of
greedy finders, each cheap and each occasionally right, is a better use of computing than
one clever exact separator. The invariant: every cut added is valid for all tours
(series-parallel / comb structure), so the bound never decreases and the LP stays feasible.

## 4. Complexity

[LIT-UNVERIFIED] Exact SEC separation is polynomial (min-cut per node or per Gomory–Hu
tree); comb separation is NP-hard in general, which is why only heuristics are used.
Constants: the call parameters above; each separator's output is capped implicitly by the
support size.

## 5. Implementations

Concorde (source above; academic-use licence per README [LIT]). No licence reading beyond
the README sentence this block. No free re-implementation was fetched (ABCD is mentioned in
literature but not retrieved). Vendoring is not possible without QSopt/CPLEX.

## 6. Preconditions and known limitations

- Needs the LP point x and a cut pool; on integer x every SEC is satisfied, so nothing is
  produced. A heuristic tour is an integer point: separation yields **nothing** on a tour.
  This is the decisive mismatch with LKH.
- The heuristics are Euclidean-friendly (support graphs from distances); MATRIX instances
  degrade the contraction heuristics.

## 7. TSP sub-problem match

`SUBSOLVE` / `CAND` only inside an LP-based stage. On a tour, the closest object is the
*relaxed* version: a fractional cover/frequency vector from many tours, or the 1-tree's
degree witness. Neither is x of an LP and neither has a proven validity structure for
subtour cuts (a violated SEC of a frequency vector is not a statement about tours).

## 8. Transfer: whole algorithm or mechanism only

`analogy-only` for the tour-only setting; `mechanism` if we ever carry a fractional
relaxation between trials. The mechanism that survives: "add the cheapest violated
structural witness, re-solve, repeat until no witness".

## 9. Target instance families

Clustered / boundary-rich instances where near-tour structures create fractional subtours
in the LP; largest effect not measured here.

## 10. Integration with LKH or our stack

Would require a fractional object. The only fractional object LKH keeps is the candidate
graph's α values; there is no interface for cuts. Would plug in only through a separate
stage that owns an LP.

## 11. Expected gain and its source

[HYP] Not in tour cost — in *bound quality* if a fractional object existed; for the
anytime heuristic no gain is predicted (0 % bracket, falsified on sight).

## 12. Expected cost

Seconds per LP re-solve at 1k; minutes at 10k on this host (memory-limited).

## 13. Minimal falsifiable experiment

Not cheap: requires building Concorde or a compatible LP+separator stack. Cheapest decisive
test: on one 1k instance, check whether the fractional edge-frequency vector of 20 LKH
trials has *any* violated SEC; if none, the family is dead for us without an LP. Cost ≈ 10
min of a script (numpy min-cut on the support graph), no LKH run needed beyond existing traces.

## 14. Prior TSP attempts

Searched `PRIOR_COVERAGE` B3 ("SEC/blossom separation: never tested"), `research/notes`.
Nothing in the programme has ever created a fractional LP point. Closed relatives: none.

## 15. Risks and kill criteria

1. Integer tours ⇒ no witnesses ⇒ family inert.
2. An LP stage at n=10k does not fit this host's memory.
3. Any LP-based fixing repeats the §3.1 result: at ~10 % gap the fixing is tiny.
Kill: zero violated SECs on the frequency vector of 3 instances.
