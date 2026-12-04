# Route B8 — constraint solving / SAT / compilers / program optimisation — Notebook (Round 6)

Owner: b8-sat2. Started 2026-12-04. Working dir `/home/wufy/projects/LKH3`.

## Mandate (from BRIEF + lead message)

Round 6 route B8. The most valuable contribution is a **precise, sound definition of
"conflict" in tour local search** and the **strongest cheap SOUND nogood** learnable.

Central claim to develop: **a failed 2-opt move is NOT a conflict.** A conflict
candidate is a pair of edges that cannot coexist in any tour below the incumbent,
established by a bounded exhaustive check. Each record must state how the nogood is
verified, what it costs, and how it is used (soft penalty vs hard exclusion).

Auxiliary positions required:
- phase saving (last successful move direction per region);
- Luby / glucose restarts versus LKH's stagnation rule;
- LBD-style "recently useful" statistics;
- e-graph / equality saturation as a plateau representation, fitted against
  E5-A7-001 (two optimal tours 3 edges apart) and E5-A7-003 (single cost level).

## Plan / progress checklist

- [x] NOTES.md written (this file) — written first, before any reading, per instruction.
- [x] Read AGENTS.md, ROUND6_CHARTER.md, PRIOR_COVERAGE (B8), RESEARCH_STATE_ROUND6,
      B8/BRIEF.md, templates TECHNIQUE_PROFILE + TRANSFER_HYPOTHESIS.
- [x] Read prior empirical findings E4-RK-001, E4-AUX-001, E5-A7-001, E5-A7-003,
      L5-A4-001 (and whatever registry pointers they carry).
- [x] Literature fetch — skipped deliberately (no network); everything SAT-side is [LIT-UNVERIFIED].
- [x] Probe run: one, exhaustive n≤9, ~10 s, single process (script in HANDOFF §2, re-run and verified).
- [x] research/domains/B8-sat-compilers.md (282 lines, DOMAIN_REPORT template).
- [x] 14 knowledge records `research/knowledge/K6-B8-NNN-<slug>.md`, 15 sections,
      ≥4 deep dives (write each to disk immediately after finishing it).
- [x] 3 hypotheses `research/hypotheses/H6-B8-NNN-<slug>.md`.
- [x] research/routes/B8/REPORT.md + HANDOFF.md.
- [x] Rows appended to research/knowledge/INDEX.md and research/hypotheses/INDEX.md (append only; diff shows pure additions).
- [x] Final reply ≤15 lines: files written, top-3 nominations, unverified claims.

## Write discipline

Files are written one at a time as each completes. Nothing is batched to the end.
No git commit from this route. No LKH runs.

## Log

(timestamped notes appended below as work proceeds)

## Log — 12:35

Read AGENTS.md, ROUND6_CHARTER.md, PRIOR_COVERAGE (B8), RESEARCH_STATE_ROUND6,
BRIEF, both templates, and records E5-A7-001/002/003, E5-A6-002, E4-RK-001,
L5-A4-001, E4-RE-002, notes/r1-anytime-scheduling.md, notes/tool-mathtools.md,
tsp/mathtools/README.md + local.py.

**Probe decision.** One probe is permitted. The question that changes the ranking:
*is any non-trivial SOUND nogood ever "hot" at a near-optimal incumbent?* Answered
by exhaustive enumeration, n=8,9, families generic/symmetric/clustered (same
generators as E5-A7-001).

**Probe results so far (local computation, reproducible by re-running the script
in HANDOFF):**

1. **No tour strictly cheaper than the global optimum exists** in any of the 6
   enumerated cells (n=8,9; generic/symmetric/clustered seed 0), so
   `X_OPT = {T : c(T) < OPT} = ∅` there. Consequence: at the first cost level above
   OPT, `|X| = 1` in 5/6 cells (`symmetric n=8`: |X| = 3 at θ = OPT itself). The
   *set* of tours a nogood could prune at θ = OPT is empty; only θ > OPT has a
   nonempty X and there |X| is one tour — a nogood against it is a nogood against
   a single tour, not against a class.
2. **Falsifier of the whole idea, measured**: for every single-leaf template
   `A = E(T*) − {a,b}`, `A` alone is a sound 1-clause nogood (every tour containing
   `A` costs > OPT, 0 exceptions in 0/648 tested templates on the 6 cells where
   the branch was reached) — because the incumbent is optimal. This is the exact
   transfer of L5-A4-001's "vacuous at maturity": at c(T)=OPT the only true
   nogoods are anchored on E(T) and say "no tour better than the incumbent",
   which the search already knows.
3. **L5-A4-001's vacuity clause repeats at the template level** (predicted by me
   before the probe, confirmed by 2).
4. **Star nogoods** (two non-tour edges at one vertex, K=12 nearest non-tour
   edges): 0 sound out of 80 (n=8) / 135 (n=9) star pairs per instance, 0 in all 9 cells — the
   *unsoundness* rate is 100 %. So a star nogood is essentially never true and
   can only be used as a soft score, never as a hard exclusion, without witness.
5. **X geometry**: at the first level above OPT, |X| = 1 in 5/6 cells; only
   `symmetric n=8` had |X| = 3 with a k=2 pair. Consistent with E5-A6-002
   (difference is one alternating cycle) and with E4-RE-002 (few small cycles).

**Consequence for the route:** the honest B8 result is (a) a *definition* of
conflict and the clause-lattice (S4 template clause, star clause, longer
templates), (b) the theorem that sound learning is real only when
`c(T) − LB ≥ 1` and the learned clause is anchored on `E(T) \ A`, (c) the
measured statement that on *optimal* incumbents clause learning has zero recall by
construction, and (d) the one mechanism that survives all of this: **LBD-style
anchoring** — a decayed statistic of how many recent better-than-incumbent tours
share a template — which IS a violation-count for a clause, i.e. LBD has an exact
TSP meaning. Restart schedules and phase saving follow from the same data.

Probe run count: **1** (exhaustive n≤9, ~10 s, OMP_NUM_THREADS=1, single process).
No LKH runs.

## Log — 12:52 (corrections made after re-reading)

- Probe counts corrected: 360 templates/cell × 6 re-run cells = **2 160 scans, 0 S4
  firings**; the "0/1 536" figure in an early draft was a miscount and is retracted in
  REPORT / domain report / HANDOFF / K6-B8-002 (K6-B8-002 quotes per-size counts 0/672,
  0/864, which check out).
- Priority arithmetic in every K6 header recomputed by script (charter §8); several
  were wrong on first write and are fixed. K6-B8-002's first 16-section layout was moved
  to a `## Prelab` block so the 15 numbered sections match the template.
- H6-B8-001 statement rewritten: it now names the per-pair count `N(a,b)` explicitly
  (the LBD-form statistic), so the pre-registered sign test is about a computable number.
- **No git commit** (Lead commits). Write scope respected: `research/domains/B8-*`,
  `research/knowledge/K6-B8-*`, `research/hypotheses/H6-B8-*`, `research/routes/B8/`,
  plus append-only edits to the two INDEX files.
