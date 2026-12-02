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

## 18:45 — RESULTS (route PR)

### Instruments (validated)
- `hkdp.c` (exact Held-Karp + W table), `inst.enumerate_band` (DFS with the
  exact completion bound), `validate.py`: **bad 0 of 180** brute-force, **bad 0 of
  90** vs enumtours.c.
- `ensemble.py`: 150 exact instances (5 processes x n in {8,10,11,12,13,14} x 5
  seeds); m=1 in 139, m=2 in 10, m=3 in 1.
- **Bug found and recorded:** the diameter-disk ("covered") test had an inverted
  sign (`dot > 0`), which made every edge "covered"; corrected to `dot < 0`, data
  regenerated. Pretest lesson: my own pretest used the same wrong formula.

### E1 (E4-PR-001) — the rank law survives at (A) level
P(edge in opt | rank): 0.873 [0.851,0.892] r=0; 0.499 r=1; 0.140 r=2; 0.082 r=3;
0.026 r=4 (n>=10, pooled). Optimal-tour rank-0 share 0.553-0.658 across all five
processes — the same band as E-MC-001's 0.564-0.591 for LKH near-optima
(its open question 2). 5-NN misses 12.4 % (cluster) / 9.5 % (gmm) of optimal-tour
edges vs 0.0 % (uniform, circle).

### E2 (E4-PR-002) — filters measured in tour-edge mass
rank>3: 3.9 % of optimal mass, 14.3 % of edges. covered: 9.9 % / 26.7 %.
rank>1: 15.8 %. rank>0: 40.2 %. Concentration C (max leg / mean leg): circle 1.00,
grid 1.66, uniform 2.05, gmm 3.2, cluster 3.6; deficiency D: 0.085 ... 0.506.
Family-level corr(C, covered loss) = 0.972 (n=5, indicative).

### E3 (E4-PR-003) — search-side probability: candidate recall CEILING
5-NN recall of reference tours 0.976-0.997; the best score is plain
NN-normalised distance; the small-n "P(edge optimal)" algebra does NOT transfer
(alpha=1 form drops recall to 0.62 at att532); a covered-edge term recovers +0.7 pp
on att532 and 0 on a280; adding rank (what LKH already does) is the only real
mover; the turn prior of L4-PR-001 re-ranked 0 of 532/1002/150/280 edges inside
the 5-NN set. **Conclusion: a static probability score has no headroom; the
probability mechanism must live in the SEARCH (which moves get tried), not in the
candidate list.**

### MATH
L4-PR-001 (turn-deficit identity, 3 withdrawals recorded), T4-PR-002
(deficiency identity `2L = Sum g + 2 Sum delta`: proven). O4-PR-003 open.

### Next (not done)
- V review of L4-PR-001 (three withdrawals), T4-PR-002.
- Turn-aware FILTER (forbid path i-j-k when |v_i v_k| + delta > Lambda) needs an
  LKH-side experiment: Lead's queue.
- (c) search-side hazard: deferred to MF (E-MF-003/005 cover it).
