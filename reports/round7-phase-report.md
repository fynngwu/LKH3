# Round 7 phase report — Phase 2 opens: AMSO prototypes A–D

**Date:** 2026-12-07 · **Lead:** root agent · **Base:** `b1b3a28`
**Scope:** prototype construction, exact-DP measurement, one equal-budget
experiment, honest route accounting.
**Status:** complete for what was funded. No claim about the frozen test set.

Read with `research/INDEX-ROUND7.md` (inventory), `research/ROUND7_CHARTER.md`
(the contract) and `research/RESEARCH_STATE_ROUND7.md` (state).

---

## 1. Executive summary

The user's Phase-2 brief asks for a solver framework (AMSO) that compresses stable
local structure into path fragments with boundary states, optimises the coarse
problem exactly, expands, and refines — and it asks for code and measurements, not
a plan. This round delivered the three prototypes that make the hypothesis
falsifiable, and it falsified the design as a *re-optimiser* with a clean
mechanism-level result:

| quantity | value |
|---|---|
| prototypes built and running | 3 of 4 as code (A, B, D), C as a census instrument |
| exact-DP ceiling cells (converged tours, 3 fragment sources) | **45** — gain **0 ppm in every one** |
| positive-control cells (deliberate damage, breakpoint-aligned cuts) | 45 — recovery **1.000 in 42**, 0.664/0.708/0.000 in 3 explained misses |
| equal-budget cells (4 instances × 2 budgets × 2 seeds; 16 baseline + 64 arm cells) | **64 arm cells** — 0 wins, 51 ties, 2 losses, 11 DNF vs LKH |
| records minted | 7 (`D7-A1-001`, `E7-A1-001`, `ALG7-A5-001`, `E7-A5-001`, `E7-A3-001`, `ALG7-A9-001`, `E7-A9-001`) |
| routes with quotable numbers | 4 of 10 at table close (A1, A5, A3-by-census, A9); A3's own instrument was validated afterwards |

**The finding, in one paragraph.** Compression is exact (D7-A1-001): an arrangement
costs exactly its frozen internal lengths plus its port connections, so compressing
loses nothing. That exactness has a corollary the design did not confront: the
incumbent's own arrangement is always feasible, so the fragment class can only
contain something better if the fragments are built from information the incumbent
does not have. The three natural sources — contiguous cuts (`inc`), size-matched
random cuts (`rand`), cuts at the longest edges (`disp`) — were solved *exactly*
(order and orientation, all `(m−1)!2^m` arrangements, validated against brute
force) on five converged LKH tours, and **none of the 45 fragment systems admits a
cheaper tour**. The reason is not the solver: LKH's 5-opt local optimality already
dominates block reordering at this granularity, which is also why `E5-A5-001` and
R2 measured zero. The loop therefore reduces to "LKH with a budget split" and ties,
except where the split costs something (both losses on one cell, +30 ppm) or where
an ensemble must be paid for first (the `cons` arm, DNF in 11/16 cells).

**What would change the verdict** is not a better coarse solver but a fragment
source that looks outside the incumbent, in a regime where the incumbent is far
from converged and the coarse problem is still small. Section 6 names the two
experiments that meet that description.

## 2. What was built

```
tsp/routes/r7_common/tourlib.py     fragment algebra + contract selftest (35 checks)
tsp/routes/r7_common/reference.py   independent brute force + Held–Karp + exact
                                    arrangement DP + a second distance implementation
tsp/routes/r7_a1/compress.py        cut rules, supernode matrix, coarse TSPLIB writer,
                                    round-trip check, compression accounting
tsp/routes/r7_a9/amso.py            the loop: 3 modes, 4 sources, exact/relaxed coarse
                                    solve, end-to-end stage accounting, identity arm
tsp/routes/r7_a9/dp_ceiling.py      mechanism ceiling by fragment source
tsp/routes/r7_a9/consensus_census.py  Prototype C census
tsp/runs/r7_a9/run_main.py          equal-budget driver (baseline + 4 AMSO arms)
tsp/routes/r7_a9/analyze.py         paired analysis, W/L/T/DNF, sign test
```

Interface contract v1 was fixed before dispatch (`ROUND7_CHARTER.md` §4), so the
five components exchange fragment systems through one representation and one cost
identity. Everything runs with `.venv/bin/python`; every table carries the command
that regenerates it.

## 3. The mathematics

**(★) Exactness.** For a partition of `V` into ordered fragments with ports,
`c(expand(π,o)) = Σ int(F_i) + Σ conn(...)`. Implemented twice
(`arrangement_cost`, `arrangement_cost_identity`) and checked against
`Instance.tour_length`; brute force over all arrangements agrees.

**Corollary A.** Cutting a tour `T` gives a class containing `T`, so
`OPT(𝔉) ≤ c(T)`. Hence a re-optimisation of *order and orientation* on fragments
cut from an incumbent can never be worse and can only be better if a cheaper tour
is in the class. This is the exact statement behind R2's and E5-A5-001's zeros —
and it predicts this round's ceiling result before it was measured.

**Corollary B.** Compression itself loses nothing; the only losses are the
supernode relaxation (measured: **gap 0** on the incumbent's own order in all 15
accounting cells) and any heuristic above the exact-DP ceiling.

**Cost model.** Exact fragment DP at n = 1000: `m=8` 14 ms, `m=10` 92 ms, `m=12`
559 ms, `m=14` 3.2 s, `m=16` ~33 s. The budget therefore caps `m ≈ 12`, i.e. ~80
nodes per fragment at n = 1000 — which is exactly the granularity at which LKH is
already locally optimal.

## 4. The experiment

Ceiling (no budget charged): 5 converged instances × 3 sources × `m ∈ {4,8,12}`
(`rand` ×3 draws) = 45 cells, exact DP, every expansion verified.

| source | m=4 | m=8 | m=12 |
|---|---|---|---|
| inc | 0.00 ppm (0/5) | 0.00 (0/5) | 0.00 (0/5) |
| rand | 0.00 (0/15) | 0.00 (0/15) | 0.00 (0/15) |
| disp | 0.00 (0/5) | 0.00 (0/5) | 0.00 (0/5) |

Positive control (the machinery can find gains): damage the incumbent with a
double bridge, cut the damaged tour at its `k` longest edges so the original tour is
in the class — recovery 1.000 in 12/15 (k=4) and 15/15 (k=6,8) cells; the three
k=4 misses are cells where a bridge edge was not among the 4 longest, i.e. the
original tour was genuinely outside the class.

Equal budget (`cost_at_budget`, end-to-end wall clock, both arms with the
protocol's grace):

| arm | cells | mean ppm | W | L | T | DNF |
|---|---:|---:|---:|---:|---:|---:|
| `amso_rand` | 16 | +0.0 | 0 | 0 | 16 | 0 |
| `amso_inc` | 16 | +1.9 | 0 | 1 | 15 | 0 |
| `amso_disp` | 16 | +1.9 | 0 | 1 | 15 | 0 |
| `amso_cons` | 16 | — | 0 | 0 | 5 | **11** |

## 5. What failed, and why it matters

1. **Six of ten routes produced no quotable number at the time of the table.**
   The user capped live subagents at 3 mid-round; four routes were stopped and two
   died at the context limit. Their modules exist and their state is documented
   (A2's 2-opt check, A5's red self-check — `orient` convention, arithmetic verified,
   see the correction below — A6's Held–Karp reconstruction, A7's `extmin` failing a
   permutation-oracle check, A4's missing selftest entry point). One of the six came
   back green after the table was closed: **A3's `consensus.py` now passes its
   selftest (0 failures, seven defects fixed)** and reproduces the Lead's census
   frozen-edge sets exactly, so its route moves from "unverified source" to
   "validated instrument". This is the round's biggest weakness and it is a capacity
   fact, not a scientific one.
2. **The instrument failure mode repeated — and then misled the Lead.** A5's DP
   reported a value its own reconstruction did not achieve, twice, in two
   independent implementations, so every DP here now asserts
   `value == identity == expansion`. The Lead then over-read the same signal: from
   a failing selftest printing `bruteforce X != claimed Y` with `Y < X` it inferred
   that the DP *under-estimated* the optimum, and published "unsound" for five
   hours. A three-way cross-check (A5 DP, A5 brute force, reference DP, reference
   brute force) on 23 systems showed agreement in 23/23: the defect is the `orient`
   convention at the `tourlib` boundary (read by position, `0/1` treated as `±1`),
   not the search. Both lessons are in `ALG7-A5-001`: an assertion that catches a
   bug does not tell you which side of it is wrong, and a *sign* in a comparison is
   not a diagnosis.
3. **The `cons` arm is not implementable inside its own budget** as specified: the
   ensemble costs `K·B`, and at the budgets where the ensemble is diverse the
   consensus lands at `m = 57`, past the exact solver. DNFs, not ppm, are the
   honest report.
4. **The dev set was too easy.** u500 and c1k converge in 3–7 s, so most equal-budget
   cells are ties between two LKH runs. A discriminating test needs n ≈ 5 000–20 000
   at 2–5 s, which the host's 1–3 GB of free RAM did not allow.

## 6. What to fund next (in order)

1. **Kick + exact-DP repair at scale.** The positive control already shows that
   cutting at the `k` longest edges and solving exactly recovers a real damage at
   14 ms for `m=8`. Iterate `double bridge → cut → exact DP → accept` inside a
   budget on n = 1 000–5 000 against LKH. This is the one configuration the
   evidence supports and nobody measured.
2. **The `m > 16` path.** `write_coarse` (A1) + LKH on the coarse instance + expand
   + polish, at n = 5 000–20 000 where 16 fragments of ~1 000 nodes is small.
   Memory, not time, is the blocker.
3. **A fragment source that looks outside the incumbent**: e.g. certified-edge
   exclusion (`T-ME-001`) or a-posteriori budget allocation (H6-B4-001), neither of
   which was tried with this compression machinery.
4. **Fix, do not discard**: A5's `segdp.py` (reconstruction only), A2's 2-opt
   check, A6's Held–Karp walk, A7's `extmin` formula. Each is a small, known defect.

## 7. Boundaries

Dev split only; single core; two seeds; one budget pair; no frozen-test run; no
reference optimum or tour entered any solver. No record is promoted to reviewed and
no `AUD-V-7-*` exists — route A10 was never launched, so the Lead's cross-checks
(the reference DP, the brute-force arrangement enumeration, the identity arm) are
reported as cross-checks.
