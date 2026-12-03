# tool-mathtools — notes for the shared toolkit (`tsp/mathtools/`)

Route TOOL (permanent owner of the shared mathematics toolkit), session 2026-12-01/02.
Companion to `research/routes/TOOL/HANDOFF.md` (state) and
`tsp/mathtools/README.md` (API contract). This note records **defects found and
fixed** so the next holder does not re-introduce them.

---

## 0. The green command

```
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest          # full
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --quick  # ~10 s
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --only exact,altstruct
```

Exit code 0 iff every check passed. Sections for modules not yet shipped print
`skip` rather than silently passing.

---

## 1. Defects in `exact.py` inherited from the mathtools-drop1 build (all fixed)

The drop-1 handoff said `exact.py` was "written but untested". It was in fact
**broken for every instance with exact ties**, which is exactly the case the
multi-optimum machinery exists for. Four distinct bugs, all in reconstruction:

1. **Singleton mask overwritten (the "broken parent chain" bug).**
   The DP base case is `f[b+1][1<<b] = D[0][b+1]`, with a single-bit `mask`.
   The main loop also visited that `mask`, and computed `rest = mask ^ (1<<e) = 0`,
   found no predecessor, and (with the `bp > 0` guard) either left a stale
   parent or overwrote the base case. Fix: `if mask & (mask - 1) == 0: continue`
   — singleton states are base cases and must never be recomputed.
2. **Parent stored as a vertex instead of a predecessor state.**
   `par[k][mask] = bp` (the predecessor *vertex*) is ambiguous: the same vertex
   can appear in different states. Reconstruction must recover the predecessor's
   `mask`. In Python, `par[k][mask] = (rest << 8) | bp`; in C, an `int8_t` parent
   plus the mask walk. The walk now validates `(pv >> 8) == prev_mask` and raises
   instead of returning a wrong tour.
3. **`if bp > 0` guard.** Rejected a legitimate predecessor vertex 0; must be
   `>= 0`.
4. **`all_tours_count(n)` off by a factor of 2** (`range(2, n)` → `range(1, n)`).

The C backend previously reran the whole Python DP just to reconstruct a tour
for `n > 15`; it now returns the tour itself (`lib_hk_tour`), so the C path is
genuinely fast and C == Python bit-identical (value and canonical tour) at
n = 5, 8, 11, 13, 16.

*Lesson for the next toolkit holder:* a "reconstruct from DP parents" routine
is not tested by comparing **values**. Test that the reconstructed tour is a
permutation of the right cost **and** that it is one of the tours the
brute-force optimum list contains. Ties are what break it.

---

## 2. Counting convention for optimal tours (important: M-C builds statistics on it)

`exact.count_optimal_tours(D)` counts **edge-set classes**, not sequences:

* the DP counts directed optimal tours *starting at 0* and divides by 2;
* a Hamiltonian cycle through 0 is visited exactly twice from 0 (its two
  orientations), so `count / 2 = #distinct edge sets`;
* the `2n` rotation/reflection representations of one tour collapse to 1.

So for an all-ties `n`-city matrix the answer is `(n-1)!/2`
(`n=8` → 2520, verified against `all_tours_count`). `enumerate_optimal_tours`
returns one canonical representative per class and deduplicates by edge set
(needed: with zero-cost edges the tight-arrow walk can reach the same tour by
two different arrow paths).

`cap` semantics: the count is **censored** — `None` means "more than `cap`",
never a wrong number. `enumerate_optimal_tours(..., with_flag=True)` returns
`truncated=True` when it hit the cap; the returned tours are the
lexicographically smallest ones.

---

## 3. `altstruct.py` — the corrected symmetric-difference structure (D-MA-001)

Implementing EXT1-01's correction exposed how easy it is to write a
plausible-but-wrong decomposition. Recorded here because M-A is cross-checking
against this module:

* **Degrees.** `deg_D(v) = 4 − 2m(v) ∈ {0, 2, 4}`. A degree-4 vertex (m=0) is
  the case the original theory dropped. Verified on the 5-point artifact:
  vertex 2 has degree 4, and its trail `0-2-1-3-2-4-0` visits vertex 2 **twice**.
* **Decomposition is a transition system, not a greedy walk.** At a degree-4
  vertex the 4 incident `D`-edges (2 T-edges, 2 T′-edges) are paired such that
  each T-edge meets exactly one T′-edge; there are exactly 2 such pairings at
  each degree-4 vertex, so `2^{z(D)}` decompositions. Walking greedily
  ("take the smallest unused opposite-colour edge") produces trails that are
  closed and edge-disjoint but do **not** split at the right places.
* **Closure test.** A trail closes when the *transition pairing* points back at
  the edge the walk started from — not merely when the walk arrives at the
  start vertex (a degree-4 origin needs a second visit).
* **A 3-edge closed alternating walk is not a trail.** `T′–T–T′` returns to its
  origin but splits 2:1 in colours. A valid trail has `|C∩T| = |C∩T′|`, hence
  even length. *(This was my own most persistent bug: I had `verify` requiring
  `len % 2 == 0` while the generator produced odd trails; both were "fixed" in
  turn. The invariant that matters is the colour balance, and even length is
  its consequence.)*
* **The trail count is not determined by D.** Earlier drafts asserted
  `len(trails) == z(D)` (and separately `== max(1, z(D))`). Both are false:
  D-MA-001 (C) says the number of *decompositions* is `2^{z(D)}`; the number of
  trails *within* one decomposition varies with the transition system. `verify`
  now checks only the real invariants: closed alternating trails, exact edge
  partition, colour balance per trail, and `Σ|C∩T| = |T \ T'|`.
  `count_decompositions(D)` gives `2^{z(D)}` separately.
* **`z(D) = 0` does not imply a single trail in general**, but `D` is then one
  simple cycle (checked by `is_simple_cycle`).

Evidence: 3 200 random tour pairs (n = 4..19) × both transition systems
(6 400 decompositions) all verify; `exchange(T, D) == T'` on all of them.

---

## 4. LP normalisation (lpmatrix) — read before comparing tables

Two published formulations differ only by normalisation and the difference has
already caused table-to-table confusion:

* the Lead's validated `research/audits/artifacts-v2/ext1-lp-thresholds.py`
  uses the **slack** form `Σ_e c_e ≤ 1`;
* route-ma's `exactlp.py` uses the **equality** form `Σ_e c_e = 1`.

`lpmatrix.exists_matrix_making_tour_local` implements the **equality** form
`Σ_e c_e = 1` and documents the rescaling: if a matrix with `Σ c = s ≤ 1`
witnesses a gap `δ`, then `c/s` has `Σ c' = 1` and gap `δ/s ≥ δ`, so the
supremum over the equality form is never smaller. Conversely any equality-form
witness is slack-form feasible. **Hence `δ*` from the two forms agree** (the
slack form is a relaxation, but the optimum is attained at `Σ c = 1` whenever a
witness exists, because scaling preserves all constraints and the objective is
homogeneous of degree 1). Tables must state which form was used *and* that the
values are unit-sum-normalised (they are not comparable to raw TSPLIB costs).

---

## 5. LP bugs that make a threshold table quietly wrong (found 2026-12-01)

Both were found only by brute-force verifying a witness, and both produce a
*confident, wrong* answer rather than an error:

1. **Missing far-tour row.** With `c(T) − c(T*) ≥ δ` absent from `A_ub`, δ is
   free and the LP optimises it up to whatever bound is present — it returned
   exactly the cap (`δ = n`) and would have been read as "counterexample with a
   huge gap". Any LP whose objective appears in exactly one constraint must be
   checked by asking *what bounds it from above*.
2. **Incomplete triangle rows.** Generating metric constraints for only one
   "long side" per triple (`a<b<c` with `c` long) certifies non-metric solutions
   as metric. Symptom: `verify_witness(...)["metric_ok"] == False`. Every triple
   needs all three rows.
3. Sign trap: the δ bound row must be `δ ≤ n`, i.e. `+1·δ ≤ n`; `−1·δ ≤ −n`
   states `δ ≥ n` and makes the model infeasible.

**Rule for every LP table in this programme:** each published δ* must be
re-derived by `lpmatrix.verify_witness` (brute force over all tours) on the
witness matrix, and the result `local=True, optimal=False, metric_ok=True`
recorded next to it.

## 6. `dual.certified_exclusion` — a rule that looks right and is not

`rc(e) > UB − LB ⇒ e excluded` was implemented, then **refuted** by
`certified_exclusion_check` (an optimal tour used an "excluded" edge). The
justification usually given silently assumes the reduced costs of the *rest* of
the tour are non-negative, which is only true with a restricted bound on tours
through `e`. The shipped function therefore brute-forces the answer for
`n ≤ 9` and returns reduced-cost *candidates* (flagged, `is_certified(n)=False`)
above that. Do not upgrade those candidates to proofs.

---

## 7. 2026-12-02 Asia/Shanghai — Round 3 bounded offline refdiff recovery

**Scope.** Started from `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`; after
interruption the tour-file validation tracer test and fixture were carried by
`0ca96e3`. Resumed with current HEAD `2026e75884a856a9525972d468dbd43615c647b5`
for compatibility only. No prior handoff result or auditor arithmetic was used
as fixture truth. No shared or R4 file edits. No commit or push by the lab.
Before minting IDs, the `research/**/*-TOOL-*` inventory was empty; [L-TOOL-001](../lemmas/L-TOOL-001-scoped-minmax.md)
and [X-TOOL-001](../counterexamples/X-TOOL-001-support-is-not-global.md) are recorded
for V in the charter directories under route-scoped IDs (not the registry).

**Working object.** Canonical undirected tours, `d(A,B)=|A\B|`; arcs require
`2≤d≤K`. The endpoints are fixed, the cost profile includes them, and its
excess is over the higher endpoint. The nested state sets are all tours,
Hamiltonian tours in the two-parent union (common edges may drop), and feasible
XOR masks from one chosen partition (common edges fixed; toggles may reverse).
The finite state generator plus min-label relaxation gives an exact height
or disconnection only once its scope passes the candidate gate. See the proof
in [L-TOOL-001](../lemmas/L-TOOL-001-scoped-minmax.md), with no claimed
literature novelty and no V promotion. Trail gain is old minus new; profile
step delta and M-A's L-MA-001 use new minus old. M-D's audited 2-opt comparison
is fixed-endpoint, not a kick count, and this tool uses unnormalised integer
costs. No LP or dual surrogate enters the certificate.

**Checked, with bounded evidence.**

* Synthetic `n=5`, metric costs generated at seed 28 (search only seeds 0–28,
  all 12 undirected tours per checked seed). From cost 70 to unique optimum 69,
  `K=2`: `global` 12 states and 70→71→69; `support` 4 states (56 edge-set
  candidates) and 70→72→69; `decomposition` two states, exact disconnection.
  The full path uses `23` outside the union. `K=3` admits the direct arc.
  Threshold-connectivity oracle and literal table are independent of the
  search and support enumeration. See [test](../../tsp/mathtools/tests/test_refdiff.py),
  [fixture report](../routes/TOOL/artifacts/round3-refdiff-metric5.json), and
  [X-TOOL-001](../counterexamples/X-TOOL-001-support-is-not-global.md).
* `n=6` pair `012345→013542`: four systems, two edge-set partitions; mask 3
  leaves one disconnected singleton cover (`012` and `345`) and one feasible
  singleton, hence three feasible subset states and a cost-neutral length-2
  sequence in the constant-10 metric. Mask 0 gives one indivisible length-8
  trail and is disconnected for `K=2`. This is not minimisation over masks.
* Existing `n=9` composite: +2 and +3 are reductions in arithmetic cover
  cost, not two completed-tour moves; both singleton covers are disconnected.
  Joint +5 is a simultaneous `K=4` arc, not a legal singleton ordering.
* One dev [eil101](../../data/raw/tsplib/instances/eil101.tsp) smoke fixture,
  one [official LKH build](../../vendor/lkh3-official/LKH), seed 1, one trial,
  `TIME_LIMIT=1`, five-second outer stop. No optimum / reference input in
  its parameter file. The offline [reference tour](../../data/raw/tsplib/tours/eil101.tour)
  was opened after the subprocess exited; both lengths recompute to 629,
  `d=3`. The `K=2` support graph has 3 tours from 35 candidates: exact
  629→634→629. Two fixed-partition states are disconnected. Global is capped
  (`n>8`); only `629≤B_all≤634`, not a measured global barrier. No timing or
  quality comparison; no retained per-trial logs or generated tours. Scoped
  [smoke JSON](../routes/TOOL/artifacts/round3-refdiff-eil101.json) records the
  binary hash and parameters; replay requires that build.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
taskset -c 15 .venv/bin/python -m unittest discover -s tsp/mathtools/tests -v
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest
taskset -c 15 .venv/bin/python -m tsp.mathtools.refdiff tsp/mathtools/tests/data/refdiff-metric5.tsp \
  --solver-tour tsp/mathtools/tests/data/refdiff-metric5-solver.tour \
  --ref-tour tsp/mathtools/tests/data/refdiff-metric5-ref.tour --paths all
taskset -c 15 .venv/bin/python research/routes/TOOL/replay_eil101_refdiff.py
```

**Gaps and next falsifier.** The global search is limited to `n≤8`, each scope
4096 candidates (even before rejecting invalid covers), transition enumeration
64 default / 256 max, compound scans 4096 plus cardinality limit (4 default).
No guarantee of shortest optimal-height path, minimum over all decompositions,
Euclidean scope separation, or agreement with LKH transient states. No ranked
reduced cost is a proof of absence. Ask V to independently reconstruct the
synthetic threshold crossings and attempt all ordered pairs of one tied `n=6`
matrix; first check any reported reverse-endpoint height discrepancy, false
cap verdict, or violation of graph nesting. Ask MA to use the edge-set partition
convention, MD to compare fixed-endpoint heights under the same move graph, and
ME not to infer certified exclusions from restricted reachability.

## Correction history (2026-12-02; TOOL baseline instrument, no pre-existing TOOL ID)

> `toy5: #decompositions == 2^z(D) == 2 (z=1)`
>
> `toy5: T is 2-opt-local (all 10 neighbours at 2-opt distance 2 cost >= 60)`
>
> `composite: each single trail raises the cost (+2, +3)`

The earlier selftest passed those statements by counting oriented permutations,
conflating a walk with its edge-set partition, or confusing an infeasible cost
sum with a move. Independently the audited bowtie has one edge-set partition
(minimum trail length four) and five undirected neighbours with costs
`60,60,60,60,80`. The two bowtie walks are not reversals. In the n=9 case +2
and +3 are improvements in arithmetic cost but neither singleton is a tour.
The [baseline altstruct docs](../../tsp/mathtools/altstruct.py) also said
“Every decomposition has exactly ... `t = #4-degree vertices`” and allowed
same-colour runs in the verifier. A non-simple closed alternating trail is
still even, and a balanced closed walk need not alternate. `z=0` gives
possibly multiple vertex-disjoint alternating cycles, not necessarily one.
The legacy `count_decompositions(SD)` and `count_trails(SD)` call names retain
their numerical behaviour, but mean the system count and `z`, respectively;
new calls use `count_transition_systems` and an actual enumeration.

Replacement: [L-TOOL-001](../lemmas/L-TOOL-001-scoped-minmax.md), checked
with [X-TOOL-001](../counterexamples/X-TOOL-001-support-is-not-global.md). No edits to
baseline KB IDs; see [AUD-V-001 §A](../audits/AUD-V-001-round-2-baseline.md#a-k5-complement-k6-certificates-targets-padding)
for the audited reconciliation of contradictory EXT/MA statements.

## 2026-12-03 — new module `coarsen` (Round 5, ACC)

`tsp/mathtools/coarsen.py`, no behaviour change to existing modules. Adds:
exact tour enumeration helpers and cost/`R(F)` (`compression_error`), exact
Moebius interaction coefficients (`mobius_coeffs`, `interaction_identity_ok`),
path-block interface matrices (`interface_matrix`), the min-plus merge with a
fixed block order (`merge_fixed_order`) with an independent contiguous-visit
validator (`contiguous_path_min`), the exact two-port coarse solver
(`solve_ports`, `coarse_optimum_bruteforce`), and — the important one —
`locked_min_ports(C, F)`: an **exact** locked optimum by contracting the maximal
forced paths into two-port objects and running a subset DP. This extends the
programme's exact-GROUND-TRUTH horizon from `n <= 10` (enumeration, `n!`/2 tours)
to `n <= 16` objects, and makes large lock sets cheap (each locked edge removes
an object). Validated 60/60 against full enumeration at `n = 5..8` with random
lock sets (`_kb_selftest`), and the ports DP against brute force over block
orders x directions on 40 random instances. Timings on the shared host:
`n=14` 0.4 s, `n=16` 2.2 s / 140 MB, `n=16` with 6 locks 0.01 s.

Selftest: `.venv/bin/python -m tsp.mathtools.coarsen`.

### Correction history — `locked_min_ports` (same day, before any route published a number)

Route A3's lab found, in its first adversarial test, that the initial
`locked_min_ports` mishandled two infeasible/degenerate shapes:
1. a forced **sub-cycle** (a cycle on fewer than `n` vertices) was parsed as an
   open path, so the DP returned a too-small "locked optimum" instead of
   infeasible; 2. a forced set that is a **full Hamiltonian path** left `k = 1`
   object and returned `None` although the completion is the single edge joining
   the two ends. Both are now handled (`forced_structure` distinguishes paths
   from cycles; `k = 1` closes the path; a forced Hamiltonian cycle returns its
   own cost). Re-validated: 800/800 agreement with full enumeration at
   `n = 4..8` over mixed random lock sets, including 88 forced-cycle cases and
   15 infeasible cases. The original validation only used subsets of a single
   tour with `k <= 3` random edges, which can never contain a cycle — the
   lesson, per AGENTS.md §3, is that a selftest drawn from the same belief as the
   code is not a test.

### Integrity alarm H (opened 2026-12-03, reproduced by the Lead) — `local.three_opt`

`tsp.mathtools.local.three_opt_moves` + `local.three_opt` do **not** enumerate the
complete 3-opt neighbourhood: they emit only the "cut three edges and
re-concatenate the three blocks" family. Missing counts against the exhaustive
distance-3 set: 2/20 (n=6), 7/49 (n=7), 16/96 (n=8), 30/165 (n=9). Independently
reproduced by the Lead with a separate code path (same counts). The descriptor
count also over-counts (392 descriptors → 101 distinct tours at n=8) and
`kind=1` returns the identity tour.

Consequence for every earlier record: a "best 3-opt improvement" computed with
this instrument is a **lower bound**, not an equality. Measured miss rate on the
*best improvement*: ~8–12 % of random L1 instances at n=6..9. Do not cite
"3-opt finds no improvement" as a fact about the 3-opt neighbourhood.
Record: `research/counterexamples/X5-A5-002-three-opt-generator-omits-tours.md`.
No fix has been attempted (the tool is owned by route TOOL); a correct generator
must be written and cross-checked against `enumerate.iter_tours` before any
round-6 use.

### Integrity alarm I (opened 2026-12-03 by A7; partially reproduced by the Lead) — identity-returning descriptors

`local.or_opt` is a *descriptor evaluator*, not a strict-neighbour generator: some
descriptors return the input tour unchanged. The Lead's matrix-free count finds
**2 identity-returning descriptors at every n = 6..9** (76/120/174/238 descriptors
respectively, so 1–3 %). A7 additionally reports that on its `symmetric n=9
seed 0` instance **21 of the 22 gain-0 Or-opt descriptors are self-loops** — that
instance-specific fraction is **not yet independently reproduced** and must be
re-derived before being quoted. The same class of hazard is already documented
for `three_opt` (`kind = 1` returns the identity).

Consequence for callers: a descent loop that assumes "gain 0 ⇒ the tour changed"
is wrong, and a "zero-gain move census" that does not filter `result == T` silently
counts self-loops. Both defects are cheap to avoid (`if r is None or list(r)==T:
continue`); neither is fixed in `local.py` because the correct fix is a
contract-level decision for route TOOL.
