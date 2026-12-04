# B3 handoff — Round 6 (operations research / exact methods)

State: block 1 complete for B3. 15 K6 profiles, 3 H6 hypotheses, one probe (E6-B3-PROBE),
domain report, indices appended. Nothing committed (Lead commits at the block boundary).

## 1. What a successor must know first

- The probe's negative is the headline: **reduced-cost fixing / lock certificates with a
  1-tree bound are vacuous at reference quality AND at 28 % above it** (E6-B3-PROBE). Do
  not re-run this; do not propose a re-pricing loop.
- The two sound objects that survive are the **toehold count** (`Σ_{e∈T} r_e = c(T) − Q`,
  always 2 in the measured regime) and the **capped extension** `L(T\{e})` (always < c(T)).
  H6-B3-001 tests whether the toehold is a location or a root artefact.
- Run the probe only as:
  ```
  OMP_NUM_THREADS=1 B3_ROUNDS=1 B3_REPAIR=0 B3_DESIGN_ROOTS=4 \
    .venv/bin/python -m tsp.routes.r6_b3.probe_intermediate
  ```
  (default env vars make a 60-round master and cost ~15 min; do not use them on a loaded host).

## 2. Next actions, in order

1. **Audit the probe before citing it** (`AUD-V-6-*`): re-run on a clean checkout, check
   that `#{e∈T: r_e>0}` can exceed 2 with a stronger master (60 rounds), and that
   `Σ_{e∈T} r_e = c(T) − Q` holds numerically in every row.
2. **H6-B3-001 axis A** (10 CPU-min): improvement-cycle membership of the 2 toehold edges
   vs random tour edges and vs LKH-ascent α toeholds. Script to write:
   `tsp/routes/r6_b3/toehold_locator.py`.
3. **H6-B3-002 survival pilot** (15 min): is the certificate pool non-empty and persistent
   after 10 trials at 10–30 % of budget? Needs the pool to be built from the round-0
   master; at reference quality the pool is empty by the probe, so run early in the budget.
4. **H6-B3-003 gated kick** (≈ 10 CPU-min of LKH): requires a patch to `LinKernighan.c`
   (`PULSE_GATE`), 3 instances × 2 budgets × 5 seeds, 2 configs.
5. If and only if an LP becomes affordable (memory permitting): the only fixing-bearing
   object is the subtour LP bound; K6-B3-009/010/013 are the ones to re-open then.

## 3. Open questions left deliberately

- Does a stronger price master (60 rounds, or LKH's α ascent) change the *number* of
  toehold edges? Not measured beyond "still 2" on the 60-round runs of the exploratory phase.
- Is seed domination "n of n" on non-Euclidean / explicit instances? The probe uses
  Euclidean distance matrices only.
- What is the cap-extension value with LKH-calibrated π (rather than the round-0)?
- Concorde build (needs QSopt/CPLEX): not attempted; if a build appears, the only
  comparison worth making is bound quality vs LP vs 1-tree, not timing (charter §6).

## 4. Files

- `research/domains/B3-operations-research.md`
- `research/knowledge/K6-B3-001-concorde-root-cut-pulse.md`
- `research/knowledge/K6-B3-002-subtour-blossom-comb-separation.md`
- `research/knowledge/K6-B3-003-cut-pool-tentative-cuts.md`
- `research/knowledge/K6-B3-004-edge-elimination-reduced-cost-fixing.md`
- `research/knowledge/K6-B3-005-chained-lk-primal-start.md`
- `research/knowledge/K6-B3-006-pricing-restricted-graph-bound.md`
- `research/knowledge/K6-B3-007-held-karp-ascent-root-formation.md`
- `research/knowledge/K6-B3-008-lagrangian-decomposition-fixing-ratios.md`
- `research/knowledge/K6-B3-009-set-partitioning-column-generation-pool.md`
- `research/knowledge/K6-B3-010-circuit-alldifferent-propagation.md`
- `research/knowledge/K6-B3-011-dantzig-wolfe-benders-tour-subproblems.md`
- `research/knowledge/K6-B3-012-branch-and-bound-node-selection.md`
- `research/knowledge/K6-B3-013-mip-primal-heuristics.md`
- `research/knowledge/K6-B3-014-or-tools-cost-class-close-node-lns.md`
- `research/knowledge/K6-B3-015-reduced-cost-fixing-intermediate-maturity.md`
- `research/hypotheses/H6-B3-001-dual-toehold-locates-improvement.md`
- `research/hypotheses/H6-B3-002-certificate-pool-persistence.md`
- `research/hypotheses/H6-B3-003-evidence-gated-kicks.md`
- `research/empirical-findings/E6-B3-PROBE-intermediate-fixing.md`
- `tsp/routes/r6_b3/probe_intermediate.py` (raw output `tsp/routes/r6_b3/data/`, git-ignored)
- `research/routes/B3/{REPORT.md,HANDOFF.md,BRIEF.md}`
- appended: `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md`

## 5. Warnings

- Do not edit `research/knowledge/K6-B3-001/002/003` headers' priority arithmetic without
  re-running the charter formula: three earlier drafts disagreed and were synced.
- The domain report's §3.1 is the only place where the probe numbers are tabulated
  (besides E6-B3-PROBE); if re-measured, update both.
- The probe uses reference tours as the UB yardstick. Any *evaluated* algorithm must not
  read them (`research/algorithm_eval_protocol.md` A.3); keep the yardstick outside the loop.
