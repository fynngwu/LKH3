# RESEARCH_STATE_ROUND7 — Phase 2 opens (AMSO prototypes A–D)

Updated by the Lead at wave boundaries. Read with `ROUND7_CHARTER.md` and your
`research/routes/R7<route>/BRIEF.md`.

## 0. State line

Round 7 opened 2026-12-07 on base `b1b3a28`. It owes **code and measured
results**, not a knowledge map. Ten routes in two waves (≤ 8 subagents in flight,
opencode channel `cc-switch-open-code-go` / `deepseek-v4.1-flash`).

## 1. What the Lead established before dispatch

- The fragment algebra and its two corollaries (charter §3.1) are implemented in
  `tsp/routes/r7_common/tourlib.py` and pass a 35-check selftest against
  `Instance.tour_length`.
- The decisive framing: compression is exact, so the fragment **source** is the
  variable that decides the round (§2 of the charter). `inc` is the calibration
  arm whose expected yield is exactly 0 by the R2/E5-A5-001 mechanism.
- Interface contract v1 (charter §4): every wave-1 route exposes named callables
  so integration does not depend on rediscovering signatures.

## 2. Routes and deliverables

| route | mechanism | first experiment | kill criterion |
|---|---|---|---|
| A1 | reversible compression algebra, ports, coarse writer | compression accounting on eil101/u1k/c1k | identity failure |
| A2 | multigrid V-cycle as a whole solver | V-cycle vs matched 2-opt | no win at 10 s on any dev cell |
| A3 | multi-solution consensus fragments, unfreezing | K = 5 consensus structure + constrained solve | consensus covers < 50 % |
| A4 | GPX2 / multi-parent / EAX reuse | 10 pairs × 3 instances vs best & mean parent | no child beats best parent |
| A5 | exact fragment order+orientation DP | yield by source (`inc`, `rand`, `disp`) | DP ≠ brute force |
| A6 | separators / boundary-state DP | small-n exact truth + separator profile | exact disagreement |
| A7 | nogoods, sound pruning | soundness + pruning rate by maturity | unsound deletion |
| A8 | mechanism × instance-class applicability | scope table on Round-7 CSVs | feature drift |
| A9 | AMSO loop (standalone + hybrid) | 36-cell main table | identity arm ≠ 0 ppm |
| A10 | independent verifier + fair benchmark + audit | verify all R7 runs, paired contrasts | verifier selftest |

## 3. Rules the Lead enforces at integration

1. A route with no passing selftest has produced no numbers; its table is marked
   `INSTRUMENT FAILED` and not quoted.
2. `inc` yields 0 ppm is a *confirmation*, not a disappointment. Any route that
   reports a large `inc` gain must show the identity arrangement was not used.
3. No record may claim a Round-7 performance win without an A10-verified tour and
   a paired contrast with CI. Dev numbers are labelled dev.
4. Nothing is committed that a reader cannot regenerate from the command printed
   beside it.

## 4. Log (Lead)

- 2026-12-07 10:20 — foundation `tourlib.py` written, 35/35 checks pass.
- 2026-12-07 10:35 — charter, 10 briefs, this state file; wave 1 dispatched.
- 10:22–10:50 — wave 1 ran; the user capped live subagents at **3**, so A2, A6,
  A7, A8 were stopped mid-flight and A1/A4 died at the context limit. A3 was
  relaunched once and its instrument still did not finish a selftest.
- 10:40 — measured seed diversity of the base tours: u1k, c1k, g1k, pr1002 return
  the **identical** tour across 3 seeds at 10 s; eil101 has 3 distinct optima.
  Recorded as the input to E7-A3-001.
- 10:45 — Lead's independent exact arrangement DP written and validated against
  all `(m−1)!2^m` arrangements (`reference.py`); two reconstruction defects found
  and fixed there, the same family as route A5's open failure.
- 11:00 — `amso.py` (Prototype D) written and green; `dp_ceiling.py` measured
  0 ppm in 45/45 ceiling cells; positive control 15/15 at k=8.
- 11:15 — equal-budget experiment (80 cells) and analysis: 0 wins, 53 ties/DNF,
  1 loss.
- 11:30 — records, index, phase report; round to be committed and pushed.

## 5. Round-7 verdict

The compression mechanism is **correct and inert as a re-optimiser**: exact DP over
the fragment order and orientation of a converged tour finds nothing, for three
fragment sources, because LKH's local optimality already covers the class. The
mechanism's live form is a *repair* operator (positive control: 1.000 recovery of a
3–16 % damage at 14 ms), which is the next experiment, not this round's result.
Six of ten routes produced no number; that is capacity, and it is recorded as such.
