# Round 6 phase report — Cross-domain algorithm mining and transfer (CDM)

**Date:** 2026-12-04 · **Lead:** root agent · **Scope:** block 1 (knowledge base,
research map, candidate library, first gates)
**Status:** complete for block 1. No solver-performance claim is made anywhere in
this report, and none was measured.

Read with `research/INDEX-ROUND6.md` (inventory), `research/ROUND6_CHARTER.md`
(the contract), `research/domains/PRIOR_COVERAGE.md` (what earlier rounds closed)
and `research/transfer/TOP50_ROUND6.md` (the ranked screen).

---

## 1. Executive summary

The round asked: *which mature algorithm, from a field that has spent decades on
problems with the same computational shape as the TSP, has a mechanism we have
never tried — and what is the cheapest experiment that shows whether it
transfers?*

**What was produced.** 12 domain routes, one synthesis route, one independent
auditor, and three correction rounds, in one block:

| quantity | value |
|---|---|
| domain reports | 12 (`research/domains/B1…B12`) |
| technique profiles | **182** (`research/knowledge/K6-*`, 15 mandatory sections each) |
| transfer hypotheses | **37** (`research/hypotheses/H6-*`) |
| instance-structure records | 14 (`research/features/F6-S1-*`) + taxonomy + a 179-row measured table |
| registered instance features | 44 (27 of cost class A, i.e. O(n log n) and < 0.1 s at n=10k) |
| audit ledger | 38 claim-scoped rows: 18 PASS, 10 PARTIAL, 8 FAIL, 2 NOT REPRODUCED |
| code instruments added | 6 (`tsp/features/*`, `tsp/routes/r6_b{1,2,5,6,9,11,12}/*`, `scripts/round6_priority.py`, `scripts/verify_reference_tours.py`) |

**The number that matters.** After de-duplication by (data structure, update
rule, invariant), the 219 documents contain **96 substantially distinct
mechanisms**, of which **21 are grounded** in a fetched source or a measurement,
and **9 are grounded, not contradicted by one of our own measurements, and not a
restatement of a line an earlier round closed** (`research/transfer/DISTINCT_COUNT.md`).
The user's target of ≥100 distinct mechanisms is **not met on a defensible
count**; it is met only by counting 27 hypotheses that merely change a regime.

**The structural finding.** The grounded mass sits in `CAND`, `BUDGET`,
`CLASSIFY`, `DECOMP`, `MEMORY` and `PERTURB`. The five modules that would carry a
*different organisation of computation* — `MERGE`, `COARSE`, `COMPRESS`,
`RESTORE`, `RESTART` — hold 46 live candidate slots between them and **4 grounded
records**, one of which is a measured negative. `MERGE` has **zero** grounded
records of any kind (`research/transfer/MATRIX_ROUND6.md` §4).

So the honest headline of block 1 is not "we found a new organisation". It is:

> Cross-domain mining is very good at **closing** lines and at **pricing**
> mechanisms, and it is bad at **grounding** a new computational organisation.
> After 182 profiles the programme still has no grounded merge, coarse, compress
> or restart mechanism — and it now knows why each of the plausible ones is
> ungrounded.

**The five directions block 2 should fund** (≈150 CPU-min of experiments plus
2–4 engineering days of instrumentation; `research/transfer/TOP50_ROUND6.md` §B):
a-posteriori **budget allocation** (H6-B4-001), persistent **history memory**
(H6-B6-003 + H6-B8-001, one experiment), **bottleneck-radius rip-up** (H6-B6-002),
the **null gate** every predictor must pass (H6-B9-003), and **configuring LKH
rather than selecting on it** (H6-B10-002). Section 6 gives the experiment,
control, cost and kill criterion for each; section 7 argues for a sixth,
deliberately *organisational* experiment that the scores do not select.

---

## 2. How the round was executed

Twelve domain routes ran in two waves (8 then 4) on the repository's mandated
subagent channel, one live agent per route, each with a written brief
(`research/routes/B*/BRIEF.md`), a fixed write scope and a record schema. A
thirteenth route (S1) built the instance-structure base in parallel with wave 2.
A synthesis route (S2) then produced the transfer matrix, the distinct-mechanism
count, the top-50 screen, the consolidated hypotheses and a consistency audit; an
independent auditor (AUD6) checked 38 load-bearing claims against fetched sources
and its own re-derivations.

Three things went wrong and were handled, because the handling is part of the
result:

1. **Three routes died at startup with no output** (B3, B4, B8). They were
   relaunched with an incremental-write instruction; all three then delivered.
   Lesson recorded: a route must write each file as it is finished.
2. **The scoring formula was not applied consistently.** 51 of 182 headers
   disagree with the charter formula (a *different* count, 50, disagree with the
   arithmetic printed in their own header — see the Lead note in
   `transfer/AUDIT_ROUND6.md`; the two measure different defects), and some routes
   included `scope`, which the charter excludes. The audit found that three surfaces (record headers, domain
   tables, the knowledge index) implied three different top-5s. Fixed centrally:
   `scripts/round6_priority.py` recomputes every priority from the eight score
   inputs and emits `research/transfer/PRIORITY_CANONICAL.md`, which **supersedes
   every per-record priority field**.
3. **An integrity alarm was raised and refuted.** B7 reported that
   `data/raw/tsplib/tours/d1291.tour` was inconsistent with its coordinates. Per
   `AGENTS.md` §3 it was checked by a second party (the Lead) and **does not
   reproduce**: the tour is a permutation of 1..1291, recomputed length 50 801 =
   declared = published optimum, with 46 distinct edge lengths, not "all edges
   25". `scripts/verify_reference_tours.py` now checks all 22 reference tours;
   only `d18512` is non-optimal (+6, already disclosed). The alarm was retracted,
   not propagated.

Two of the block's own claims were corrected in place after the audit, with
`## Correction history` sections quoting the offending sentences: B6's "LKH's α
*is* the present congestion price" (false: present congestion is a multiplicative
occupancy factor, α is an additive base cost held constant during a trial — the
vacuity argument itself is sound) and B9's "constant-offset artefact" inference
(its probe changes family, start state and n at once, and drops the improving
tail its own artifact records). A third defect, B10's self-contradicting run
count, is being reconciled at the time of writing.

---

## 3. What the knowledge base contains, and how to read it

Every profile fills 15 mandatory sections: origin problem and history; mechanism
and data structure; *why it wins* (the invariant or potential function, not the
reputation); complexity with the constant that matters; implementations with
licence; preconditions and known limitations; which of the 16 solver modules it
targets; whether the whole algorithm or only a mechanism transfers; target
instance families; integration point in LKH or our stack; expected gain and its
physical source; expected cost; the minimal falsifiable experiment; **prior TSP
attempts**; and kill criteria.

Four evidence tags are mandatory and are not interchangeable:

- `[LIT]` — established in a fetched source (with the URL recorded);
- `[DOMAIN]` — demonstrated *in the origin field*, not on TSP;
- `[HYP]` — our conjecture that it transfers, with a falsification condition;
- `[MEASURED]` — we ran it and got this number, with a command and an artifact.

The audit's most useful service was to check the first tag against reality: 18
claims PASS, 10 PARTIAL, 8 FAIL, 2 NOT REPRODUCED. Its failures were not
fabricated citations — every DOI was metadata-only and every licence was verified
live — but **over-strong prose**: a formula printed without its `+1`, an
inference that the probe did not identify, a number reused downstream as
something it was not.

---

## 4. The map

`research/transfer/MATRIX_ROUND6.md` gives 16 modules × 12 technique families,
twice: once over all live records (149 records, 278 module-slots) and once
restricted to grounded records (22 records, 37 of 192 cells = 19 %).

Reading the two matrices together:

- **Coverage is wide.** Every module has at least one live candidate. The load is
  on `DECOMP` (37 slots), `BUDGET` (35), `CLASSIFY` (29), `MEMORY` (27).
- **Grounding is narrow.** 8 of the 22 grounded records are grounded *because a
  precondition failed* — 0 locks, 0/2046 decongestion moves, an estimator that
  picks the worst of 19 partitions, effective resistance that does not rank tour
  edges. A negative about a precondition is a real result, but it is not a
  mechanism to build on.
- **The organisation modules are empty of grounding.** `MERGE` 0, `RESTORE` 1,
  `INIT` 1, `COMPRESS` 1, `COARSE` 1. The 46 live slots in those five modules are
  hypotheses whose cheapest decisive experiment has not been run.

This is the single most important sentence in the block for planning purposes:
the round did not fail to find merge/coarse/compress mechanisms; it found ten,
eight and eight of them respectively, and could not ground a single one in the
time available. That is a statement about the *cost of grounding*, not about the
richness of the source fields.

---

## 5. What the block closed (the most valuable output)

Each row is a line the programme should not spend CPU on again without a new
mechanism argument. The record is the evidence; the last column is what it
forbids.

| line | result | record |
|---|---|---|
| 1-tree reduced-cost fixing, including at **intermediate** maturity | The toehold `#{e ∈ T : r_e > 0}` is **2 edges always**; capped extension is 7–32 % below `c(T)` at every edge; coefficient locks 0/n; all n edges dominated under the weakest dominance test, so no stronger language can lock one | `E6-B3-PROBE`, `K6-B3-015` |
| PathFinder present congestion on TSP | Every tour meets degree capacity 2, so the present term is **move-inert** (every vertex pays the same constant); only the **history** term is new | `K6-B6-001`, `K6-B6-006`, probe 0/2046 |
| "Trial cost ∝ changed region" | After a double bridge + matched descent the dirty region is **0.42 n – 1.0 n**, and it is start-independent | `D6-B7-001` |
| Clause learning / sound nogoods | The strongest cheap sound nogood exists (template clause, three endpoint pairings, exact integer check) and fires **0 times in 2 160 scans** at a mature incumbent — by construction, since `Ω_θ` is empty there | `K6-B8-002` |
| Partition selection by a local loss estimator | A 19-point resolution sweep chosen by the local estimator picked **teeth 2, the worst point** (oracle 19); random Voronoi got 16. Partition quality does not order teeth | `H6-B11-003`, probe |
| Alignment-block crossover | Never beat best-of-8 random blocks (+8 worst on eil101); 4/6 erased by descent | `H6-B11-002`, probe |
| k-server / work-function potentials as a TSP heuristic | The bound is **amortised, not pointwise**; offline k-server is polynomial, so no admissible TSP heuristic follows from this source | `K6-B12-002` |
| Bit-parallel exact window DP at 10⁶ windows/s | Arithmetic refutation: ~10⁸ transitions per window at w=20, i.e. 5–6 orders off | `K6-B12-004` |
| Parallel portfolio at equal total CPU | Loses `k·P(n)` in preprocessing (0.7 s at n=1k, 26.7 s at c5k) | `K6-B12-006` |
| Algorithm selection over the current library | Ideal-selector gap **195.9 ppm**; non-dominated per-cell seed spread **371–4 350 ppm** and a leading-pair floor of **987–2 649 ppm**, i.e. the gap is 0.07–0.20 of the floor; only 3 cells (2 instances, single-seed) have both an EAX and an LKH run, and no cell has the full comparable library | `K6-B10-001`, `K6-B10-011` |
| Coarse reordering / multigrid coarse correction (inherited) | Restated, not overturned: `E5-A5-001` (0/17 optima, p = 1.14e-12) kills the *cluster-reorder-with-fixed-internal-order* move, not every coarse operator | `E5-A5-001`, `K6-B4-002` |
| QEM / progressive-mesh split (inherited) | Restated: a sum of quadrics is a squared norm and cannot represent "free individually, costly jointly" | `E5-A8-001` |

Two of these (row 5, row 6) are *new measurements made this round* and they
matter beyond their own lines: together with `X5-A3-002` they say that **local
estimators cannot choose a partition**, which is the load-bearing assumption of
every decomposition proposal in B1, B2 and B5.

---

## 6. What survived: the five funded directions

Costs are experiment costs; all five need a **shared instrument extension** first
(section 10), which is 2–4 engineering days and is not included in the CPU
figures. Every one of them has a gate that can kill it cheaply.

### 6.1 H6-B4-001 — a-posteriori estimator as a budget allocator (priority 20)
**Mechanism.** Score each tour segment per trial with a defect `η_s`, mark the top
θ (Dörfler), draw the next trials' perturbation sites from the marked set. The
move set does not change; only the drawing law.
**Why it is first.** It is the only proposal that attacks `BUDGET` with a
mechanism that is neither a schedule nor a restart — i.e. it is not the line R1
closed — and it claims fewer wasted trials, not a better tour, so it is
orthogonal to every negative in the prior-coverage map.
**Experiment.** Compute `η_s` on a trial stream and ask whether the top decile
carries ≥ 40 % of subsequent gains. ≤ 10 CPU-min.
**Kill.** If the score is not concentrated, the direction dies for free.

### 6.2 H6-B6-003 + H6-B8-001 — persistent history / dynamic activity (priority 19)
**Mechanism.** A per-object accumulator (vertex for EDA, endpoint-pair template
for SAT) incremented on violation and decayed per trial; the kick or partner
order is drawn in proportion to it. EDA's `history_pres`, SAT's VSIDS/LBD.
**Why fund.** The most duplicated mechanism in the block (6 records, 3 routes),
grounded in both source fields, and the only item with a built-in falsifying
control: a **π-only arm** that uses the accumulated dual but not the history.
**Experiment.** 3 arms (uniform, history, π-only) × 3 dev instances × 5 paired
seeds × {20 s, 60 s} ≈ 60 CPU-min. Success: history beats π-only by ≥ 0.3 %
(sign test p ≤ 0.05), or the pair-score AUC ≥ 0.60.
**Kill.** π-only ties.

### 6.3 H6-B6-002 — bottleneck-radius rip-up kick (priority 18)
**Mechanism.** Destroy a radius-`r` ball around the tour's most forced edge,
rejoin with an **odd-trail** redirect, descend a matched number of moves.
**Why fund.** It is the only kick in the block with a structural reason to differ
from a double bridge: B6's probe proves the fixed-outside window operator R2 used
lies in the **even-trail subgroup**, which is why R2 got 0 ppm; an odd-trail
repair is outside that class.
**Experiment.** 200 paired kicks per instance on c1k/c5k/g1k, matched descent,
control = uniform double bridge; record P(return) *and* damage size (B9's probe
shows P(return) is near zero for every operator at n=1000, so damage size is the
discriminator). 20–40 CPU-min.
**Kill.** No damage-size difference on ≥ 2 of 3 instances.

### 6.4 H6-B9-003 — the null gate (priority 17)
**Mechanism.** Any new predictor must beat a record-order null (bag replay plus
the constant-offset/plateau null of `T-MF-001`) before it may spend trial budget.
**Why fund.** ≤ 5 CPU-min, and it is the one item every other `PERTURB`/`MEMORY`
hypothesis passes through. Its failure mode is the programme's own history: M-F's
hazard law was never established and three later routes built predictors on it.
**Decision.** Any predictor with p ≥ 0.01 or held-out AUC ≤ 0.55 leaves the queue.

### 6.5 H6-B10-002 — configure LKH, do not select on it (priority 14)
**Mechanism.** A model-based configurator races LKH parameter sets on dev; the
deliverable is the best fixed config and a val confirmation.
**Why fund.** Its expected gain (≥ 300 ppm) is larger than the measured size of
the selection prize (196 ppm), it needs no `SRC/` change, and it supplies the
**"best fixed config on dev, confirmed on val" baseline the repository does not
have**. Every later claim that compares a mechanism to "LKH default" is currently
comparing it to an unoptimised straw man.
**Experiment.** 4 dev instances × 3 seeds × 10 s, 40 configs with racing ≈ 1.5 CPU-h.
**Kill.** A flat landscape is itself the deliverable.

---

## 7. The sixth experiment the scores do not select, and why it should be funded

Four of the five funded directions sit in `PERTURB`/`MEMORY`/`BUDGET`/`SELECT` —
the same "another local rule" centre of gravity that the round was opened to
escape. The matrix says why: those are the modules with grounding.

If block 2 funds only those five, it will produce five careful measurements and
leave the organisation question exactly where Round 5 left it. I therefore
recommend a sixth, deliberately organisational experiment, chosen because it
attacks the **only module with zero grounded records**:

> **H6-B5-003 — tour alignment as registration.** Treat two tours as two cyclic
> orders of the same city set and run an ICP-style loop (correspondence →
> order-move → re-correspondence) to produce a child tour. Cost `O(|B|)` per
> move, transform group closed-form, control = pick the better parent.
> Expected: recombination throughput, not a ppm claim. 1 CPU-hour.
> Kill: the child never beats the better parent on ≥ 2 of 10 pairs, or a basin
> trap makes it worse than a random crossover at matched accepted moves.

It is not the highest-scoring record (canon 18, fourth). It is the one that
converts `MERGE` from 0 grounded records to 1, in either direction, and a clean
negative would let the programme stop treating merge as an open frontier.

---

## 8. Instance structure: what separates, and what the suite is missing

S1 registered 44 features (27 class A), measured a 179-row table over 111 TSPLIB
instances, the 23 harness-suite instances and 10 synthetic families × 3 seeds in
~32 s, and answered the question the Lead posed.

**Do the four harness families separate on cheap features?** Yes, but
**ordinally and n-dependently**: `align_axis_purity` isolates grid (4.4–4.7 vs
≤ 2.5 elsewhere) and `occ_slot_ratio` orders uniform 1.00 > mixed 0.92 >
clustered 0.36–0.69. A classifier built on these would be a ranking, not a
partition.

**What the suite lacks.** TSPLIB contains two structure classes the harness does
not: **lattice-aligned** instances (57 of 94 files at purity > 10, versus a single
low-purity grid in the suite) and **sparse/holey** instances (43 of 50 files at
n ≥ 300 with occupancy < 0.75). Corridor, two-far-cluster, hierarchical and ring
families are absent entirely. Since the round's specialist-solver plan depends on
structure classes, this is a concrete gap: the development suite cannot exercise
two of the classes TSPLIB actually contains.

Two documented negatives are as useful as the positives: `occ_hole_frac` and
`uni_ripley_L*` did not behave as their names suggest and are marked as such.

---

## 9. The portfolio diagnostic: selection is below the noise floor

The user asked for the ideal-selector upper bound as a *diagnostic*. B10 computed
it for the library that exists: **195.9 ppm** gap between the single best fixed
algorithm and the per-cell oracle, against a non-dominated per-cell seed spread of
**371–4 350 ppm** and a leading-pair floor of **987–2 649 ppm** — a ratio of
0.07–0.20 (`K6-B10-001`, `K6-B10-011`, both corrected on 2026-12-04 after the
audit found the first floor estimate had included a dominated entry).

The implication is not "selection is useless". It is: **with the current library,
selection cannot be validated at all**, because the effect is smaller than the
measurement noise, and no cell in the run tree contains a comparable library
(LKH default, LKH-QUADRANT and EAX on the same instance × budget × seeds; only 3
cells, on 2 instances and one seed each, have both an EAX and an LKH run). What is
missing is ~96 runs filling that grid. Until it exists, a "specialist library + selector" claim would be
unfalsifiable — which is why H6-B10-002 (configure, don't select) is funded and
the selector itself is not.

---

## 10. Instrument debt (must be paid before block 2 spends CPU)

1. **Rich trial records.** The shipped Round-4 instrument writes
   `trial,time_s,cost,penalty,improved,prec` only (`vendor/builds/r4-src/SRC/FindTour.c:88`).
   Three of the five funded experiments need per-trial *spatial* content — which
   edges changed, which nodes were active, per-segment gains. This is a ~50-line
   C patch and it gates the whole bar. There are 1 371 `trials.csv` files on the
   host, but none of them carries the fields the experiments need.
2. **Canonical scoring.** `scripts/round6_priority.py` is now the only source of
   priority order; the per-record fields are historical.
3. **Reference-tour verification.** `scripts/verify_reference_tours.py` (22 tours,
   0 problems except the disclosed `d18512` +6).
4. **Known instrument defects, still open.** `local.three_opt` omits 10–18 % of
   the distance-3 neighbourhood (alarm H, reproduced) and `local.or_opt` returns
   the input tour for some descriptors (alarm I, partially reproduced). Any
   measurement built on them is a lower bound. B3 also reported that
   `dual.one_tree` behaved inconsistently mid-session; an auditor must re-run its
   probe on a clean checkout before `E6-B3-PROBE` is cited as final.

---

## 11. Honest limitations of block 1

- **The ≥100 target was not met on a defensible count** (96). Meeting it by
  counting regime changes as mechanisms would be exactly the inflation the
  charter forbids.
- **Grounding is 21/182.** The block is a map of hypotheses, not a library of
  validated techniques. The 9 "live grounded" mechanisms are the real asset.
- **No LKH comparison was run.** Every performance statement in this report is
  either inherited or `[HYP]`. The probes measured structure and counting
  statistics, not solver outcomes.
- **Probes are single-seed and small-n.** B1's recall table is 3 instances; B7's
  dirty-region result is 2 instances; B11's partition sweep is 1 instance
  (eil101); B9's n=1000 result is 2 instances. They are screening measurements,
  not findings at scale.
- **The organisation gap is unresolved.** Section 4 says it plainly; section 7
  proposes the cheapest way to start resolving it.
- **Three routes were relaunched after startup failures**, so their blocks are
  shorter than the others; B4 in particular delivered 15 profiles under a
  finish-fast instruction.

---

## 12. Block-2 plan (ordered, with gates)

| # | action | cost | gate / deliverable |
|---|---|---|---|
| 1 | Extend the trial instrument with spatial per-trial records | 2–4 eng-days | a `trials.csv` schema with changed-edge and active-node fields, selftested |
| 2 | H6-B9-003 null gate on the two statistics that already have both a positive and a negative claim | ≤ 5 CPU-min | predictors with p ≥ 0.01 or AUC ≤ 0.55 leave the queue |
| 3 | H6-B10-002 configure LKH; publish the best-fixed-config baseline | 1.5 CPU-h | a val-confirmed config; every later comparison uses it |
| 4 | H6-B4-001 estimator concentration | ≤ 10 CPU-min | top decile ≥ 40 % of gains, else the direction dies |
| 5 | H6-B6-003 + H6-B8-001 three-arm experiment | 60 CPU-min | history beats π-only by ≥ 0.3 %, p ≤ 0.05 |
| 6 | H6-B6-002 odd-trail bottleneck kick | 20–40 CPU-min | damage-size difference on ≥ 2/3 instances |
| 7 | H6-B5-003 tour alignment (the organisational probe) | 1 CPU-h | `MERGE` gains its first grounded record, either sign |
| 8 | Fill the library grid (~96 runs) **only if** 2–7 leave a specialist worth selecting | 2–3 CPU-h | the ideal-selector bound becomes computable above noise |

Actions 2–4 are gates: if they fail, block 2 shrinks to action 1 plus the
organisational probe, and that is a legitimate outcome.

---

## 13. Where everything is

| what | where |
|---|---|
| round contract, evidence tags, scoring, module vocabulary | `research/ROUND6_CHARTER.md` |
| what earlier rounds closed, by domain | `research/domains/PRIOR_COVERAGE.md` |
| 12 domain reports | `research/domains/B*.md` |
| 182 technique profiles + index | `research/knowledge/` |
| 37 hypotheses + index | `research/hypotheses/` |
| instance taxonomy, feature table, 14 records | `research/features/` |
| transfer matrix, distinct count, top-50, consolidated hypotheses, audit, portfolio | `research/transfer/` |
| canonical priority ranking | `research/transfer/PRIORITY_CANONICAL.md` |
| independent audit ledger | `research/audits/AUD-V-6-001-round6-knowledge-block.md` |
| route reports and handoffs | `research/routes/B*/`, `research/routes/S1`, `S2`, `AUD6` |
| probes and instruments | `tsp/routes/r6_*`, `tsp/features/`, `scripts/` |
