# K6-B3-004 — Edge elimination against a certified bound (MIP reduced-cost fixing, forward pass)

- **Domain:** operations research (branch-and-cut, reduced-cost fixing)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** CAND, SUBSOLVE
- **Scores:** gain=2 match=4 scope=3 overhead=1 difficulty=3 maturity=5 novelty=3 cheap=3 → priority=13
  (2+4+5+3+3−1−3 = 13)
- **Sources:**
  - Concorde source tree 03.12.19 at `/tmp/b3conc/concorde`: `TSP/tsp_lp.c:2755-2775`
    (`CCtsp_edge_elimination` guard: "No need for elimination, bounds are optimal" when
    `exact_lowerbound > upperbound − 1`), `TSP/branch.c:2293-2400` (`CCtsp_find_branch_edge`
    reads `edges[j].fixed`/`.branch`), `TSP/tsp_call.c:147-236` (user upper bound `-u`,
    warm tour `-t`), `TSP/tsp_lp.c:266-286` and `2429-2570` (`addbad_variables` price
    procedure with `CCtsp_PRICE_RCTHRESH` and `CCtsp_PRICE_MAXPENALTY`),
    `INCLUDE/tsp.h:40-45` (tolerance constants).
  - `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` — supported: solver scope
    (TSPLIB up to 15,112 cities) and licence.
  - `https://www.math.uwaterloo.ca/tsp/concorde/benchmarks/bench.html` — supported:
    benchmark table; most instances one node (i.e. elimination + LP did the work).
  - _Fetched this session, in-repo measurement_ — `tsp/routes/r6_b3/probe_intermediate.py`
    (see K6-B3-015 for the full numbers): the 1-tree version of this rule removes `n/2`
    edges at LKH quality and never more.

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

In MIP, an edge (variable) is "reduced-cost fixed to 0" when `rc_e > UB − LB` for a valid
`LB`; the classic implementable form is RedCostFixing / bucket (Padberg–Rinaldi-style
"ascending piecewise-linear" buckets on the persistent data structure) [LIT-UNVERIFIED:
Achterberg 2007 thesis; Padberg–Rinaldi 1991]. Concorde's version is *bound-guided edge
elimination*: it drops edges from the LP graph before branching, and it branches only on
edges that are neither fixed nor already branched.

## 2. Core mechanism and data structure

[DOMAIN] Per edge the LP graph keeps flags `fixed`, `branch` (`branch.c:2310`), plus the
LP structure `CCtsp_lpgraph`. The elimination routine uses an **exact lower bound**
(`lp->exact_lowerbound`, big-number arithmetic) and a user or tour upper bound, and
eliminates every edge with reduced cost above `UB − LB` (the fetched source's guard is
`ub = bigguy(upperbound − 1)` and the comparison `cmp(exact_lowerbound, ub) > 0` — a
one-unit margin, i.e. integer costs and strict improvement). It is followed by a
re-solve on the restricted LP, and by `addbad_variables` when the restriction may have
hurt the bound.

The bucket form that makes this cheap: for each vertex keep the three cheapest edge costs
`w1 ≤ w2 ≤ w3`; an edge of cost `L ≥ w3` can be eliminated whenever `L − w3 > UB − LB`
and the vertex-degree-3 case can be handled with the "middle edge" table. An edge whose
endpoints are both saturated (degree 3) in the 1-tree restricts the table by one slot.

## 3. Why it wins

It removes decisions *once* instead of at every node; and the validity needs only
`LB ≤ OPT`, so a cheap weak bound still eliminates anything clearly hopeless. The integer
margin (±1) converts "≥ UB" into "cannot be in a tour cheaper than UB".

## 4. Complexity

[DOMAIN] The bucket sweep is O(m + n) per pass over the current edge set; the exact bound
is the cost. Elimination improves LP sparsity, which pays back in every later LP solve.

## 5. Implementations

Concorde (source above; academic-use licence per README [LIT]). No separately licensable
fixed-edge library fetched this session.

## 6. Preconditions and known limitations — and where they fail on TSP

1. **Integer costs** for the +1 margin. Our instances are integer (TSPLIB EUC_2D / ATT
   distance rounding preserved by `dual.py`/harness) — precondition holds. `[DOMAIN]`
2. **A bound good enough**. `[MEASURED]` The 1-tree bound at LKH quality has a relative gap
   of ~10 % of c, so the elimination threshold `UB − Q ≈ 0.1·c` exceeds every reduced cost
   on a Euclidean instance; what passes is a technical artefact of the root's two slots
   (exactly n/2 edges = root's NN candidates plus the second root slot). The certificate is
   sound but carries no information.
3. **A tighter LB**. Only the LP bound (subtour LP) closes to within ~1 %; no LP here.
4. **Elimination is one-way.** A too-aggressive elimination at a node forbids recovering the
   edge later; the tie rules must be strict.
5. **FORWARD vs BACKWARD fixing.** Concorde eliminates *unpromising* edges (sound:
   `rc > UB−LB`). Locking an edge *into* a good tour (`rc` small) is unsound without
   knowing the optimum is unique (E5-A4-001 tie issue). The programme must not repeat
   the "lock" idea in this direction.

## 7. TSP sub-problem match

`CAND` (restrict the candidate set with a certified argument instead of a distance rank) and
`SUBSOLVE` (the cheap bound). On our side: given an LKH incumbent T with cost UB and any
valid LB, remove candidate edges with `rc > UB − LB` before the next trial. This is exactly
the measured-vacuous direction on a 1-tree bound; its value hinges on a much tighter LB
(H6-B3-001).

## 8. Transfer: whole algorithm or mechanism only

`mechanism`. The bucket data structure and the ±1 discipline transfer; the LP-bound quality
does not.

## 9. Target instance families

All; benefit grows with the tightness of `LB` and with the size of the candidate set
(large n, large k).

## 10. Integration with LKH or our stack

A post-processing stage that prunes a `CandidateFile` using `(UB, LB)`, or a patch before
`CreateCandidateSet`. Interface: `PiFile` (prices) + `CandidateFile` (edges) + a bound
value. The programme's existing `alpha.c`/candidate tooling takes exactly these inputs.

## 11. Expected gain and its source

[HYP] Cheaper trials (smaller candidate set) at unchanged quality: predicted 0–0.5 %
speed-up; falsified if the pruning touches < 1 % of candidate edges on 3 dev instances
(which the measured 1-tree data predicts it will).

## 12. Expected cost

[HYP] Bucket pass O(m) once per trial if frequencies change; amortised. Memory O(n) per
vertex table.

## 13. Minimal falsifiable experiment

`[MEASURED, not a test]` — the probe in K6-B3-015 already answers the decisive part on a
1-tree bound: **zero** informative eliminations at LKH quality on eil101/pr1002/u1k. A
follow-up only makes sense with a stronger LB; the cheapest such test is one subtour-LP
bound on eil101 via an installed LP solver (not available this block).

## 14. Prior TSP attempts

The programme's L5-A4-001 / E5-A4-001 / X5-A4-001 tested the lock/ban certificates (the
*fixed* direction) and found them sound but vacuous at `c(T)=OPT`. This profile tests the
*elimination* direction (Concorde's), and K6-B3-015 extends the measurement to an
intermediate-quality incumbent — the gap stays ~10 % and the elimination stays O(1).

## 15. Risks and kill criteria

1. Bound too weak (measured). 2. Tie handling: a non-strict elimination loses an optimal
edge at a tie. 3. Cost of maintaining an LB between trials exceeds the saving.
Kill: the ratio `(UB − LB)/UB` stays above 5 % at n = 1k–10k with the best available LB
(the probe suggests ~10 %).
