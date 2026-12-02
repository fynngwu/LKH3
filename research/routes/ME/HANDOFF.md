# HANDOFF — M-E route (mathematical programming & duality for TSP)

- **Route:** M-E. **Owner:** dual-lab (next session: new M-E lab).
- **Date:** 2026-12-01. **Status:** active, first block published; experiments
  reproducible, no running jobs left by this session (except optional probes;
  check `ps`/`job_list`).
- **Read first:** `research/MATHEMATICS_PROGRAM.md`,
  `research/templates/KNOWLEDGE_RECORD.md`, `research/routes/ME/REPORT.md`,
  `research/notes/me-dual.md`, then KB records D-ME-001, L-ME-001, T-ME-001,
  T-ME-002, X-ME-001, E-ME-001. Legacy instrument: `research/notes/r6-dual-candidates.md`.
- **Write scope:** `tsp/routes/r6_dual/**`, `tsp/runs/r6dual/**`,
  `research/notes/me-*`, `research/routes/ME/**`, KB files tagged ME.
- **Budget/cores:** `taskset -c 14`; <=2 processes; `.venv/bin/python`
  (numpy 2.5.5, scipy 1.18.1, networkx 3.7 available).

## Current math problem

Certified edge exclusion for symmetric TSP from dual/relaxation information:
under what conditions can edge e be *proved* absent from every optimal tour,
given (i) a valid upper bound UB (any tour) and (ii) a dual object (1-tree π,
α-nearness, MST forcing gain, later 2-matching/subtour LP dual)? We have the
sound criterion: `LB_e(π) > UB ⇒ e ∉ T*` for the v-rooted Held–Karp 1-tree
(T-ME-001) and the O(1) forcing-gain formula (T-ME-002), plus the exact
interpretation of LKH's α as MST forcing sensitivity (L-ME-001).

## Established (see records for complete proofs)

- D-ME-001 definitions; L-ME-001 MST forcing sensitivity = α (proved);
  T-ME-001 certified exclusion theorem (proved); T-ME-002 forced-1-tree
  sensitivity formula (proved); X-ME-001 naive criteria fail (decisive
  counterexamples); E-ME-001 small-n exclusion power / AUC ranking.
- Instrument facts: LKH TIME_LIMIT includes preprocessing (correction in
  `r6-dual-candidates.md` §1.4 — the earlier `TIME_LIMIT=B−preproc` rule is
  INVALID); LKH's `Minimum1TreeCost` numerically equals `max_v` classic
  v-rooted min 1-tree in tested cases (unproved).

## Unproven / conjectures (next session's attack)

1. **Forced-dual strengthening**: `max_π L_{v,e}(π)` (per-edge forced 1-tree
   dual) is strictly greater than L_{v,e}(π*) for a global π* on a positive
   fraction of edges, and increases certified exclusions by ≥X at fixed UB−LB.
   No conjecture record yet — needs a record C-ME-001 + numerics.
2. The `max_v` identity for LKH's 1-tree: exact characterization + proof
   (currently numerically supported on 4 cases only).
3. α vs 1-tree forcing gain: α is the MST forces; the 1-tree forcing gain uses
   MST(V\{v}); relationship open (X-ME-001c has numerical evidence of
   non-domination).

## Main mathematical obstacle

The 1-tree relaxation's forcing sensitivity is a *tree* sensitivity (MST
exchange); a gap `UB − LB` does not transfer to edge exclusions unless the
forced *dual* is re-optimized per edge, because the forcing gain is computed
against a π optimized without the forced edge. Also the HK dual is only
"tight" (LB=OPT) on many small instances but has 0.5–2% gap at n≥1000, where
plain forcing excludes very few edges. The decisive question is whether a
*per-edge* dual (or the subtour LP dual, which dominates HK) yields enough
exclusion at realistic gaps to prune search.

## Next concrete questions (smallest decisive experiment first)

1. Compute forced dual per edge: subgradient ascent on `max_π L_{v,e}(π)` for
   all edges of one n=12 instance; measure `Δ*_e − Δ_e(π*)`, count new
   exclusions; compare to LP `min c·x s.t. x_e=1` reduced-cost exclusion.
2. Subtour-LP (degree constraints + subtour cuts) with scipy linprog + networkx
   min-cut separation for n≤80; compare exclusions vs 1-tree at equal UB;
   check HK-bound = subtour-LP-value relation numerically (dominance).
3. Realistic-gap study: TSPLIB eil51/berlin52/eil101 exact optima (published;
   tours: run LKH to published optimum, verify length) + our ascent LB; count
   certified exclusions vs gap; identify regime where exclusions are nonempty.

## Must-read / must-reuse

- `tsp/routes/r6_dual/common.py` — LKH runner, candidate/π file I/O, LKH-exact
  α via `mst_path_max_alpha`, kNN/quadrant sets; `control_roundtrip.py` (proved
  bit-identical injection control); `me_dual.py` (rooted 1-tree, MST, Held–Karp
  DP, random instances); `me_experiments.py` (exclusion/AUC harness).
- LKH source of truth for α: `vendor/lkh3-official/SRC/GenerateCandidates.c`,
  `Ascent.c`, `Minimum1TreeCost.c`, `CreateCandidateSet.c`, `GetTime.c`,
  `LKHmain.c`.
- Instance/data: `data/raw/tsplib/instances/` (+ `published_optima.json`);
  `data/raw/tsplib/tours/` empty at handoff; `tsp/mathtools/` may exist by now
  (toolsmith) — check before rewriting exact DP.
- Complements: M-A (combinatorial exclusion), M-B (geometric necessary
  conditions) — fusion candidate: 1-tree/α exclusion × geometric filters.

## 2026-12-02 status — second block STOPPED by Lead (nothing finished)

Read `research/notes/me-dual.md` §"second block" first: it is the full state.
Summary: (i) the predecessor's `lkhdump/` was unfinished (no alpha dump, never
built); (ii) it is now finished as **auditable tooling** —
`lkhdump/patch_alpha.py` (idempotent patch on a copy), `lkhdump/build.sh`
(out-of-tree build to `/tmp/lkhdump_me`, `vendor/` untouched), env vars
`LKH_TREE_DUMP` / `LKH_ALPHA_DUMP` / `LKH_CAND_DUMP` (the last one carries the
*final* candidate rows with true alpha and cost, because LKH's own
`CANDIDATE_FILE` stores alpha = 100·log2(1+a) and drops a=INT_MIN edges);
(iii) `me_lkhalpha.py` (β/α reimplementation + comparison driver) exists but is
**untested**; (iv) the α formula read out of the source is *not* the plain
`r_e − max_{path∈MST} r` formula assumed by L-ME-001 — it subtracts the 1-tree
extra-edge cost for the special leaf and uses LKH's ancestor-"Beta" values
elsewhere. **No record was modified**, so all records still carry the round-2
defects listed in EXT1-03.

## Running experiments / resume

None left intentionally running. To reproduce first block:
```
taskset -c 14 .venv/bin/python tsp/routes/r6_dual/me_experiments.py   # ~2 min
```
Then inspect `tsp/runs/r6dual/me/small_random.json`; the analysis snippets are
in `research/notes/me-dual.md`. Note: `exp_budget.py` was corrected (equal-CPU
mode removed after verifier FAIL) — do not resurrect the old rule.

## Resume order (EXT1-03, unchanged from the stop point)

1. `bash tsp/routes/r6_dual/lkhdump/build.sh` (≈60 s) → `/tmp/lkhdump_me/LKH`.
2. Fix + run `me_lkhalpha.py --selftest` (berlin52, eil51) until the tree
   recomputation (W, Dad, V) and the β/α dump reproduce LKH exactly; then
   `--all` on berlin52/eil51/eil101/pr1002/fnl4461 + the 32 exact n=9–12.
3. Only then: T-ME-001 rewrite (+ Correction history), T-ME-002 preprocessing
   costs, E-ME-001/L-ME-001 restatement vs the real α, C-ME-001, TASK 3.

## 2026-12-02 THIRD block — real LKH α extracted; EXT1-03 items 1–3 addressed

### Headline
* **L-ME-001 is now CONDITIONAL, not refuted.** LKH's α equals the MST forcing
  sensitivity γ on **every pair not incident with the 1-tree's special leaf**
  — verified exactly on 1,006,900 pairs across berlin52 / eil51 / eil101 /
  pr1002 (0 exceptions, integer equality). The O(n) leaf star is the only
  exception (LKH uses the extra-edge cost there). The 2026-12-01 unconditional
  claim is withdrawn.
* **The α the search uses comes from the last DENSE post-ascent 1-tree.**
  Dump tag: `GenerateCandidates` call 1 ← `Minimum1TreeCost` call 240
  (berlin52), 284 (eil51), 293 (eil101), 1845 (pr1002), all `Sparse=0`.
  `Ascent()` ends with `FreeCandidateSets()` + a dense recompute
  (Ascent.c:181-183) before `CreateCandidateSet.c:149`. The Norm of those trees
  is 0 / 8 / 24 / 120 — i.e. generally **not** a tour, and its cost is the
  printed LB.
* **E-ME-001 F3 is retracted.** The "LKH-α" column was γ. With the real α:
  α ≥ Δ on 4/4 instances (eil51 0.9927 vs 0.9913; berlin52 1.0000 vs 0.9996;
  eil101 0.9974 vs 0.9968; pr1002 0.9998 vs 0.9997). "Δ 0.980 > α 0.964" does
  not survive — it compared Δ with γ and the sign reverses with the true α.
  In absolute terms all three dual scores are within 0.002 AUC; reduced cost
  is clearly worse (0.48–0.56).
* **T-ME-001 repaired** (EXT1-03(1)): wrong-direction chain replaced by the
  direct feasibility argument; `## Correction history` added.
* **T-ME-002** (EXT1-03(2)): `## Preprocessing and query costs` added —
  binary lifting O(n log n) build / O(log n) query vs HLD/O(1); the full
  per-edge sweep is **O(n²)** (Θ(n²) queries), never O(n) per edge overall;
  LKH's own O(n²)/O(n)-space propagation beats lifting here.

### Tooling state (IMPORTANT for the next session)
`tsp/routes/r6_dual/me_lkhalpha.py` was **rewritten from scratch** this block.
Source-level facts established (all now in code comments):
* Dense Prim scans **all** nodes of the Suc list, not only Blue's successors
  (blue nodes carry `Cost = INT_MAX`); `Follow(NextBlue, Blue)` splices the
  new blue right after Blue.
* `Minimum1TreeCost` ends with `Precede(N1, FirstNode)`, so **the Suc list is
  mutated between calls** — a from-scratch Prim on a fixed order cannot
  reproduce call k>0, which is the *main* open tooling gap.
* `Connect` commits `NextCost = d` **before** the `d <= Max` early `return`
  and commits `Next = N` **after** it; `Minimum1TreeCost` only counts leaves
  with `Next != 0 && NextCost > Max`.
* LKH's `Sum` is in Precision=100 units: `Sum = 100·Σ tree D + NextCost`.
* berlin52 call 0 reproduces **exactly** (52/52 Dad, W=655300, Norm=22, extra
  edge 33→51 at 47500) with `FirstNode`=node 1.
* Overall replay: **14/241 calls exact**, 8927/12532 node agreements. The
  residual error is purely the `Connect` leaf choice under multi-leaf `Max`
  ties. **Not a blocker** — every scientific claim above comes from the dump
  (ground truth), not from the port.

### New/changed files
* `tsp/routes/r6_dual/me_lkhalpha.py` — rewritten (port + dumps + verify).
* `tsp/routes/r6_dual/lkhdump/patch_alpha.py` — now also tags each `A` line
  with the tree call that supplied `Dad`/`Cost` (6th field); `MEset_tree` via
  `LKH.h`. `build.sh` unchanged; `vendor/` still untouched.
* `tsp/routes/r6_dual/me_alpha_extract.py` — per-instance α/γ extraction →
  `tsp/runs/r6dual/me/alpha_<NAME>.json`.
* `tsp/routes/r6_dual/me_auc_real.py` — the re-ranking table → `auc_real.json`.
* `data/raw/tsplib/tours/{eil101,pr1002,fnl4461}.tour` — generated with stock
  LKH, each verified to hit the published optimum.

### Next (smallest decisive step first)
1. Fix the `Connect` tie model (needs a dump of the live Suc list, not the
   NextCost chain) → 241/241 reproduction, then delete the "unverified" caveat.
2. Run the 32 exact n=9–12 instances **through LKH** (write .tsp, run
   instrumented LKH, dump α) so the real α is measured on the same instances
   where Δ and γ were compared in block 1 — closes E-ME-001 F3 properly.
3. Then C-ME-001 (forced-dual strengthening) and the subtour LP (STEP 5),
   neither of which was reached this block.

## Round 3

- **Status:** audit; no running work.
- **Generation:** independent M-E lab (`agent-10`) → successor.
- **Last updated:** 2026-12-02 19:35 Asia/Shanghai.
- **Context trigger:** requested bounded Round 3 block complete; earlier sections are historical.

### Current mathematical problem

For a fixed root `v` and price `π`, find the minimum transformed rooted 1-tree
with all queried edges `F` forced, minus `2Σπ`. It must bound **final** tours
containing `F`. Study the interaction beyond exact singleton gains at the
same root/price, and reuse the basis along a committed branch stack.

### Established definitions and results (submitted; V review pending)

- Existing IDs at base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`: D-ME-001,
  L-ME-001, T-ME-001/002, X-ME-001, E-ME-001. No C-ME-001 file; the old
  proposed experiment is not an existing conjecture record.
- [D-ME-002](../../definitions/D-ME-002-joint-rooted-forcing.md): admissible
  means a nonroot forest plus at most two root edges. Non-admissible is `+∞`,
  not a finite sensitivity. Admissible need not mean tour-extendable.
- [T-ME-003](../../theorems/T-ME-003-fixed-price-joint-supermodularity.md):
  rank layers yield an exact gain, supermodular at one root/price, including
  signed weights and ties. This gives a lower bound by singleton sum, not
  exact additivity. Strict `L(F)>U` is safe for final committed membership.
- [L-ME-002](../../lemmas/L-ME-002-rollback-forced-one-tree.md): push uses
  heaviest *unforced* path/root-pair exchange; pop undoes one swap. An exact
  optimum exists inside the full-graph `B₀∪F` (not arbitrary candidates).
- [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md): ordinary
  dense LKH α is the chosen-leaf fixed-price singleton gain. Full-MST γ
  matches off that leaf star and may differ on it. The old `max_v` claim
  fails on [X-ME-003](../../counterexamples/X-ME-003-dense-lkh-not-best-root.md).
- [E-ME-002](../../empirical-findings/E-ME-002-exact-joint-forcing-controls.md):
  165,644 exhaustive queries (`n≤6` all sets, `n=7` size ≤4), 47,672 finite;
  328,896 finite mixed differences (39,049 positive, zero negative);
  26,758 strict over singleton sum, 1,183 tour-extendable joint-only cutoffs
  versus a fixed-cycle UB, zero bounds above actual forced tour optima.

### Unproven conjectures / exact proof position

The layer proof constructs a greedy completion maximizing every low-weight
count; incidence-span dimension plus root slot rank gives submodular rank.
Taking the negative rank deficit yields supermodular gain. The update proof
uses a cut in an arbitrary new optimum to bound the difference by a single
allowed exchange. These elementary proofs are complete under the assumptions,
not formally audited. No claim about performance, arbitrary rollback deletion,
or improved upper/lower bounds after reoptimizing. An open test is whether
cache/dynamic paths reduce per-state work at the same certificate values.

### Known counterexamples and failed methods

- [X-ME-002](../../counterexamples/X-ME-002-joint-forcing-boundary-witnesses.md):
  `K4` base/singletons/sum/joint = `10/(11,10)/11/12` at `U=11`. Both
  edges individually appear in optima. Removing a heuristic candidate
  produces a false singleton certificate; a transient superior bound does
  not apply after deletion of a forced edge.
- [X-AUX-001](../../counterexamples/X-AUX-001-reoptimised-forcing-not-modular.md)
  (Lead): optimized-price bound is neither sub- nor supermodular, even on
  `K4`. A whole-query maximum over prices/roots remains sound. Never sum
  independently maximized gains.
- Old α–γ equality counts used `d−Beta` from the same generator, and the
  written γ leaf-star fallback was α. Superseded, not independent evidence.

### Main mathematical obstacle

A useful exact application must represent force sets that persist in **all**
completions of the pruned state; a trial candidate edge, a closing edge, and
an LK continuation are not such commitments. Integer proof logic here has
no floating-point or sparse-ascent certification policy.

### Next concrete mathematical questions

1. V independently rederive the ranks, exchange and extended-valued scope;
   rerun the JSON and `K4` arithmetic, including `X-AUX-001`.
2. Use independently contracted quotient MSTs on bounded force stacks,
   comparing values and work to current rollback, with no timing/quality claim
   until a protocol is designed. Any mismatch falsifies the implementation.
3. Direct upstream LKH replay of the star (no supplied penalties/target
   optimum, `SUBGRADIENT=NO`) and independent singleton enumeration on tied
   examples. Obtain Volgenant–Jonker and Helbig-Hansen–Krarup full texts to
   check technique overlap before claiming a differentiator beyond scope.

### Must-read / related routes

[Source verification](../../notes/me-round3-sources.md) and
[dated notebook](../../notes/me-dual.md#2026-12-02--round-3-core-b-asiashanghai)
(the notebook entry is titled “2026-12-02 — Round 3 Core B (Asia/Shanghai)”).
Relevance: M-A committed edge/exchange descriptions, M-B candidate restrictions
only with proven preservation, M-C joint vs marginal statistics (the present
quantity is a deterministic undirected set bound, not a probability), V for
proof/scope review and Lead/FUSION for branch representation. Concorde
price/fix uses an LP and valid edge universe, not the rooted tree/rank model.

### Running experiments and how to resume

None. [Code](../../../tsp/routes/r6_dual/joint_one_tree.py),
[checker](../../../tsp/routes/r6_dual/check_joint_one_tree.py), and
[artifact](artifacts/joint_one_tree.json). From repository root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 14 python3 -B tsp/routes/r6_dual/check_joint_one_tree.py
```

### Resource / coordination notes

Single CPU 14, bounded seeds, standard library, no LKH/Concorde execution,
TSPLIB/reference inputs, shared tool edits, heavy tracked data, staging,
commit or push by the lab. Lead controls shared indexes and archiving.

### Recommendation to successor

Continue from the fixed-price full-graph completion object; obtain V before
promotion. Do not restore the invalid singleton/LKH interpretations.

### Correction history

- “LKH's `Minimum1TreeCost` numerically equals `max_v` classic v-rooted min
  1-tree” is not a characterization; [X-ME-003](../../counterexamples/X-ME-003-dense-lkh-not-best-root.md)
  replaces it. “Each score must use its own native dual” conflates valid
  prices and a measured score: any finite `π` is valid when the rooted
  minimum is recomputed in consistent units; see [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md).
- “Dense Prim scans **all** nodes of the Suc list” and the claim alpha is
  defined after “`FreeCandidateSets()` + a dense recompute” have the official
  source operations wrong: nonblue successor scan, and dense recompute
  **before** freeing (on ordinary default ascent completion). The
  [source note](../../notes/me-round3-sources.md) verifies these and the
  relevant [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md) scope.
- “`CANDIDATE_FILE` stores alpha = 100·log2(1+a) and drops a=INT_MIN edges”
  is not the official 3.0.6 write routine, which writes stored integers.
  See the [verified source note](../../notes/me-round3-sources.md) for this
  code distinction and [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md)
  for what ordinary evaluated α actually denotes.
- “1,006,900 pairs ... integer equality” is not independent path verification;
  “α ≥ Δ on 4/4 instances” is not a matched comparison or rerun of the
  earlier random sample. Use [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md)
  and the corrected historical [E-ME-001](../../empirical-findings/E-ME-001.md).
