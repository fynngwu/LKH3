# A9 HANDOFF — next block: run the matched-count grid on a clean interpreter

## State at handoff (2026-12-03)

- **Deliverable status: PARTIAL.** `acc_v0.py` is written; its two exact coarse solvers
  exist; the grid did **not** run clean.
- **Record filed:** `X5-A9-001` (Counterexample / Negative Result), status
  `inferred — pending clean measurement`. No `ALG5-A9-001` was minted: the mechanism has
  not survived (or failed) its own ablation, because the ablation numbers are not
  trustworthy.
- **Blocking defect:** REPORT.md §5(a). Same source, same interpreter, contradictory
  results across invocations (a 7-edge tour costed 126 then 208; `itertools.product`
  gave 6 then 4 tuples; `x in list` returned False for a present element). Reproduced
  with `python -B`, i.e. not a stale `.pyc`.

## Exact next steps (in order)

1. **Clear the instrument.** Run, on a clean host/interpreter:
   ```
   .venv/bin/python -B -m tsp.routes.r5_a9.acc_v0 --selftest --verbose
   .venv/bin/python -B -m tsp.mathtools.coarsen
   ```
   The selftest must reach **0 failures**. It checks, with references that do not use
   the code under test: the D5-AUX-001 witness (S1 = 46 = `coarsen.solve_ports`,
   S2 = 38 = `opt_ports` = brute force over block orders x directions); S1 vs
   `coarsen.solve_ports` and S2 vs `coarsen.coarse_optimum_bruteforce` on 14 random
   instances with a block of size >= 3; restored-tour feasibility by `verify`
   (permutation + degree 2 + one cycle + block contiguity); 2-opt/Or-opt local
   optimality by exhaustive scan; `best_3opt` vs the enumerated tour-set gap at n = 8.
   *If the contradictions reproduce on the new host, stop and escalate to the Lead — do
   not report any measurement until they are gone.*
2. **Fix the S2 solver to the two-seam formulation** (NOTES.md N1): state
   `(mask, current block, entry, exit)` plus the block-0 entry for the closure. The
   version in the file has been through several state formulations; the selftest is the
   arbiter.
3. **Run the grid** (REPORT.md §4) and fill the missing table:
   `policy x {S1, S2} x {adaptive, static} x {c2 on, off}` at B = 12 coarse solves, with
   `fine_ctrl` at B and at 4B.
4. **Decide the record.** Upgrade `X5-A9-001` to `proved for the measured families` if
   ACC never beats the matched control; mint `ALG5-A9-001` only if some configuration
   beats the *4B* fine control.

## What must not be repeated

- Do **not** compare an ACC run against a *2-opt* control: at k = 3 ACC_S1 contains
  strictly more moves than 2-opt, so that comparison is rigged in ACC's favour.
- Do **not** use a plain 3-opt control for k >= 4: `ACC_S1` deletes up to `3(k-2)`
  edges of the incumbent (NOTES N2), so 3-opt is a *weaker* control there and any "ACC
  wins" from it is an artefact.
- Do **not** quote `solve_ports` as the free-internal-order optimum (D5-AUX-001).

## Two findings for other routes (independently checkable, no reliance on A9's code)

1. **D5-AUX-001's "interface composition" cell.** The value 38 is right; the formula as
   written fixes the cyclic order and uses one inter-block edge per direction, which is
   the S1 object (46). Free internal order needs **two** seam edges per boundary. Flag
   for A10: the record's Lemma 3 should state the two-seam DP explicitly.
2. **The containment question behind E5-A5-001 open question 3** ("is `g_coarse = 0`
   implied by 2-opt optimality algebraically, for any partition?"). Answer: **no, and
   not even containment in 3-opt** — for k >= 4 a coarse re-ordering of a 2-opt optimum
   can delete up to `3(k-2)` edges of the incumbent, so if `g_coarse` is nevertheless 0 at
   17/17 optima, that is an empirical fact about the clustered family, not a corollary
   of 2-opt optimality. This is exactly the kind of "counterintuitive boolean" the
   repository rules say to trust only after reproduction: A5 should re-run the census
   on uniform instances and n = 11–12.
