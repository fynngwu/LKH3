# K6-B3-010 — `circuit` / `alldifferent` propagation and cost-based filtering

- **Domain:** operations research (constraint programming)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** CAND, SUBSOLVE
- **Scores:** gain=1 match=2 scope=2 overhead=3 difficulty=3 maturity=5 novelty=2 cheap=2 → priority=6
  (1+2+5+2+2−3−3 = 6)
- **Sources:**
  - Attempted and **not retrieved**: `https://www.scipopt.org/doc/html/cons_circuit.php`
    (404), `.../prop_circuit.c` (404), `.../cons_circuit_8c.php` (404). Therefore no claim
    about SCIP's `circuit` propagator strength is made from SCIP.
  - Two OR-tools files were fetched and carry no TSP `circuit` propagator content for our
    purpose: `https://raw.githubusercontent.com/google/or-tools/stable/ortools/constraint_solver/routing_constraints.cc`
    (vehicle-routing path/dimension constraints: `ResourceAssignmentConstraint`,
    `PathSpansAndTotalSlacks`, path cumul bounds), `.../routing.cc` (routing model, cost
    classes). Licences read: OR-tools `LICENSE` = Apache 2.0.
  - `https://raw.githubusercontent.com/scipopt/scip/master/LICENSE` = Apache 2.0 (read);
    `https://raw.githubusercontent.com/scipopt/scip/master/README.md` (read: SCIP is a
    "constraint integer programming", "branch-cut-and-price" framework).

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

CP models the TSP as `Next[i]` successor variables with an `alldifferent` constraint (each
vertex has one successor) plus a `circuit` (subtour-elimination) constraint, and a
cost-variable / cost-based filtering layer that prunes successors whose cheapest completion
exceeds the incumbent. It is the competitive exact route on non-geometric instances; on
Euclidean instances it is far behind branch-and-cut [LIT-UNVERIFIED].

## 2. Core mechanism and data structure

[LIT-UNVERIFIED] `Circuit`: maintain the successor graph's SCCs, forbid an arc that closes a
premature cycle (`next[i] = j` is removed if j already has a predecessor, or if the arc would
form a cycle shorter than n); `alldifferent` (Régin's algorithm on matchings) prunes values
that cannot be in any perfect matching of the residual bipartite graph. Cost-based filtering:
maintain `minPathCost` per path; an arc is pruned if `minPathCost(path_end_of(arc), root)
exceeds UB` — a "cost-based arc consistency" whose bound for TSP is the MST/path bound.

## 3. Why it wins

The incumbent UB turns search into a *descending* problem: as soon as the incumbent drops,
many arcs are inconsistent with "extend to a tour under UB". The invariant is: every kept
arc has at least one completion of cost < UB. The pruning is a *sound* fixing rule with a
bound (Held–Karp-like) — the same mathematics as K6-B3-004.

## 4. Complexity

[LIT-UNVERIFIED] `alldifferent` + `circuit` propagation is O(n·m log n)-ish per call; the
cost-based layer needs a bound per path — O(n²) bound recomputation if naive.

## 5. Implementations

SCIP (`cons_circuit`, Apache 2.0 — but the source/doc could not be fetched this session, so
its exact propagation rules are **unread**); OR-tools CP-SAT `Circuit` (`subcircuit` /
`AddCircuit`; source fetched has no file with those names in the two files we got);
numbered-list encodings in Gecode (not fetched). None vendored here.

## 6. Preconditions and known limitations — the measured precondition

The whole mechanism rests on "arcs pruned by cost". `[MEASURED]` (K6-B3-015 /
domain report §3.1): on our three dev instances, with the incumbent's own tour as UB and a
tour-free price master, the number of edges that any tour under UB can still use is **all of
them minus n/2**; the pruning is empty. So the CP layer would find `Next[i]` domains of size
n−2 at UB, i.e. no more information than the distance rank already gives.

## 7. TSP sub-problem match

`CAND` (prune `Next` domains) and `SUBSOLVE` (the cost-bound layer). The only cheap
completion bound available to us is the 1-tree bound of the tour with a path's edges
forbidden (K6-B3-015's capped extension); measured 7–32 % below c(T) on every tour edge at
every quality, i.e. no domain can be pruned.

## 8. Transfer

`analogy-only`. The propagation machinery (SCC maintenance, Régin matching) is a
search-space technique for an exact solver with a strong bound; LKH's search has neither
variables nor bound.

## 9. Target families

Non-geometric / explicit-matrix instances in the CP literature; on Euclidean the LP
dominates.

## 10. Integration

Not proposed: LKH has no variable-based search to prune.

## 11. Expected gain

[HYP] 0 % tour cost; could only help an exact solver at small n. Falsified on sight by the
measured emptiness of the pruning.

## 12. Expected cost

O(n²) bound maintenance per propagation, which is the same order as LKH's preprocessing —
no saving.

## 13. Minimal falsifiable experiment

At n = 1k, compute for every vertex the "second cheapest edge after forbidding the
incumbent's two edges" sum and ask how many vertices' `Next` domain can be pruned to ≤ 3
values under UB (with UB = incumbent). If ≥ 50 % of vertices prune to ≤ 3, the line is
alive. Cost ≈ 5 min. The K6-B3-015 data predicts < 1 %.

## 14. Prior TSP attempts

The programme's `research/routes/B8` brief owns SAT/CP; PRIOR_COVERAGE lists "CP `circuit`
propagation: OPEN — never tested". The nearest measured relatives are E5-A4-001 (fixing
vacuous) and §3.1 of this report (same, at 30 % above OPT).

## 15. Risks and kill criteria

1. Cost-based filtering with a 1-tree bound is empty (measured).
2. SCC maintenance is O(n) per propagation but per *node*, and we have no nodes.
3. Domain sizes at UB are n−2: memory O(n²) for no gain.
Kill: ≤ 1 % of vertices prune as above.
