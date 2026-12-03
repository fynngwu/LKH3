# METHOD_REGISTRY_ROUND5 — method families of Round 5 (Adaptive Combinatorial Coarsening)

One entry per *method family* (a way of making a solver decision, stated so two
routes studying it are recognisably the same). Evidence grades as in
`METHOD_REGISTRY_ROUND4.md`. MF5-* families are new this round; MF-00..MF-10
(Round 4) remain the reference for pre-existing families and are **not**
re-opened here.

| id | family | core idea | mathematical object | evidence | status |
|---|---|---|---|---|---|
| MF5-01 | **variable locking / compression** | decide which edges/segments to freeze so the remaining problem is small | set function `R(F)` of the lock set | **FALSIFIED as a scalar algebra**: `R` monotone, neither sub- nor supermodular; interactions bimodal; rank-2 truncation contradicts a measured order-2 value | dead (as a scalar law) |
| MF5-02 | **blocker hypergraph** | carry the loss as a max over stored inclusion-minimal "first-impossible-at-budget-t" lock sets | hypergraph of budget-dependent conflicts | **PARTIAL, exact**: `R(F) = max` over stored blockers; any sub-inventory gives a certified lower bound; completeness = rank question, rank-2 refuted, rank-3+ unmeasured | explore (next block) |
| MF5-03 | **boundary-profile composition** | compose regional cost tables indexed by boundary degree + endpoint pairing | profile `s`, tables `Q_i^{F_i}(s_i)`, identity `R(F)=min_s[D(s)+Σd_i(s_i)]` | **PROVEN (scoped)**: exact identity + two-sided bounds; needs the gluing lemma, proven for `FIX`/`CONTIG` at `k ≤ 4, n ≤ 8` | active |
| MF5-04 | **path-block compression** | contract path blocks into two-port supernodes | interface matrix `M_S(i,j)`; T-hull `(T,pairing)` | **PARTIAL**: `FIX` and `CONTIG` solved exactly; `ORDER` state **not closed** on pairings (2/10/76/764 T-hull states at 2/4/6/8 ports) | active |
| MF5-05 | **multi-scale / coarse reordering** | treat cluster order and cluster-internal order as separate scales | cluster-order permutation move set | **FALSIFIED (exact)**: at *all* 17 2-opt optima the coarse move set has zero improving move; coarse improvement is depleted at optima (`p = 1.1e-12`); spectral energy predicts worse than edge count | dead |
| MF5-06 | **dual lock/ban certificates** | certify an edge lockable/bannable from a valid full-graph bound | `L(E(T)\{e}) ≥ c(T)` / `L(E(T)∪{e}) ≥ c(T)` | **PROVEN** for any valid `L`; **coverage vacuous at maturity**: at `c(T)=OPT` no re-pricing can certify anything; soundness violations 0 | closed for mature incumbents |
| MF5-07 | **compressed joint exchange** | search multi-structure exchanges on the contracted common part | cyclic port-consistent orders of `k` objects; `O(2^k k^2)` | **PROVEN correspondence** (set identity) and cheap (`k=12` ~60 ms), but **no headroom in the measured regime**: differences are one alternating cycle, no cut vertices | dead at `n ≤ 12`; one scale test left |
| MF5-08 | **safe-lock selection by backbone/product structure** | lock only edges present in *every* optimum; never by marginal frequency | product law `N(F)=Π c_i(F_i)` on independent blocks | **PROVEN (scoped)** on the grid-chain product: backbone lock keeps all optima, marginal-frequency lock survives with `(4/5)^r` | active (calibration only) |
| MF5-09 | **plateau/equivalence-class migration** | move among near-equal-cost tours to find new exits | zero-gain graph, minimax barrier, matched-move-count protocol | unmeasured this block (A7 in flight) | explore |

## Ledger of duplicates found by the Lead

- A2's "S1/S2" and the Lead's "S1/S2" are **different** spaces; canonical names
  `FIX`/`CONTIG`/`ORDER` now supersede both (see `INDEX-ROUND5.md` §2). Any
  Round-6 record using "S1/S2" without the canonical name is ambiguous.
- MF5-04's `FIX` solver and MF5-07's ports DP are the **same** algorithm used for
  different questions; do not cite them as independent evidence.
