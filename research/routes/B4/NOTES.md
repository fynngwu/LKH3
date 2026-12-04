# B4 route notebook — Round 6 (numerical math / multiscale / scientific computing)

## Plan (written at startup, 2026-12-04)

1. Read AGENTS.md, ROUND6_CHARTER.md, PRIOR_COVERAGE.md (B4 section),
   RESEARCH_STATE_ROUND6.md, routes/B4/BRIEF.md, templates.
2. Read exact negative results: E5-A5-001, X5-A5-003, E5-A8-003.
3. Write DOMAIN report `research/domains/B4-numerical-multiscale.md` (150-300 lines).
4. Write 10-14 knowledge records `research/knowledge/K6-B4-NNN-*.md`, 15 sections,
   >=4 deep dives. File-by-file, written as each is finished.
5. Write 2-3 hypotheses `research/hypotheses/H6-B4-NNN-*.md`.
6. Append rows to research/knowledge/INDEX.md and research/hypotheses/INDEX.md.
7. Write routes/B4/REPORT.md and HANDOFF.md.

## Core intellectual position (decided before evidence collection)

The programme refuted a naive multigrid transfer that needed COARSE MOVES TO BE
IMPROVING. We must separate three claims the analogy makes:

- (A) coarse-to-fine *improving moves* (reorder clusters only can improve)
  -> refuted at 2-opt optima, E5-A5-001, best gain 0, p=1.14e-12.
- (B) coarse *energy/spectral* descriptors predict where repair cost lives
  -> refuted as a ranking signal (X5-A5-003) at least vs edge count.
- (C) multilevel with exact containment in the FIX objective (R=V^T restricted
  to unfixed edges) -> exact but conditionally empty (E5-A8-003).

Untouched:
- (D) error indicator as BUDGET ALLOCATOR (a-posteriori estimation): needs only
  concentration + stability of the indicator, not coarse improvement.
- (E) restriction/prolongation derived from the tour itself (tour-feasibility by
  construction), a *combinatorial* two-level scheme, not a geometric partition.
- (F) SMOOTHING/A-POSTERIORI theory: 2-opt optimum = "fold" in a discrete
  Lyapunov/energy landscape; inequality E(u) <= E(U) + C*sqrt(sum eta^2) style
  sharpening of the local-optimum gap is a theory question, not a search one.

## Discrimination experiment (designed, not run)

Property vs law: for each instance, compute 2-opt, 3-opt and Lin-Kernighan
optima; apply the SAME coarse operator (the tour-derived restriction) at each.
If "coarse correction empty" holds at 2-opt optima but NOT at 3-opt/LK optima
-> property of the move set. If it holds at all -> candidate law.
We can only specify this; the programme forbids LKH runs here.

## Probe budget
At most one <=2 min single-process probe, OMP_NUM_THREADS=1. Optional.
