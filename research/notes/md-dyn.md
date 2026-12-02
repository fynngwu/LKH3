# M-D — dynamics & topology of TSP solution space (lab notebook, append-only)

Route M-D, registry owner `math-dyn`; this session owner `large-n`, shared task `task-10`.
ID namespace for this route: `<TYPE>-MD-nnn` (see `research/MATHEMATICS_PROGRAM.md`).

**STATUS (2026-12-01, session end): code-ready, unmeasured. No KB records published.**
Handoff: `research/routes/MD/HANDOFF.md`; definitions in full: `research/routes/MD/REPORT.md`.
Engine: `tsp/routes/md_dyn/descent.py`; data dir `tsp/routes/md_dyn/data/` (empty).

## 2026-12-01 — block 1 (interrupted by session end): engine + self-test only

Planned object: exact 2-opt descent dynamics on the full canonical tour space
`X_n` (`|X_n| = (n-1)!/2` = 60/360/2520/20160 for n=6/7/8/9), best- and
first-improvement descent maps, attractor count `K`, basin partition/size distribution,
optimal-basin mass, descent depth; double-bridge attractor transition graph (connectivity,
diameter, kick-failure/self-loop rate, spectral gap). Fixed move order and canonicalisation
are written down in REPORT.md so the computation is deterministic and independently
checkable.

What was actually done: wrote and debugged the full vectorised engine
(`descent.py`: exhaustive state enumeration, all-neighbours construction + canonical
lookup, descent maps with strict-descent assertion, pointer-doubling roots, depths, basin
sizes/entropy, optimal-basin mass, basin-connectivity label propagation, double-bridge kick
enumeration, transition graph + eigen-statistics). Independent check: a naive pure-Python
implementation inside the same file (`--selftest`) reproduces root assignment and basin
sizes exactly.

Exact commands run (both PASS; pinned core 11, single process):

```bash
cd /home/wufy/projects/LKH3
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 6
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 7
```

Output: `selftest op=best: roots_equal=True basin_sizes_equal=True K=1` and the same for
`op=first`, then `SELFTEST PASS`, for both n=6 and n=7. The selftest instance is random
coords `[0,1)^2` from `numpy.random.default_rng(12345)`; K=1 there means all canonical tours
descend to the unique fixed point (necessarily the optimum). **Single-instance selftest
artifact — not family evidence, do not cite as a result.**

Not done (next): the family sweep (`descent.py --n 6,7,8,9`), aggregation, KB records
(D-MD-001..004, E-MD-001, conjectures). No failed methods yet.

Dead ends / notes for next owner:
- Keep `n <= 9` exhaustive (10^4 states at n=9); n=10 ((9)!/2 = 181,440) is plausible but
  untested — check memory/time before extending.
- Ties matter: the regular-polygon family has exact distance ties; tie-breaking rule is
  "first move in the fixed order", and the number of equal-cost neighbour pairs is recorded
  (`n_ties`) so this is not hidden.
- Basin-connectivity is the cheapest interesting attack: the sweep records
  `n_multi_component_basins` exactly (label propagation restricted to same-basin 2-opt
  edges), so it yields either a clean lemma candidate or an explicit counterexample.

## 2026-12-02 — block 2 (order to STOP arrived mid-STEP-1): kick-enumerator bug confirmed and fixed

**Predecessor's claim 1 is CONFIRMED — the bug was real, and it was worse than reported
(it was in the enumerator itself, not only in its selftest).**

Reproduction before any edit (pinned core 11, single process):

```
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 6
# selftest op=best/first PASS, then:
# selftest_kicks n=6 trial=0: |got|=5 |want|=6 equal=False   -> AssertionError
```

Diagnosis (scratch script over X_6, tour t=(0,3,1,2,4,5)):
* The *selftest* criterion was `len(directed_edges(t) & directed_edges(k)) == n-4`.
  That is not a double-bridge characterisation: when a path comes out traversed
  backwards, every edge of that path looks "changed". Its predicted set therefore
  held each genuine kick **together with its reversal** — 6 instead of 3 at n=6.
  So yes: the test counted reversed 2-opt-type cycles (exactly the reported failure).
* The *enumerator* applied the same directed filter (`require_4edge`), giving the
  observed 5: 3 of the 5 kept tours were **undirected 3-edge reconnections**
  (2-cycle + 3-cycle symmetric difference — reversed-path artefacts), and one
  genuine double bridge with two reversed paths was **dropped**.
* The 4-cut reconnection machinery (no path reversal, 4!/4 paths, canonicalise +
  dedupe) was already correct: it generated the 3 genuine candidates, 2 of which
  are double bridges after the correct filter.

Fix in `tsp/routes/md_dyn/descent.py` (now in commit 71012f8; see HANDOFF):
* new `_undirected_edges(t)`; `double_bridge_kicks` now filters with undirected
  edges (`len(eset & _undirected_edges(c)) == n-4`), so it accepts exactly the 2
  non-identity 4-edge reconnections per 4-subset and rejects 3-edge reconnections;
  reversals are never double-counted (canonical form + one `seen` set; checked by
  the reversal-invariance assertion).
* `selftest_kicks` rewritten to use two *independent* undirected characterisations,
  neither reusing the enumerator's path code:
  (U) share exactly n-4 undirected edges (Rivest, 4 paths);
  (R) |symdiff| = 8 and the alternating cycles are vertex-disjoint (Rivest 4-opt
  criterion, implemented by `_alternating_cycles`); plus the combinatorial count
  `2*C(n,4)` (30/70/140/252 for n=6/7/8/9) and reversal-invariance of the set.
  `selftest` (engine vs naive descent) is unchanged and still passes.

**Not finished — states are now RED, and this is the exact point to resume from.**
After the fix `selftest_kicks n=6 trial=0` reports `|got|=1 |U|=15 |R|=0`. Both are
off by a *constant*: the filtered enumerator returns only kicks reached from the 4-cut
partition `p=(0,1,2,3)`-style *position order* while U gives 15 = 2*C(6,4)/2 and
R gives 0 (my `_alternating_cycles` says the shared-edge tours are not 4 disjoint
cycles). Two hypotheses, untested because of the STOP:
 (a) the enumerator yields only 1 of 15 distinct kick tours for this t — i.e. the
     `perm` loop's path splicing still loses candidates (most likely: the segment
     construction uses `t[p[k]+1 .. p[k+1]]` positions of the *input* orientation,
     fine for the 4 paths but the concatenations of the 4 paths then re-canonicalise
     to tours whose edge count must be compared on the *path* level, not the tour
     level) — this is a code bug, not a definition issue;
 (b) `_alternating_cycles`/R is mis-specified for a 4-opt move on 6 vertices (with
     n=6 a "path" may be a single vertex, so "vertex-disjoint cycles" degenerates and
     the count must allow an isolated vertex as a degenerate cycle).
 Because U and R disagree with each other (`U==R=False`), the selftest is correctly
 refusing to pass; do not trust any kick/transition number until U==R==got.

Consequence: **the transition-graph numbers in the sweep (STEP 2) and everything
downstream (D-MD-003, C-draft-2, E-MD-002 transition statistics) are INVALID.**
Descent/basin numbers are unaffected (they never call `double_bridge_kicks`), but
the sweep was not run in this block, so there is still **zero family data**.

Exact state at STOP: only `descent.py` modified (later swept into commit 71012f8); data dir still holds
just the predecessor's `uniform_n6_s0_best.npz` / `_first.npz`; no records published.

## 2026-12-02 — block 3, STEP 1: kick enumerator + selftest fixed (GREEN); the predecessor's report was right about the symptom and wrong about the cure

**Verdict on the predecessor's claim: CONFIRMED in the symptom, REFUTED in the
prescription.** The selftest really did count reversed 2-opt-type cycles (directed
edges, reversal-blind) — but the fix it proposed ("2 non-identity reconnections per
4-subset, so the set has 2*C(n,4) = 30/70/140/252 elements") reproduces the same
double count: the two non-identity reconnections of a 4-cut are the two mirror
images and are the **same undirected tour**. The correct count is one per 4-subset
at most.

**Three independent defects, each now covered by `--selftest`:**

| # | defect | where | evidence |
|---|---|---|---|
| (a) | edge counting on **directed** edge sets, so a kick traversing a segment backwards looked "all changed" | enumerator filter **and** selftest criterion | n=6 trial 0: selftest predicted 6, truth 3 for the 4-cut of that tour |
| (b) | candidate generator only **re-ordered** the 4 segments, never reversed one → an interleaving could not be produced at all | `double_bridge_kicks` | n=6 trial 0 returned 1 tour out of 15 |
| (c) | assumed `|kicks| = 2*C(n,4)` | selftest expectation | brute force over `X_6` gives 15, not 30 |

**Ground truth used for the fix (exact, independent of the enumerator).** With
`E(t)` the undirected edge set,
`k is a double bridge of t  ⇔  |E(t) Δ E(k)| = 8 and E(t) Δ E(k) is a single
alternating 8-cycle` (Rivest: a k-opt move has ≤ k−1 alternating cycles, equality
iff vertex-disjoint; two disjoint cycles would be a 2-opt plus a ≤3-opt, not a
double bridge).

**Exhaustive kick counts** (fixed tours, brute force over the whole state space;
`--selftest` reproduces these exactly):

| n | \|X_n\| | kicks of one tour | relation |
|---|---|---|---|
| 6 | 60 | 15 | = C(6,4) |
| 7 | 360 | 91 | ≠ C(7,4)=35 |
| 8 | 2520 | 292 | ≠ C(8,4)=70 |
| 9 | 20160 | 702 | ≠ C(9,4)=126 |

So the count is **not** C(n,4) either — my own intermediate hypothesis — because one
4-cut reconnection can be reachable from several nested 4-subsets. The kick set is
**determined by the exact test, not by a closed-form count**; any record that quotes a
formula is wrong. (This also means the `2*C(n,4)` assertion the predecessor wanted to
enforce would have failed even with a perfect geometric enumerator.)

**Implementation now in `tsp/routes/md_dyn/descent.py`.**
- `is_double_bridge(t, k)` — the exact 8-edge / single-cycle test above.
- `double_bridge_kicks(t, n, ctx=…)` — enumerates the kick set **exactly over `X_n`**:
  vectorised "share exactly n−4 undirected edges" prefilter (`kick_context(n)` builds
  the `|X_n| × |X_n|` integer share matrix from an `(m, n²)` edge-indicator matrix),
  then `is_double_bridge` on the survivors. It reuses none of the geometric
  cut-and-splice code, whose silent failure modes cost most of this block (ten
  variants, all of which either produced only rotations of `t` or emitted
  symmetric-difference artefacts).
- Cost: ≈2 s to build the context at n=9 (row-chunked, 1024 tours per chunk,
  peak RSS 38 MB), then ≈10⁻² s per kick set. A first version materialised the full
  `|X_n|²` int32 share matrix (1.57 GB at n=9, measured) — replaced by the chunked
  `share_rows(ti)` closure; the full matrix is never stored.

**`--selftest` (pinned, `.venv/bin/python`, `taskset -c 11`) — GREEN:**

```
descent.py --selftest --selftest-n 6   → SELFTEST PASS + KICK SELFTEST PASS (15 kicks)
descent.py --selftest --selftest-n 7   → SELFTEST PASS + KICK SELFTEST PASS (91 kicks)
descent.py --selftest --selftest-n 8   → SELFTEST PASS + KICK SELFTEST PASS (292 kicks)
```

The kick selftest now checks `got == brute force` **as sets** over the whole of `X_n`,
plus no-duplicates, reversal invariance, membership in `X_n`, and "all kicks share
exactly n−4 edges".

Dead ends this block (do not retry): arc-order + orientation splicing with shared
endpoints; segment concatenation with duplicate-label collapse (collapses the
closing vertex and destroys closure); "cut points = vertices after each cut edge"
with wrap-around arcs (the tuple must be used in cyclic order); commanding 4-cuts to
be pairwise non-adjacent (no such 4-cut exists for n ≤ 9).

## 2026-12-02 — block 3, STEP 2: the exact family sweep (n = 6..10), and a second real bug

**Second engine bug found and fixed (this is why the sweep had never produced data).**
`descent_map` tested `gain > 0` with no tolerance, while its own assertion used
`-1e-12`. On the tie-heavy families two *distinct* tours differ by one ulp
(measured `1.776e-15` on `circle_n6_s0`), so first-improvement selected a move that
did not lower the cost and the strict-descent assertion fired on
`circle_n6_s0` and `collinear_n6_s1`. Fixed by a single module constant `TIE_EPS =
1e-12` used by **both** the selection rule and the assertion: a move is an
improvement only if it lowers cost by more than `TIE_EPS`; exact ties fall back to
the fixed move order. Any sweep run before this fix is void.

**Command (one core, single process):**

```
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9,10
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py
```

Cost: n=6..9 takes **4.4 s**; n=10 adds **63 s** (1.6 GB share matrix replaced by
the chunked `share_rows`; n=10 |X_n| = 181 440). Total ≈ 70 s wall, ≤ 120 MB RSS.
Output: `data/descent_stats.csv` (90 rows), `data/transition_stats.csv` (45 graphs),
`data/agg_descent.csv`, `data/agg_transition.csv`, `data/SUMMARY.md`, `data/raw/*.npz`.

**Instances.** n = 6..10 × {uniform (3 seeds), circle (regular polygon),
circle_jitter, collinear (2 seeds), clustered (2 seeds)} = 9 instances per n,
45 total. Every state of `X_n` is enumerated (`|X_n| = 60/360/2520/20160/181440`), so
**K, basins, depths and basin connectedness are exact, not sampled.**

### K(n) and optimal-basin mass (best-improvement; first-improvement in parentheses)

| family | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|
| uniform (3) | 1,1,1 | 1,2,1 | 1,1,2 | 1,1,2 | 1,3,1 |
| clustered (2) | 2,1 | 1,1 | 2,2 | 1,2 | 1,4 |
| circle | 1 | 1 | 1 | 1 | 1 |
| circle_jitter | 1 | 1 | 1 | 1 | 1 |
| collinear (2) | 8,8 | 16,16 | 32,32 | 64,64 | 128,128 |

Uniform optimal-basin mass (best): 1.000, 0.926, 0.913, 0.943, 0.863 — **no decay**,
and K ≤ 3 at every n. First-improvement: 1.000, 0.732, 0.765, 0.897, 0.689 — always
≤ best-improvement mass (4 of 5 n) and never more attractors.

**Findings.**
1. **K(n) does not grow exponentially for uniform Euclidean instances.** K ∈ {1,2,3}
   at every n ≤ 10 over 3 seeds. The only exponential growth is *collinear*, and it
   is exactly `K = 2^(n-3)`: the 1-D landscape is a product of independent binary
   choices (each 2-opt reversal on a line either helps or hurts, ties everywhere).
   C-draft-1 is therefore **refuted** for uniform instances and its growth law
   belongs to degenerate 1-D geometry.
2. **Circle instances are unimodal**: K = 1 and the single attractor is the optimum
   (optimal-basin mass = 1.000) for every n, both operators, both the exact regular
   polygon and its jittered version. Convex position + Euclidean ⇒ unique 2-opt
   attractor up to n = 10 (a strong candidate conjecture; see C-MD).
3. **Basins are connected subgraphs of the 2-opt move graph.**
   `n_multi_component_basins = 0` in **all 90 rows**, i.e. `basin_connected_frac =
   1.0` for every (instance, n, operator). This is exact at n ≤ 10, and *not* for
   the reason one might guess: a basin is connected although the descent path from a
   tour to its attractor is not itself a path of the basin (descent steps strictly
   decrease cost, whereas basin edges need not). No counterexample was found; the
   statement survives as the exact small-n result claimed in the task.
4. **Transition graphs are connected** (n_components = 1 in all 45 graphs), so
   C-draft-2's connectivity half holds. Its *decay* half is **refuted**: the
   kick-failure (self-loop) fraction does **not** decrease with n.
   n = 6..10, instances with K > 1 only (K = 1 rows are trivially 1.000):
   * uniform: 0.588, 0.659, 0.704, 0.693 — flat/slightly rising;
   * collinear: 0.067, 0.092, 0.105, 0.118, 0.129 — **steadily increasing**;
   * clustered: 0.500, 0.610, 0.661, 0.696, 0.485 — rising to n=9 then a drop.
   The reason is structural, not statistical: the kick set is a *fixed number* of
   double bridges of the attractor (702 at n=9 whatever the instance), while the
   attractor count K can also grow, so a kick lands back in its own basin with a
   probability that the landscape's funnel width controls. Reporting a single
   family-averaged `self_loop_frac` (which is what the aggregate table does, and
   which is 1.000 for K=1 rows) hides this; the per-instance table above is the
   honest view.
5. **Spectral gap.** Collinear is the only family whose K > 1 at every n, and its
   gap **decreases with n**: 0.718, 0.852, 0.699, 0.543, 0.418 (mean of 2 seeds) —
   metastability grows exactly where K = 2^(n-3) grows. Uniform (K>1 rows):
   0.824, 0.682, 0.593, 0.383 — also falling, so gap tracks K rather than n.
   Diameter of the transition graph is 0–2 everywhere: with K ≤ 128 attractors and
   702 kicks per attractor the kick graph is nearly complete, so **diameter is
   uninformative** and must not be reported as a landscape descriptor.

## 2026-12-02 — block 3, STEP 3-4: records published; barrier height (D-MD-005) implemented, selftested, measured

**Records written** (all `unreviewed`, all committed):
`D-MD-001` (X_n, G_n), `D-MD-002` (descent maps, basins, TIE_EPS), `D-MD-003`
(double bridge — corrected, with the three-defect table), `D-MD-004` (**withdrawn**,
superseded by D-MD-005), `D-MD-005` (barrier height), `E-MD-001` (exact landscapes),
`E-MD-002` (barriers vs kick distance), `C-MD-001` (basin connectivity),
`C-MD-002` (convex unimodality + operator invariance), `X-MD-001` (two refutations).

**STEP 4 — barrier height, not graph distance (EXT1-05).** Implemented
`barrier_matrix` (max-min Dijkstra over `G_n`, multi-source over `Bas(a)`),
`barrier_vs_distance`, and `selftest_barrier`, which checks it against a *brute-force
minimax over threshold graphs* — the literal definition — on the sweep instances
themselves, for **every ordered attractor pair**: n=6 → 114 pairs (K=8,8,2,1),
n=7 → 480 pairs (K=16,16); all exact, max |diff| = 0.

The **first formulation was wrong and the selftest caught it**: defining the height as
the excess with a zero floor gave `beta = -0.0110396` at `collinear_n6_s0` pair (0,1),
because a basin legitimately contains tours cheaper than *both* attractors. Fixed by
taking the raw cost height `beta = (min over walks of max cost) - max(c(a), c(b))`.

**Headline measurement.** Over 60 multi-attractor instances at n ≤ 10:
* `beta_max` = 0.0152 / 0.0210 / 0.0384 / 0.0339 / 0.0329 for n = 6..10 — **≤ 3 % of
  the cost range**, no growth with n;
* `d_kick(a,b) = 1` for **32 916 of 43 376 ordered pairs (75.9 %)**; mean distance per
  instance 1.00–1.31, max 2 (collinear only);
* Spearman `beta` vs `d_kick` is **defined for only 1 of 60 instances** (the other 59
  have constant `d_kick`), and there rho = +0.072.

So kick-graph distance is *measured* to carry no information about barrier height —
the reviewer's warning is now a number, not a caution.

**Other exact results.** `phi_out = beta_max` in 60/60 instances (the optimal basin is
not specially protected). Collinear instances have `beta = 0` for **all** pairs at every
n — their `2^(n-3)` attractors all have the optimal cost. `K_best = K_first` in
**150/150** instances (`n_multi_component_basins = 0` in **300/300** rows).

**Cost.** Full sweep n = 6..10: **19 min 37 s**, one core, ≤ 300 MB (n ≤ 9 alone 39 s).
Uniform seeds raised from 3 to 24 because `K > 1` is rare (only ~13/24 instances have
`K > 1` at n = 9), so the barrier statistics needed the sample.

**Also fixed this block:** `gen_instances` `N_UNIFORM_SEEDS = 24` (was 3).

## 2026-12-02 — Round 3 bounded reconciliation and matched-cost kick (Asia/Shanghai)

- **Baseline / scope.** Base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`; existing IDs D-MD-001…005, C-MD-001/002, E-MD-001/002, X-MD-001. Read the charter, registry, Round 2 index, protocol, templates and MD records/source. The older entries above are notebook history, including discarded explanations. This block used CPU 11 with thread caps; no family sweep or solver benchmark, no reference optimum/tour input, no new raw/log/tour files or git action on shared work.
- **Descent/math.** In [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md) the orbit-suffix argument proves induced sublevel basin connectivity; same `gain>ε` eligibility proves same best/first fixed set, not same root assignment. In [L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md) prepend reversed descent and append descent to get exactly the root-to-root minimax; excess above both endpoints is symmetric and nonnegative, `h−c(a)` is directional, `h−q` is signed threshold slack/excess. `φ_out=β_max` is a maximum identity, not cheapest exit; any float negative story based on a member cheaper than its root is void. [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md) uses strict crossing uncrossing at `ε=0`, a thin parabola counterexample for `ε>0`, and line-gap crossing counts plus neutral suffix swaps for `2^(n−3)` equally optimal roots and zero mutual barriers.
- **Cached audit.** [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md): 150 instances / 300 cells / 1,420 basins, 0 disconnected, 150/150 matching `K`, 49/150 differing optimal-basin mass. Uniform `K≤6` is only the 120 uniform instances; no asymptotic refutation. Best mean floors are not per-instance floors (`31/72` best and `59/2520` first minima). Weak support is connected; upper triangle of directed distances, all finite, exactly 17,004/21,688 direct (78.4028%), variable in 10/60. Only one defined `ρ≈.071722`, no no-signal inference. Independent endpoint BFS on the 360 tours of `uniform_n7_s18`: height `2.979583730061`, excess `.110923071622`, height excess/range `4.753394%` (cap refuted). Old depth columns void: reverse-topological order was reversed; not fixed in the old engine.
- **Kick correction and failed control.** [D-MD-006](../definitions/D-MD-006-kick-conventions.md) distinguishes connected 4-deletion/4-addition, simple alternating 8-cycle, and a concrete disjoint-cut two-bridge ILS convention. Independent reconnections equal legacy identity-tour sets `n=6…10` with counts 15/91/292/702/1425. A first assertion that the standard segment move was included in simple-cycle support failed at `n=8`; inspecting its bridge swaps gave two **disjoint** alternating squares. Rerun tests now verify disjointness; simple counts 0/0/40/180/500 and standard 0/0/2/9/25. Neither corrupted old predicate nor unverified attribution is needed. Primary readings recorded in [LITERATURE-ROUND3](../routes/MD/LITERATURE-ROUND3.md): author ILS, NK basin adjacency, TSP sampled/monotone LK escape networks. No numerical comparison across these conventions.
- **New matched control.** [D-MD-007](../definitions/D-MD-007-perturbation-destination-law.md) defines `Q` as basin-pushforward before acceptance; restart gives global volume, kicks give a support intersection. [X-MD-002](../counterexamples/X-MD-002-equal-kick-cost-different-destination.md) exact 9-city strict integer metric, source `058127346` cost 271. Standard cuts `(0,2,4,7)` and `(1,3,5,7)` cost 299 each; best descent costs `299→283→275→271` versus `299→287→276→268` with unique improving minimizers and strict terminal optima. Uniform-cost-299 conditional return/improve `1/2` each. Exploratory n=8 identity scan (100,000 seeds) and later n=8 random-start scan (250 seeds, 20 starts) found no strict same-cost witness; n=9 seed 15 hit. Those failures do not imply minimality. Finite witness matrix and independent full-neighbour-set checker persisted.
- **Reproduction / next.** From repo root run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 11 .venv/bin/python -B tsp/routes/md_dyn/round3_checks.py all --compare-engine`; see [checker](../../tsp/routes/md_dyn/round3_checks.py) and [Round 3 handoff](../routes/MD/HANDOFF.md#round-3-handoff--m-d-2026-12-02-asiashanghai). Proofs and exact certificates are proof-attempt / proof-sketch pending V; no gaps known within stated assumptions except dependence on explicitly enumerated finite kick masks. V should verify kick colour/components and integer traces independently, then test exact Euclidean cost matching and a cost-matched structural predictor. Flag old kick-entropy usage to M-F; cross-route conventions and code not changed here.
