# M-A report — graph theory & combinatorics of TSP tours (first block, interrupted)

**Agent:** math-graph · **Date:** 2026-12-01 · **Status:** file-first handoff (session cut
at 17:30 before compute started; all results below are hand-proved, no experiment was run).

## Formal results (incremental, all verifiable by hand)

**Object.** Symmetric TSP on K_n with edge costs c; a tour = Hamiltonian cycle, identified
with its edge set. For tours T,T': D = T△T' (symmetric difference).

**D-MA-001 (Alternating-cycle decomposition).** In D every vertex has degree 0 or 2, and
exactly one incident edge in D from T and one from T' (when degree 2). Hence D is a
disjoint union of vertex-disjoint even cycles of length >= 4 that alternate T-/T'-edges
(no 2-cycle possible in a simple graph). This decomposition is unique. Each cycle C has
|C∩T| = |C∩T'| = |C|/2 >= 2; k := |T\T'| = sum over cycles of |C|/2. Define the gain
g(C) := sum_{e in C∩T'} c_e - sum_{e in C∩T} c_e. Then **sum_i g(C_i) = c(T') - c(T)**
(identity, complete proof in L-MA-001).

**D-MA-002 (Cycle-exchange neighbourhood; CE-locality).** N_cyc(T) := {tour T' : T△T' is a
single alternating cycle}. Equivalently: an alternating cycle w.r.t. T is v_1...v_{2j} with
T-edges {v_{2i-1}v_{2i}} a matching and non-T edges {v_{2i}v_{2i+1}}; the exchange T△C is a
2-regular spanning graph, and it is a tour iff contracting the T-edges of C (j path
components) and adding the non-T edges gives a connected 2-regular multigraph. Call C
*connected-type* if T△C is a tour, *disconnected-type* otherwise. T is **CE-local** if no
T' in N_cyc(T) has c(T') < c(T). N_2(T) (=2-opt) ⊆ N_3(T) (=single 4- or 6-cycle) ⊆ N_cyc(T).
For general k let k-opt-local mean: no tour T' with |T\T'| <= k and c(T') < c(T).

**L-MA-001 (Gain identity).** Proved completely (see record): alternating decomposition,
|C∩T|=|C∩T'|=|C|/2, and the additive gain identity above.

**L-MA-002 (Small-n exactness thresholds; proved).** No metric assumptions (any symmetric c):
(i) n <= 5: every 2-opt-local tour is optimal.
(ii) n <= 7: every 3-opt-local tour is optimal.
(iii) n <= 7: every CE-local tour is optimal.
*Proof idea.* Let T be local, T* optimal, T≠T*. D = T△T* is nonempty. Every alternating
cycle has >= 4 vertices and the cycles are vertex-disjoint (D-MA-001), so c >= 2 cycles
implies n >= 8. For n <= 7, D is a *single* alternating cycle, i.e. T* ∈ N_cyc(T).
(iii) contradicts CE-locality (or ties are fine, then T is optimal). (i) n<=5: the only
single-cycle length is 4, so |T\T*| = 2, a 2-opt move. (ii) n<=7: single-cycle length is 4
or 6, so |T\T*| <= 3, a 3-opt move. Contradiction in each case. Ties do not matter (a tie
means T is optimal too). [ORIGINAL formulation; elementary counting; literature check pending.]

**DR-MA-001 (Obstruction analysis; partial theorem + explicit gap).** Let T be CE-local,
T* optimal, c(T*) < c(T). Then:
(P1, proved) D = T△T* has c >= 2 cycles (else contradiction);
(P2, proved) every cycle C_i with g(C_i) < 0 is of *disconnected type* (if connected-type,
T△C_i ∈ N_cyc(T) would improve T);
(P3, proved) since sum_i g(C_i) = c(T*) - c(T) < 0, at least one negative cycle exists, so
CE-local non-optimal tours require >= 2 cycles with all negative gains on disconnected
cycles. **At n = 8 this forces exactly D = C_1 ⊔ C_2 with two 4-cycles** (two cycles use
>= 8 vertices), both exchanges disconnected, g_1 + g_2 < 0.
*Exact gap:* joint feasibility is not established: CE-locality forbids improvement by ALL
alternating cycles (incl. 8-cycles at n=8), not only by C_1, C_2; and the union exchange
T△C_1△C_2 must be a tour. Nothing yet forces contradiction nor gives a construction.

## Conjectures (falsifiable, predictions stated; not yet computationally attacked)

- **C-MA-001.** There is a symmetric cost matrix on n=8 vertices and a CE-local tour T that
  is not optimal (obstruction of DR-MA-001 is realizable). Prediction: exhaustive over the
  8!/2 = 20160 tours + random symmetric matrices, or an LP/feasibility search over the 28
  distances, finds one; if exhaustive search over a broad random ensemble finds none, the
  conjecture should be demoted to "CE-local = optimal for n <= 8".
- **C-MA-002.** CE-local non-optimal tours exist for every n >= 8 (extension/padding
  construction from n=8). Prediction: construction at n=9,10 and a general padding rule;
  refutation = prove non-existence for some n or find monotonicity obstruction.

## What was NOT done (honest)

No code, no runs, no experiments: the 8-minute stop-and-handoff arrived before compute.
`tsp/routes/ma_graph/` is empty (planned module described in HANDOFF). No counterexample
verified; C-MA-001/C-MA-002 are un-attacked predictions, not evidence-backed claims.
