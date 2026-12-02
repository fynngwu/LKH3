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

## 2026-12-02 17:5x — PRIORITY CHANGE (Lead message, `research/notes/lead-round4-candidates.md`)

The Lead measured that LKH's ascent is the whole preprocessing cliff
(1.3–1.5 s at n≈1300–2400) and that QUADRANT candidates (α ≡ 1, no ascent)
beat ALPHA on clustered/circle dev instances at 2–10 s. My central question is
therefore now: **can α/dual information be obtained at quadrant cost?**

Assigned sub-questions:
- (a) **Restricted α**: compute α only for candidates that survive a cheap
  geometric filter (quadrant ∪ k-NN), i.e. an ascent over an O(n·k) subgraph.
  Measure ordering agreement with full α (Kendall τ, precision@10/20/30) and,
  separately, report preprocessing time.
- (b) **Local/incremental α**: is there a sound local α surrogate maintainable in
  O(k²) per accepted k-opt move that agrees with true α on the active frontier?
  State precisely what "sound" can mean; if impossible, exhibit the obstruction.

Additional measurement I run before either: **how much of α is actually used**.
LKH's `GenerateCandidates` inserts only the MaxCandidates smallest-α pairs per
node (with the strict `a > MaxAlpha` cutoff). If the ordering beyond rank k is
never observed, the right proxy question is *precision@k of top-k membership*,
not global Kendall τ.

Constraints accepted: solver claims only from `vendor/builds/r4-src` with
`R4_TRIAL_FILE`; my own patch goes to `vendor/builds/r4-du` with the diff
exported to `research/solver-discovery/experiments/patches/`; `vendor/lkh3-official`
and `vendor/builds/r4-src` untouched (my scratch build lives in
`vendor/builds/r4du-src`).

### Correction to my own instrument (logged 2026-12-02)

`dual_core.lkh_dense_1tree_batch` (a line-by-line claim to reproduce LKH's dense
`Minimum1TreeCost`) **does not reproduce LKH's sum**: on eil51 with LKH's own
dumped π, LKH's W/P = 422.44 while every Prim order I tried gives −15.25 … 370.73.
LKH's own W is also not reproducible from its own dumped Dad table (ΣW over Dad
= 208.28 vs W/P = 422.44), so the difference is internal to the ascent's call
sequence, not to my implementation choices. **Therefore**: the α I compare
against is the *exact* α dumped from LKH's own `GenerateCandidates` loop
(`vendor/builds/r4du-src`, env `R4DU_DUMP`), and the root/price convention of my
proxies is stated explicitly per experiment. The faithful-Prim claim is withdrawn.

## Log

- 17:40 instrument `tsp/routes/r4_du/dual_core.py`: exact chosen-root 1-tree,
  exact α (off-star MST path max = L-ME-003; star row = `r_vx − q_v`), sparse
  PathMax, subgraph α, LKH-ascent re-implementation.
- 17:41 `selftest.py`: brute-force enumeration of all rooted 1-trees (n ≤ 6) over
  24 random metric instances: off-star α equals the brute forced-1-tree gain on
  every pair; star α is ≤ the true gain and **can be negative** in LKH's own
  formula (5 instances) — LKH's star α is a *moving* quantity, not a fixing.
- 17:54 instrumented build `vendor/builds/r4du-src` (env `R4DU_DUMP=<file>`)
  writes the exact base 1-tree (FirstNode, Dad, Cost, Pi) and the full
  n(n−1) α table from LKH's own `GenerateCandidates` code path.
