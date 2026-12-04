# S2 — route brief (Round 6): transfer matrix and hypothesis consolidation

**Read first:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md`, then
**all** of `research/domains/B*.md`, `research/knowledge/K6-*.md`,
`research/hypotheses/H6-*.md`, `research/features/TAXONOMY_ROUND6.md` and
`research/features/TABLE_ROUND6.md`.

**Write scope:** `research/transfer/`, `research/routes/S2/`. Append-only to
`research/knowledge/INDEX.md` if you find an unindexed record. Do not commit.

You are the synthesizer. You do not mine new domains and you do not run
experiments. Your job is to make the block's output *decidable*: turn ~120
profiles and ~30 hypotheses into one matrix, one ranked shortlist, one
consolidated hypothesis set, and one honest audit.

## Deliverables

1. `research/transfer/MATRIX_ROUND6.md`
   - Rows: the 16 solver modules (charter §3). Columns: technique families.
   - Cell: count of profiles + best priority score + the strongest evidence tag
     available (`[LIT]`/`[DOMAIN]`/`[HYP]`/`[MEASURED]`).
   - A second matrix restricted to `[MEASURED]` or `[DOMAIN]` evidence, so the
     reader can see how much of the map is actually grounded.
   - Modules with **no** candidate technique are a finding; list them.
2. `research/transfer/DISTINCT_COUNT.md`
   - How many *substantially distinct* mechanisms the block produced, with the
     de-duplication rule stated (two profiles are the same mechanism if they
     share data structure + update rule + invariant). Report the raw count, the
     deduplicated count, and the 10 largest duplicate clusters.
   - The user's target is ≥100 distinct; say whether it was met.
3. `research/transfer/TOP50_ROUND6.md`
   - The 30–50 techniques worth deeper analysis, each with: ID, module,
     mechanism in one line, expected gain bracket, cost, why it is not a closed
     line (cite the closed record and the mechanism difference), and the single
     cheapest decisive experiment.
   - Then a **top 8** with a half-page each: the five the Lead should fund and
     the three that are high-value-but-expensive (long-term queue).
4. `research/transfer/HYPOTHESES_ROUND6.md`
   - Consolidated, deduplicated 15–30 hypotheses with a ranking table
     (hypothesis ID, module, regime, expected gain, cost, falsification
     condition, priority).
   - Mark every hypothesis that duplicates a closed line as `abandoned` with the
     record that closes it.
5. `research/transfer/AUDIT_ROUND6.md`
   - Consistency audit over the block's files: broken cross-references; K6
     records missing a required section; H6 records whose `Derived from` IDs do
     not exist; score arithmetic that does not match the stated formula;
     `[HYP]` written in the indicative; citations to URLs never fetched (spot
     check the most load-bearing 20); duplicate IDs; two routes claiming the
     same technique without a boundary statement.
   - A table of findings with severity and the file to fix. Do not fix other
     routes' files; report.
6. `research/transfer/PORTFOLIO_ROUND6.md`
   - The specialist-library plan: which specialists are implied by the matrix,
     what each would own, the ideal-selector upper bound **estimator** (define
     it precisely, including how to compute it from existing LKH/EAX runs
     without touching the frozen test set), the cheap-feature ladder, and the
     break-even formula for the selector's own cost.
   - If the existing run data under `tsp/runs/` is sufficient to compute the
     upper bound for the current {LKH default, LKH QUADRANT, EAX} library, do it
     and report it with the command; if not, state exactly what is missing.
7. `research/routes/S2/REPORT.md` + `HANDOFF.md`.

## Rules

- You may read everything; you may write only in your scope. Never edit a K6/H6
  record to make it consistent — report the inconsistency.
- Distinguish, in every table, *grounded* (LIT/DOMAIN/MEASURED) from *hypothesis*.
  The block's headline claim must be a count of grounded mechanisms, not of files.
- If the block's output does not support a coherent top-5, say so and explain
  which route's failure caused it. A negative synthesis is an acceptable result.
- Budget: ~20 CPU-minutes; no LKH timing runs.
