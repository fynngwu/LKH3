# M-E route report — mathematical programming & duality (incremental, formal)

Owner: dual-lab. Date: 2026-12-01. Status: **active, first block**. Read with
`research/routes/ME/HANDOFF.md`, `research/notes/me-dual.md`, and KB records.

**Historical snapshot only.** For current Round 3 scope, use the appended
[handoff](HANDOFF.md#round-3--2026-12-02-asiasanghai) and the records below.
The original results are kept in place for provenance, not relied on as
established lemmas or confirmed experiments.

## Correction history

- 2026-12-02: “LKH's α is exactly the MST forcing sensitivity” is false
  without qualifications. Use [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md)
  at the selected leaf/price and only for the plain dense code path.
- 2026-12-02: “it computes `max_v L_v(π)` in the tested cases” cannot be used
  as a characterization. It fails on [X-ME-003](../../counterexamples/X-ME-003-dense-lkh-not-best-root.md).
- 2026-12-02: “334 of 320 optimal edges” has denominator 336 found in the
  historical artifact; “LKH-α mean 0.964” was the MST proxy. Corrections
  and scope: [X-ME-001](../../counterexamples/X-ME-001.md) and
  [E-ME-001](../../empirical-findings/E-ME-001.md). The “O(1) per edge
  after one 1-tree computation” query cost omits the path-max structure;
  see [T-ME-002](../../theorems/T-ME-002.md).

## 1. Original first-block summary (superseded; preserved as history)

* **D-ME-001** (definition, proved-well-defined): symmetric TSP as a graph
  problem; transformed costs `r^π_ij = c_ij + π_i + π_j`; v-rooted 1-tree
  family 𝒯_v (spanning tree on V\{v} + 2 edges at v); Lagrangian function
  `L_v(π) = min_{T∈𝒯_v} Σ_{e∈T} r^π_e − 2Σ_i π_i`; HK lower bound
  `LB = max_π L_v(π)`; forced-edge bound `L_{v,e}(π)` = same minimum over
  T∈𝒯_v with e∈T; forced gain `Δ_{v,e}(π) = L_{v,e} − L_v ≥ 0`;
  α-nearness as implemented by LKH-3: `α_π(e) = r^π_e − max_{f∈P_T(i,j)} r^π_f`
  for e∉MST(T), `α=0` for tree edges, where T = MST under r^π.
* **L-ME-001** (lemma, proved): MST forcing sensitivity. For e=(i,j)∉MST_r,
  the minimum spanning tree containing e is MST_r+e−f, f = max-r edge on the
  i-j path; its cost minus MST_r cost = `r_e − max_{f∈P(i,j)} r_f = α_π(e) ≥0`
  (≥0 by the cycle property). For e∈MST_r the forcing gain is 0. Hence **LKH's
  α is exactly the MST forcing sensitivity** (complete proof in the record).
* **T-ME-001** (theorem, proved): forcing exclusion certificate. Let UB be the
  length of any known tour (so OPT ≤ UB). If for some π, v:
  `L_{v,e}(π) > UB`, then e lies in no optimal tour; moreover for e∈T* we
  always have `L_{v,e}(π) ≤ OPT`, so the test never excludes an optimal edge.
  (Proof: every tour is in 𝒯_v; Lagrangian identity.)
* **T-ME-002** (theorem, proved): sensitivity formula for the v-rooted 1-tree:
  for e not incident to v, `L_{v,e}(π) − L_v(π) = max(0, r_e − maxpath_{T_v\{v}} r)`
  (T_v = min 1-tree); for e=(v,x),
  `= max(0, r_{vx} + c₂ − (c₁+c₂'))` where c₁,c₂ are the two cheapest r-edges
  at v (careful case split in record). This makes the certified test O(1) per
  edge after one 1-tree computation.
* **X-ME-001** (counterexample, decisive): naive criteria fail.
  (a) `α_π(e) > 0 ⇒ e ∉ T*` is false: on all 32 exact random instances
  (n=9–12) 1–3 **optimal** edges have α>0 (50 optimal edges total with α>0).
  α is a valid forcing *gain*, not an exclusion certificate.
  (b) `r^π_e > UB − L_v(π) ⇒ e ∉ T*` is false: with UB=OPT it "excludes"
  334 of 320 optimal edges over 32 instances (i.e. nearly every edge, including
  optimal ones) — reduced cost alone is not a valid exclusion margin; the
  forcing gain is the correct quantity.
  (c) (numerical, not yet a theorem) α is not a lower bound of the 1-tree
  forcing gain when the 1-tree is rooted differently from LKH's MST tree.
* **E-ME-001** (empirical, numerical): on 32 exact instances n=9–12
  (uniform integer Euclidean, seeds 0–7 each n; Held–Karp DP optimal tours),
  π from our subgradient ascent: (i) criterion soundness: 0/32 instances had an
  optimal edge certified excluded (validates T-ME-001); (ii) exclusion power at
  UB=OPT: 53%–100% of edges excluded (mean 59% at UB=OPT(1+1%), 17–36 of 36–66
  edges); (iii) prediction AUC for optimal-edge membership (higher score =
  predicted optimal, ties 0.5): forcing-gain Δ mean **0.980**, LKH-α mean 0.964,
  reduced cost r mean 0.823, length mean 0.871 — Δ beats α on 26/32 instances;
  (iv) LB from our ascent equals OPT exactly on 18/32 instances (ascent found a
  tour, Norm=0).
* Implementation fact verified numerically (not yet a lemma): LKH-3's
  `Minimum1TreeCost` is NOT the classic fixed-special-node min 1-tree; it
  computes `max_v L_v(π)` in the tested cases (value matched exactly, on
  u1k/pr2392/pcb3038 using LKH's own dumped π, and on eil101 at π=0:
  classic(v=0)=558 vs LKH=564 = max_v classic). Consequence: LKH's ascent is a
  *stronger but still valid* dual (max of valid bounds is valid).

## 2. Incremental numbers

* Code: `tsp/routes/r6_dual/me_dual.py` (1-tree, MST, DP optimum, α), 
  `me_experiments.py` (exclusion/AUC/counterexample runs).
* Raw data: `tsp/runs/r6dual/me/small_random.json` (32 instances, all fields).
* Probe data for LKH preprocessing/bounds: `tsp/runs/r6dual/summary_probe.csv`.
* LKH π/candidate dumps used for cross-checks:
  `tsp/runs/r6dual/probe2/<inst>_default/{pi.txt,cand.txt}`.

## 3. What is NOT yet done (do not over-claim)

* Forced-*dual* optimization: we only tested π from a global ascent, NOT
  `max_π L_{v,e}(π)` per edge; the latter should materially increase exclusions
  (open q.1 below).
* No LP/2-matching (subtour-LP) reduced-cost comparison yet; no blossom.
* No certified exclusion experiments on TSPLIB/n>100 yet; no comparison of
  exclusion power at realistic UB−LB gaps (solver UB, ascent LB at n≥1000).
* LKH's adaptive special-node identity is numerically checked, not proved.
