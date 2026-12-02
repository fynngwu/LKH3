# ALG4-RE-001 — Free-boundary k-window polish of kicked tours (pre-registered, NOT yet run)

- **Type:** Algorithm (proposal + pre-registered experiment manifest)
- **Route:** RE (Round 4)
- **Owner:** re
- **Date:** 2026-12-02
- **Status:** proposed (pre-registered; no benchmark run by this route)
- **Strength:** speculative
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D4-RE-001, L4-RE-001, E4-RE-001, R2 (`research/notes/r2-block-lns.md`)

## Statement (mechanism, one change from R2)

R2 fixed **both** boundary vertices of a window and re-optimised the interior exactly; its
predicate is implied by LKH locality, so it is 0 on converged tours (L4-RE-001 (iii): 0/6 455
windows at k ≤ 16 on a 984-ppm tour). The proposed mechanism differs on **four** points, each
forced by a measured fact:

1. **Free boundary.** The window sub-problem minimises over *all* Hamiltonian paths of the window's
   k+1 vertices (D4-RE-001 (B)), not over interior reorderings with fixed ends. This removes the
   implication "LKH-local ⇒ no gain" and is the only predicate with measured content (E4-RE-001).
2. **Applied to kicked tours, not to the incumbent.** At trial acceptance time, the candidate
   produced by LKH's own double bridge (damage 7 000–150 000 ppm measured, `greedy_kick.py`) is
   polished before its cost decides acceptance. R2 polished converged tours (nothing to find).
3. **Anchored on FB-bad windows with budget alpha.** Only the `α` windows with the largest FB gain
   (the DP returns the gains natively) are solved; α is capped by a DP-transition budget of
   2·10^7 transitions per acceptance check (≈ 8 ms measured at k = 11: 1.4 s / 1 291 windows).
4. **Acceptance rule changed once**: accept a polished candidate when it beats the incumbent, or is
   within `τ` (e.g. 200 ppm) of it — the FB polish makes "near-miss" candidates worth keeping,
   which is impossible without a repair operator.

Everything else (LKH 5-opt, kicks, seeds, budget) is LKH 3.0.6 reference configuration, mechanism
compiled out when `R4_FBPOLISH = 0`.

## Assumptions

Mechanism sees only the instance and its own tours; **no reference tour, no optimal value** (charter
§5.1). Exact DP window sizes k ≤ 12 on n ≤ 2 500 (13 windows × 8 ms ≈ 100 ms per acceptance).

## Motivation

Reformulates MF-07 after the R2 failure; the failure diagnosis (predicate vacuity) is proved, not
assumed (L4-RE-001 (iii)).

## Derivation

L4-RE-001 shows *why* R2 cannot work (FO ⇒ nothing to find on converged tours) and E4-RE-001 shows
where the signal is (FB, within instance). A repair operator on kicked candidates is the minimal
change that uses FB.

## Evidence

None yet. Instrument and gap generator exist; the weak-local-optimum generator `climb.py` has an
unresolved bug (REPORT.md 18:55), so no part of this manifest has been exercised.

## Counterexamples

R2 itself is the counterexample to the fixed-outside version (0 ppm on 9 571 windows).

## Status

proposed 2026-12-02.

## **Pre-registered experiment manifest (for the Lead / EV; one-shot per candidate)**

- **Prediction (direction, regime, size):** on dev cells {d1291, nrw1379, fl1400, d1655, pr2392}
  × budgets {2 s, 10 s} × seeds {1,2,3}, `FBP(k=11, α=8)` improves the final verified cost over
  LKH 3.0.6 reference configuration in **mean gap by ≥ 100 ppm** (Round-4 "interesting" bar), with
  ≥ 60 % of paired cells improved and no cell worse by > 50 ppm. Effect would be *noise* if
  < 50 ppm. Mechanism attribution requires the `R4_FBPOLISH = 0` build to reproduce baseline
  tours bit-for-bit on 5 instances × 2 seeds (INSTRUMENTS.md gate).
- **Ablation set (each one change):** (a) polish converged tours instead of kicked candidates
  (predicted 0 ppm, replication of R2); (b) fixed-outside instead of free-boundary (predicted 0 ppm);
  (c) α = n/2 (all windows) with no budget cap (prediction: no further gain, large time cost).
- **Cost accounting:** every DP transition counts as time in the anytime column; model-free, table-free.
- **Never:** reference tours in the binary's inputs; the reference optimal value in any acceptance.
- **Where to run:** `research/solver-discovery/evaluation/queue/Q4-<NNN>-re.md`, Lead-scheduled,
  A/B interleaved, EV-verified.
