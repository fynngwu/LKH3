# K6-B3-006 — Partial-graph bound + separation oracle (price-to-certify a restricted graph)

- **Domain:** operations research (lagrangian/polyhedral bound certification)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** SUBSOLVE
- **Scores:** gain=2 match=4 scope=3 overhead=2 difficulty=2 maturity=5 novelty=3 cheap=2 → priority=12
  (2+4+5+2+3−2−2 = 12)
- **Sources:**
  - Concorde source tree 03.12.19 at `/tmp/b3conc/concorde`: `TSP/tsp_lp.c:266-292`
    (addbad parameters: `PRICE_GEN = 20000`, `PRICE_GEN_FACTOR=3`, `PRICE_POOL = 1000`,
    `PRICE_ADD = 100`), `TSP/tsp_lp.c:2429-2570` (chunked generation, reduced-cost filter,
    penalty accumulation), `TSP/control.c:2982-3020` (`sparse_edge_check` →
    `CCtsp_addbad_variables` → `lowerbound = val + penalty` only while `full_edges_valid`),
    `INCLUDE/tsp.h:40-45` (`CCtsp_PRICE_RCTHRESH = -0.00001`,
    `CCtsp_PRICE_MAXPENALTY = 0.10`).
  - `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` — supported: academic-use
    licence; LP solver dependency; program list.
  - `https://www.math.uwaterloo.ca/tsp/concorde/benchmarks/bench.html` — supported: the
    benchmark table.

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

A full LP on all edges is impossible on large Euclidean instances, so Concorde solves the
LP on a sparse edge set (the 50-nearest plus added columns) and must keep the bound valid
for the full graph. The pricing procedure is the answer: generate candidate columns,
compute their reduced costs, add the bad ones, and if none can be added, charge the
total penalty (a bound deficit) against the bound.

## 2. Core mechanism and data structure

[DOMAIN] `CCtsp_addbad_variables(lp, eg, &penalty, &nadded, rcthresh, maxpenalty, phase1,
&feasible, silent, rstate)`:
- generate a chunk of `PRICE_GEN + PRICE_GEN_FACTOR·n` candidate edges with
  `len(x,y) − π[x] − π[y] < 0`;
- `price_list` computes their reduced costs w.r.t. current duals (node π, cut π, clique π);
- keep those with `rc < rcthresh`; add the worst `PRICE_ADD = 100` at a time whenever the
  pool exceeds `PRICE_POOL = 1000`, recompute reduced costs for the pool, drop the clean
  ones;
- accumulate `penalty += rc` over all generated edges with `rc < 0`; stop when a full pass
  adds nothing and `penalty < −maxpenalty`. The bound used by the caller is
  `val + penalty`, and is only *recorded* as a valid bound while `lp->full_edges_valid`.

## 3. Why it wins

It converts an exactness question ("did we miss an edge?") into a bounded-cost question
("is the total negativity of the missed edges bounded?"). The penalty is a *certificate of
the restriction*'s quality, not a proof of optimality — the equality of the restricted and
full LP values is only claimed once full pricing runs.

## 4. Complexity

[DOMAIN] Each pass is proportional to the generated chunk (a k-d-tree range query with a
radius derived from duals) plus one reduced-cost evaluation per generated edge. Chunking
keeps memory bounded at `O(PRICE_GEN + n)`.

## 5. Implementations

Concorde (academic-use licence per README [LIT]). No separate "pricing oracle" library
fetched.

## 6. Preconditions and known limitations

- Requires duals (π of the LP). LKH's π are 1-tree duals, not LP duals: the pricing
  inequality `c_e − π_i − π_j < 0` would enumerate the wrong set (1-tree π are not a valid
  LP dual, hence no bound either).
- The reported bound must be `val + penalty` until full pricing; skipping that gives an
  invalid bound. `[DOMAIN]` guard `full_edges_valid`.
- Euclidean k-d-tree generation; MATRIX instances fall back to dense.

## 7. TSP sub-problem match

`SUBSOLVE` (the pricing subproblem). On our side: a candidate-set audit — given the
candidate graph H and a bound `L_H` computed on H, the price step bounds how much a tour
using a non-H edge could improve. That is exactly the (missing) half of L5-A4-001 §5 (the
bound must be on the full graph); a price-penalty is the constructive way to keep a
restricted bound valid. This is the single most transferable *proof* technique in Concorde.

## 8. Transfer: whole algorithm or mechanism only

`mechanism`. The chunk-and-penalty loop transfers to any restricted-computation solver; the
dual source does not.

## 9. Target instance families

Large n where full pricing is impossible (n ≥ 10k) — precisely where our LKH candidate set
starts to matter. On small n the candidate graph is complete enough that the penalty is 0.

## 10. Integration with LKH or our stack

Our stack already computes a candidate-restricted bound (LKH's `LowerBound` at π is on the
candidate graph — `Minimum1TreeCost(1)` — while `Minimum1TreeCost(0)` is full). The price
step would audit `LowerBound` against the full graph with the candidate set replaced by
"all edges not in H with length below the candidate radius". Fits into the same stage that
writes `CandidateFile`.

## 11. Expected gain and its source

[HYP] Not a tour-cost gain; a *bound-integrity* gain that would let us use the
candidate-restricted bound for fixing (K6-B3-004) without the unsoundness L5-A4-001 §5
warns about. Predicted: the price penalty at k = 10 is ≥ 1 % of the restricted bound at
n = 10k, i.e. the restricted bound is not usable without the correction.

## 12. Expected cost

[HYP] One k-d-tree range query per node with a dual-derived radius: O(n log n + m) per pass.

## 13. Minimal falsifiable experiment

On one 1k instance: compute `L_H` on the k = 10 NN candidate graph and `L_full` on all
edges at the same π (O(n²) 1-tree is fine at 1k), and the difference. If `L_full − L_H` is
< 0.1 % of L_H, the candidate-restricted bound is effectively tight and a price step buys
nothing. Cost ≈ 2 min (the probe of K6-B3-015 already does the 1-tree side; this adds one
full 1-tree).

## 14. Prior TSP attempts

Searched `PRIOR_COVERAGE` (B1 "Delaunay frees O(n²) floor… bound matches α to ≤0.001 %"),
`research/notes/lead-round4-candidates.md` (DELAUNAY candidate set: "the dual bound
matching α to ≤0.001 %"). That is the *empirical* version of this mechanism on a different
candidate graph and it came out tight — a positive prior for the mechanism, not a negative.

## 15. Risks and kill criteria

1. The penalty is zero in practice (the DELAUNAY evidence suggests so) → nothing to gain.
2. 1-tree duals are not LP duals → the enumeration is over the wrong set, and the penalty
   is not a valid bound. Must use the 1-tree Lagrangian objective, whose pricing is
   `r_e < UB − Q` ordering, i.e. K6-B3-004's rule.
3. Full pricing is O(m) dense at 10k = too slow without the k-d-tree.
