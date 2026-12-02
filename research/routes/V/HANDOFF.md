# HANDOFF — route V (independent math review board)

**Date:** 2026-12-01 17:45 (session closed; fresh Lead next session)
**Owner:** verifier · **Shared task:** task-16 (math review board; was in_progress,
completed on handoff) · previous item task-5 (infrastructure audit) COMPLETE.

## Status
- Infrastructure/protocol audit : DONE first pass. `research/audits/audit-20261201-1715.md`,
  artifacts `research/audits/artifacts-v1/`. Lead has since fixed the main harness
  bugs (time axis/streaming timestamps, rglob+schema audit/report, nint floor, GEO/
  EXPLICIT); **second harness pass deferred by Lead until math-phase measurement
  needs settle**. EAX-label/serial-remeasure items accepted-but-deferred by Lead.
- Math records reviewed so far: R6 note §1.4 (FAIL, see below), struct-stats
  Delaunay counterexample + statistics (PASS, independently reproduced), R1 note
  (AUXILIARY, caveats). No formal KB records were reviewed yet: KB had only
  `D-MF-001` (definition) and `DR-FUSION-000` (plan) at handoff, both unreviewed.
- Running background jobs: none. Nothing to resume.

## Claims reviewed and verdicts
| target | verdict | key point |
|---|---|---|
| `notes/r6-dual-candidates.md` §1.4 + `routes/r6_dual/exp_budget.py` budget model | **FAIL (wrong)** | LKH `TIME_LIMIT` **does** charge preprocessing (`StartTime` before ReadProblem/CreateCandidateSet). Claim that `TIME_LIMIT = B − preproc` gives equal total budget is inverted: it yields total ≈ B−preproc and biases cheap-preprocessing variants upward. Decisive: u5k TIME_LIMIT=1 → wall/CPU 37.4 s with 0 trials; R6's own probe2 c5k: preproc 43.29 s, wall 43.36 s. Fix before M-E uses driver. |
| struct-stats 8-point non-Delaunay optimal-tour counterexample | **PASS** | unique optimum 2448; (3,5) not weak-Delaunay/Gabriel/RNG/β1.5; lens witnesses reproduce. Provenance: existence is classical → downgrade to [LITERATURE/REDISCOVERED]. |
| struct-stats P(non-DT edge) n=8..12, 300 each | **PASS** | re-ran exact RNG stream with own brute force/Held–Karp/Delaunay: rates 0.0167/0.080/0.070/0.0767/0.1133 match their 0.017/0.080/0.070/0.077/0.113. Note multiple optima occur (0.3–1.7%) → records must specify optimal-tour convention. |
| R1 note | AUXILIARY, caveated | §F5 harness claim correct; §F2 "4.08 s ascent at IP=0" mislabels O(n²) candidate generation; fitted n^2.16 law load-confounded; no math promotion. |
| Lead-log numbers | 4/6 untraceable | performance only; Lead will annotate as informal /tmp calibration. |

## Open review queue (next Lead should point V at these)
1. `research/definitions/D-MF-001-improvement-hazard.md` (unreviewed; definition).
   Preliminary reading notes: (a) `N_g` risk-set convention must count a run's
   *final censored* gap correctly (they say right-censored, OK) but pooling runs
   with different `T` mixes different censoring patterns — require per-run T and
   a KM-style estimator or a check that T variation is negligible; (b) "memoryless
   ⇔ geometric" needs trials to be time-homogeneous across *budget* (longer
   budget ⇒ longer tail) — check hazard is estimated at fixed B only;
   (c) seed pairing / independent runs (they use different seeds, OK); (d) the
   Table will need the artifact path. Check C-MF-001 / E-MF-001 when they land.
2. `research/derivations/DR-FUSION-000-plan.md`: planning only, no claims —
   no verdict needed, but it pre-registers F1–F5; use it as review checklist.
3. As records appear: proof-check all `lemmas/theorems/derivations` (claim
   `proved`/`proof-sketch`), counterexample-hunt every `conjectures`/
   `empirical-findings` (adversarial: collinear, cocircular, ties, grids,
   symmetric sets, tiny n exhaustive), check every `[ORIGINAL]` provenance
   (literature/rediscovery), and audit math→`ALG-*` derivation chains + ablations.
   Message Lead immediately on FAIL of any promoted (proved/numerically-supported)
   claim.
4. Deferred harness second pass (only after Lead says math-phase measurement needs
   are settled): verify Lead's fixes (stdbuf timestamped streaming, rglob audit
   counts, floor(d+0.5), GEO/EXPLICIT) on fixtures; re-check EAX protocol when
   final performance measurements are re-run.

## Reviewer tooling (independent of toolsmith's tsp/mathtools — keep it that way)
`research/audits/tools-v1/` (persisted) and live copy `/tmp/v/math/`:
- `small.py` — brute-force all tours, Held–Karp w/ multiplicity + one optimal tour,
  exact weak-Delaunay (per-pair linear feasibility, handles collinear/cocircular),
  Gabriel/RNG/β-skeleton, NN ranks with tie policies, exact segment-reorder DP,
  generators (uniform/collinear/cocircular/grid/jitter/clusters).
- `hk.c` / `hk` — fast independent C Held–Karp (n≤16, cost + #optima + tour).
- `repro_delaunay.py` + `delaunay_stats.json` — the n=8..12 reproduction.
- `research/audits/artifacts-v1/verify.py`, `remeasure.py`, `audit_eax_runs.py`,
  `re_lkh.jsonl`, `re_eax.jsonl`, `re_eax_rep.jsonl`, harness snapshot — infra audit.
Usage: `.venv/bin/python research/audits/tools-v1/repro_delaunay.py` (needs the
venv numpy; compiles nothing — `hk` binary is included).

## Audit IDs
- Infrastructure: `research/audits/audit-20261201-1715.md` (call it AUD-V-000).
- Math passes: use `research/audits/AUD-V-001.md` next (none written yet; findings
  above are in `REPORT.md`). Request: add `Review: reviewed-by-AUD-V-nnn (verdict)`
  to records only after Lead confirms the ID scheme.

## Critical items for the next Lead (act without re-reading everything)
1. **R6/M-E budget model is wrong** (§1.4): fix `exp_budget.py` before any M-E
   performance claim; the "equal CPU" driver currently favours cheap
   preprocessing. No completed comparison exists, so no published number is
   corrupted yet.
2. Harness first-pass caveats remain valid for any performance number (audit
   file): LKH parser time axis (now fixed by Lead — verify), EAX CPU-cutoff vs
   unpaid startup and 50-gen overshoot, 5 recorded EAX cells with wall > B+grace,
   EAX not reproducible at fixed seed under load, LKH preprocessing load-sensitivity
   (22→41–50 s at n=5k), EAX baseline on non-suite u1000/u5000, and 4/6
   lead-log numbers untraceable. These are performance/protocol only; they do
   not affect the math programme.
3. Do not treat aux notes (R1/R2/R4/R6 performance claims) as KB results.
4. Keep V independent of lab code; reproduce statistics on the labs' *exact*
   RNG streams/artifacts where possible (worked well for struct-stats).

---

## Round 3 HANDOFF — 2026-12-02, Asia/Shanghai

**Status:** completed (frozen baseline block only) · **Generation:** agent-13 / V → successor · **Trigger:** requested round close / no more baseline computation

### Current mathematical problem

Separate proved conclusions, wrong arguments, and unreproducible empirical rankings at frozen `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`. Formal claim-by-claim review is [AUD-V-001](../../audits/AUD-V-001-round-2-baseline.md); later edits and AUX proofs are out of this baseline's scope. The historical “none written yet” line above has been superseded; the legacy infrastructure review remains AUD-V-000.

### Established definitions and results / exact proof position

- **MA:** `k=|T\U|` is undirected edge change count. For cumulative distance locality K5/N3 exactness is non-vacuous (five N2 gains sum to twice the complement gain); K6/N4 exactness has 15 checked far equalities in three stabilizer orbits. Positive rows have independent exact dual checks (K6 nonmetric N2 `2/7`, not `1/4`). Strict simple cycles, connected support/single trails and cumulative N_k are separate. Ordered circuits modulo dihedral traversal recover the `2^z` local pairings; their edge-set partitions forget information.
- **MG2/ME:** `P_u` has degree equality and no edge cap; `P_b` has the unit edge cap. Tight means `LB=OPT`; the bound and its saturation rule are exact for the box, so every tight field certifies exactly all optima, not just those for uncapped-dual y. The rooted forced 1-tree exclusion and MST exchange argument pass, not an empirical α/AUC review.
- **MB/MC:** proper exact Euclidean crossing strictly improves by the only legal splice; collinear overlaps need not. Rounded n=4 fixture has unique crossing optimum 9 vs 10,13. For i.i.d. replicas overlap moments are `Σp², Σp_ef²`; covariance for two optima has mixed signs, rank one, and total ordered sum zero. Named T-MB-001(c) and X-MC-001 fixtures reproduced; no rate reruns.
- **MD:** deterministic descent basins are induced-connected by orbit suffixes; strict thresholded best/first maps share fixed points. Reversing in-basin descent proves basin-to-attractor minimax equals attractor-to-attractor and is symmetric after subtracting the higher endpoint. Exact strict convex and collinear cases have direct proofs; full floating landscapes weren't rerun. Aggregates are table reconciliation only (direct edges 17004/21688 for stored finite upper-triangle pairs, not a new directed count).
- **MF:** `H_occ/n=I(tour;uniform sampled edge)` gives the valid effective-count bound; actual baseline grid stats use Bernoulli rather than occupancy sum. Pretrial age resets *after* the outcome. The score rank is inverted, fits/predictions differ, and recorded regressors do not test the marked record process.

### Failed methods and main obstacle

Uniform high-B padding fails (2070 → 2060 by a projected neutral 2-opt); subfamily exactness does not follow from superfamily exactness; EXT's alternating triangles and all-positive covariance are false. MD's published kick is a connected 8-edge difference, not a simple 8-cycle, and symmetrised connectivity is not directed reachability. MF's 32 tracked haz3 traces are all incomplete/event-free (70,009 rows) and actual corrected raw logs are absent from baseline; do not infer either direction of age effect or a validated hazard power law. Most important general obstacle is preserving the same definition in the statement, code, and summary, including signed scores, normalization and sample space.

### Next concrete steps / reviews needed

1. Route owners should preserve IDs, quote rejected phrases and link AUD-V-001 or replacement IDs. No promotion of the audit's new arguments until a successor review. TOOL: fix transition-system naming and orientation-count controls; baseline `_all_tours` counts 10 oriented representatives of five undirected K5 distance-2 neighbours before deduplication. README's odd-trail statement contradicts cyclic alternation.
2. Test MD threshold connectivity against minimax with one keyed n=6 landscape and emit directed and undirected matrices explicitly. Verify a replacement comparative entropy/hazard calculation on jointly validated in-budget trial records and synthetic pretrial clocks. Do not reuse signed NLL or opaque count-only tags.
3. Independent successor should review Round 3 route proofs / AUX separately, not retroactively treat them as part of this baseline audit. No new blanket empirical or literature verdict.

### Must-read evidence and how to resume

Start at [AUD-V-001](../../audits/AUD-V-001-round-2-baseline.md) and [V notebook](../../notes/v-audit.md). Rerun the four exact/bounded commands in the record after `git archive` of the pinned baseline (do not read concurrently edited author files); [structural equalities](../../audits/artifacts-v3/base/base_structure.json), [LP bounds](../../audits/artifacts-v3/base/base_thresholds.json), [geometry/overlap](../../audits/artifacts-v3/base/base_geometry_overlap.json), [table controls](../../audits/artifacts-v3/base/base_aggregates.json). No background experiment remains. Reproduction uses a single CPU (16), thread environment `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`, stdlib except SciPy as a discovery engine for the rationally verified LPs and the requested toolkit companion diagnostic. No comparative benchmarks, solver reference inputs, raw/tour/log outputs or shared edits. Recommend accepting scoped PASS rows, quarantining FAIL clauses, and assigning PARTIAL cases to separate, named future audits.
