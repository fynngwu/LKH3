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

### LKH's selected 1-tree is NOT the minimum 1-tree of the dumped Dad (finding, 2026-12-02)

`R4DU_TRACE` on eil51 (no time limit, stock pipeline): the final dense call
(`Minimum1TreeCost(0)`) reports `W/P = 422.44`, `Norm = 8`, special node 5,
`q = 2863`, and `SUMCOST = 63660`. Pricing the **dumped Dad table itself** at the
**dumped π** gives Σ r^π = 636.60, which equals `p_v` (2737) + q (2863) +
Σ_{V\{v}} = 636.60 **exactly**; i.e. the dumped tree is a spanning tree of all n
vertices, and its transformed weight is 636.6, whereas the advertised 422.44 only
matches an exchange direction (`r_{v,x} − q_v + …`) of the MST. **Honest
conclusion:** LKH's printed `Lower bound` and the α values it computes use
quantities internal to a specific call sequence (`Dad`/`Cost`/`Beta`/`NextCost`
left over from earlier calls) which are *not* exactly the textbook rooted-1-tree
LP value of L-ME-003; reproducing them bit-for-bit requires the full call
sequence, which is not worth the effort for a candidate proxy. The instrument
used from here on is **LKH's own dumped α** (`R4DU_DUMP`) as the reference, and
my proxies are defined against the textbook α (`L-ME-003` off-star) at the same
dumped π and the same MST. The comparison therefore answers: *does a cheaper
MST/dual give the same ordering?*, which is what a cheaper α would be used for.

## 18:05–18:20 — measurement design and first results (EMPIRICAL unless tagged)

### D0: LKH's dumped α is NOT the MST path-maximum α at its own π (measured)

Against LKH's own n(n−1) α table (eil51, k=8, pi dumped): recomputing
`α = r^π − max_path(r^π)` at the *same* π and the *same* MST gives equality on
only 98/2450 off-star entries.  LKH's table is instead consistent with
`α = r^π(a,b) − B_b` where `B_b` uses the maximum over **a connected sub-path** of
the tree (not the whole a–b path), and it is *row-consistent with itself*: α(i,j)
and α(j,i) differ by a constant −126 for every non-tree pair (checked).
Consequence: the "α = MST path maximum gain" identification (L-ME-003) is NOT
what the 3.0.6 binary in `/vendor` computes, at least in the post-ascent call.
I record this as a *measured* fact (E4-DU-002), not as a refutation of L-ME-003's
scope argument (which assumes `Beta(To)` = From–To path maximum).

### D1: how much of α does the candidate rule use (eil51, k=8)

| quantity | value |
|---|---|
| pairs with `α ≤ MaxAlpha` (`MaxAlpha=828 = |Excess·Cost|`) | 100 % of pairs |
| median entries inserted per node | 9 |
| nodes with a full k=8 list | 13.7 % |
| entries strictly better than the worst inserted but NOT inserted | 233 (6 nodes) |
| the same test, exact LKH semantics | reproduces LKH's insertions |

So the insertion rule is **not** exactly top-k: on a few nodes a long run of
pre-inserted neighbours (the annular sweep for `From == FirstNode`) blocks
better α entries.  This is why the ordering beyond rank ~9 is invisible *and*
why a proxy can only be judged on top-k membership over the pool.

### D3: probe cells (single seed, shared host, NOT a published benchmark)

`tsp/routes/r4_du/probe_du_cells.py` → `data/probe_du_cells.json`.  Arms: ALPHA
(default), DIST (same candidate multiset, re-ordered by distance, via the Lead's
`R4_CAND_ORDER` in `vendor/builds/r4-src`), QUADRANT.

| inst | budget | ALPHA | DIST-order | QUADRANT |
|---|---:|---:|---:|---:|
| d1291 | 2 s | 50943 | 50936 | **50801** |
| d1291 | 10 s | **50801** | 50936 | **50801** |
| fl1400 | 2 s | 20190 | 20167 | 20466 |
| fl1400 | 10 s | 20175 | 20165 | 20167 |

Readings (single seed, ±noise ~50–100): DIST-order never loses badly to ALPHA
(≤ 135 on d1291 10 s), and on fl1400 it recovers the costs QUADRANT reaches with
1.5–2× the trial count — but it does **not** remove the fl1400 2 s cliff because
the ascent still runs (the ascent is the cost, not the sorting).  The arm that
matters for the cliff is therefore R4_ASCENT_FRAC (Lead's), not the ordering.
**Conclusion of the probe: the ordering question is nearly neutral at these
budgets; do not spend the Round-4 budget on it.**  A proper test would need the
Lead's queue (3 seeds, interleaved).

### D2: proxy agreement with LKH's list (4 instances so far, pool = 8-NN symmetric)

| inst | LKH entries inside 8-NN | P4 distance rank | P0 textbook α at LKH π | P3 α at π=0 | P5 anti-1-tree dual |
|---|---:|---:|---:|---:|---:|
| eil51 | 89 % | .846 / .901 | .784 / .839 | .850 / .905 | .762 / .817 |
| pr1002 | 80 % | .839 / .889 | .806 / .855 | .828 / .878 | .822 / .871 |
| fl1400 | 30 % | .860 / .886 | .850 / .875 | .852 / .878 | .865 / .889 |
| d1291 | 63 % | .783 / .937 | .761 / .911 | .790 / .943 | .775 / .927 |

(precision / recall of top-8 membership; pool = 8-NN ∪ 8-NN.)
**No surrogate, including full textbook α at LKH's own prices, reproduces more
than 87 % of LKH's list**, and plain distance rank is at least as good as any
dual.  The ordering agreement is *negative* at the pooled level (Kendall τ of
α vs distance ≈ 0.04–0.27 for LKH's own α, ≈ 0.0 for the textbook α), because α
is a *relative* quantity (L4-DU-001): on fl1400 the pooled Spearman ρ(α, c) is
**−0.30**.
