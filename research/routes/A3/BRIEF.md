# A3 BRIEF — Progressive compression and reversible decompression

**Question:** build Progressive-Mesh-style collapse/split for tours, with proven
round-trip exactness and a computable compression loss.

**Lead's starting lemma (finish the proof, then use it):**
*A tour visits `S` contiguously **iff** it contains some spanning path of `S` as
an edge set* (interior vertices of that path already have degree 2, so no
external edge is possible). Consequences to verify and state precisely:
- the compressed space of a partition `{B_1..B_k}` is the **union** of the
  `2^{k-1}` direction classes `Ω(P_1 ∪ … ∪ P_k)`, each of which is an ordinary
  edge-locked space;
- therefore the coarse optimum is an exact problem: a TSP with two ports per
  supernode, solvable by a subset DP over blocks in `O(2^k k^2)` (already
  implemented and validated against brute force in
  `tsp.mathtools.coarsen.solve_ports`; re-validate independently);
- there is **no decompression error at all** — restoration is the identity on
  tours; the only loss is the compression error `R(locked paths)`, and the
  coarse optimum equals `min over direction classes` of the locked minima.

**Mandatory next steps**
1. Independent re-verification of the ports DP and of the class-union identity
   on 40+ random instances, `n = 6..8`, partition sizes 2–3, both L1 and exact
   Euclidean integer matrices. Report any mismatch as a counterexample.
2. **Monotonicity:** for `F_0 ⊆ F_1 ⊆ …`, the locked optimum is non-decreasing
   and the feasible set nested. Give the exact equality conditions (when does
   adding a lock *not* change the optimum?) and a proof.
3. **Priority/loss accounting:** for a fixed incumbent, define the loss of
   compressing block `B` (contiguous visit forced). Compute the exact loss for
   every block of every incumbent on n=6..9 and study whether loss is predictable
   from local data only (block length, internal edge lengths, port gaps). This is
   the decision rule A9 will use.
4. **Three collapse/split strategies** (e.g. longest-contiguous-run, lowest-loss
   greedy, error-threshold like Dörfler), each with a small-instance failure case
   you construct deliberately. Prove or refute: greedy lowest-loss first is
   monotone in the number of blocks (does adding one more block ever *increase*
   the loss? find the witness or prove monotonicity).
5. **Adaptive cycling:** can an inner loop (freeze most blocks, optimise block
   order exactly, then unfreeze the worst block, re-optimise) be implemented
   exactly for `k ≤ 12` at small n, and does it ever beat full re-optimisation at
   equal *node* count? Report the honest negative if not.

**Deliverables:** `L5-A3-001` (contiguity ⇔ path lock; class union),
`T5-A3-*` (monotonicity / priority), `E5-A3-*` (loss tables), `X5-A3-*`
(strategy failures), `ALG5-A3-001` (the collapse/split scheme), code in
`tsp/routes/r5_a3/`. `REPORT.md`, `NOTES.md`, `HANDOFF.md`.
