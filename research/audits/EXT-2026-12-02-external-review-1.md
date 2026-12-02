# External review intake — round 1 feedback (2026-12-02)

> Historical intake and Lead follow-ups. Some addenda contain claims subsequently
> rejected (notably transition-system counts, covariance signs, and parser scope).
> Use the [Round 3 independent ledger](../INDEX-ROUND3.md#independent-review)
> for current verdicts; original statements below are retained for traceability.

- **Type:** review intake (not yet an `AUD-V-*` record; each item must be closed
  by a formal audit record from route V and by record status changes)
- **Received:** 2026-12-02, from the user as "第一轮数学审查反馈"
- **Written by:** Lead
- **Status:** open — items EXT1-01 … EXT1-10, assigned per §2
- **Consequence rule:** any record touched by a *confirmed* item must change its
  `Status` field and gain a `Correction history` section. IDs are permanent: a
  refuted record is not deleted, it is marked and superseded by a new ID.

---

## 1. Items

### EXT1-01 (M-A, **confirmed by Lead**) — degree error in D-MA-001

**Reviewer statement.** For `D = T△T'`, the correct vertex degrees are

    deg_D(v) = 4 − 2·m(v) ∈ {0, 2, 4},   m(v) = #edges of T at v that are also in T'

The original proof dropped the case `m(v)=0` (degree 4). Consequences: alternating
closed trails may share vertices; the decomposition is not unique; counting
arguments that assume vertex-disjoint cycles are invalid; the D-MA-002
neighbourhood-inclusion claim, the three small-n exactness clauses of L-MA-002,
and the DR-MA-001 / C-MA-001 / C-MA-002 / O-MA-001 chain must be re-derived.
The reviewer supplied an explicit 5-point metric counterexample
(`c(T)=60`, all 2-opt neighbours `≥60`, a 3-opt neighbour at 50).

**Lead independent verification (script + raw output preserved):**
`research/audits/artifacts-v2/ext1-five-point.py`, output
`research/audits/artifacts-v2/ext1-five-point.json`. Results:

1. The matrix is symmetric, integer, and satisfies the triangle inequality on all
   125 ordered triples (0 violations).
2. `T=(0,1,2,3,4)` has cost 60; its 5 two-opt neighbours cost 60,60,60,60,80;
   the 3-opt neighbour `T*=(0,1,3,4,2)` costs 50. **The counterexample is real.**
3. `deg_D = (2,2,4,2,2)` — vertex 2 has degree 4. `D` has 6 edges, and
   `D` admits **two distinct alternating closed-trail decompositions**
   (`0-4-2-1-3-2-0` and `0-4-2-3-1-2-0`), so non-uniqueness is witnessed by the
   same example, not merely asserted.
4. `T*` is a 3-opt neighbour (`|T\T*| = 3`) but `T△T*` is **not** a simple cycle,
   hence `T* ∉ N_cyc(T)`: the claimed inclusion `N_3(T) ⊆ N_cyc(T)` in D-MA-002 is
   **false** as stated.
5. At n=5 a simple alternating cycle has length 4 (a 6-cycle needs 6 distinct
   vertices), so `N_cyc(T) = N_2(T)` at n=5; hence the 5-point `T` is also a
   **CE-local non-optimal tour**. The DR-MA-001 "n ≥ 8, two 4-cycles" obstruction
   analysis therefore does not apply at the minimal scale at all.

**Minimal-scale results from the Lead's LP computation (to be reproduced,
extended and proved by M-A; see EXT1-02).**

**Required actions.** D-MA-001 (restate + correction history), D-MA-002 (inclusion
false), L-MA-001 (re-audit its proof for use of vertex-disjointness), L-MA-002
(all three clauses), DR-MA-001 (superseded), C-MA-001/C-MA-002 (superseded),
O-MA-001 (answer changes), INDEX.md and registry rows.

### EXT1-02 (M-A, **new computation, Lead preliminary**) — correct minimal-n thresholds

Because a tour's k-opt neighbourhood depends only on the tour, not on the labels,
"there exists a symmetric cost matrix and a tour that is k-opt-local but not
optimal" is a **single linear program per (n,k)**, with `T = (0,1,…,n−1)`:

    maximise δ  s.t.  c ≥ 0,  Σ_e c_e ≤ 1,
                       c(T') − c(T) ≥ 0     for all tours T' with |T\T'| ≤ k,
                       c(T) − c(T*) ≥ δ     for one tour T* with |T\T*| > k.

δ* > 0 ⟺ a counterexample exists; δ* ≤ 0 with feasibility ⟺ no counterexample.
(All tours are relabelling-equivalent, so one LP per (n,k) is exhaustive over
combinatorial types; costs are homogeneous, hence the normalisation.)

Lead's results (`research/audits/artifacts-v2/ext1-lp-thresholds.py`,
scipy `linprog`/HiGHS, general symmetric **non-metric** costs):

| n | k | δ* | verdict |
|---|---|---|---|
| 4 | 2 | — (no tour at distance > 2) | 2-opt-local ⇒ optimal (trivial) |
| 5 | 2 | 0.3333 | **fails** (matches the reviewer's metric example) |
| 5 | 3 | 0.0000 (sup, not attained) | exact for n=5 |
| 6 | 2 | 0.2857 | fails |
| 6 | 3 | 0.1667 | **fails — 3-opt can fail already at n=6** |
| 7 | 2,3 | 0.2857 / 0.1538 | fails |
| 8 | 2,3,4 | 0.2857 / 0.1429 / 0.0909 | fails |

The n=6,k=3 witness was reconstructed and re-verified directly (all 6-vertex
tours at distance ≤ 3 from T have cost ≥ c(T); a distance-4 tour is strictly
cheaper). Its matrix is highly degenerate and **not metric** (16 triangle
violations), so the metric question is open. This kills L-MA-002's
"3-opt-local ⇒ optimal for n ≤ 7" clause and shows the failure scale is n=6,
not n=8.

**Open sub-questions handed to M-A.** (a) metric version (add the triangle
inequalities to the LP) and, if positive, Euclidean realisation; (b) the same LP
for the *single-simple-cycle* (CE) and *single-trail* neighbourhoods; (c) a proof
of exactness for n ≤ 4 (k=2) and n ≤ 5 (k=3) and a structural characterisation of
the minimal witnesses (the n=6 witness looks like a two-cluster obstruction).

### EXT1-03 (M-E) — inequality direction, O(1)-query preconditions, real LKH α

**Reviewer statements.**
1. T-ME-001's exclusion conclusion is sound, but one inequality in its proof has
   the wrong direction (`≥ L_v(π) ≥ L_{v,e}(π)`; in fact `L_{v,e}(π) ≥ L_v(π)`
   because the constrained minimum is over a subset).
2. T-ME-002's "O(1) per edge" forcing-gain query must state the preprocessing
   condition, time and space for max-edge-on-tree-path queries.
3. **LKH's α is defined from the minimum 1-tree obtained by the ascent, not from a
   plain MST.** The "α" column of E-ME-001 was an MST forcing sensitivity, so the
   AUC 0.980 vs 0.964 comparison does **not** establish that the new score beats
   the real LKH α. The true LKH α must be extracted from the official code and
   compared edge by edge.

**Lead confirmation.** The inequality is indeed mis-stated (the chain as written
implies `L_{v,e} ≤ L_v`; the theorem survives with a direct argument — `H` is
feasible for the constrained minimum when `e ∈ H`). Items 2–3 are accepted as
open computational work: L-ME-001 identifies α with `MST` forcing sensitivity,
which is not what LKH computes unless separately proved.

**Required actions.** Rewrite T-ME-001's derivation; add explicit
preprocessing/query-cost statements to T-ME-002; read
`vendor/lkh3-official/SRC/{CreateCandidateSet,Ascent,Minimum1TreeCost,GenerateCandidates}.c`,
export the real per-edge α, and recompute E-ME-001's ranking table and AUC
against (i) LKH α, (ii) MST forcing γ, (iii) 1-tree forcing Δ. L-ME-001 must be
restated as a *conditional* identification or refuted.

### EXT1-04 (M-C) — four distributions, not one

**Reviewer statement.** Keep strictly apart: (a) the true uniform distribution on
all optimal tours; (b) the algorithm-induced distribution of LKH at fixed
parameters/budget; (c) a single reference optimal tour; (d) the empirical
distribution over independent runs. Repeated identical output from one solver is
not evidence about the true optimum set. Extend to joint/conditional
probabilities, correlations, higher-order dependence, and how local decisions
affect global optimality. "Non-Delaunay optimal edges" is a known phenomenon; the
existing counterexample and rates are a starting point, not a discovery.

**Required actions.** Restate D-MC-001 so the four measures are separate objects
with separate estimators; add joint/conditional statistics with exact ground
truth at small n; audit E-MC-002's "10/10 identical tours" claim as an
algorithm-induced statement only; mark the non-Delaunay *existence* as
[LITERATURE] with a located source.

### EXT1-05 (M-D) — the sweep was never run

**Reviewer statement.** The enumerator exists but no instance-family experiment
was run. Continue with attractors/basins, transition networks, funnel structure,
perturbation-induced transitions, barrier heights and reachability of the optimal
basin, spectral properties vs difficulty. **Do not confuse transition-graph
distance with cost-barrier height.** Read the existing TSP fitness-landscape /
local-optima-network / ILS literature first, and aim for *predictive* statements
and structured perturbations derived from them.

**Required actions.** Run `descent.py --n 6,7,8,9`, publish D-MD/E-MD/C-MD
records, then implement barrier height (not just kick-graph distance) and
spectral quantities; literature pass first.

### EXT1-06 (M-F) — entropy is a marginal proxy; fix the causal estimator

**Reviewer statement.** Explain *why* improvement probability decays and why
near-optimal paths overlap: information accumulation, entropy and correlation
structure of the solution set, history dependence, information distance between
local optima, perturbation-introduced information vs structure loss. The existing
predictive experiment needs stronger controls (simple time-decay model,
independent instances). Distinguish the marginal-entropy proxy from the true
joint entropy of the solution set. Fix the known a-causal estimator.

**Required actions.** Re-implement the causal wait-time hazard; add a
plain-time-decay control and a second instance family; state that `H`/`N_eff` are
marginal proxies with an explicit bias bound; attempt a joint-entropy or
interaction-information estimate on small exact ensembles.

### EXT1-07 (M-B, M-G) — launch both routes with real resources

M-B (computational geometry) and M-G (open mathematics) were never started. Both
get a dedicated agent this round. M-B: spatial structure, local geometric
relations, global connectivity, geometric necessary conditions, region
partitioning, how geometry constrains the optimum. M-G: free choice among matrix
analysis, spectral theory, optimal transport, variational methods, continuous
relaxations, asymptotics; agents may propose their own objects, theorems and
conjectures.

### EXT1-08 (DATA/R2, **confirmed by Lead**) — the 9,571 window count is wrong

**Reviewer statement.** R2's prose claims 9,571 windows while its own table sums
to 7,403; the experiment covers only the selected windows and cannot support
"all contiguous windows are optimal".

**Lead verification — the reviewer's arithmetic is right and the source of 9,571
is now identified.** Recount from the raw per-cell artifacts:

| cell set | windows | improvable | source |
|---|---:|---:|---|
| `cells/main60s_s1/*.segments.csv`, uniform-cut cells (= `results/main.csv`) | **7,403** | 0 | per m: 1988 / 1655 / 1419 / 1240 / 1101 |
| `cells/main60s_s1/*.segments.csv`, weak-cut cells (not in `main.csv`) | **2,168** | 0 | 10 extra cells, m=10…18 |
| subtotal of the `main60s_s1` cell directory | **9,571** | 0 | this is where 9,571 came from |
| `cells/weak14_*/*.segments.csv` (= `results/weak14.csv`) | **2,525** | 0 | separate experiment |

So 9,571 is not invented: it is the *whole cell directory* (uniform + weak),
while the table in `notes/r2-block-lns.md` and `routes/TOOL/REPORT.md` reports
only the 25 uniform cells (7,403). The prose conflated the two, which makes the
sentence "9571/9571 windows … at every m" unsupported by the table it cites.
Correct scoped statement, now used everywhere: **7,403 disjoint uniform-cut
windows and 2,168 weak-cut windows on five converged 60 s LKH tours
(9,571 evaluations, 0 improvable, gain 0), plus 2,525 weak-cut windows in the
separate m=14 experiment (0 improvable).** Nothing is claimed about unselected
windows; "all contiguous windows are optimal" is not asserted.

**Status.** Closed by the Lead (data accounting, not a mathematical claim); the
edited files carry a dated correction note naming the cell set.

### EXT1-09 — shared tool: reverse reference-optimum analysis

Use `T*` (TSPLIB reference optimal tour) and a suboptimal `T` (LKH output) to
study structural difference: how many edges must change, minimal improving
operations vs direct-to-`T*` operations, which replacements are independent,
which must be joint to keep Hamiltonicity, which single moves cost more but
combine to a gain, and whether the different alternating-structure decompositions
correspond to different barriers. **Research use only** — no evaluated algorithm
may read reference tours or optimal values (`research/algorithm_eval_protocol.md`).

### EXT1-10 — strengthen `tsp/mathtools/`

Exact small-n solving; enumeration of all tours / all optimal tours; local-search
neighbourhood enumeration; symmetric-difference and alternating-structure
analysis; local-optimum and basin enumeration; random counterexample search; **LP
construction of distance matrices with prescribed properties**; dual bounds and
forced-edge costs; reproducible experiments with independent verification.

---

## 2. Assignment and acceptance criteria

| item | owner | first deliverable | acceptance |
|---|---|---|---|
| EXT1-01 | M-A (math-graph) | corrected D-MA-001 + X-MA-001 | independent reproduction of the 5-point example, all affected records re-stated with status + correction history, V audit |
| EXT1-02 | M-A | LP threshold table n≤8 (general + metric) + CE variant | reproducible script, LP witness re-verified by brute force, proof of the small-n exactness cases |
| EXT1-03 | M-E (dual-lab) | real LKH α export + re-ranked E-ME-001 | α extracted from LKH's own code path, per-edge agreement statistics, T-ME-001/002 repaired |
| EXT1-04 | M-C (struct-stats) | four-distribution restatement + joint statistics | exact small-n ground truth, cross-validated, single-optimum claims demoted |
| EXT1-05 | M-D (math-dyn) | sweep + E-MD record | exhaustive n stated, families stated, barrier ≠ distance implemented |
| EXT1-06 | M-F (math-inf) | causal hazard + controls | held-out log-loss vs time-decay baseline, second family |
| EXT1-07 | M-B, M-G | D/C records in the first block | at least one precise falsifiable object each, no "planning only" |
| EXT1-08 | Lead | corrected counts | done (see §1) |
| EXT1-09 | TOOL + all routes | `mathtools/refdiff.py` | deterministic, tested against a hand-checked instance |
| EXT1-10 | TOOL (toolsmith) | `tourio/exact/local/enumerate/geometry/stats/basin/dual/lpmatrix/refdiff` | `python -m tsp.mathtools.selftest` green, cross-checked vs `research/audits/tools-v1/` |

## 3. Process notes (unchanged charter, restated for this round)

* Numerical evidence never promotes a record to `proved`; a record may only reach
  `proved` after an independent `AUD-V-*` review.
* Every claim carries its metric assumptions. The M-A correction is exactly a
  case where a count that is valid for *vertex-disjoint* cycles is invalid for
  Eulerian symmetric differences; assume nothing about vertex-disjointness.
* Retractions are recorded, not deleted.

---

## Addendum — false integrity alarm from M-B (2026-12-02, closed by Lead)

Route M-B raised `research/routes/MB/INTEGRITY-WARNING.md`, claiming that
Python arithmetic in this sandbox returns silently wrong results depending on
source spelling, and recommending that **every** numerical claim since
2026-12-01 be treated as unverified. **The alarm does not reproduce and the
claim is rejected.** Lead's checks:

1. `3185+1480 = 4665`, and `4665 <= 4525` is **False**. That is the correct
   value: 4665 > 4525. The warning treated the correct answer as an error.
2. Its point triple a=(-8,28), b=(37,-22), c=(-1,-28) gives
   |ac|²=3185, |cb|²=1480, |ab|²=4525, so LHS=4665 > RHS=4525 and the
   predicate must be False. Geometrically |ac|+|cb| = 95.19 > 67.27 = |ab|,
   so c is not on the segment (the master triangle inequality is not violated
   and could not have shown it was). The "38.47+56.44 > 67.27" line uses a
   number that is not a distance in that triple.
3. Systematic sweep: 20,000 random integer triples, `math.hypot` vs exact
   integer squares, and the boundary sweep `4665 <= v` for v=4520..4529 — zero
   violations, under `.venv/bin/python` 3.12.3 and `/usr/bin/python3`.
4. Independent toolkit check: `tsp.mathtools.exact.held_karp` vs a
   hand-written brute force on a random n=8 instance — both 1186; the
   returned tour re-costs to 1186.

**Consequence:** no numerical result in the programme is invalidated. The
lesson recorded for the review board is procedural, not arithmetical: a
counterintuitive boolean is much more likely to be a correct answer than a
broken interpreter, and an integrity alarm must be *reproduced by a second
party before it is propagated*. M-B has been instructed to rewrite the file as
a corrected false alarm and to check whether a real bug in its own code
produced the "two spellings disagree" observation.

---

## Addendum 2 — Lead arithmetic error in the m=2 overlap law (caught by route-mc)

In my instruction to route-mc I asserted, for an instance with exactly two
optima and d = |T1△T2|:

    E|T1∩T2| = Σp_e² − d/4,   Σp_e² = n − d/2,   E|T1∩T2| = n − d

**Both formulas are wrong.** With c = |T1∩T2| (so c + d/2 = n): common edges
have p_e = 1, symmetric-difference edges p_e = 1/2, hence

    Σ p_e² = c + d/4 = n − d/4        (I wrote n − d/2 — I applied p(1−p)=0
                                       to the common edges instead of p²=1)
    E|T1∩T2| = c + d/4 = n − d/4      (I wrote n − d)

Lead's independent check (random integer metrics, n=7, m=2 instances,
200,000 independent draws): Σp_e² = 6.0, measured E|T1∩T2| = 5.99908, and
n − d/4 = 6.0 while my n − d = 3. So E|T1∩T2| = Σp_e² **exactly**, for m=2 and
(independently, by linearity of expectation over independent draws) for every m.

**Consequences.**
1. E-MC-003 statement 4 ("overlap = Σp² − |D|/4") is **retracted** by route-mc;
   L-MC-001 now proves E|T1∩T2| = Σp_e² for all m. A measured deviation from a
   linearity identity is always an instrument bug, never a finding — recorded as
   a lesson.
2. My structural claim survives and is now proved: since 1_e is affine in the
   single bit X = 1[T = T1], Cov(1_e,1_f) = +1/4 on D for **all** pairs (one
   sign, not ±), and 0 if either edge is outside D.
3. The "up to 96 % of (A)-support never sampled" figure came from a broken
   family: `family_coords("att532", n, ·)` built a lattice then truncated with
   P[:n], so every n ≤ 12 kept only the first column — n *collinear* points.
   21 E-MC-003 rows and 12 E-MC-005 rows are VOID (quarantined under
   `research/routes/MC/artifacts/void/`). On correct 2-D instances 20 LKH seeds
   cover 8/8 (3×3) and 5/6 (4×4) of the optimum set: 83–100 %, with zero edges
   having q_e = 0 while p_e > 0. The figure must not be cited.
   What survives is the mechanism: (B) is deterministic per seed, so the
   empirical measure has only min(k, |supp B|) atoms and coverage plateaus.
   For fusion F2 the operative point is that p̂_e = 0 means "unobserved", not
   "impossible".
4. **Process lesson for the Lead:** handing a collaborator an unverified formula
   is the same failure mode as a lab publishing an unverified number. Route
   owners are expected to re-derive anything the Lead asserts, and route-mc did.

## Addendum 3 — the LKH trace parser defect is programme-wide

route-mf found that LKH prints a non-improving trial WITHOUT the two-space
prefix, so the block-1/2 regexes matched only improving lines: u1k seed 1's
1000 trials were recorded as 4 rows, all marked improving. This voids E-MF-001
items 1–2, C-MF-001(a),(b), and the handoff "verified facts" 1–3.

It also means **every route that parses LKH TRACE_LEVEL output for improvement
times is exposed** (R1 anytime scheduling, R2 block LNS inputs, R6 dual
candidate runs, and any E-* record built from trial sequences). One-line check:
the number of rows must equal `Trials.min` in the log.

Corrected result (new decoder, held-out log-loss in nats/trial, lower better):
a plain power law p ∝ t^(−α), α ≈ 1.46, is the right model; `age` w is WORSE
than plain time-decay in 0/8 held-out runs; non-parametric 10-bin hazards
overfit by +0.016 nats. **"Age is a state variable" is NOT supported.** Any
aging/restart argument for LKH at these budgets must be withdrawn.

---

## Addendum 4 — Lead's "two decompositions" was a hardcoded artifact (caught by route-ma)

My EXT1-01 claim that the 5-point example exhibits "two distinct alternating-trail
decompositions" is **wrong as stated**, and route-ma found why:
`research/audits/artifacts-v2/ext1-five-point.py` line 124 **hardcoded**
`["0-4-2-1-3-2-0", "0-4-2-3-1-2-0"]` instead of computing decompositions, and
`altcycle.canonical_trail` canonicalised only up to rotation, not reversal.
Those two strings are **one trail traversed in two directions**.

**Correct object.** A decomposition of an Eulerian max-degree-4 graph into
alternating closed trails is a **transition system**: at each degree-4 vertex,
a pairing of the 4 incident edges (degree-2 vertices go straight). Closed walks
are equivalent up to rotation AND reversal. For the 5-point D, z = 1 so there
are 2 transition systems, but they give **3 distinct cycle-sets**:

| transition system | cycles |
|---|---|
| pairing A | [0,2,1,3,2,4] (a single closed trail re-entering vertex 2) |
| pairing B | [0,2,3,1,2,4] (likewise) |
| (one of the two indexings) | {0,2,4} ∪ {1,2,3} — **two 3-edge alternating trails** |

So the decomposition genuinely is NOT unique, but not for the reason I gave, and
the elementary statement is subtler than "vertex-disjoint cycles": the two-edge
"cycle" {0-2-4-0} is a triangle that alternates T/T' in the edge sequence
(pattern O-B-O). Lead reproduced this with an independent transition-system
enumerator (3 distinct cycle-sets from 2 transition systems).

**Consequences.**
1. `ext1-five-point.py` is patched: it now computes `decompositions_of(D)` from
   the transition systems and reports `n_transition_systems = 2^z` separately.
   The rest of the artifact (costs, 2-opt-locality, deg_D, CE-locality) is
   unaffected and re-ran.
2. route-ma's correction of `2^z(D)`: **2^z counts transition systems, not
   decompositions**; the number of decompositions is ≤ 2^z and varies. Verified
   law over all tour pairs n≤7: z=0→1, z=1→1 or 2, z=2→2 or 3, z=4→4,
   z=5→6/7/8/10, z=7→20/22.
3. The smallest TRUE non-uniqueness: n=6, T=(0,1,2,3,4,5), T*=(0,1,3,5,4,2) —
   4 transition systems, 2 decompositions (one 8-trail, or two 4-gons).
4. General lesson, now applied: **a selftest that asserts `len(set(decompositions)) == 2**z`
   passes while being wrong** — it encodes the mistaken identity. `altcycle.py`
   is annotated so nobody cites it as evidence.

This is the second load-bearing claim of mine that a route lab corrected by
recomputation (the first: the m=2 overlap formula, Addendum 2). Both survived
as *conclusions* but not as *arguments*, which is exactly what an independent
route is for.
