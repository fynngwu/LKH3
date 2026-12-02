# Route PR — Probability and Statistical Laws of Good Tours (Round 4)

Status: IN PROGRESS. Started 2026-12-02 17:40.

## Question
Conditional law of an edge in the optimal/near-optimal tour given its rank, its
neighbours' choices and the point process; and which LOCAL-STRUCTURE probabilistic
statements are provable on small exact instances AND usable to rank moves.
Known negatives: T-MC-001 (low-order marginals don't determine overlap laws);
LKH elites edge-identical (E-MF-006 / E-MC-002) — no ensemble diversity in (B).

## Inherited facts I will NOT redo
- E-MC-001 rank law (near-optimal tours, 10 instances: minrank<=0 in 56-59%).
- E-MC-003/005/006/007/008: exact (A) small-n ensembles; (B) support undersampling.
- T-MC-001, L-MC-001/002/003. MF hazard blocks (trial-index hazard, age not a state).

## Plan (seed (a)+(b) deep; (c) deferred to M-F; (d) design-only report)
1. Exact (A) ensembles, n=8..14, 4 point processes (uniform, clustered, grid,
   Gaussian mixture) x 3+ seeds: Held-Karp with multiplicity + Pareto-front
   band enumeration. Instrument validated vs brute force n<=8 and vs enumtours.c.
2. E1 "P(e in opt | rank)" law: decay exponent (log-log slope), rank-0 fraction,
   per-process differences; controls: distance to nearest neighbour, Delaunay.
3. E2 pairwise: is p_ef = p_e p_f? Same-tour edge dependence (overlap with the
   shifted/adjacent edges), i.e. is there a Markov chain along the tour?
   Compare a 1st-order Markov surrogate of tour likelihood to independence.
4. MATH: a genuine derivation. Candidate: exact optimal-tour law for regular
   n-gon (convex position) and for product/lambda instances; and/or an
   identifiability statement: which rank-indexed statistics determine p_ef.
5. Solver mechanism: probability-based candidate ordering / move ranking,
   cost per edge, calibration error, predicted gain (Lead owns benchmarks).

## Pre-registered predictions (before running)
- P1: On continuous (non-lattice) point processes at n<=14 the exact optimal set
  is a.s. unique (m=1) for Euclidean costs → (A) has no law on generic instances;
  any "P(e in opt|rank)" law must come from averaging over instance samples, not
  over tours. (Prediction from degeneracy: distinct tour costs are generic.)
- P2: rank-0 (NN) edges have P(e in opt) ~ 0.5-0.6 for n~12, decaying steeply;
  the log-log decay is NOT 1/rank (faster).
- P3: p_ef != p_e p_f with positive sign for edges sharing an endpoint
  (degree constraint) and negative for "crossing" pairs.

## Log
- 17:40 read charter, registry, D-MC-001/002, T-MC-001, L-MC-001, E-MC-001..008,
  X-MC-001, MC+MF handoffs, evaluation README, INSTRUMENTS.

## 18:18 — INSTRUMENT (validated)
`tsp/routes/r4_pr/hkdp.c` (C): exact Held-Karp `opt` and the table
`W[S][a]` = cheapest path a -> (chain through exactly S) -> 0, both ends counted,
S a bitmask over vertices 1..n-1.
`inst.enumerate_band(D, eps)`: DFS over simple paths from 0 pruned by the
EXACT completion bound `s + W[rem][bt]`, returns m, per-edge multiplicities,
tours. `validate.py`: **bad 0 of 180** vs brute-force enumeration of all
undirected tours (n=5..8, eps 0/1/2, 5 point processes x 3 seeds) and
**bad 0 of 90** vs `tsp/analysis/struct/enumtours.c` (n=8,10,12).
Bugs found during the build (recorded so successors do not repeat them):
C `scanf("%d", &n)` with `n` shadowed by a macro parameter; loops reusing `k`
while `D()` read the global `N`; the "bit0 = vertex 0" convention vs masks over
{1..n-1}; a silent `-Wimplicit-function-declaration` from renaming a function;
and `W[S][0]` holding 0-initialised garbage. Lesson for AGENTS.md: always build
with `-Wall` and treat any implicit-declaration warning as an error.
