# B3 route report — operations research, exact algorithms and mathematical programming (Round 6)

- Route: B3. Owner: b3-or2. Date: 2026-12-04.
- Deliverables: `research/domains/B3-operations-research.md` (299 lines);
  15 K6 profiles (deep-dive: 001, 002, 003, 004, 014, 015; profiled: 005–011;
  screened-out: 012, 013); 3 transfer hypotheses; 1 probe finding (`E6-B3-PROBE`);
  this report and `HANDOFF.md`.

## What was produced and where

| item | path | note |
|---|---|---|
| domain survey | `research/domains/B3-operations-research.md` | 299 lines, §0–§9, fetched-source list §8 |
| profiles | `research/knowledge/K6-B3-001…015-*.md` | 15 files; 6 deep-dive, 6 profiled, 3 screened-out |
| hypotheses | `research/hypotheses/H6-B3-001…003-*.md` | toehold locator, certificate pool persistence, evidence-gated kicks |
| probe | `tsp/routes/r6_b3/probe_intermediate.py` | one probe, eil101/pr1002/u1k, ≤ 175 s, no LKH run |
| finding | `research/empirical-findings/E6-B3-PROBE-intermediate-fixing.md` | the only measured result of the route |
| index rows | `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md` | appended |

## The one answer that matters

**Intermediate maturity does not rescue reduced-cost fixing on a 1-tree bound.**
Measured (E6-B3-PROBE): at LKH reference quality (gap 9.7–12.8 % of c) and at 28 % above it,
no test locks a single tour edge — capped extension 7–32 % below c(T) at *every* edge, the
coefficient bound locks 0 of n, and *all n* tour edges are dominated under the weakest
(shortcut) seed-domination test, which no stronger dominance language can undo. The
toehold `#{e∈T : r_e>0}` is exactly 2 at every quality. Round 5's vacuity is therefore a
property of the ~10 % 1-tree gap, not of the tour's optimality; the non-vacuous regime
requires an LP-tight bound, which LKH does not have and which we cannot pay for on this
host at n ≥ 10k.

## Concorde's transferable architecture

The pulse (`CCtsp_cutting_loop`, read in the local 03.12.19 tree) contributes three design
patterns: (i) evidence-gated expensive separators (`no_tighten`, `nexttol`-gated pool
families), (ii) a dedicated price-to-certify step that bounds the cost of a restricted
graph, (iii) constant separator budgets. Only (i) transfers without an LP, as an
*evidence-gated kick* (H6-B3-003). (ii) survives as the audit K6-B3-006 but the in-repo
DELAUNAY evidence says the penalty would be ~0. (iii) is unmeasurable here.

## Top-3 nominations (with reasons)

1. **H6-B3-001 (dual toehold as a price)** — priority 15. Measured O(1) sound object, the
   only survivor of the vacuity line; one 10-minute experiment decides root-effect vs
   tour-effect. Pre-registration was corrected after the probe (§ Prediction of H6-B3-001).
2. **H6-B3-003 (evidence-gated kicks)** — priority 11. The "organisation of computation"
   thesis in the cheapest LKH-compatible form; a zero is as informative as a win.
3. **H6-B3-002 (certificate-pool persistence)** — priority 14. Decides the MEMORY module
   with data from existing CSVs; cheap enough to run regardless of block-2 funding.

## What could not be verified

- Concorde's PDF/tutorial/bb pages and the source README URL return 403 from this host;
  only the HTML README and benchmark page were verified over the network. The 03.12.19
  source tree used for line citations came from a local tarball, not this session's network.
- SCIP's `circuit` propagator documentation was not retrievable (404); no propagation rule
  is claimed from SCIP. Gurobi pages redirected without content; no Gurobi licence claimed.
- No LP was run; every statement about LP-based bounds (Held–Karp vs LP asymptotic ratio,
  column-production payoffs) is `[LIT-UNVERIFIED]` and carries no numbers.
- `dual.one_tree` behaved inconsistently during the session (a variant rejecting non-zero
  diagonals appeared); the probe wraps it and every reported row was produced after the
  wrapper existed, but an auditor must re-run on a clean checkout.
- The probe's own bug history (inverted comparison, root-frame mixing, statement before
  docstring) is recorded in the domain report and E6-B3-PROBE and must be re-checked.

## Bugs found and fixed in flight (kept on record)

1. Reduced-cost comparison inverted (`<` instead of `>`).
2. Pagh reduced cost computed in the wrong root frame (shift removed globally) — mixed a
   root-0-frame value with a best-root bound; the normalisation error the charter warns about.
3. Rotationally "correct but meaningless" lock test when the branch condition was
   mis-written; replaced by the capped extension and seed domination after the negative
   result was noticed.
4. `os.environ` read placed before the docstring (syntax/behaviour hazard).
5. Domain-report rows drifted from profile scores (11 vs 14, 12 vs 9, 2 vs 6); all
   recomputed from the charter formula and synced.
