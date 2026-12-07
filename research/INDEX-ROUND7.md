# Research index — Round 7 (Phase 2 opens: AMSO prototypes A–D), 2026-12-07

Base `b1b3a28`. Read `ROUND7_CHARTER.md` (contract), `RESEARCH_STATE_ROUND7.md`
(live state) and `domains/PRIOR_COVERAGE.md` (closed lines) first.
Phase report: [`reports/round7-phase-report.md`](../reports/round7-phase-report.md).

## 1. Headline

The round asked whether high-quality tours contain stable structure that can be
*compressed* into ported path fragments, the coarse problem solved exactly, and the
result expanded back. It built the three prototypes that make the question
answerable (A compression, B exact fragment DP, C consensus census) plus the loop
(D), and measured them.

**The compression algebra is exact** (D7-A1-001): expanding an arrangement costs
exactly the frozen internal lengths plus the port connections. **And that is the
problem**: because the incumbent's own arrangement is always feasible, the
fragment class of a converged tour can only contain something better if the
fragment source *looks outside* the incumbent — and the three natural sources do
not. Measured: **0 ppm in 45/45 exact-DP ceiling cells** (E7-A5-001), with a
positive control that recovers 1.000 of a deliberate 3–16 % damage once the cut
points align.

At equal end-to-end budget the loop therefore cannot win: **0 wins, 51 ties,
2 losses, 11 DNF in 64 arm cells** (E7-A9-001), and the consensus arm DNFs 11/16 because the
ensemble must be paid for inside the budget it is meant to save (E7-A3-001).

## 2. What is new and load-bearing

| item | result | record |
|---|---|---|
| Fragments as ported paths; exactness identity (★) and its two corollaries | proved, implemented twice, cross-checked against `Instance.tour_length` | `D7-A1-001` |
| Compression accounting (frozen length, bits removed, relaxation gap) | 15 cells, 0.71→0.98 frozen, 414–8462 bits, gap 0 on the incumbent's order | `E7-A1-001` |
| Exact fragment order+orientation DP | correct vs all `(m−1)!2^m` arrangements; measured cost model (m=8: 14 ms, m=12: 559 ms, m=16: ~33 s at n=1000) | `ALG7-A5-001` |
| Does any fragment source admit a cheaper tour? | **no**, 0/45 cells, three sources; positive control 15/15 at k=8 | `E7-A5-001` |
| Is a K-seed consensus informative where it is affordable? | no: identical tours at convergence (`m=1`), `m=57` where they differ, K× budget to build | `E7-A3-001` |
| AMSO loop, standalone + LKH-hybrid, end-to-end accounting | runs, verified, and loses/ties | `ALG7-A9-001`, `E7-A9-001` |

## 3. The two numbers that decide the round

1. **0 ppm in 45/45** ceiling cells — the class is empty, not the solver weak.
2. **0 wins in 64** arm cells (51 ties, 2 losses, 11 DNF) — and the ties are structural (the warm-up
   *is* LKH), so the honest reading is that the mechanism adds nothing yet.

## 4. What was *not* delivered, and why

The user's ten-route plan was executed as ten briefs; a mid-round instruction
capped live subagents at 3, so four routes were stopped mid-flight and their state
is recorded honestly rather than dressed up:

| route | state | what exists | numbers? |
|---|---|---|---|
| A1 | complete (Lead-completed the records) | `compress.py`, green selftest | yes, `E7-A1-001` |
| A2 | stopped by the cap | `multiscale.py` (selftest **failing**: its own 2-opt check) | **no** |
| A3 | instrument **validated** at the end of the round | `consensus.py` (selftest 0 failures; reproduces the Lead's frozen-edge set exactly on both census cells) | census is the Lead's, `E7-A3-001`; module ready to regenerate it |
| A4 | died at startup | `recombine.py` (no selftest entry point) | **no** |
| A5 | instrument **unvalidated** (selftest red, arithmetic cross-checked green) | `segdp.py` (15/30 systems fail its own check; `solve_exact` agrees with the reference DP on **23/23** Lead systems, so the defect is the `orient` convention at the `tourlib` boundary, not the DP) | Lead DP instead, `ALG7-A5-001`, `E7-A5-001` |
| A6 | stopped by the cap | `separators.py` (Held-Karp reconstruction raises; separator search partially cross-checked) | **no** |
| A7 | instrument unvalidated | `nogood.py` (`extmin` disagrees with a permutation oracle as the route reports it; `propagate` raises by design) | **no** |
| A8 | tool built, one labelled FAIL | `scope.py` (45 pass / 1 power-property FAIL), no mechanism×class table (too few cells) | **no** |
| A9 | complete (Lead) | `amso.py`, `run_main.py`, `analyze.py` | yes, `E7-A9-001` |
| A10 | not launched (cap) | — | Lead verification only |

Six of ten routes produced no quotable number. That is the round's largest
weakness and it is a *capacity* result, not a scientific one: the three routes
that were allowed to finish (compression, exact DP, consensus census) are the
three whose answers the round needed, and they are the three that delivered.

## 5. Verification status

* `tourlib --selftest`: 35/35.
* `reference --selftest`: 0 failures, including a regression test for the `m = 1`
  branch (found and fixed while building the Prototype-C recovery cell: it indexed
  the matrix 1-based and dropped the closing edge; it never reached an accepted
  tour, because every expansion is re-measured with `check_tour`).
* `compress --selftest`: 0 failures (one defect fixed: the `m = 1` branch).
* `amso --selftest`: 0 failures (14 checks, including the identity arm = 0 ppm).
* `r7_a3.consensus --selftest`: 0 failures (last edit of the round; seven defects
  fixed, one of them measured rather than assumed — a reversal changes **4**
  undirected occurrences, verified over all start/length pairs).
* Every tour in every table passes `harness.check_tour` (permutation + length
  recomputed by the harness, not by the route).
* No record is promoted to reviewed. `A10` did not run, so no `AUD-V-7-*` exists;
  the Lead's cross-checks are reported as cross-checks, not as an audit.

## 6. Boundaries of every claim above

Dev split only (`eil101, u500, c1k, u1k`, plus the five converged instances for
the ceiling). The frozen test split was not touched. Single core, one budget pair,
two seeds. Where the paper record says "ties", read "LKH with a budget split", not
"a working mechanism".
