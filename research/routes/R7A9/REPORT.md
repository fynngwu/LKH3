# R7A9 REPORT — AMSO integration (Prototype D)

**Status:** complete. `tsp/routes/r7_a9/amso.py` (selftest green), an equal-budget
driver `tsp/runs/r7_a9/run_main.py`, an analyzer `analyze.py`, and the mechanism
ceiling `dp_ceiling.py`.
**Records:** `ALG7-A9-001`, `E7-A9-001`.

## What was built

A loop with three modes (`hybrid` = LKH warm-up + polish, `standalone` = numpy
2-opt/or-opt, `dp_only` = the identity arm), four fragment sources (`inc`, `rand`,
`disp`, `cons`), an exact fragment solver for `m ≤ 16` and a greedy+exact-orientation
solver above it, and end-to-end timestamped accounting with
`cost_at_budget` reconstructed from the stage trace.

## Result

0 wins, 53 ties/DNF, 1 loss against LKH-3.0.6 at equal budget on 80 dev cells
(`E7-A9-001`). The `cons` arm DNFs 11/16 because the ensemble is paid for inside
the budget. The DP ceiling (`E7-A5-001`) explains the zeros: the fragment class
of a converged tour contains nothing better.

## What the loop is still good for

* As a **repair operator**: the positive control shows the exact DP recovers 1.000
  of a 3–16 % damage in 15/15 cells once the cut points align with the damage, at
  14 ms for `m = 8` (n = 1000). A kick + exact-DP-repair loop is the one
  configuration this round did not measure and that the evidence supports.
* As the **accounting harness** every future compression claim must use: the
  identity arm makes "compression changed nothing" detectable in one command.
