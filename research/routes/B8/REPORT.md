# Route B8 — Report (Round 6, block 1)

**Domain:** constraint solving, SAT, compilers and program optimisation.
**Owner:** b8-sat2. **Date:** 2026-12-04. No git commit (Lead commits at the block boundary).

## What was produced

| deliverable | file(s) | notes |
|---|---|---|
| domain report | `research/domains/B8-sat-compilers.md` (282 lines) | 14-technique inventory, 5 deep dives, top-3, rejected list |
| technique profiles | `research/knowledge/K6-B8-001 … 014` (14) | 4 deep dives (001 CDCL, 002 nogoods, 003 LBD/activity, 004 e-graphs); all 15 sections + a prelab on 002 |
| transfer hypotheses | `research/hypotheses/H6-B8-001 … 003` | soft pair statistics, band-automaton subsolver, gated two-scale restart |
| notebook | `research/routes/B8/NOTES.md` | plan, probe log, read list |
| handoff | `research/routes/B8/HANDOFF.md` | state, probe script, next actions |
| index rows | appended to `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md` | append-only |

## Headline results (in order of importance)

1. **A conflict in tour local search is not a failed move.** It is an edge set `A` no
   tour below the threshold `θ` contains. The strongest cheap sound nogood we found is
   the **template clause** `E(T*) \ {a, b}` (K6-B8-002 S4): a tour containing it is the
   two paths plus exactly two reconnection edges, so completeness is a **3-element
   enumeration** and soundness is an exact integer check — no 1-tree, no prices, no
   full-graph oracle. Used as **hard exclusion** (it is a certificate, K6-B8-013); soft
   scores use S4′ (first witness) and are allowed to be wrong.
2. **Measured: clause learning is vacuous at a mature incumbent** — 0 template scans fired
   out of 2 160 (360 templates × 6 cells) at n = 8, 9 across 9 cells; star clauses were 0 sound
   out of 80–135 per instance. This is structural: at `θ = OPT` every set of tour edges is
   "not contained in any better tour" *because there is no better tour*, so all clauses
   are true and none prunes. This reproduces `L5-A4-001` clause 4 from the SAT side and
   explains `E5-A7-003` (single cost level) as "Ω_θ is empty".
3. **LBD has an exact TSP meaning** as a per-template *violation count* with decay
   (K6-B8-003). Its sign at a mature incumbent is the one genuinely open cheap question
   (H6-B8-001). `cnt(A) = 0` ⇔ S4 clause; `cnt(A) ≥ 1` ⇔ soft score.
4. **E-graphs are analogy-only for tours** (K6-B8-004): congruence never fires on a
   single-expression object, and the "extraction" degenerates to the anti-escape
   direction `E5-A7-002` already measured. A band automaton (K6-B8-010) is the better
   plateau representation because it admits *credible* (not equal) costs.
5. **Restarts: the transferable part is the trigger statistic, not Luby** (K6-B8-006),
   and H6-B8-003 is gated by a zero-CPU predictive test so the Round-1 negative can be
   respected rather than re-run.

## Top-3 nominations

1. **H6-B8-001** (soft witness-based pair statistics, K6-B8-002/003) — decides the sign
   of the only stateful statistic this field offers; cheapest experiment in the route
   (reuse trial logs + one uniform sample). **Do not** run any hard-exclusion variant at
   mature incumbents; the probe already speaks.
2. **H6-B8-002** (band automaton over candidate-pool ports, K6-B8-010/014) — the only
   sound *subsolver* candidate; ~20 CPU-min; yields an exact local-isolation certificate
   (`T5-A7-001` is the global analogue at n ≤ 9). Control **must** be an
   enumeration-complete 3-opt (`X5-A5-002` alarm H).
3. **H6-B8-003** (two-time-scale restart trigger, gated offline), K6-B8-006 — 10 CPU-min
   offline gate, then 20 CPU-min; closes the *statistic* half of an only partially closed
   question.

Fourth, if budget grows: **K6-B8-005 phase saving** (O(n) bytes, ~1 h, seed-noise risk
high given `E4-RK-001`).

## What could not be verified

- **No literature was fetched.** No URL appears anywhere in B8's output. Every SAT/compiler
  claim is `[LIT-UNVERIFIED]` without page or benchmark numbers (charter §2.1 respected;
  `## 9 Unverified background` in the domain report lists what to fetch first).
- All "cost" figures in the K6 headers (µs per set test, ms per trial, `O(2^m)` states) are
  design estimates or from the programme's prior measurements (`research/notes/r1-anytime-
  scheduling.md`, prior coverage "8–13 ms per trial at n≈2.4k"); only the probe figures are
  measured this session.
- Whether the template-clause probe fires at **non-mature** incumbents is untested (n ≤ 9
  instances have no non-mature regime worth probing: the optimum is the global optimum).
- The claim "the e-graph has no TSP application" is an argument, not a measurement; the
  supporting measurement is `E5-A7-001`'s family census (prior work).
- The C-side cost of the pair-exclusion filter inside LKH is unmeasured (no LKH runs
  allowed this block).
