# M-E notebook — duals, α-nearness, certified edge exclusion (append-only)

Owner: dual-lab. Started 2026-12-01 on the mathematics pivot. Scope:
`tsp/routes/r6_dual/**` code, `research/routes/ME/**`, KB tagged ME.
Cores `taskset -c 14`. Python: `.venv/bin/python` (numpy/scipy/networkx).
Legacy instrument notes: `research/notes/r6-dual-candidates.md` (candidate/π-file
injection, round-trip control bit-identical; READ the correction in §1.4/§6).

## 2026-12-01 first block — what was done

1. Read LKH source (`Ascent.c`, `Minimum1TreeCost.c`, `GenerateCandidates.c`,
   `CreateCandidateSet.c`, `GetTime.c`, `LKHmain.c`, `Connect.c`).
   Established: transformed costs r = c + π_i + π_j; subgradient π += t(deg−2);
   α(i,j) = r_ij − max_{path in MST} r; LKH's `Minimum1TreeCost` = MST + one
   edge from a leaf (longest "second nearest" among leaves), which numerically
   equals `max_v` classic v-rooted min 1-tree (checked: eil101 π=0 → 564 =
   max_v, root0 = 558; u1k/pr2392/pcb3038 with LKH's own π: lkh-style exactly
   equals LKH's printed BestW, classic(root0) is 0.1–0.4% weaker). Therefore
   LKH's printed bound is a valid bound that is *stronger* than the fixed-node
   HK bound at the same π (max of valid lower bounds is valid).
2. Built `me_dual.py`: rooted 1-tree + brute-force Prufer check (n=5–7, exact
   match), MST Prim, Held–Karp DP exact runs, random instances, α matrix.
   `me_experiments.py`: exact small-n exclusion study (32 instances) + naive
   criterion checks + AUC ranking.
3. Results → KB D-ME-001, L-ME-001, T-ME-001, T-ME-002, X-ME-001, E-ME-001.
   Headline numbers in `research/routes/ME/REPORT.md`.

## Key findings (one line each)

* α_LKH = MST forcing sensitivity exactly (L-ME-001, proved): α(e) = r_e −
  max path r, = min extra MST cost to force e. NOT an exclusion certificate.
* Certified exclusion (T-ME-001, proved): UB (any tour) + π; if
  min_{v-rooted 1-tree ∋ e} Σr − 2Σπ > UB ⇒ e ∉ T*; never excludes optimal edges.
* O(1) forcing-gain formulas (T-ME-002, proved): tree edges gain 0; non-tree
  gain r_e − max path (MST of K_n−v); v-incident case split.
* Naive rules fail (X-ME-001, decisive): α>0 optimal edges ubiquitous (50
  across 32 instances); reduced-cost rule "r_e > UB−LB" flags nearly all edges
  including optimal ones — unsound.
* Power (E-ME-001): at UB=OPT(1+1%), 40–73% of edges certifiably excluded
  (n=9–12); AUC for optimal-edge ranking Δ 0.980 > α 0.964 > length 0.871 >
  reduced cost 0.823.

## Failed/dead ends (do not repeat)

* `exp_budget.py` equal-CPU budget model (TIME_LIMIT = B − preproc) is WRONG:
  LKH `StartTime` is set in LKHmain before ReadProblem, so TIME_LIMIT includes
  preprocessing (checked at trial boundaries). Corrected in file and in
  `r6-dual-candidates.md` §1.4/§6. No equal-budget performance numbers are
  claimed.
* Naive "α>0 ⇒ exclude" / "reduced cost > gap ⇒ exclude" — refuted; see X-ME-001.
* LKH-style 1-tree attempted as brute-force min over tree+edge for n≤7: it is
  not the *global* min 1-tree; taking max over special nodes is what matches.
  Don't model LKH's W as a min over a fixed family.

## Next commands (resume points)

```
taskset -c 14 .venv/bin/python tsp/routes/r6_dual/me_experiments.py   # 2 min, rewrites me/small_random.json
```
Next block plan (in `research/routes/ME/HANDOFF.md`): forced dual per edge
(max_π L_{v,e}), subtour-LP reduced-cost exclusion with linprog+networkx
min-cut for n≤80, TSPLIB published-optima realistic-gap study.

## 2026-12-02 second block — STOPPED MID-BLOCK by Lead (state saved, nothing finished)

The block was stopped after ~30 min of context-gathering + tooling; **no new
experiment was run and no record was edited**. State on disk:

1. **Read**: EXT1-03 (all three reviewer items), T-ME-001/002, L-ME-001,
   E-ME-001, HANDOFF, and LKH source
   (`Minimum1TreeCost.c`, `MinimumSpanningTree.c`, `Connect.c`, `Ascent.c`,
   `CreateCandidateSet.c`, `GenerateCandidates.c`, `OrderCandidateSet.c`,
   `AddTourCandidates.c`, `SymmetrizeCandidateSet.c`, `ReadProblem.c`,
   `ReadPenalties.c`).

2. **Predecessor's partial dump**: `tsp/routes/r6_dual/lkhdump/SRC/` is a full
   copy of `vendor/lkh3-official/SRC` whose only change is a `LKH_TREE_DUMP`
   hook in `Minimum1TreeCost.c` (dumps per-node Dad/Cost/Pi/V + extra edge).
   It had NOT been built and had no alpha dump. `vendor/` untouched (verified).

3. **Finished the dump (tooling only, verified working)**:
   - `lkhdump/patch_alpha.py` — idempotent text patch applied to a *copy*;
     adds (a) the tree dump (kept predecessor's format), (b) per-edge raw
     `To->Beta, d, a` dump inside `GenerateCandidates`, (c) `GenerateCandidates`
     renamed to `GenerateCandidates_MEcore` + wrapper that dumps the FINAL
     (post-clamp, post-sort, post-Symmetrize/AddTourCandidates) rows, and
     writes `LKH_CAND_DUMP` in the full 3-value form `M id to cost alpha`
     (needed because LKH's own `CANDIDATE_FILE` carries alpha = 100*log2(1+a)
     and drops a=INT_MIN edges).
   - `lkhdump/build.sh` — out-of-tree build to `/tmp/lkhdump_me` (default
     `$TMPDIR`), **never** touches `vendor/`. Builds clean.
   - Smoke test on berlin52 (MAX_TRIALS=1): 241 tree calls, 2 generator calls
     (ascent pass `AscentCandidates=50`; final pass `MaxCandidates=5`,
     `MaxAlpha=14503` = clamp `(Optimum*Precision - Cost)` since EXCESS is not
     applied for TSP), 5304 raw E lines, 2905 final C lines, CAND_DUMP written.
     **Interpretation confirmed**: `MaxAlpha` clamps the final pass only, i.e.
     the alpha the search actually uses is exactly the UNSORTED-clamped LKH
     alpha; the `(Optimum*Precision - Cost)` cap is a *pruning* device, not a
     rounding of alpha.
   - `me_lkhalpha.py` — driver: from-scratch dense Prim 1-tree (same node-list
     tie-breaking, same W formula `sum(c)+sum(pi)+NextCost-2*sum(Pi)`),
     from-scratch beta/alpha generator check against the E dump, own-vs-LKH
     candidate row check. **UNTESTED beyond import — assume it has bugs.** It
     also has a leftover no-op helper (`ij_same_edge`) and a dead `pathindex`
     stub to delete.

4. **Source facts established by reading (ready to write down verbatim, this is
   the EXT1-03 §2 raw material)**
   - `CreateCandidateSet`: default TSP path = `ReadPenalties()` fail → π=0 →
     `Ascent()` → `Cost = Ascent()` return (= `BestW`), then
     `LowerBound = Cost/Precision`, then `MaxAlpha = |Excess*Cost|` (= Cost/n,
     EXCESS defaults to 1/n) tightened to `Optimum*Precision - Cost` if smaller,
     then `GenerateCandidates(MaxCandidates=5, MaxAlpha, Symmetric=0)`.
   - `Ascent`: first `W = Minimum1TreeCost(Sparse)` (Sparse=(TYPE==DELAUNAY ||
     POPMUSIC || MaxCandidates==0) → **0 for TSPLIB TSP with default
     MAX_CANDIDATES=5**, i.e. dense all-pairs Prim); then, because
     `MaxCandidates > 0`, `GenerateCandidates(AscentCandidates=50, MaxAlpha, 1)`
     builds a *sparse candidate graph*; all subsequent ascent iterations use
     `Minimum1TreeCost(1)` = Prim restricted to that sparse graph; at the end
     `W = Minimum1TreeCost(Sparse)` is recomputed on the DENSE graph with
     `BestPi`. **So the 1-tree that defines alpha is NOT necessarily the 1-tree
     whose cost is the LB** — alpha uses the dad/cost of the *last* dense tree
     (recomputed after the ascent) with the final π.
   - `Minimum1TreeCost`: MST (Prim) → V = deg−2 → for each degree-1 node
     (`V==-1`) `Connect` = cheapest edge to a node that is not its tree-adjacent
     neighbour or tree neighbour → take the leaf with the LARGEST such
     second-nearest cost → add it. `FirstNode` is moved to that leaf (`Precede`)
     unless it already is it. **This is not a standard v-rooted Held-Karp
     1-tree family** (it is the LKH "dense 1-tree" of Helsgaun 1998) — the
     predecessor's "max_v classic 1-tree" reading needs re-checking, not
     assumed.
   - `GenerateCandidates` alpha (from the comments): for From != FirstNode
     `From->Beta` = max tree Cost on the First→From path (marks), then for each
     To: `To->Beta` = max(`To->Dad->Beta`, `To->Cost`) (or `To->Dad->Beta` if
     the path did not cover To), `a = D(From,To) - To->Beta`. For
     `From == FirstNode`: `a = D - FirstNode->NextCost` (NextCost = the extra
     edge's cost; `a=0` if To is FirstNode->Dad). For `To == FirstNode`:
     `a = D - FirstNode->NextCost` (or 0). **This is NOT the plain `r_e −
     max_{path in MST} r` formula of L-ME-001**: the comparison value includes
     the *extra* 1-tree edge's cost for pairs involving the special leaf, and
     for other pairs is the max over the tree path of the *transformable*
     costs with LKH's cheap "Beta" propagation (which equals max path cost only
     when the ancestor marks are consistent with To's ancestor chain — the
     `if (To->Mark != From)` fallback means it can differ from the true path
     max). Verification by dump is therefore mandatory; this is exactly what
     `me_lkhalpha.py` still has to settle.
   - Tie conventions: MST ties broken by node-list order; candidate insertion
     keeps MaxCandidates rows sorted by `(Alpha asc, Cost asc)` but the
     condition is `a > alpha or (a == alpha and cost >= c)` → **on ties the
     FIRST-seen edge is kept**, so which edge survives is order-dependent;
     `Alpha` compared as int; all costs ints in Precision=100 units.
   - `SymmetrizeCandidateSet` + `AddTourCandidates` are applied AFTER the sort
     and may exceed MaxCandidates → the dump taken at `GenerateCandidates`
     exit under-reports the search's set for LKH >= 3.0.12; report both variants.

5. **Not done** (all of TASK 1, TASK 2.3–2.4, TASK 3): T-ME-001 rewrite +
   correction history, T-ME-002 preprocessing/query-cost measurement
   (binary lifting vs O(n)-per-root vs the Euler/HLD O(1) scheme and the
   O(n²)-vs-O(n log n) per-edge sweep statement), α-vs-γ statistics, revised
   AUC table, E-ME-001/L-ME-001 restatement, C-ME-001, subtour-LP, joint
   constraints, exclusions-vs-gap table, F1 viability verdict.

**Resume point**: `bash tsp/routes/r6_dual/lkhdump/build.sh` then fix and run
`taskset -c 9 .venv/bin/python tsp/routes/r6_dual/me_lkhalpha.py --selftest`
(berlin52, eil51) before touching TSPLIB scale.

## 2026-12-02 third block — LKH's real alpha, extracted and characterised

### What now reproduces (and what does not)

`tsp/routes/r6_dual/me_lkhalpha.py` was rewritten (the block-2 version assumed
the identity Suc order and a successor-only Prim scan; both are wrong).

**Established exactly** (dumped vs recomputed, integer):
* The MST layer: with `FirstNode` = node 1 and Prim scanning **all** nodes of
  the Suc list (not just Blue's successors; blue nodes have `Cost = INT_MAX`),
  `Dad` matches LKH on **52/52** nodes of berlin52 call 0, and
  `Sum = 100·(Σ tree D) + NextCost` with the dump's `Cost` = 100·D.
* The list mutation: `Minimum1TreeCost` ends with `Precede(N1, FirstNode)`, so
  the Suc list *is* mutated between calls — a from-scratch Prim on a fixed
  order cannot reproduce call k > 0.
* The extra edge for berlin52 call 0: leaf **33** → 51 at 47500 (both are
  non-adjacent in the tree), reproduced exactly by the `Connect` port with
  LKH's `NextCost`-committed-then-`d <= Max`-return ordering.

**Not yet reproduced**: the exact `Connect` leaf choice on calls where several
leaves tie near `Max`, so the tree port is at 14/241 calls exact and 8927/12532
node-dad agreements overall on berlin52. This is a tooling gap only — everything
below is derived from the *dump*, which is ground truth.

### The structural facts that matter (dump-verified, no port needed)

The dump was extended so that every `GenerateCandidates` call records the tree call
that supplied its `Dad`/`Cost` (6th field of the `A` line). For berlin52:

```
gen call 0 -> tree call 0   (Sparse=0, W=655300, Norm=22, MaxCand=50, MaxAlpha=INT_MAX)  # ascent
gen call 1 -> tree call 240 (Sparse=0, W=754200, Norm=0,  MaxCand=5,  MaxAlpha=14503)    # final
```

* Ascent() ends with `FreeCandidateSets()` + a **dense** `Minimum1TreeCost`
  (Ascent.c:181-183), and `CreateCandidateSet.c:149` runs the final
  `GenerateCandidates(MaxCandidates, MaxAlpha, ...)`. Hence **the tree that
  defines the alpha the search uses is the last DENSE post-ascent 1-tree**, not
  any sparse 1-tree and (for this instance) not the tree whose cost is the
  printed bound if they differ.
* berlin52: that tree has `Norm = 0` — it *is* a tour, and `W = 7542.00` is the
  optimum. eil51: `Norm = 8`, `W = 422.44`; eil101: `Norm = 24`, `W = 627.31`;
  pr1002: `Norm = 120`, `W = 256726.91`.

### Alpha is the MST forcing sensitivity — with an O(n) exception

For every dumped generator edge (a, To) with `To != FirstNode`:

    alpha(a, To) = D(a, To) + pi_a + pi_To - Beta(To)
                 = D(a, To) - max{ transformed cost on the FirstNode..To
                                   tree path }

which is **exactly** the MST forcing sensitivity of L-ME-001 (`gamma`), not a
1-tree quantity. Measured agreement (all dumped raw edges, integer equality):

| instance | alpha tree | Norm | leaf-incident pairs | non-leaf pairs | alpha == gamma |
|---|---|---|---|---|---|
| berlin52 | call 240 | 0 | 102 / 2652 | 2550 | **2550/2550** |
| eil51 | call 284 | 8 | 100 / 2550 | 2450 | **2450/2450** |
| eil101 | call 293 | 24 | 200 / 10100 | 9900 | **9900/9900** |
| pr1002 | call 1845 | 120 | 2002 / 1003002 | 1001000 | **1001000/1001000** |

The **only** deviation is the O(n) star around the 1-tree's special leaf
`FirstNode`, where LKH uses `alpha = d - FirstNode->NextCost` (0 for the tree
neighbour), i.e. the *extra-edge* cost instead of the path max. On eil51 that
changes 2 of the 100 leaf pairs (node 38 → 0 instead of -126); everywhere else
`d - NextCost` coincides with the path-max value.

**Consequence for L-ME-001**: it is correct as an *identity for alpha except on
the O(n) leaf star*, and the "except" set is exactly the pairs LKH treats
specially *by construction*. So:

* L-ME-001 stands as "alpha is the MST forcing sensitivity for all pairs not
  incident with the 1-tree's special leaf" — **verified exactly**, 1,006,900
  pairs across four instances, zero counterexamples.
* It must be **restated as conditional** on the special-leaf pairs: there the
  shipped LKH value is the 1-tree extra-edge sensitivity, not the MST one. The
  headline claim "LKH's alpha == MST forcing sensitivity" is therefore true up
  to an O(n) set, not unconditionally. Not refuted; bounded.

## 2026-12-02 third block — AUC re-ranking with the real alpha

`tsp/routes/r6_dual/me_auc_real.py` (scores oriented so higher = more likely
optimal; AUC ties at 1/2; reference optimal tour per instance verified against
the published optimum):

| instance | n | LB | α_LKH | γ_MST | Δ_1tree | r | length |
|---|---|---|---|---|---|---|---|
| eil51 | 51 | 422.44 | 0.9927 | 0.9927 | 0.9913 | 0.5038 | 0.9816 |
| berlin52 | 52 | 7542.00 | 1.0000 | 1.0000 | 0.9996 | 0.4799 | 0.9212 |
| eil101 | 101 | 627.31 | 0.9974 | 0.9974 | 0.9968 | 0.5398 | 0.9809 |
| pr1002 | 1002 | 256726.91 | 0.9998 | 0.9998 | 0.9997 | 0.5605 | 0.9983 |

* α and γ give **identical AUC to 4 dp** and Spearman 1.000: they agree on all
  non-leaf pairs and the leaf star is O(n) of Θ(n²) edges.
* **α ≥ Δ on 4/4** (block 1 reported Δ > α on 26/32 small instances — but it
  was comparing Δ with γ, and on TSPLIB the sign reverses).
* Reduced cost is below chance-ish (0.48) on berlin52/eil51 — it is dominated
  by π and not a length proxy at all.

Caveats stated in the record: single reference tour (EXT1-04 distribution (c)),
AUC near saturation at TSPLIB scale, reference tours for eil101/pr1002/fnl4461
generated by stock LKH and verified to equal the published optimum.

### Methodological bug fixed this block
An earlier version of `me_auc_real.py` fed LKH's (unrooted) 1-tree π into
`me_experiments.forcing_gain_rooted`, which implements the **rooted** formulas
(valid only for a v-rooted dual). That produced Δ AUC ≈ 0.48 — a false
"inversion". Each score must use its own native dual. Recorded so the next
session does not repeat it.

## 2026-12-02 — Round 3 Core B (Asia/Shanghai)

Independent M-E lab, base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`.
Pre-existing IDs: D-ME-001, L-ME-001, T-ME-001/002, X-ME-001, E-ME-001.

- [D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md): force `F` in a
  fixed-root minimum 1-tree at `w=c+π_i+π_j`, subtract `2Σπ`. A nonroot
  forest plus at most two root edges is admissible, not necessarily
  tour-extendable. Empty relaxation means `+∞`; signed weights allowed.
- [T-ME-003](../theorems/T-ME-003-fixed-price-joint-supermodularity.md):
  greedy simultaneously fills low-weight rank layers with the expensive
  forced edges carried along. Rank submodularity implies supermodular gain
  and at least the same-price singleton sum. No subtraction of infinities.
  [L-ME-002](../lemmas/L-ME-002-rollback-forced-one-tree.md): add the next
  forced edge and drop the heaviest unforced path/root-pair edge. Undo the
  one swap on LIFO pop. The exact sparsifier `B₀∪F` uses a full-graph base.
- [X-ME-002](../counterexamples/X-ME-002-joint-forcing-boundary-witnesses.md):
  metric `K4` joint 12 beats sum 11 at incumbent 11; both edges separately
  appear in optima. Candidate omissions can false-prune. A transient bound
  does not apply after a member of `F` is deleted. Reoptimizing penalties per
  query breaks both modular directions; see Lead's checked
  [X-AUX-001](../counterexamples/X-AUX-001-reoptimised-forcing-not-modular.md).
  A max of whole-query bounds remains safe.
- [E-ME-002](../empirical-findings/E-ME-002-exact-joint-forcing-controls.md):
  20 synthetic instances (`n=3…7`, seeds 0–3); every set through `n=6`, size
  ≤4 at `n=7`. 165,644 queries match exhaustive minima (47,672 admissible),
  39,049 positive / 0 negative among 328,896 finite mixed differences;
  26,758 strictly beat the sum, including 1,183 tour-extendable joint-only
  cutoffs at a predetermined tour UB. No bound exceeds true forced cost
  on 26,644 tour-extendable queries. Independent enumeration and both
  insertion orders/rollback; [checker](../../tsp/routes/r6_dual/check_joint_one_tree.py),
  [updater](../../tsp/routes/r6_dual/joint_one_tree.py),
  [compact JSON](../routes/ME/artifacts/joint_one_tree.json).

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 14 python3 -B tsp/routes/r6_dual/check_joint_one_tree.py
```

Proofs are complete at stated scope, held at `proof-attempt` / `proof-sketch`
until V. No quality benchmark, solver/reference input, or shared-tool edits.
Next: independent V audit, quotient MST cross-check of rollback, official
LKH replay without target inputs, and prior-technique comparison. Related
M-A (committed edges), M-B (certified graph preservation), FUSION (branch
representation); deterministic undirected bounds, not M-C probabilities.

### Correction history (legacy α and root claims above)

- “α_LKH = MST forcing sensitivity exactly” and “FirstNode..To tree path”:
  replacement [L-ME-003](../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md).
  In plain dense LKH, ordinary α is the singleton gain at its chosen leaf;
  the correct path is From–To. γ cannot be negative. “max_v classic v-rooted
  min 1-tree” fails on [X-ME-003](../counterexamples/X-ME-003-dense-lkh-not-best-root.md)
  (5 vs 6). “Each score must use its own native dual” confuses validity and
  comparison: any finite price works if the proper rooted minimum is recomputed.
- “1,006,900 pairs” reused dumped `Beta`, not independent validation;
  “alpha = 100*log2(1+a)” is not the official 3.0.6 write path. See
  [source verification](me-round3-sources.md) (author archive and Concorde
  exact reduced-cost fixing). No novelty or performance claim. “Δ 0.980 > α
  0.964” and its apparent reversal are not controlled comparisons; see the
  corrected [E-ME-001](../empirical-findings/E-ME-001.md).
