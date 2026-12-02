# REPORT — Route R4-DU (duality, α-nearness, joint bounds)

- **Owner:** du lab (delegated by Lead, Round 4).
- **Opened:** 2026-12-02 17:40 Asia/Shanghai.
- **Charter:** `research/RESEARCH_PROMPT_ROUND4.md` §2/§5/§6; families MF-03 (dual
  features) and MF-04 (joint exchange evaluation).
- **Code:** `tsp/routes/r4_du/`; artifacts `tsp/routes/r4_du/data/`.

## Goal

1. **Cost of α (MF-03).** LKH computes α from a *dense* `Minimum1TreeCost(0)`
   at the final π (`Ascent.c:184-186`, then `CreateCandidateSet.c:149`
   `GenerateCandidates`). At n ≥ 5k the O(n²) dense pass plus the O(n²)
   GenerateCandidates pass dominate preprocessing. Question: is there a cheaper
   α-proxy that preserves the *ordering* (Kendall τ) or the top-K membership
   (precision@K) of the true α, measured on dev instances?
2. **Joint bounds (MF-04).** Given L-MA-003/L-MA-001 (exchange gain identity) and
   T-ME-003 (fixed-price joint forcing is supermodular) / X-AUX-001 (re-optimised
   forcing is neither sub- nor supermodular): can a **sound** joint lower bound
   on the completion cost of a multi-edge exchange be built, and is it ever
   *stronger* than the per-edge (2-opt) rules? Exact small-n enumeration.
3. **α as a decision feature** also for kicks / trials (secondary; only if 1–2
   finish early).

## MATH REQUIREMENTS (self-imposed, from the dispatch)

At least one complete proof or decisive counterexample on
(a) subgraph-vs-full duals, (b) soundness of the joint bound, or
(c) monotonicity of forced costs under price changes.

## Plan / pre-registered experiments

- **P1 (α ordering proxy).** Pre-registered prediction: exact α and α computed
  from a *truncated* ascent (same π, fewer layers / short warm start) have
  Kendall τ ≥ 0.90 on the symmetric difference with the top-`k_nn` edges, and
  that the *top-5 candidate membership* per node agrees at ≥ 95 %.
  Falsified if τ < 0.90 or precision@5 < 0.95 on majority of dev instances.
- **P2 (subgraph duals).** Prove: for a fixed π, `α` on a supergraph ≤ α on a
  subgraph pointwise (monotone in edge set), with an exact equality condition;
  and quantify when a k-NN-subgraph α is *not* a valid α: exhibit the smallest
  counterexample where a `k`-NN subgraph MST forces an edge that the full MST
  does not (α_sub > α_full).
- **P3 (joint bound).** Build the exact joint completion bound for a set of
  forced edges at one root/price (T-ME-003 singleton sum, whole-query value,
  and the "movement-then-force" version compatible with a *move*), and test on
  exact small-n enumeration whether a joint rule prunes an improving move that
  per-edge rules keep, or vice versa.

## Log

(appended as work proceeds)
