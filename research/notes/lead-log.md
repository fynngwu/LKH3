# Lead log — TSP research programme

Append-only. Verified facts, decisions, open questions. Times are local (Asia/Shanghai).

## 2026-12-01 16:42 — programme start

Workspace inherits a prior LKH-acceleration project (Phases 1-2: CVRP/VRPTW
constraint checking, ascent profiling). That work is retained as prior knowledge
(`reports/phase2-report.md`), but the programme goal is new: original TSP
mechanisms that beat LKH-3.0.6 and GA-EAX under equal wall clock.

Infrastructure built:
* `tsp/PROGRAM.md` — charter + fairness protocol + harness contract.
* `tsp/harness.py` — instance parse/verify/generate (EUC_2D, CEIL_2D, ATT),
  benchmark suite (dev/val/test; TSPLIB + uniform/clustered/grid/mixed
  generated), run-directory-per-cell runner for LKH / EAX / our solvers,
  atomic meta writes, `sweep`, `report`, `compare` (paired bootstrap + sign test),
  `audit` (independent tour verification).
* `research/registry.md` — routes R1 (anytime scheduling), R2 (exact block LNS),
  R3 (structural laws), R4 (large-n decomposition), R5 (backbone recombination),
  R6 (dual-guided candidates), V (adversarial audit).

Verified facts (Lead-run, single process, this host):
* LKH-3 default `INITIAL_PERIOD = max(100, n/2)` (ReadProblem.c:497-500); the
  ascent does up to ~2*InitialPeriod minimum-1-tree computations.
* u5k (n=5000, uniform): LKH default `TIME_LIMIT=10` spends **22.1 s in
  preprocessing and completes 0 trials**; wall 22.1 s; no tour written.
  GA-EAX at 10 s: 5,315,548; at 60 s: 5,088,764; LKH at 60 s: 5,089,384 (EAX
  marginally better). So the short-budget regime is dominated by LKH's
  preprocessing, not by search quality.
* eil101 (n=101): both LKH and EAX find the optimum 629 in well under 1 s.
* u1k (n=1000 generated, seed 11): LKH 10 s = 2,309,333 (calibration seed-7 u1000
  instance); harness u1k 10 s EAX = 2,282,108. LKH does up to n trials quickly.
* EAX facts (from eax-baseline lab): never writes bestSolution.txt (stdout only);
  CPU-clock cutoff sampled every 50 generations; precompute (O(50n^2)) happens
  before its clock starts; O(n^2) memory.
* LKH hooks usable for original mechanisms without patching: CANDIDATE_FILE
  (write if absent / read as candidate source if present, carries alpha values),
  INITIAL_TOUR_FILE (+FRACTION), INPUT_TOUR_FILE, EDGE_FILE, EXTRA_CANDIDATES,
  KICK_TYPE/KICKS, MOVE_TYPE, PATCHING_A/C, TRACE_LEVEL=2 prints ascent BestW.

Open questions:
* Does exact block LNS (R2) close any of the remaining gap on LKH tours, or is
  LKH's 5-opt already locally optimal at m<=16? (If no, R2 is a valuable negative.)
* Is LKH-3's candidate/quadrant heuristic systematically weak on grid/degenerate
  instances (R3/R6)?
* Can a decomposition incumbent (R4) beat default LKH/EAX at n>=20k, B<=60 s?
* What is the best allocation policy as a function of (n, B) (R1), and does it
  extrapolate to val/tuned-LKH comparisons?
* Fusion: warm-start LKH from improved incumbents (INITIAL_TOUR_FILE) — does it
  compound gains or is it erased by trials?

## 2026-12-01 17:00 — user request: TSPLIB case library

User asked to download TSPLIB instances + good solutions as research cases.
Dedicated lab `tsplib-cases` (task-7) downloading ~113 instances from the
mastqe/tsplib GitHub mirror (official Heidelberg/ZIB hosts are dead), reference
tours from mirrors/Wayback where possible, LKH-generated references otherwise,
all independently verified, into `data/raw/tsplib/` + `INDEX.json`.

## Decisions

* Equal-budget comparison protocol (final): fresh process per cell; wall budget
  B; grace max(2 s, 30% B) with hard kill; cost_at_budget from solver's anytime
  trace; final verified tour cost recorded separately; DNF cells reported, never
  dropped; EAX cells labelled CPU-clock-cutoff. Final measurements run
  single-process, pinned, with no other programme load, interleaved across
  solvers per (instance, budget, seed).
* Our final solver may orchestrate LKH-3 as a search engine, but every mechanism
  claimed as ours must be (a) implemented by us, (b) ablated against the
  identical LKH configuration without the mechanism, and (c) attributed
  honestly. LKH default AND best-fixed-config LKH are both baselines.
* Fused solver must also be compared against a "tuned-LKH" baseline and a
  best-of-{LKH,EAX} portfolio oracle, so the report separates "parameter
  scheduling gain" from "new mechanism gain".

## 2026-12-01 17:05 — REDIRECT: mathematics-driven programme

User redirected the programme from engineering/performance to mathematics-driven
TSP discovery. Actions: `research/MATHEMATICS_PROGRAM.md` (charter), KB dirs
`research/{definitions,conjectures,lemmas,theorems,empirical-findings,
counterexamples,open-problems,derivations,algorithms}`, record template with
mandatory sections, ID namespacing `<TYPE>-<ROUTE>-<NNN>`, registry rewritten.
Routes M-A..M-G + TOOL + V; engineering routes R0/R1/R2/R4/R6 demoted to
auxiliary/instruments. New labs: math-graph (M-A), math-geom (M-B), math-dyn
(M-D pivot of large-n), math-inf (M-F pivot of sched-lab), math-open (M-G),
toolsmith (TOOL pivot of block-lns); struct-stats -> M-C, dual-lab -> M-E,
verifier -> math review board V; tsplib-cases continues data curation.

## 2026-12-01 17:20 — verifier audit of the (auxiliary) measurement stack

Verifier found critical protocol bugs before the pivot: LKH anytime parser used
search-local trial times as cumulative (wrong cost_at_budget), EAX cutoff/protocol
asymmetry, load-sensitive preprocessing, audit/report glob+coverage bugs, nint
vs np.rint mismatch, and some lead-log numbers without run-dir artifacts.
Fixes applied to tsp/harness.py: streaming timestamped logs (`read_timestamped`,
stdbuf line buffering) used for all anytime curves (LKH and EAX), rglob-based
result loading and audit with verified/skipped counts, floor(x+0.5) nint, and
full GEO/EXPLICIT distance support (verified against LKH on 10 instances).
Deferred as auxiliary until the mathematics phase settles: EAX labelling, serial
interleaved re-measurement, serial-load control. IMPORTANT: no performance table
may be reported until re-measured under the fixed protocol, and EAX must be
labelled "CPU-clock cutoff, startup excluded, wall measured".
Lead-log calibration numbers below 17:05 came from informal /tmp runs; they are
superseded by harness cells (`tsp/runs/**`) and must not be quoted as final.

## 2026-12-01 17:20 — EAX baseline instrument finalised (aux)

- Validity: passes independent verification (eil101 629, pr1002 259045,
  pr2392 378032, all recomputed). Vendored source = upstream commit 1e4b2c5,
  Apache-2.0, reproducible build.
- Baseline (pop=100/off=30, CPU-cutoff): eil101/pr1002 hit optima within 5s;
  pr2392 optima by 20-60s; u1000 2309333; u5000 5315548 (20s) / 5088764 (60s,
  isolated) but DNF at 5s because initial population 2-opt alone needs 10.5-14s
  CPU at this load. EAX therefore (a) cannot be compared at equal wall budgets
  without grace covering its precompute, (b) is not applicable at n>=~13k
  (RSS ~ 8.15*(n/1000)^2 + 52 MB; 1.5GB at n~13.3k; brd14051 ~1.7GB).
- EAX never writes bestSolution.txt (stdout only); stops on CPU clock; wall
  overshoot up to 2x under load; fixed-seed runs are not bit-reproducible
  (generation count depends on machine state). These caveats are permanent
  properties of this baseline and must be stated in any performance table.
- Consequence for final deliverable: fair comparisons vs EAX are only possible
  at n<=~10k and need explicit grace + both CPU and wall reported; at larger n
  the honest statement is "EAX not applicable/not measured".

## 2026-12-01 17:30 — harness protocol fixes (post verifier audit)

See the audit entry above. Fixed: streaming timestamped stdout (stdbuf -oL) is
now the sole source of anytime events for LKH and EAX; rglob result loading;
audit reports verified/skipped counts; exact TSPLIB nint rounding; GEO and
EXPLICIT distance support validated against LKH on ulysses16/22, gr17/21/24,
fri26, hk48, brazil58, si175, brg180. Performance measurement remains AUXILIARY
until the mathematics phase yields mechanisms worth evaluating; any final
performance section will be re-measured serially interleaved under this protocol.

## 2026-12-01 17:40 — R1 auxiliary result (important negative + durable laws)

sched-lab wrap-up (dev, seed-1 mostly, single process; ambient load noted):
1. Time-to-first-trial (LKH preprocessing, deterministic, before any trial):
   0.65-0.71s @n=1k, 0.87 @1002, 3.81 @2392, 6.44 @3038, 17.22 @4461,
   24.6-26.7 @5000. Fit T_prep ~ 2.4e-7 * n^2.16 (n=1k-5k, residual -17..+23%).
   Consistent with the 20k cell where default LKH never finished preprocessing in
   562s CPU (large-n lab, loaded host).
2. O(n^2) alpha-candidate-generation floor (4.08s @n=5k, independent of
   INITIAL_PERIOD) + ascent cost proportional to INITIAL_PERIOD; DELAUNAY
   candidate type removes the floor (0.10s at IP=0, 13.1s full-ascent vs 24.6s)
   and matches the ALPHA dual bound to <=0.001% on u5k/fnl/pcb/pr2392.
3. DNF boundary confirmed: if B < T_prep(n), default LKH writes no tour at all
   (TIME_LIMIT checked between trials), e.g. (u5k,10s),(c5k,10s),(fnl4461,10s).
4. NEGATIVE/LIMITING: at u5k B=60s, 10 configurations spanning preprocessing
   0.03-32.9s all land in 5,077,322-5,084,851 (0.15% spread); default 5,077,931.
   2-3x more trials do NOT buy cost at B=60 (sparse-improvement slow tail).
   => The original "cut preprocessing to win anytime quality" premise is NOT
   supported except at the DNF boundary. Recorded as an honest refutation; the
   question "why does the improvement tail flatten" is now in the fusion question
   bank (M-C/M-D/M-F).
5. Harness cost_at_budget bug it flags was already fixed by the timestamped-stream
   change (Lead, 17:30); old r1sched cells keep both wall-strict and legacy
   fields, so no re-run is needed for the math phase.

## 2026-12-01 17:25 — session closed by user (handoff state)

All labs instructed to STOP new work and write file-first handoffs. State:
ROOT_HANDOFF.md (repo root) + research/routes/*/{REPORT,HANDOFF}.md +
reports/session-2026-12-01-summary.md + this log. Verifier finished with two
independent PASSes (non-Delaunay counterexample; n=8-12 rate statistics) and one
FAIL (R6 §1.4 budget model). Route status at close: M-A first block in progress,
M-C partial records, M-D definitions only, M-E partial, M-F one definition record
(D-MF-001), M-B and M-G not launched, TOOL not built, DATA checkpointed (111
instances, tours partial). Aux routes R1/R2/R4/R6 closed with kept negative
results. Next session: read ROOT_HANDOFF.md §7 and follow the plan; first fix
tsp/mathtools, consolidate KB records, then launch M-B/M-G and fusion.

## 2026-12-02 — Phase-2 round 2 opens: external review intake + 8 labs launched

Received external review round 1 (user message). Written up as
`research/audits/EXT-2026-12-02-external-review-1.md` (EXT1-01 … EXT1-10) with
owner, first deliverable and acceptance criteria per item. Registry rows updated;
route history appended.

Lead's own verification before delegating (artifacts in
`research/audits/artifacts-v2/`):
1. `ext1-five-point.py` — the reviewer's 5-point example is a genuine metric
   counterexample to "2-opt-local ⇒ optimal for n≤5": T=(0,1,2,3,4) cost 60,
   five 2-opt neighbours 60/60/60/60/80, T*=(0,1,3,4,2) cost 50, triangle
   inequality clean on all triples. deg_D = (2,2,4,2,2) — the missing degree-4
   case. The same D admits two distinct single-trail decompositions
   (0-4-2-1-3-2-0 and 0-4-2-3-1-2-0), so non-uniqueness is a witness, not a
   caveat. Since a 6-cycle needs 6 distinct vertices, at n=5 the CE
   neighbourhood equals the 2-opt neighbourhood, so this tour is also a
   CE-local non-optimal tour: the whole DR-MA-001 "n≥8, two 4-cycles" analysis
   is void, as is L-MA-002's n≤7 clause.
2. `ext1-lp-thresholds.py` — decisive LP per (n,k): all tours are
   relabelling-equivalent and costs are homogeneous, so "∃ c and a k-opt-local
   non-optimal tour" is ONE LP. Non-metric δ*: (5,2)=1/3, (6,3)=1/6, (7,3)=0.154,
   (8,4)=0.091; (5,3)=0 (exact). Metric variant: (5,2)=0.111, (6,3)=0.0625 —
   so **3-opt can fail at n=6 even with the triangle inequality**. Random
   Euclidean search found 2-opt-local non-optimal instances at n=6,7,8 and a
   3-opt-local non-optimal 6-point instance. Exactness survives only at the
   trivial scales (2-opt n≤4; 3-opt n=5); this is handed to M-A with the LP
   method as the decisive instrument.
3. R2 window accounting (EXT1-08): the 9,571 figure is real but mis-scoped — it
   is the whole `cells/main60s_s1` directory (7,403 uniform + 2,168 weak), while
   the table reports only the 7,403 uniform cells; the separate m=14 weak
   experiment adds 2,525. Corrected in 6 files with a dated note; the claim is
   now scoped and does not assert anything about unselected windows.

Roster this round (8 concurrent, core pin per lab): M-A math-graph (correction +
LP thresholds + coloured-Eulerian/EAX structure), M-E dual-lab (real LKH α,
proof repair, subtour LP/forced duals), M-C struct-stats (four distributions,
exact ensembles, entropy proxy gap), M-D math-dyn (sweep, barrier heights,
landscape→difficulty prediction), M-F math-inf (causal hazard + decay control,
entropy proxy, mechanism), M-B math-geom (launched), M-G math-open (launched),
TOOL toolsmith (mathtools incl. altstruct/lpmatrix/refdiff). Route V (audit)
starts as soon as a slot frees; its first targets are the corrected M-A records
and the first-round records with no AUD link.

## 2026-12-02 — round 2, second launch (model switch by user)

First launch (9 agents) was stopped by the user for a model switch. Before
stopping, three labs had written usable groundwork, now committed (68bcea2):
- M-A: `tsp/routes/ma_graph/altcycle.py`, `lpthresh.py` — the LP reduction plus a
  **Farkas certificate** (exact `Fraction` arithmetic) for the δ*=0 exact cases,
  and a correct observation that the LP maximum is ATTAINED (the Lead's
  "(sup, not attained)" wording was wrong).
- M-D: `descent.py` (+66/−7) and `data/raw/uniform_n6_s0_{best,first}.npz` — the
  sweep had started at n=6.
- M-E: `tsp/routes/r6_dual/lkhdump/` — the LKH source copy for the α dump.
- M-C: `tsp/analysis/struct/enumtours.c` — new exact enumerator with ε-support.
Relaunched with new agent names (old names remain reserved):
math-graph2, dual-lab2, struct-stats2, math-dyn2, math-inf2, math-geom2,
math-open2, toolsmith2. Each successor is told explicitly to read its
predecessor's committed files before writing, and to verify the predecessor's
claims rather than trusting them. The Farkas certificate is passed to M-A as the
required instrument for turning "LP says δ*=0" into a proof. toolsmith is told
to ship tourio/exact/altstruct/lpmatrix within ~25 min and announce the API.
Next slot to open: route V (independent review), priority targets the corrected
M-A records and the round-1 records with no AUD link.

## 2026-12-02 — consolidation: 8 permanent route owners

User instruction: keep exactly 8 agents, no more respawning with new names.
Governance rule adopted: **one permanent agent per route** —
route-ma, route-mb, route-mc, route-md, route-me, route-mf, route-mg, route-tool.
Inactive predecessor agents are never reused; names are permanent.

Verified defects found by the killed generations (passed to the permanent owners
as facts to confirm, not rediscover):
1. **M-D kick enumerator is wrong** (md-sweep): both the selftest and the
   enumerator compared *directed* edge sets, so the selftest's expected set held
   each kick plus its reversal (6 vs 3 real at n=6) and `require_4edge` kept 3
   undirected 3-edge artefacts while dropping a genuine double bridge. Fixed to
   |got|=1 but still RED: U≠R≠got, `_alternating_cycles` suspect at n=6.
   **No transition/kick number from M-D is trustworthy yet.**
2. **LKH's α is not L-ME-001's MST formula** (dual-lab2): α is computed on the
   *dense* 1-tree recomputed after the ascent with `BestPi`, the tree is the
   Helsgaun dense 1-tree (MST + largest-leaf second-nearest edge), and the α
   formula subtracts the extra-edge cost for the special leaf and uses ancestor
   "Beta" values. If confirmed, L-ME-001 is at best conditional and E-ME-001's
   "AUC 0.980 > 0.964" comparison is not against the real LKH α.
3. **lpthresh's Farkas certificate is wrong** (ma-correction): the certificate
   system is stated homogeneously and ignores the normalisation c ≥ 0, Σc ≤ 1;
   the valid bound is c(T) − c(T*) ≤ Σ_e c_e, trivially from normalisation, not
   a neighbour-weighted combination. Also: the n=5 matrix is metric but NOT
   Euclidean (Schoenberg: B = −½JMJ has negative eigenvalues −42.7, −3.74), and
   "CE fails at n=5" holds only under the strict simple-cycle reading — under
   the single-trail reading every tour is a neighbour at n=5.
4. **E-MF-001's decay is not a valid measurement** (math-inf2): trial length is
   LKH's MAX_TRIALS = n, not TIME_LIMIT. u1k/c1k runs end at exactly T=1000;
   pcb3038 ends anywhere in 83..1023 by hitting the 30 s wall, so it is randomly
   censored. E-MF-001 pooled cells with different T. The pr1002 "anomaly" is
   simply T=1002=MAX_TRIALS=n. Regenerate with MAX_TRIALS ≫ n before any decay
   claim. Hypothesis H1: LKH trial hurdle is render-time based, so per-trial
   hazard ∝ y^{-(1+δ)}, not 1/t — a clue worth testing.
5. **MB sharp-β is a proof attempt with a stated gap** (math-geom2): uncrossing
   and convex-position proofs look complete; "non-crossing ⇒ 2-opt" is FALSE;
   the lens bound |ac|+|cb| ≤ √2|ab| gives β=√2 SC against a half-lens, but the
   global splice step is the gap. X-MC-001's blocking point satisfies
   268+519 < √2·619, which would put β=√2 in doubt — that must be re-checked
   exactly. mbgeom.beta_skeleton is buggy (returns ~0 edges) and rounds β down
   (unsound for a necessary condition).
6. **enumtours.c** compiles after a printf/fflush fix but is NOT validated; its
   header is printed LAST, and the header must be printed after rec() or
   snapshotted via volatile.

Toolkit state: `tourio.py` usable; `exact.py` untested; altstruct/lpmatrix/
selftest/README missing.

## 2026-12-02 — M-G first block: a retraction, and why it is worth keeping

`math-open2` (killed) pursued the Sobolev/conditionally-negative-definite
representation and **self-reported a false positive**: it had earlier claimed a
passing selftest that never passed. On final check S−N₂ = −5.63 < 0 while the
code returned Q = +0.598, so `Q=(S−N₂)/L`, `Q≥0`, `S=θ`, the sandwich inequality
and `Q_{θ*}=θ*/5` are all withdrawn.

Records (statuses set, banners added, nothing deleted): D-MG2-001, T-MG-002,
T-MG-004, C-MG-001, C-MG2-002 → `refuted`. T-MG-003 unused (draft deleted).

What is worth keeping:
- **X-MG-001** — 4-point star tree metric, every tour has θ = −18, so "θ ≥ 0" is
  false for general metrics. Hand-computed; must be scripted before citation.
- **Degeneracy observation** (the block's only real content): any *continuous*
  lift to the line is 1-Lipschitz and saturates on every tour edge, so
  |x_u−x_v| = c_uv and the energy collapses to ½Σc_e³ − θ, a function of the
  edge-length multiset — order-blind. A discontinuous layout is not a functional
  of the closed curve. So length-embedding/Sobolev representations of tours look
  like the wrong representation. Needs a proper no-go lemma + literature check.
- Trivially real: w = θ/L² = (n−1)/L − 1 is injective in L, so any θ-only score
  is a re-parametrisation of length.

Process note: the retraction is more valuable than a wrong theorem. It is the
reason the programme must keep "a numerical experiment never promotes a record
to proved" and why selftests must be run, not reported. `mgcore.py`'s selftest
encodes the retracted claims — it is to be rewritten, not repaired.

Next M-G questions handed to `route-mg`: the order-sensitive isoperimetric
defect ρ(T) = 4A(T)/L(T)² of the tour polygon (cheap, decisive, and genuinely
order-sensitive); script X-MG-001; the Euclidean bound c(T) ≤ (n−1)·c_min; turn
the degeneracy argument into a no-go lemma.

## 2026-12-02 — round 2 checkpoint: what the correction machinery has caught

Twelve lab-blocks have now run (three generations), each stopped by the user
within ~5–20 min of a 60–90 min slot. In that time the correction machinery
caught the following, all now recorded in the KB with retraction/correction
histories rather than deletion:

1. **D-MA-001 degree error** (external review). deg_D ∈ {0,2,4}, not {0,2};
   the alternating decomposition is not unique. X-MA-001 gives the n=5 metric
   witness. All 8 dependent M-A records re-stated.
2. **L-MA-002 thresholds off by 1 and 2** (route-ma). New exact table with
   Farkas certificates: 3-opt-local ⇒ optimal for n ≤ 5 (no metric needed),
   first failure at n=6; 4-opt exact at n=6; strict CE fails at n=5.
3. **L-ME-001's α formula is not LKH's α** (dual-lab2, from the source):
   LKH uses the dense 1-tree recomputed after ascent with BestPi, and the α
   formula has the special-leaf extra edge and ancestor Beta terms. E-ME-001's
   "AUC 0.980 > 0.964" is therefore not a comparison with the real LKH α.
4. **E-MF-001's decay is an artefact of MAX_TRIALS = n** (math-inf2): u1k/c1k
   runs end at exactly T=1000 and pcb3038 is randomly censored; the pooled
   "3 orders of magnitude" decline is invalid. pr1002's "anomaly" is T=n.
5. **M-D kick enumerator** (route-md): three defects — directed-edge counting,
   a generator that never reversed a segment, and the false premise
   |kicks| = 2·C(n,4). Ground truth n=6/7/8 = 15/91/292. Also a second bug:
   `gain > 0` with no tolerance vs a 1e-12 assertion, which is why no sweep had
   ever produced data. All earlier sweeps void.
6. **M-D draft conjectures refuted by the (now working) sweep**: K(n) does not
   grow exponentially (uniform K ∈ {1,2,3} for n≤10), optimal-basin mass does
   not decay. Basin connectivity HOLDS at n≤10. Collinear family K = 2^(n−3).
7. **enumtours.c counted directed tours** (route-mc): m was 2× too large, so
   the "unit square m=3" was an artefact; the true value is m=1. After the fix,
   generic Euclidean instances at n≤12 almost always have a UNIQUE optimum, so
   the four-distribution separation only bites on tie-rich or clustered data.
8. **M-G's Sobolev scaffolding was vacuous** (route-mg): Q_θ rewrites to a local
   edge-length functional ½Σc_e³/L²; the claimed sandwich fails on 400/400
   random instances. L-MG2-001 (2-matching LP never beats OPT at K_n) is the
   honest replacement.
9. **TOOL's exact.py reconstruction bug** and `all_tours_count` off-by-one;
   `altstruct.py` now independently reproduces the EXT1-01 artifact and shows
   the decomposition is a TRANSITION SYSTEM with 2^z(D) decompositions.
10. **M-B's false integrity alarm** — investigated by the Lead, rejected, root
    caused by M-B itself (wrong sign substituted into its own exact lemma, then
    verified against itself). Result: a binding practice rule and a new exact
    Fraction-bracketing verifier (`verify_t_mb_001c.py`).

Operational note: the labs consistently produce a high ratio of *retractions of
predecessor claims* to new theorems, because each generation re-derives instead
of trusting. That is the intended behaviour of the charter, but it also means
steady-state requires blocks long enough to finish a record — the 75-minute
kill window is shorter than the fix-then-produce cycle.

## 2026-12-02 — round 2 status after ten route-blocks

Committed through 1fbb2e5. Route state:

| route | state | headline |
|---|---|---|
| M-A | block complete | L-MA-003: **3-opt-local ⇒ optimal for n≤5, no metric needed**; 4-opt exact at n=6; 3-opt first fails at n=6. Exact Farkas certificates. Corrected the Lead's hardcoded "two decompositions" → transition systems, 2^z counts TS not decompositions. Superposition obstruction OPEN (n=6 scan found no witness). |
| M-B | block complete | T-MB-001 uncrossing proved (a′,a″); **non-crossing ⇏ 2-opt optimal** verified with exact 2^-100 interval arithmetic; β*=√2 lemma assembled but deliberately withheld pending independent check. |
| M-C | block complete | Four distributions separated; **generic Euclidean n≤12 almost always has a UNIQUE optimum**, so (A)/(B)/(C) only differ on tie-rich/clustered data; L-MC-001 E|T1∩T2|=Σp² proved for all m; 33 rows void (att532 "lattice" was collinear). |
| M-D | block complete, 14 records | **C-draft-1 refuted**: K ∈ {1..6}, no exponential growth, optimal-basin mass never below 0.75. Basins connected (0/300 disconnected). **Kick-graph distance is constant (75.9% pairs adjacent, max 2) and carries zero information about barrier height**; barriers < 3% of cost range. |
| M-E | block interrupted | LKH α ≠ L-ME-001's MST formula (dense 1-tree, BestPi, Beta ancestors). E-ME-001's AUC comparison invalid as stated. Not yet written up. |
| M-F | block complete (parsers) | **LKH trace parser defect is programme-wide**; R1 n_trials/anytime columns VOID; harness `_parse_anytime_lkh` latent defect. **"Age is not a state variable"**: power law α≈1.46 beats age in 0/8 held-out runs. |
| M-G | block complete | Sobolev line retracted; **T-MG2-001(4) LB(y)=2Σy+Σmin(r_e,0) valid for every y**; **degree-2 LP integral in 700/700 but = OPT in only 14/700 → gap is the subtour gap**. |
| TOOL | drop 3 | 84-green selftest; tourio/exact/altstruct/lpmatrix/local/enumerate usable. Two LP bugs found and fixed (missing far-tour row; only 1 of 3 triangle rows). |

**Systemic observations for the next Lead.**

1. **The single most valuable output this round was corrections, not theorems.** Three
   independent trace/probe defects (LKH trace regexes, enumtours directed counting,
   descent gain tolerance) had silently produced *plausible* numbers. Every one was
   found by a successor re-deriving rather than trusting.
2. **Two Lead claims were wrong** (m=2 overlap formula; "two decompositions") and were
   caught by route labs. Both conclusions survived; both arguments died. The audit
   template must therefore treat the *argument*, not the conclusion, as the object.
3. **Selftests that encode a mistaken identity pass reliably.** `len(set(decs))==2**z`
   and the LP that was "optimal at δ=n" are the same failure: the test was derived from
   the same wrong belief as the code. Only an independent quantity catches it.
4. **The n≤10 landscape is not a rugged landscape.** Funnels, unimodal convex
   instances, connected basins, sub-3% barriers, constant kick distance. Any theory of
   TSP search difficulty must explain why difficulty appears at large n while the small-n
   landscape has none of the expected structure — that is now the sharpest open question
   in the programme, and it directly threatens the F3 fusion premise ("landscape-based
   search control").
5. Threads still open: M-E's α work unwritten; M-A's superposition obstruction;
   M-B's β*=√2 splice gap; M-G's dhk_exact (invalid, unused); the m≫20 testbed for the
   joint-entropy question; route V has never run a formal audit.

## 2026-12-02 — M-E resolved: the reviewer was right, and the sign reverses

External review EXT1-03 asked whether the "α" used in E-ME-001 was the real LKH
α. Answer, from an instrumented LKH dump (vendor untouched):

- The α the search uses comes from the **last dense post-ascent 1-tree**
  (`Sparse=0` at berlin52 call 240, eil51 284, eil101 293, pr1002 1845),
  consistent with FreeCandidateSets + the dense recompute before
  CreateCandidateSet. Those trees are generally NOT tours (Norm 0/8/24/120).
- On every non-leaf pair, **α = γ (MST forcing sensitivity) exactly**:
  2550/2550, 2450/2450, 9900/9900, and 1001000/1001000 on pr1002 — 1,006,900
  pairs, zero exceptions, integer equality. The only deviation is the O(n) star
  around the special leaf, where LKH uses the extra-edge cost.
- **L-ME-001 is therefore conditional, not refuted**: correct on non-leaf pairs,
  with an explicit O(n) leaf-star exception. The unconditional 2026-12-01 claim
  is withdrawn.
- Re-measured AUC (optimal vs non-optimal edges): α 0.9927 / 1.0000 / 0.9974 /
  0.9998 vs Δ 0.9913 / 0.9996 / 0.9968 / 0.9997 vs length ≈0.98 vs reduced cost
  0.48–0.56. **α ≥ Δ on 4/4**: the original "AUC 0.980 (Δ) > 0.964 (α)" does not
  survive and the sign reverses; but all three duals sit within 0.002 AUC, so
  the honest reading is "interchangeable", not "new score wins". E-ME-001's
  F3 conclusion is retracted; the new F6 table replaces it.
- T-ME-001's proof is repaired (e ∈ H ⇒ H feasible for the constrained minimum).
- T-ME-002 now states query costs honestly: binary lifting O(n log n) build /
  O(log n) query, HLD O(1) query, but the full per-edge sweep is **O(n²)** in
  query count and never O(n) overall; LKH's own O(n²)/O(n)-space propagation is
  the better engineering choice.

Self-caught error worth keeping: the first Δ run fed LKH's UNROOTED π into the
ROOTED forcing formulas, producing a false Δ ≈ 0.48. **Each score must use its
own native dual.** This is the fourth "same quantity, different convention"
trap this round (after slack vs equality LP normalisation, directed vs
undirected counting, and marginal vs joint entropy), and it is now the single
most common error mode in the programme.

Consequence for fusion F1/F2: the "certified edge filtering" and "membership
score" directions cannot be justified by "our score beats α". A dual-derived
score is interchangeable with LKH's α at these sizes; any real gain must come
from somewhere else (geometry, ensemble statistics, or joint constraints).

Not done: STEP 5 (subtour-LP / C-ME-001), and measuring α on the same 32
n=9–12 instances as Δ. Both are the M-E successor's first items.

## 2026-12-02 — TOOL MVP complete; Lead-side verification and two caveats

`tsp/mathtools/` is now an 8-module toolkit with `selftest` at **112 checks,
0 failed, 3.3 s** (Lead re-ran it independently: exit 0, same numbers).
Modules: tourio, exact, altstruct, lpmatrix, local, enumerate, dual, refdiff.

Lead-verified by hand:
- `refdiff`'s **composite counterexample** is real and is the first concrete
  instance of the EXT1-09 phenomenon in the programme: n=9, T cost 66, R cost 61,
  gap 5, symmetric difference of 8 edges with two degree-4 vertices (3 and 6) and
  two trails whose gains are +2 and +3; neither trail alone yields a tour; the
  joint flip gives 5. This is the "single moves cost more but combine to a lower
  cost" structure the review asked for, now pinned in a selftest so a regression
  is caught.
- `dual.py` reproduces eil51 bound 422.489 vs 426 = 99.18 %.

Two caveats recorded for the next Lead:

1. **The composite instance is a refdiff/EXT1-09 exhibit, NOT an instance where a
   3-opt-local tour is non-optimal.** Lead check: T is not 3-opt local (min cost
   among k≤3 neighbours is 62 < 66). Do not cite it as a local-search
   counterexample — L-MA-003 already has the correct minimal witnesses.
2. **`dual.certified_exclusion` is a proof only for n≤9**, and the natural rule
   rc(e) > UB − LB is UNSOUND (the toolkit's own checker refutes it). Above n=9
   the function returns *candidates*, not certificates. M-E must not cite
   "certified exclusions" at larger n, and neither may fusion F1.

Standing requirement adopted: **every published δ* in this programme must carry
a `lpmatrix.verify_witness` result (local=True, optimal=False, metric_ok=True)
in the same table.** Two of the toolkit's LP bugs (a missing far-tour row that
let δ grow to the cap; one of three triangle rows per triple, which certified
non-metric solutions as "metric") were caught only that way, and both produce
tables that look *better* than reality.

## 2026-12-02 — M-F block 3: EXT1-06 closed, and a mechanism survives

All four external-review items for M-F now have records.

**1. Entropy proxy resolved with a proof, not just numbers.** H_marg ≥ log m by
subadditivity, hence **N_eff = exp(H/n) ≤ m always**, with N_eff/m ∈ [0.247,
0.743] measured on 111 exact ensembles. So the marginal proxy can never
overstate diversity the way the earlier text implied; the correction to D-MF-002
and C-MF-002(c) is a proved inequality, not a fitted warning. Also: m = 1 rows
(90 of 111) are vacuous (H_marg = 0, N_eff = 1) — in generic small Euclidean
instances the whole question is trivial, consistent with M-C's m-distribution.

**2. Mechanism, pre-registered then tested.** Of three candidate mechanisms for
the decay, one survives and two are refuted:
- M-a (record process / extreme value, gain ∝ 1/t): **SURVIVES** on pr2392,
  slope −0.91 [−1.24, −0.61] over 185 events.
- M-b (defect saturation): **premise refuted** — 16/16 pr2392 and 16/16 c1k runs
  have ZERO improvements after T/2; the last improvement lands at 3–17 % of the
  budget. The "t^(−1.5) decay" is a transient fit, not a tail law.
- M-c (constant perturbation information ⇒ flat hazard): **REFUTED**, α 1.46–1.55.

**3. Information geometry of ensembles (E-MF-006).** Optimal sets are information
clusters at 34–46 % of the random-tour null. **LKH elites are information-SINGULAR**:
all 9 u1k and all 24 c1k delivered tours are edge-identical, d_inf = 0; pr2392
within d_inf ≤ 40. This is the cleanest statement yet of why single-solver
ensembles cannot substitute for the optimum set, and it strengthens M-C's
four-distribution warning with a distance measure rather than a frequency
argument.

**4. Scope discipline.** Both records now open with a binding scope paragraph
(config, families, T, seeds, held-out split) and effect sizes with paired 95 %
CIs; everything is labelled numerically-supported, never "law".

**Implication for fusion F3 (landscape-driven control).** M-D found the n≤10
landscape is shallow and funnelled; M-F now finds that at n=1000–2392 the search
stops improving by T/2 in every run. Together: the decay is not a rugged-landscape
metastability effect, it is a record-process effect with a hard floor. A control
mechanism keyed on "remaining improvement potential" has nothing left to act on
after the halfway point at these budgets — which is consistent with R1's refuted
"scheduling buys quality" result, now with a mechanism.

**Blocked for the successor:** (a) hazard selftest cannot calibrate Δ(age) on
real traces because its aging generator is itself a power law — the age
refutation rests on the real cells only, which is stated; (b) M-b's defect
measure needs a per-trial tour hash, i.e. a patched LKH — outside M-F's write
scope and worth assigning explicitly; (c) exact ensembles at n ≥ 16 time out.

## 2026-12-02 — repository rule: push at the end of every research round

User-mandated. Written into two places so it cannot be missed:
- `AGENTS.md` (new, repo root) — the binding operational rules, which every agent
  session loads automatically;
- `research/MATHEMATICS_PROGRAM.md` §7 — the persistence rules, sixth bullet.

The rule: a round is not finished until its commits are on `origin/master`.
Procedure: triage any killed-agent partial writes → `git add` research/tsp with
the heavy paths excluded → commit naming the round and headline results →
`git push origin master` → confirm `git status -sb` has no `ahead` marker and
`git log --oneline origin/master -1` is the new commit → record the pushed hash
in this log.

Round 2 was pushed as `f1fb19c` (4919eed..f1fb19c) on 2026-12-02, 27 commits.

## 2026-12-03 — Round 3 archive receipt (Asia/Shanghai)

The closing research commit `095ddb81e9f82e9e4ce17fccdd0bed4f5e561b0e`
was pushed to `origin/master`. The actual advertised GitHub ref (`git
ls-remote`), remote-tracking ref and local HEAD all agreed after the push;
the branch was not ahead. This receipt is separate so it records the actual
research hash, not a self-referential placeholder. Round 3 started at
`eea38e6`; its initial files were incorporated during the concurrent branch
advance, including `c6c3730` and the `0ca96e3` partial TOOL carry-over. The
closing commit isolates the remaining Round 3 research and did not stage or
rewrite any concurrent Round 4 outputs.

The [Round 3 index](../INDEX-ROUND3.md) leads to the 10 route handoffs, four
scoped audits, and dependency registry. Main results: fractional exact covers
characterise which remote-tour comparisons local inequalities imply;
fixed-field joint 1-tree forcing is supermodular with exact rollback, but
reoptimising prices can lose that property; equal-cost kicks can descend to
different attractors. A guarded overlay example has a 104 completion from
108 and joint-only branch certification, with the visited count falling from
73 to 47 on matched tiny controls. Exact artifacts, independent reruns and
114 toolkit checks plus 8 targeted tests passed. No equal-budget superiority
to LKH3/EAX, timing speedup, or VRP transfer is established by Round 3.

## 2026-12-03 — repository diet and the data policy (user directive)

User directive: the repository had accumulated too much; add `data` to
`.gitignore` keeping only summary tables; clean the GitHub repository's
accumulated history; keep the repo as small as possible; and make the
"push at the end of every round" rule part of the project rules.

What was done:

1. **Rule** — `AGENTS.md` gained §1b (data policy: summaries in git, raw data on
   disk) and §1c (round-completion checklist, six binding items ending with a
   remote-verified `git ls-remote` check). The pre-existing §1 push rule is
   unchanged.
2. **Untracked** 3 232 data files (50.6 MB): `tsp/routes/*/data/`,
   `research/agents/*/data/`, `data/analysis/{runs,coverage}/`, `data/runs/`.
   The dataset of record (`data/raw/tsplib/`, 10 MB with per-instance sha256 in
   `INDEX.json`) stays tracked so the repository remains self-contained.
3. **History rewritten** with `git-filter-repo --invert-paths` over the same
   five path globs; `origin` re-added; force-pushed and verified against the
   remote (`git ls-remote origin master` = local HEAD).
4. **Sizes**: pack 62.1 MB → **15.6 MB**; `.git` 97 MB → 17 MB. Tracked files
   6 118 → ~3 000.
5. **Data on disk preserved**: filter-repo's hard reset deletes files that were
   tracked in the old HEAD but absent from the new one, so the previously-tracked
   data was restored from the pre-rewrite bundle. Current disk state: route data
   685 MB (untracked), `research/agents/R4/ev/data` 31 MB (restored),
   `data/runs` 41 MB, `data/analysis/*` 6 MB. Backup bundle:
   `/tmp/lkh3-backup/repo-full-1001.bundle` (74 MB, all pre-rewrite refs).

Caveat recorded for successors: any clone made before 2026-12-03 has the old
history; it must be re-cloned, not merged.

## 2026-12-03 — repository rule: opencode subagent channel, max 8 in parallel

Pushed hash `949942a` (`AGENTS.md` §5). User directive: every dispatched
subagent goes through the opencode model channel
`cc-switch-open-code-go/deepseek-v4.1-flash`, **not** `wb2api`; never fall back
silently; and no more than **8 opencode children in flight at once**, batched in
waves, across `subagent`, `subagent_fork` and `workflow` fan-outs.

Route verified the same day with a one-line smoke test (`provider-probe`
returned `OK-OPENCODE-PROVIDER`). Reasoning effort ids on this route: `off`,
`high`, `max`.

## Round 5 block 1 — Adaptive Combinatorial Coarsening (2026-12-03)

Opened 12:00, block closed 13:10, checkpoint pushed at `52cd40d` ("Round 5
checkpoint: ACC opening block"). Ten routes, two waves, eight live at a time on
`cc-switch-open-code-go/deepseek-v4.1-flash`; one advisor consultation on
`openai-codex/gpt-6.2-sol` (1 of 5 used).

Headline: the exact-ground-truth horizon of the programme moved from `n ≤ 10` to
`n ≤ 16` with arbitrary lock sets (`coarsen.locked_min_ports`, validated 800/800
then 1200/1200 adversarially by an independent auditor); the compressed-space
question was found to have *three* different answers (`FIX`/`CONTIG`/`ORDER`)
with two exact solvers and one non-closure; and four method families were closed
with evidence rather than intuition. Three of the Lead's own published claims
were refuted during the block (two by the auditor, one by the advisor) and
corrected in place with correction histories, which is the intended failure mode
of this programme. Final hash recorded after the closing commit.

Round-5 block 1 final hash: `05c16a694bd6d786318dd665c9d7bc45f0253755` (pushed to origin/master).
Verified with `git ls-remote origin master` at close.

Round-5 block-1 **true final hash**: `927e3ec` (supersedes the `482c251` line
above, which was recorded one commit early). Pushed and verified against
`git ls-remote origin master`; working tree clean.

Route closure at the block boundary: **A1, A2, A4, A5, A6, A7, A8, A10 delivered
records; A9 delivered a partial block with an explicit "untrusted numbers" refusal
(correct behaviour) and one inferred counterexample; A3 (two launches) produced
code in `tsp/routes/r5_a3/` but no records — the contiguity/ports work was
absorbed into `D5-AUX-001`, `T5-A2-001` and audit findings 4–5, so A3's block is
superseded rather than lost, and a successor must read those three before
re-running anything on block compression.** Not started: the frozen test suite and
any equal-budget LKH comparison — Round 5 made no solver-performance claim.

Round-5 addendum (2026-12-03 14:45): A3's second launch finished after the block
was nominally closed and delivered 7 records, so the block-closure note that A3
was "superseded" is itself superseded. Its independent re-derivation of the
two-space split, the exact `S1`/`S2` gap frequency, the fact that loss is **not**
monotone in block count (60/60), and the proof that local loss estimators are
blind all stand as Round-5 results and are indexed in `INDEX-ROUND5.md`.

Round-5 block-1 **final hash (supersedes 927e3ec and 482c251)**: `a880829`.
Pushed, `git ls-remote origin master` matches `git rev-parse HEAD`, working tree
clean. All ten routes + the advisor consultation are closed.

## Round 6 block 1 — Cross-domain algorithm mining and transfer (2026-12-04)

Opened 12:20, block closed 14:25. Twelve domain routes in two waves (B1–B8, then
B9–B12), plus S1 (instance structure) in wave 2, S2 (synthesis) and AUD6 (audit)
in wave 3. All on `cc-switch-open-code-go/deepseek-v4.1-flash`, one live agent per
route, never more than 8 in flight.

Pushed hash: `40a97651028e39e64f45f4bac06d364c80e83843` (verified with
`git ls-remote origin master`).

Headline: 182 technique profiles, 37 hypotheses, 12 domain reports, 44 instance
features and a 179-row feature table, 6 synthesis documents, a 38-row independent
audit. The documents de-duplicate to **96 substantially distinct mechanisms** —
**21 grounded**, **9 live**. The user's ≥100 target is not met on a defensible
count, and the phase report says so.

The block's structural finding is that cross-domain mining is much better at
*closing* lines than at *grounding* new ones: the five organisation modules
(`MERGE`, `COARSE`, `COMPRESS`, `RESTORE`, `RESTART`) hold 46 candidate slots and
4 grounded records, with `MERGE` at zero. Twelve lines were closed with evidence,
three of which the programme had listed as open (intermediate-maturity
reduced-cost fixing; PathFinder present congestion; "trial cost ∝ changed
region"). The selector diagnostic came out below the seed-noise floor (196 ppm vs
several hundred to several thousand), so selection cannot be validated with the
current library.

Five directions are funded for block 2 (≈150 CPU-min plus 2–4 engineering days of
instrument): a-posteriori budget allocation (B4), history memory (B6+B8),
odd-trail bottleneck rip-up (B6), the null gate (B9), and configuring LKH rather
than selecting on it (B10) — plus one deliberately organisational experiment the
scores do not select, tour alignment (B5), because `MERGE` has zero grounded
records.

Process notes worth keeping. (1) Three routes died at startup with no output and
were relaunched with an incremental-write instruction; all three then delivered.
(2) The charter's scoring formula was applied inconsistently by 51 of 182 records
and three surfaces implied three different top-5s; fixed centrally by
`scripts/round6_priority.py`, whose table now supersedes every per-record
priority field. A formula in a charter is not a formula in a record unless one
script owns it. (3) B7 raised an integrity alarm on `d1291.tour`; the second-party
rule refuted it (`scripts/verify_reference_tours.py`, 22 tours, 0 problems apart
from the disclosed `d18512` +6), so it was retracted rather than propagated. (4)
Two of the block's own claims were corrected in place with correction histories
(B6's "α is the present price"; B9's "constant-offset artefact"), and B10's
self-contradicting run count is being reconciled.

No solver-performance claim was made in this block, and no equal-budget LKH
comparison was run.

Round-6 addendum (2026-12-04 14:35): B10 reconciled its selector diagnostic after
the audit. Final numbers: 195 meta.json rows → 132 with verified cost → 56 cells;
`eax_lkh_overlap = 1` withdrawn (string-join artefact; real overlap 3 cells, 2
instances, single-seed); 0 cells contain the full {default, QUADRANT, EAX}
library; ideal gap **195.9 ppm** against a leading-pair seed floor of **987–2 649
ppm** (ratio 0.07–0.20). The conclusion — selection is below the noise floor and
cannot be validated with the current library — is unchanged and stronger.
Addendum recorded in `research/transfer/PORTFOLIO_ROUND6.md` §8.

---

## Round 7 — Phase 2 opens: AMSO prototypes A–D (2026-12-07)

**Pushed hash:** `5babb89` (`git ls-remote origin master` verified against
`git rev-parse HEAD`). Base `b1b3a28`. Phase report
`reports/round7-phase-report.md`; index `research/INDEX-ROUND7.md`.

**What was asked.** The user's Phase-2 brief: build AMSO — compress stable local
structure into ported path fragments, solve the coarse problem with mature exact
methods, expand, refine — as ten parallel routes (A1–A10) with four prototypes
(A reversible compression, B exact fragment order+orientation DP, C multi-solution
consensus, D the full loop, standalone and LKH-hybrid), and produce code,
reproducible experiments and conclusions.

**What was delivered.** The three prototypes that make the hypothesis falsifiable
plus the loop, seven records, and one clean mechanism-level outcome:

* `D7-A1-001` — fragment system with ports and the exactness identity (★):
  `c(expand(π,o)) = Σ int(F_i) + Σ conn`. Two corollaries: the fragment class of a
  tour always contains that tour; the only losses are the supernode relaxation
  (measured gap 0 on the incumbent's own order) and heuristics above the DP ceiling.
* `E7-A1-001` — compression accounting: frozen length 0.71→0.98, arrangement space
  smaller by 414–8462 bits, 15 cells.
* `ALG7-A5-001` — exact subset DP over (mask, last fragment, last orientation),
  validated against *all* `(m−1)!2^m` arrangements; cost model at n=1000: m=8
  14 ms, m=10 92 ms, m=12 559 ms, m=16 ~33 s.
* `E7-A5-001` — **the decisive result**: on five converged LKH tours, three
  fragment sources (`inc`, `rand`, `disp`), `m ∈ {4,8,12}`, the exact optimum of
  the fragment class equals the incumbent in **45/45 cells** (0 ppm). Positive
  control: after a double-bridge damage, cutting at the `k` longest edges and
  solving exactly recovers **1.000** of the damage in 15/15 cells at k=8, so the
  zeros are a property of the class, not of a broken instrument.
* `E7-A3-001` — a K=5 consensus is degenerate exactly where it is affordable:
  at 10 s the five seeds return the *identical* tour on u1k/c1k/pr1002 (m=1, no
  freedom); at 2 s on u1k the consensus has m=57 fragments (past the DP ceiling)
  and costs K×B to build, i.e. it needs a 5× speedup to break even; at 1 s on
  n=1000 LKH emits no tour at all.
* `ALG7-A9-001` + `E7-A9-001` — the loop, end-to-end budget accounting, 80 dev
  arms: **0 wins, 51 ties, 2 losses, 11 DNF** (both losses on one cell, +30.2 ppm). The `cons` arm
  DNFs 11/16 because the ensemble is paid for inside the budget it is meant to save.

**The scientific conclusion.** Compression is exact and therefore inert as a
*re-optimiser*: it cannot add information the incumbent lacks, and LKH's 5-opt
local optimality already dominates block reordering at every size the exact DP can
afford. That is the same mechanism as R2's 0 ppm and E5-A5-001's 0/17, now stated
as a theorem-shaped corollary and measured at n up to 1002 with exact optimality
rather than heuristics. The mechanism's live form is as a **repair operator** (the
positive control: 1.000 recovery of a 3–16 % damage at 14 ms), which the next block
should measure against LKH's own kick+local-search.

**Route honesty / capacity.** The user capped live subagents at **3** mid-round.
Of ten briefed routes, four produced quotable numbers (A1, A5-by-Lead-DP,
A3-by-Lead-census, A9) and six produced none: A2 (2-opt check fails), A3
(selftest did not finish), A4 (died at the context limit, no selftest entry point),
A5 (its DP reports a value its reconstruction does not achieve — instrument
failed), A6 (Held–Karp walk raises), A7 (`extmin` unsound vs a permutation oracle),
A8 (tool green except one power property, but no mechanism×class table possible
with 3 instances), A10 (never launched). Each is documented in `INDEX-ROUND7.md` §4
and in the route's own REPORT/HANDOFF. This is the round's main weakness and it is
capacity, not science: the three routes that finished are the three whose answers
the round needed.

**Instrument lessons worth carrying.** (1) A DP whose value is checked only against
its own arithmetic is not checked: two independent implementations each reported a
value their reconstruction did not achieve (closure against the wrong start
orientation; walking another run's parent table). Every DP here now asserts
`value == identity == expansion`. (2) A mechanism that returns zero everywhere must
be shown to return nonzero when an improvement provably exists; the double-bridge
positive control is that instrument and should be standard for any future
"compression" or "repair" claim. (3) The dev set is too easy for this question:
u500 and c1k converge inside 3–7 s, so most equal-budget cells are two LKH runs
tying. A discriminating test needs n ≈ 5 000–20 000 at 2–5 s, which the host's
1–3 GB of free RAM did not allow.

**Protocol compliance.** Dev split only; frozen test untouched; no BKS or reference
tour entered any solver or any fragmentation decision; single core; seeds and
budgets recorded; every tour in every table passes `harness.check_tour`; primary
metric `cost_at_budget` reconstructed from each arm's own timestamped trace, with
both arms under the same grace. No record promoted to reviewed; no `AUD-V-7-*`
exists because A10 never launched.

**Round-7 correction push:** `358c8d0`. The equal-budget tally sentence in
`E7-A9-001` (and the three surfaces quoting it) said "53 ties/DNF, 1 loss"; the
per-arm table was right and the sentence was wrong. Corrected to **0 W / 51 T /
2 L / 11 DNF over 64 arm cells**, both losses on c1k B=5 seed 1. Correction
history appended to the record; verdict unchanged.

**Round-7 addendum — A5's instrument is unsound, not merely inconsistent.** Its
final selftest (after the route's last edit) reports **15 failures of 30 systems**,
all `bruteforce costs X != claimed Y` with **Y < X** (6 954 800 arrangements
enumerated). An under-estimate cannot be a parent-walk defect: the transition set
admits something infeasible. The likely cause — start-orientation seeding indexed
on the flat `2*i+o` axis versus the closure term `C[:,:,start,0]` and the
`open_cost` self-loop ban — is written up in `ALG7-A5-001` "Instrument status".
Consequence for the round: none (no number was ever taken from it; the Lead's
independently validated DP carries `E7-A5-001`). Consequence for the next block:
`segdp.py` must not be reused, even as a heuristic, until its selftest is green;
the fix is a few lines in the seeding and closure.

**Round-7 addendum — correction of the addendum above.** The addendum asserted that
A5's DP "under-estimates the true optimum in 15/30 systems … it is *unsound*" and
proposed the start-orientation seeding as the cause. **That inference is
withdrawn.** A three-way cross-check on Lead-built systems shows
`a5.solve_exact == a5.solve_bruteforce == reference.exact_arrangement_dp ==
reference.brute_arrangement` (n=40 m=6 → 2 153 840; n=37 m=7 → 1 139 314; n=12 m=6
→ 513 966; every arrangement valid), and 20 further random systems (m = 2..8,
single-node fragments included) agree in **20/20** — 23/23 total. The selftest's red
state is therefore a defect in the `orient` convention at the `tourlib` boundary
(`orient` read **by position**, and a `0/1` vector treated as `±1`, so every
fragment is silently reflected) on `solve_bruteforce`'s read-back path, not an
unsound DP. Route A5's own diagnosis says exactly this and is appended to
`research/routes/R7A5/REPORT.md`.

The general lesson, now written into `ALG7-A5-001` and the phase report: an
assertion that fires tells you *that* something is wrong, not *which* side; a sign
in a comparison printed by a failing self-check is not a diagnosis. The route still
quotes no numbers (its selftest is red, and the charter requires green), but the
next block should **fix and keep** `segdp.py` — after the boundary fix it is a
faster drop-in for the reference DP inside the AMSO loop. `INDEX-ROUND7.md` row A5
was changed from "instrument unsound" to "instrument unvalidated (selftest red,
arithmetic cross-checked green)"; row A7 was softened from "instrument unsound" to
"instrument unvalidated" for the same reason (the Lead verified neither).

**Round-7 addendum — A3's instrument came back green, and the census is reproduced.**
After the table was closed, route A3 fixed seven defects in
`tsp/routes/r7_a3/consensus.py` (the hang was a loop over isolated vertices in
`_chains`; also chain-walk endpoint handling, cycle closure, `set.intersection` on a
`frozenset`, `coverage`'s closing-edge charge, the reversal edge count — **4**
undirected occurrences, verified exhaustively over all start/length pairs rather
than assumed to be 2 — and a brute-force path enumerator that omitted length-1
paths and double-counted directions). Its selftest now reports **0 failures**
(verified by the Lead).

Lead cross-check against the independent implementation used for `E7-A3-001`
(`amso.cut_frozen_from_tours`), on both census cells:

| cell | A3 frozen edges | A3 m | A3 frozen frac | Lead frozen edges | Lead m | Lead frac | symmetric difference |
|---|---:|---:|---:|---:|---:|---:|---:|
| eil101, K=5, 10 s | 89 | 12 | 0.8617 | 89 | 12 | 0.8617 | **0** |
| u1k, K=5, 10 s | 999 | 1 | 0.9985 | 999 | 1 | 0.9985 | **0** |

So the census in `E7-A3-001` is now triangulated: two independent implementations
agree on the frozen subgraph, the fragment count and the frozen fraction, on the
diverse cell and on the degenerate one. The numbers themselves are unchanged (they
were produced before the fix); what changed is their status from "one
implementation" to "two".

Surfaces corrected: `INDEX-ROUND7.md` row A3 (unverified → **validated**),
`R7A3/REPORT.md` (the "unverified source" bullet and its stale "Next block" text),
`E7-A3-001` owner line plus a `Correction history` block, and the phase report
§1/§5.1. The route remained under the 3-agent cap throughout: no LKH runs, no
`unfreeze` cell, no `X7-A3-001`; the planted-localisation unit inside the selftest
reports a **20/20** hit rate, which is a synthetic unit check and not a dev result.

**Round-7 addendum — Prototype C part 3 (wrong-compression recovery) measured, and
a Lead-instrument defect fixed.** The recovery cell (`tsp/routes/r7_a9/unfreeze_cell.py`,
numbers in `tsp/runs/r7_a9/results/unfreeze_cell.{md,json}` and
`unfreeze_cell_eil101.txt`) is now recorded in `E7-A3-001` "Part 3". Two results:

1. **Where a wrong compression could exist, it does not.** A wrong freeze needs a
   diverse *and* decent ensemble. u300/u500 converge to the same tour at 1 s, 2 s and
   20 s (5/5 identical → consensus = whole tour, m = 1); u1k/c1k emit no tour at 1 s;
   only eil101 has a diverse ensemble, and there the un-unfrozen compression already
   returns the optimum.
2. **Node-granular unfreezing and the exact coarse solver are mutually exclusive.**
   `unfreeze` releases a fragment's interior, so one split costs `k − 2` fragments;
   with m ≤ 16 the released mass is ≤ ~14 nodes. Measured: eil101 m0 = 12 →
   `headtail` m = 96, `budget 0.01` m = 45 (every policy overshoots on the first
   split); degenerate cells m = n. Design fix named: block-granular unfreezing with
   a fragment-count budget, or a heuristic coarse solve afterwards — neither measured.

Instrument defect found by building the cell: `reference.exact_arrangement_dp`'s
`m == 1` branch indexed the matrix 1-based and dropped the closing edge. It never
reached an accepted tour (the loop re-measures every expansion with `check_tour`),
and a regression test is now in `reference.selftest` (0 failures with it).

## Round 8 — strong-solver baselines + Suffering-TSP co-failure library (M1+M2)

**Pushed:** `7be1550` (2026-12-07). Base `990ca3c`. User brief titled this
"Round 7"; repository numbering continues at 8 because the committed Round 7
(AMSO) is closed and frozen. No Round-7 ID was reused.

**M1 — baselines.** Built LKH-2.0.12, LKH-3.0.15, Nagata GA-EAX 1.0,
GA-EAX-restart and Concorde 03.12.19 (QSopt 1.0 backend). 47/48 validation
cells reproduce the published TSPLIB optimum; the one skip is original GA-EAX
at n=2392 (O(n²), no cutoff). Provenance, tarball/binary hashes and parameter
semantics: `research/routes/R8M1/PROVENANCE.json`. Concorde's official QSopt
download is gone (404, no Wayback snapshot); the preserved 64-bit archive is
committed under `vendor/solvers/qsopt64/` and the exact values are independently
re-verified.

**M2 — exact library + classification.** All 200 Suffering-TSP instances
(n=128…221) were solved to proven optimality by Concorde (200/200, 1 612 s;
`research/routes/R8M2/optima.json`). 15,200 equal-budget cells at 0.1/1/10 s
with five seeds, plus a 250-cell 60 s hard/control stage. At 10 s, LKH-3 multi
is optimal in 91.2 % of cells, GA-EAX-restart in 74.6 %. The five both-hard
instances (`eax_70_101`, `eax_91_105`, `eax_22_90`, `eax_55_91`, `eax_6_104`)
are **identical** in two campaigns run under different host load (v1/v2
robustness check). At 60 s the common-failure set is empty on the subset; what
persists is complementary hardness: `lkh_13_89`, `lkh_19_97`, `lkh_44_95`
(LKH 0/5, EAX 5/5) and `eax_10_101`, `eax_11_109`, `eax_12_103`, `eax_70_101`
(EAX 1/5, LKH 5/5). LKH's `CROSSOVER=EAX` executed in 113 of 3,000 genetic
cells (3.8 %); the gain over single-run LKH (74.2 % → 91.2 %) comes from
restarts/merging, not crossover.

**Next:** M3 should study the complementary pairs, not a non-existent common
core: compare the successful solver's tour with the proven optimum, locate the
first divergent edge, and test candidate-set injection as a diagnostic. The
five 10 s co-hard instances remain the object for budget-limited failure.

### Round 8 follow-up — independent audit and symmetric budgets

**Pushed:** `551ede6`. The independent audit (`research/routes/R8AUD/REPORT.md`)
returned FAIL on fairness and claims. Fixed in this follow-up:

1. **Symmetric 85 % budgets.** Added `eax-restart-85` (killed at 8.5 s for a
   10 s nominal cell, same as LKH's internal limit) and reran 3 000 cells plus
   125 60 s cells. Primary 10 s optimal rates are LKH-3 multi 0.912 and
   `eax-restart-85` 0.696 (the 100 % EAX arm, 0.746, is now a sensitivity
   bound). Calibration (`R8M2/budget_calibration*.md`): LKH 100 % vs 85 %
   changes 3/100 cells better, 2 worse, 95 equal; EAX 100 % vs 85 % is better
   in 31/100 and never worse. The five-instance 10 s both-hard set is
   unchanged; the 60 s common-failure set is still empty.
2. **Per-instance table corrected** to the committed v2/EAX85 classification.
3. **1 s counts corrected**: 48 both-hard (43 `eax_*`, 5 `lkh_*`).
4. **Denominators**: `summary.md` now reports optimal rate over all attempted
   cells and over valid (verified) cells; at 10 s they coincide.
5. **Acceptance rule clarified**: process wall may exceed the deadline for
   shutdown/merge, but a tour is accepted by its file mtime; `over_budget`
   means the tour itself was late.

Audit verdicts remain recorded as issued; the Lead response is
`research/routes/R8AUD/LEAD_RESPONSE.md`.
