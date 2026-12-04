# B7 route report — robotics, path planning and autonomous navigation (Round 6)

Owner: b7-robotics · Date: 2026-12-04 · Block 1 (knowledge and map)

## What was produced

| deliverable | files | count |
|---|---|---|
| domain report | `research/domains/B7-robotics-path-planning.md` (288 lines) | 1 |
| technique profiles | `research/knowledge/K6-B7-001…016-*.md`, all 16 sections each | 16 (7 deep dives / 9 shorter) |
| transfer hypotheses | `research/hypotheses/H6-B7-001…003-*.md` | 3 |
| probe | `tsp/routes/r6_b7/probe_kick_locality.py`, `data/probe_kick_locality.tsv` (**ORACLE-CEILING**, starts at the optimum), `data/probe_kick_locality_nn.tsv` (neutral NN start, control) | 1 probe run in two start conditions (14 s + 12.5 s, 2 instances, 16 seeds each) |

Deep dives: K6-B7-001 (D* Lite/LPA* bookkeeping), 002 (ARA*/AD*), 003 (CBS), 004 (Hybrid A* shot),
007 (JPS), 009 (BIT*), 013 (receding horizon). The brief asked for ≥ 4; 7 were written.

The block's mandated question — *can a trial cost be made proportional to the changed region?* — is
answered by the probe as: **the changed region is 0.42 n–1.0 n after a kick and a 30-move 2-opt
descent, so "proportional to the changed region" holds only as "proportional to n"**; but **the
node tests can be restricted to the grounded dirty set with a 2.5–6.2× saving at a measured quality
cost** (quality matched in 12/16 paired runs). This splits the D* Lite transfer into "provenance
of the state" (alive, H6-B7-001) and "repair of the state" (no evidence, H6-B7-003 weakened).

## Protocol note — the probe is an ORACLE-CEILING diagnostic (audit AUD-V-6-001)

Audit AUD-V-6-001 found that `probe_kick_locality.py` descends from the published optimal tour, which
`research/algorithm_eval_protocol.md` A.3 forbids as a solver input.  We took **option (b)**: the
oracle file is kept and relabelled.  It is an **upper bound** on what a real run sees.  **It must not
be quoted as a kick-quality measurement.**  The neutral-start control (`--start nn`: nearest neighbour
from node 0, no reference tour) was run and is the number to quote:

| quantity | oracle start (upper bound) | neutral NN start (quote this) |
|---|---|---|
| dirty region after kick + 30 moves, pr1002 | med 1.00 n (0.94–1.00) | med 1.00 n (0.94–1.00) |
| dirty region after kick + 30 moves, fnl4461 | med 0.42 n (0.33–0.54) | med 0.42 n (0.33–0.54) |
| kick Δ (median) pr1002 and fnl4461 | +14 958 and +4 724 | +19 725 and +5 019 |
| improvable nodes after descent | 12.5 and 13 | 282.5 and 1 170 |

Reading: the dirty-region fraction is **start-independent** on both instances (the bookkeeping fact in
K6-B7-001 §16 (1) therefore carries over unchanged).  The kick and improvability numbers are not: a
neutral start is far from 2-opt optimal, so a 30-move descent barely dents it (282/1170 improvable
nodes remain).  So the oracle columns must not be quoted as kick quality.  They only bound it.

## Top-3 nominations (with one-line justification each)

1. **H6-B7-001 — persist the end-of-trial don't-look state** (K6-B7-001, prio 13). The only untested
   lever that attacks LKH's per-trial cost itself; the Lead's correction means LKH already has a
   best-tour mask, and the probe shows that mask leaves only 0.13–0.60 % of nodes active on
   fnl4461/pr1002 — so the gain must come from *not re-deriving* state, exactly where persistence
   adds something. Cheapest decisive experiment: one counter patch, 72 runs, 25–45 CPU-min.
2. **H6-B7-003 — exact windows anchored on the kick's cut points** (K6-B7-004/013, prio 15). The
   probe localises all improvable nodes to 9–14 piece-end nodes; an exact ≤ 12-node window there is
   the Hybrid A* "shot" pattern and can recover the dirty-restriction quality loss (4/8 on fnl4461)
   at ≤ 20 CPU-min in the existing harness.
3. **H6-B7-002 — lower-bound-anchored budget rule** (K6-B7-002, prio 11). Decidable offline from
   existing traces (0 solver CPU) and it closes a line opened twice (R1, round-4 escalation); its
   falsifier is E5-A7-002-shaped and cheap to check.

## What could not be verified

- **Authoritative sources not retrieved:** CBS paper, ARA* (NIPS 2003), Anytime A*, LPA* journal,
  D* (1994), PRM*/RRT* proof, Khatib 1986, elastic bands 1993, MPC survey 2000, ALNS 2006, STN 1991,
  HTN. These profiles carry `[LIT-UNVERIFIED]` mechanism statements with no numbers (report §9).
- **Licence of `karlkurzer/path_planner` unknown** — both LICENSE paths 404; do not vendor.
- **d1291 alarm RETRACTED** (Lead, AUD-V-6-001). The alarm did not reproduce: my in-session check used
  the entry-point file `data/raw/tsplib/tours/d1291.tour`, which my reader distinguishes from
  `d1291.50801.tour`.  The Lead's `scripts/verify_reference_tours.py` confirms all 22 reference tours;
  only `d18512` is non-optimal (+6, already disclosed in `data/raw/tsplib/README.md:15`).
- **No LKH run was made**, so every C-side statement about LKH (8–13 ms/trial, alive `InBestTour`
  fractions under real LKH masks rather than our re-implementation) is unmeasured at solver level.

## Probe integrity log (why the numbers can be trusted)

Three defects were found and fixed *before* the recorded run: (i) a node-id nearest-neighbour cache
reused after the tour moved, producing a whole-tour reversal loop on `d1291` (kick Δ = +1 239 740 on
a 50 801-tour); (ii) a uniform double bridge whose re-links spanned the 2-D plane (Δ ≈ +5.2e6, 20–25 %
of tour length); (iii) filtered gains using the wrong edge list. The production probe carries `FATAL`
guards (permutation preserved, Δ equals join − cut) and its smoke output was cross-checked by an
independent brute force (7-point instance: 120 tours, optimum 451 = tour (0,1,5,3,2,6,4)).
