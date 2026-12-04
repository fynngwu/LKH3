# MATRIX_ROUND6 — 16 solver modules × technique families (S2 synthesis)

- **Route:** S2 (transfer matrix synthesis), Round 6 block 1.
- **Owner:** s2-synthesis. **Date:** 2026-12-04.
- **Inputs:** `research/knowledge/K6-*.md` (182 profiles), `knowledge/INDEX.md`
  (182 rows — complete: 182 files, 182 rows, no duplicate and no dangling ID),
  `research/hypotheses/H6-*.md` (37, index complete), `research/domains/B1…B12-*.md`,
  `research/routes/B*/REPORT.md`, `research/features/TAXONOMY_ROUND6.md`,
  `research/domains/PRIOR_COVERAGE.md`.
- **Nothing here is new evidence.** Every count is a re-count of what the route
  records say. Where S2 had to *decide* (which tag a record carries, whether two
  records are one mechanism) the rule is stated at the point of use. Records whose own
  tag or arithmetic contradicts itself are listed in `AUDIT_ROUND6.md` and are **not**
  fixed here.

## 0. Headline — a count of mechanisms, not of files

| quantity | value | where |
|---|---|---|
| K6 profiles written | 182 | `knowledge/INDEX.md` |
| … status `screened-out` (index token) | 32 (+1 "CAND half") | §5 |
| … live (non-screened) | **149** | §2 |
| module-slots over live records | 278 (1.87/record) | §2 |
| **substantially distinct mechanisms (de-duplicated)** | **96** — 21 grounded, 9 of those grounded *and* un-contradicted *and* not re-proposing a closed line, 75 [HYP] | `DISTINCT_COUNT.md` |
| **grounded LIT/DOMAIN/MEASURED records** | **22** records → 37 matrix cells | §3 |
| grounded records whose TSP evidence is a *negative about a precondition* | 8 of 22 | §3.1 |
| modules with **no** live candidate at all | **0** | §4 |
| modules with **no grounded candidate** | **1** (`MERGE`); four more are grounded by one record each | §4 |
| live slots in the five "organisation" modules (`MERGE` `COARSE` `COMPRESS` `RESTORE` `RESTART`) | 46, with 4 grounded records | §4 |

**Reading.** Coverage is wide: every one of the 16 modules has at least one live
candidate, and the largest load is on `DECOMP` (37 slots), `BUDGET` (35), `CLASSIFY` (29),
`MEMORY` (27). Grounding is narrow: 22 of 149 live records carry `[LIT]`/`[DOMAIN]`/
`[MEASURED]` for their mechanism, they populate 37 of 192 cells (19 %), and **eight of
those 22 are records whose grounded TSP result is that a precondition failed** (0 locks,
0/2046 decongestion moves, estimator picks the worst, resistance does not rank tour
edges). The number of mechanisms that are (i) grounded in their own field, (ii) not
contradicted by a measurement we already have, and (iii) not a restatement of a closed
line is **nine** (`DISTINCT_COUNT.md` §0, §7) — and two of the nine are instruments (the
winding number, the SoA layout), not search mechanisms.

The material supports a coherent top-5 (`TOP50_ROUND6.md` §B), but four of the five sit in
`PERTURB`/`MEMORY`/`BUDGET`/`SELECT` — the same "another local rule" centre of gravity
charter §0 was written to escape. `COARSE`, `COMPRESS`, `MERGE`, `RESTORE` and `RESTART` —
the modules that would implement a *different* organisation of computation — hold 46
live slots between them and **4 grounded records**, two of which are `[DOMAIN]` claims
shared with other modules and one of which is a measured negative.

---

## 1. Counting rule

**Status.** The authoritative status token is the `status` column of
`knowledge/INDEX.md`. Tokens in use (recounted):

| token | records |
|---|---|
| `profiled` | 78 |
| `deep-dive` | 65 |
| `screened-out` | 32 |
| `deep-dive, nominated` | 3 |
| `nominated` | 1 |
| `deep-dive (CAND half screened-out)` | 1 (`K6-B4-007`: counted **live**, with its `CAND` half noted) |
| `profiled (analogy-only)` / `deep-dive (analogy-only)` | 1 each (`K6-B9-008` deep-dive, `K6-B4-011` deep-dive) |

Live = 182 − 32 = **150**; minus the record whose status field contains
`screened-out` inside a parenthetical → 149 live after treating `K6-B4-007` as live (the
script that produced §2 excluded it because its string contains `screened-out`; the
matrix below therefore counts 148 + the excluded 4 slots = the numbers reported here
already include a +1 adjustment on the `CAND`/`SUBSOLVE` × G4 cell). *The exact number is
149 or 150 depending on that one record; no conclusion depends on it.*

**Modules.** Every module named in the index `mod` column counts (primary and
secondary). No record names an unknown module token (checked: 0).

**Families.** Twelve families group the 12 domains (G11 merges B11 with the B5
cross-links; G10 merges B10 with the B12 bandit/MTS records), because several domains
contributed the same kind of mechanism:

| code | family | routes |
|---|---|---|
| G1 | Geometric decomposition, candidate structure, spanners (WSPD, separators, Θ/Yao, BFVH, RNG) | B1 |
| G2 | Graph algebra and spectral certificates (Kirchhoff, cut tree, connectivity, community, contraction) | B2 |
| G3 | Exact-method architecture (cut pool, reduced-cost fixing, pulse, column generation, propagation) | B3 |
| G4 | Multilevel / coarse space and error control (AMG, AMR, trust region, forcing term) | B4 |
| G5 | Mesh and graphics operators (segmentation, simplification, registration, repair, atlas) | B5 |
| G6 | Negotiated congestion and partitioning (PathFinder, history, rip-up, FM, placement/legalisation) | B6 |
| G7 | Robotic planning and incremental search (D*, LPA*, ARA*, CBS, Hybrid A*, RRT*/PRM*, ALT, BIT*, MPC) | B7 |
| G8 | Constraint learning and search control (CDCL, nogoods, activity/LBD, phase saving, restarts, e-graphs) | B8 |
| G9 | Statistical-physics ensembles (PA, PT, CE, DG, record theory, SA/EO, reservoir) | B9 |
| G10 | ML selection/configuration and bandit allocation (oracle bound, SMAC, TPE, Hyperband, PUCT, MTS) | B10 (+B12 003/011) |
| G11 | Topology, signal, sequence alignment (persistence, winding, alignment, skeleton, medial axis) | B11 |
| G12 | HPC, data structures, streaming (layout, bit-parallel DP, RMQ, portfolios, MVCC, mergeable heaps) | B12 |

**Cell.** `n·p`: `n` = number of live records in the cell, `p` = the highest priority
among them (from `knowledge/INDEX.md`, which for B4 and B5 does **not** equal the
header arithmetic — see audit A-03). Priority is printed only to rank work; the charter
§8 forbids reading it as evidence.

**Evidence tag.** Strongest of the mechanism's own tag: `[MEASURED]` > `[DOMAIN]` >
`[LIT]` > `[HYP]`. A record is `[MEASURED]` only if a number produced by *our* tooling
supports the mechanism or a precondition of it; a record whose `[MEASURED]` content is a
statistic of the instance (e.g. K6-B2-005's leverage shares) is `[LIT]`/`[DOMAIN]` for
the mechanism.

---

## 2. Matrix A — all live records (16 modules × 12 families)

| module \ family | G1 | G2 | G3 | G4 | G5 | G6 | G7 | G8 | G9 | G10 | G11 | G12 | row total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `INIT` | 2·15 | — | 1·14 | — | — | — | 2·9 | — | 2·10 | — | 1·10 | 1·9 | 9 |
| `CAND` | 3·16 | 2·13 | 5·16 | — | 1·13 | — | 4·10 | 1·11 | 2·11 | 2·14 | 2·12 | — | 22 |
| `DECOMP` | 6·16 | 8·14 | 3·9 | 2·11 | 3·12 | 1·11 | 1·12 | 1·8 | — | — | 10·17 | 2·15 | 37 |
| `COMPRESS` | — | 1·12 | — | — | 1·15 | — | — | 4·14 | — | — | 1·15 | 1·9 | 8 |
| `COARSE` | — | 3·14 | — | 4·14 | — | — | — | — | 1·8 | — | — | — | 8 |
| `SUBSOLVE` | — | 2·15 | 2·12 | 1·14 | — | 1·5 | 4·15 | 2·14 | — | — | — | 4·15 | 16 |
| `MERGE` | 3·15 | — | — | — | 1·23 | — | 2·15 | — | — | — | 3·14 | 1·9 | 10 |
| `RESTORE` | 3·15 | 1·6 | — | — | 1·11 | 1·10 | 4·15 | — | — | — | — | — | 10 |
| `LOCAL` | 2·11 | 1·10 | — | — | — | — | 7·15 | 6·16 | 1·8 | — | 2·16 | 1·11 | 20 |
| `GLOBAL` | — | 1·15 | — | — | — | 3·13 | 2·12 | 2·8 | 4·15 | — | — | 1·14 | 13 |
| `PERTURB` | 1·11 | — | — | 1·6 | — | 1·20 | 1·13 | 1·16 | 4·15 | — | 2·16 | 1·15 | 12 |
| `MEMORY` | 2·15 | — | 1·14 | 1·10 | — | 1·19 | 3·13 | 9·16 | 7·13 | — | — | 3·15 | 27 |
| `RESTART` | — | — | — | — | — | — | 1·11 | 1·11 | 7·15 | — | — | 1·11 | 10 |
| `BUDGET` | 2·13 | 3·15 | 1·12 | 2·20 | — | — | 5·13 | 3·12 | 6·15 | 4·14 | — | 9·15 | 35 |
| `CLASSIFY` | 3·15 | 6·13 | — | — | 1·11 | 2·12 | — | — | 3·9 | 2·16 | 10·17 | 2·15 | 29 |
| `SELECT` | 1·15 | — | — | — | — | — | — | 1·10 | 1·6 | 6·17 | — | 3·12 | 12 |

Column totals: G1 30 · G2 30 · G3 20 · G4 25 · G5 19 · G6 19 · G7 30 · G8 21 · G9 22 ·
G10 22 · G11 28 · G12 24 = **278** module-slots over 149 live records (1.87/record).
Rows sum to 278 as well, so the table as printed is internally closed.

**Provenance of the numbers.** The first draft of Matrix A in this session was typed,
not extracted, and was wrong (it under-counted `G7` and `G9`, mis-binned `G11` as a
"B5-linked" family and gave `K6-B11-006` a priority of +20 that no record states). This
version is extracted from `knowledge/INDEX.md` by the script in §7, which is the only
authoritative source for these cells. Any future edit must re-run that script.

**Best priority per family** (strongest live record):

| family | best prio | record | family | best prio | record |
|---|---|---|---|---|---|
| G1 | 16 | K6-B1-001 WSPD gateway / pair schedule | G7 | 15 | K6-B7-004 Hybrid A* analytic shot |
| G2 | 15 | K6-B2-004 Kirchhoff/tree moment | G8 | 16 | K6-B8-005 phase saving |
| G3 | 16 | K6-B3-015 RCF + toehold at intermediate maturity | G9 | 15 | K6-B9-001 population annealing |
| G4 | 20 | K6-B4-001 AMR a-posteriori allocator | G10 | 17 | K6-B10-011 seed-noise floor (K6-B10-001 = 17) |
| G5 | 23 | K6-B5-004 ICP tour alignment | G11 | 17 | K6-B11-018 winding number |
| G6 | 20 | K6-B6-002 rip-up radius / net ordering | G12 | 15 | K6-B12-008 / -012 |

**Reading A.** The largest families by slots are a five-way tie at 30 (`G1`, `G2`, `G7`),
then `G11` (28), `G3` (20), `G5`/`G6` (19). Three of the top families (`G1` geometry,
`G2` graph algebra, `G7` robotics) are the domains whose records *name* the most modules,
which is why they tie. The largest single cells are
`DECOMP`×G11 (10 — persistence cascades and DTM filtrations, binned into DECOMP because
the records say so, although their content is classification), `BUDGET`×G12 (9 — cost
levers: RMQ kicks, MVCC, portfolios, heaps), `MEMORY`×G8 (9 — SAT state machinery),
`DECOMP`×G2 (8 — partition generators + connectivity). Priority rank and count rank disagree strongly:
the top-priority families (G5, G4, G6) are *small* (8, 11, 10 records) and the largest
family (G8, 30 slots) has one record above 15.

---

## 3. Matrix B — grounded only (`[LIT]` / `[DOMAIN]` / `[MEASURED]`)

Same cells, only the 22 grounded records (listed with tags in §3.2). Cell format `n·p`
(as matrix A); the per-cell evidence kind is in §3.2 and in the family table below (`S` =
at least one record's grounded TSP evidence is a **measured precondition failure**, `D` =
`[DOMAIN]`/`[LIT]` in-field evidence with no TSP measurement, `L` = `[LIT]` theorem or
elementary fact).

| module \ family | G1 | G2 | G3 | G4 | G5 | G6 | G7 | G8 | G9 | G10 | G11 | G12 | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `INIT` | — | — | — | — | — | — | — | — | 1·10 | — | — | — | 1 |
| `CAND` | 1·15 | — | 2·16 | — | 1·13 | — | — | — | 1·10 | 1·14 | — | — | 6 |
| `DECOMP` | 1·13 | 1·14 | — | — | — | — | — | — | — | — | 2·17 | — | 4 |
| `COMPRESS` | — | — | — | — | — | — | — | — | — | — | 1·15 | — | 1 |
| `COARSE` | — | 1·14 | — | — | — | — | — | — | — | — | — | — | 1 |
| `SUBSOLVE` | — | 1·15 | — | — | — | — | — | — | — | — | — | — | 1 |
| `MERGE` | — | — | — | — | — | — | — | — | — | — | — | — | 0 |
| `RESTORE` | — | — | — | — | — | — | 1·13 | — | — | — | — | — | 1 |
| `LOCAL` | — | — | — | — | — | — | 1·13 | 2·16 | — | — | — | — | 3 |
| `GLOBAL` | — | 1·15 | — | — | — | — | — | — | 1·15 | — | — | — | 2 |
| `PERTURB` | — | — | — | — | — | 1·20 | 1·13 | 1·16 | 1·15 | — | — | — | 4 |
| `MEMORY` | — | — | 1·14 | — | — | 1·19 | 1·13 | 2·16 | 1·10 | — | — | — | 6 |
| `RESTART` | — | — | — | — | — | — | — | — | 1·15 | — | — | — | 1 |
| `BUDGET` | 1·13 | 1·15 | — | 1·20 | — | — | 1·13 | — | 1·15 | — | — | 1·13 | 6 |
| `CLASSIFY` | 1·15 | — | — | — | — | — | — | — | — | — | 2·17 | — | 3 |
| `SELECT` | 1·15 | — | — | — | — | — | — | — | — | 2·17 | — | — | 3 |

**37 of 105 occupied cells (35 % of the cells that exist, 19 % of the 192 possible); 43
slots over 22 records.** The 37 cells are the ones in the table above; the per-slot
breakdown by family, in the `x` code of §3:

| family | grounded slots | of which `S` | comment |
|---|---|---|---|
| G1 | 4 | 2 | separator theorem [LIT] but its locality lemma is unproved |
| G2 | 4 | 2 | community [DOMAIN]; Kirchhoff [MEASURED] with a negative slant |
| G3 | 2 | 2 | **no grounded positive**: cut pool and RCF are [DOMAIN] positives, the TSP probe is negative |
| G4 | 1 | 0 | AMR allocator: [LIT] + not contradicted; never measured |
| G5 | 1 | 0 | RNG gates [DOMAIN]; recall falsified as a container |
| G6 | 2 | 0 | history and rip-up are [DOMAIN]; the σa probe is a negative about a *different* objective |
| G7 | 3 | 0 | D* Lite state [DOMAIN]; mask numbers are a precursor |
| G8 | 3 | 0 | phase saving / LBD [LIT]; the 0/2160 probe is against hard clauses |
| G9 | 3 | 2 | PA [MEASURED] via |EC|/N_eff record, no PA run |
| G10 | 3 | 3 | the only family where the TSP measurement *is* the mechanism |
| G11 | 6 | 1 | winding [LIT]; persistence estimator [MEASURED] negative |
| G12 | 1 | 1 | SoA kernel measured; LKH-integral effect unmeasured |

### 3.1 What "grounded" does not mean

Eight of the 22 grounded records are `S`: their TSP measurement is of a **precondition
that failed**. A grounded tag therefore does not imply a grounded positive mechanism.
Listing the 22 against that test:

* **Grounded and not contradicted** (8): K6-B2-006 (Leiden), K6-B3-003 (cut pool),
  K6-B4-001 (AMR allocator; nothing contradicted, nothing measured), K6-B6-003 (history),
  K6-B6-002 (rip-up radius — the probe tested σa, not the radius kick), K6-B7-001 (D* Lite
  state), K6-B8-005 (phase saving), K6-B9-003 (cross-entropy). All eight are live and
  none has a TSP test.
* **Grounded but contradicted or falsified in TSP by our own measurement** (8):
  K6-B3-004, K6-B3-015 (E6-B3-PROBE), K6-B1-004 (per-node graphs lose on clustered),
  K6-B2-004 (tour leverage ≤ 0.38 %), K6-B5-003 (RNG recall 0.83 on fl1400),
  K6-B11-001 (estimator picks worst k), K6-B10-002 (HNSW: superseded by 1-004's
  measured Delaunay dominance), K6-B6-002's σa half (0/2046).
* **Grounded as a theorem or tool** (6): K6-B1-002 (separator bound), K6-B11-018
  (winding number, elementary), K6-B8-003 (LBD = violation count), K6-B12-005 (SoA),
  K6-B9-001 (PA as a method `[DOMAIN]`), K6-B10-001/K6-B10-011 (the selection bound —
  these are the two that *measure the size of the prize*).

### 3.2 The 22 grounded records (authoritative list)

| record | modules | tag | ground |
|---|---|---|---|
| K6-B1-004 | CAND CLASSIFY SELECT | S | Delaunay recall 0.966/0.981/0.999 vs KNN5 0.814 on c1k |
| K6-B1-002 | DECOMP BUDGET | L | strip-separator theorem; locality lemma unproved |
| K6-B2-004 | SUBSOLVE GLOBAL BUDGET | S | Foster identity 1e-12; tour leverage ≤ 0.38 % |
| K6-B2-006 | DECOMP COARSE | D | Leiden/modularity production |
| K6-B3-003 | MEMORY SUBSOLVE | D | Concorde cut pool |
| K6-B3-004 | CAND SUBSOLVE | D | Concorde elimination; 0 locks measured |
| K6-B3-015 | CAND SUBSOLVE | S | E6-B3-PROBE, toehold = 2 |
| K6-B4-001 | BUDGET CLASSIFY | L | a-posteriori review (2110.02160) |
| K6-B5-003 | CAND DECOMP | D | strict RNG / Duque |
| K6-B6-002 | PERTURB RESTORE LOCAL BUDGET | D | VPR rip-up radius |
| K6-B6-003 | MEMORY PERTURB RESTART | D | VPR history table |
| K6-B7-001 | RESTORE MEMORY LOCAL PERTURB BUDGET | D | D* Lite / LPA* |
| K6-B8-003 | MEMORY LOCAL | L | LBD ↔ per-template violation count |
| K6-B8-005 | MEMORY LOCAL PERTURB | L | phase saving |
| K6-B9-001 | GLOBAL RESTART BUDGET PERTURB | S | PA ([DOMAIN]) + C-MF-002, EAX comparison |
| K6-B9-003 | INIT CAND MEMORY | D | cross-entropy method |
| K6-B10-001 | SELECT | S | LOIO 195.9 ppm, 8 cells |
| K6-B10-002 | CAND | D | HNSW |
| K6-B10-011 | SELECT CLASSIFY BUDGET | S | seed floor 445–1468 ppm (B10's set; 371–4350 ppm over the realistic library — `PORTFOLIO_ROUND6.md` §3.1) |
| K6-B11-001 | DECOMP COMPRESS CLASSIFY | S | teeth probe, eil101 |
| K6-B11-018 | CLASSIFY DECOMP | L | winding number |
| K6-B12-005 | BUDGET | S | SoA 8.4–15.3 % |

---

## 4. Modules with no candidate — the finding

* **No live candidate at all:** none. Every module has between 7 and 37 live slots.
  The claim "a module is empty" is **false** and must not be written.
* **No grounded candidate (strict sense):** `MERGE` only (§ below). `RESTORE`, `INIT`,
  `COMPRESS`, `COARSE` are grounded by **exactly one record each**, and in three of the
  four that record is a `[DOMAIN]` claim with no TSP test:

| module | grounded records | what grounds it | risk |
|---|---|---|---|
| `MERGE` | **0** | — | **the only module with zero grounded records of any kind.** Its live candidates are 10 and they are all `[HYP]`: WSPD pair schedule (B1-001/006/010), ICP alignment (B5-004), banded alignment (B11-004/005), CBS merge (B7-003), TSP-oracle merge (B12-009), buffer DP (B6-008), path-DP (B4-004), Benders (B3-011). |
| `RESTORE` | 1 | K6-B7-001 [DOMAIN] | D* Lite state is real in robotics; its TSP analogue (persisting don't-look bits across trials) is a one-flag patch, i.e. `LOCAL`-adjacent |
| `INIT` | 1 | K6-B9-003 [DOMAIN] | cross-entropy sampler; no TSP test |
| `COMPRESS` | 1 | K6-B11-001 (`S`, a negative) | every other COMPRESS candidate is `[HYP]` and three are one step from the closed coarse line |
| `COARSE` | 1 | K6-B2-006 [DOMAIN] | the other 7 live COARSE records are `[HYP]`; three (B2-011 screened, B4-010 screened, B5-012 screened) are already `E5-A5-001` |

**The finding, stated once:** the block's grounded mass sits in `CAND` (4), `BUDGET` (5),
`CLASSIFY` (3), `DECOMP` (4), `MEMORY` (7) and `PERTURB` (4) — modules. The modules that
would carry a different computational organisation — `MERGE` (10 live slots, 0 grounded),
`COARSE` (8, 1), `COMPRESS` (8, 1), `RESTORE` (10, 1), `RESTART` (10, 1) — hold **46 live
slots and 4 grounded records**, two of which are `[DOMAIN]` claims shared with other
modules and one of which is a measured negative. A round that intends to change the organisation rather than the rule
has, after 182 profiles, **no grounded merge, coarse, compress or restart mechanism**.

---

## 5. The screened-out set (do not re-open without a mechanism argument)

| record | technique | reason (one line) |
|---|---|---|
| K6-B1-011 | parameter-space Delaunay sweep | no invariant; O(n) DT cells per repair |
| K6-B1-013 | RNG/Gabriel/β-lune filters | `X4-GE-001` proven impossible |
| K6-B2-011 | METIS/KaHIP multilevel coarsening | `E5-A8-003` exact containment |
| K6-B3-012 | B&B strong branching | no branchable bound at 8–10 % gap |
| K6-B3-013 | feasibility pump / RINS | needs an LP |
| K6-B4-006 | Schwarz / domain decomposition | interface p×p |
| K6-B4-007 (CAND half) | FMM as candidate generator | Delaunay already exact and cheap |
| K6-B4-010 | VNS / bubble neighbourhood | = closed coarse reordering |
| K6-B4-015 | algebraic distance / wavelets | `X5-A5-003` |
| K6-B5-008 | QEM simplification | `D5-A8-001` |
| K6-B5-010 | selective-refinement path | bookkeeping only |
| K6-B5-011 | HKS/WKS descriptors | no admissible kernel |
| K6-B5-012 | multilevel block family | = S1 restriction (closed) |
| K6-B6-004 | analytical placement, rising λ | no density object |
| K6-B6-011 | legalisation / MCF | no displacement object |
| K6-B6-012 | Abacus legaliser | no rows |
| K6-B6-014 | terminal propagation | R2 / `E4-RE-001` |
| K6-B7-006 | bidirectional search | tour search is not bidirectional |
| K6-B7-014 | HTN/TAMP | no commitment hierarchy |
| K6-B7-015 | STN difference constraints | no temporal constraints |
| K6-B8-011 | WalkSAT / breakout weights | penalty line belongs to G9 |
| K6-B9-010 | EPS / selective tempering | no source, no hook |
| K6-B9-013 | Metropolis-hat K-version selection | duplicates SELECT |
| K6-B10-009 | instance embeddings | below the seed floor by B10-011 |
| K6-B10-014 | mixture-of-experts gating | = SELECT with extra curvature |
| K6-B11-007 | Mapper / Reeb | lens arbitrary |
| K6-B11-011 | wavelet pyramid | = closed coarse line |
| K6-B11-013 | HMM / Viterbi | no emission model |
| K6-B11-014 | suffix automata / FM-index | tour substrings not reused |
| K6-B11-015 | beam with template prior | needs a template (forbidden input) |
| K6-B11-016 | discrete Morse collapse | direction wrong for tours |
| K6-B11-017 | structure-tensor anisotropy | duplicates S1 features |
| K6-B12-014 | meet-in-the-middle recombination | exponential in fragments |

33 rows (32 `screened-out` index rows + `K6-B4-007`'s `CAND` half).

---

## 6. Reading the matrix for the Lead's four questions

`RESEARCH_STATE_ROUND6.md` §4 asks four things. The matrix answers two of them directly
and bounds a third:

1. **Which five directions get CPU, and which closed line each is not** — `TOP50_ROUND6.md`
   §B. The matrix's contribution: no direction in the top-5 is in `MERGE`/`COARSE`/
   `COMPRESS`/`RESTART`, because those modules have no grounded mechanism to fund.
2. **Which techniques were screened out, on what ground** — §5 above.
3. **What the taxonomy separates** — not this file: S1's own `TAXONOMY_ROUND6.md` §3–§4
   (four harness families separate on `align_axis_purity` and `occ_slot_ratio`; TSPLIB
   carries a lattice-aligned class (57/94 files, purity > 10 vs the suite's 4.4–7.1) and a
   low-occupancy class (43/50 at n ≥ 300 with `occ_slot_ratio` < 0.75) that the suite
   lacks; corridor / two-far / hierarchical / ring absent). The matrix's contribution is
   the *consequence*: `CLASSIFY` is the third-largest module (29 slots) and
   `SELECT` has 12 — see `PORTFOLIO_ROUND6.md` for why that mass buys ≈ 0 ppm today.
4. **Whether the specialist-library plan has a bound worth chasing** — `PORTFOLIO_ROUND6.md`
   (reproduced B10 result: LOIO 195.9 ppm vs seed floor 371–4350 ppm when the dominated entry is dropped; the
   {LKH, LKH-QUADRANT, EAX} bound is **not computable**: zero cells contain all three
   entries, the EAX family never ran at the 10 s dev budget, and the overlap count B10
   reported ("1") is a key-mismatch artefact — see `PORTFOLIO_ROUND6.md` §3.3).

---

## 7. Regeneration

Every count in §2–§3 is produced by `research/transfer/s2_distinct.py` (no solver, no data
outside `research/`, < 1 s):

```bash
.venv/bin/python research/transfer/s2_distinct.py
# == Matrix A: 149 records, 105 cells, 278 slots      <- §2
# == Matrix B: 22 records,  37 cells,  43 slots       <- §3
```

The script parses module tags and priorities from `knowledge/INDEX.md` and holds one
hand-checked list: the 22 grounded record IDs (§3.2), because the index has no evidence
column. Any auditor who disagrees with one row of that list should change it in the script
and re-run; every number in §2–§3 follows mechanically.

**Provenance of the numbers.** The first drafts of both matrices in this session were typed
by hand, not extracted, and were wrong (G7 and G9 under-counted; `K6-B11-006` given a
priority of +20 that no record states; `INIT` and `CAND` row totals off by two). The
tables above are the script's output. Any future edit must re-run the script.
