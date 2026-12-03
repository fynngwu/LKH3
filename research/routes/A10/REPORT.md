# A10 REPORT — Block 1 + Block 1b (independent verification of the Round-5 opening)

- **Route:** A10 (independent verifier — author of no Round-5 claim)
- **Date:** 2026-12-03 (Asia/Shanghai)
- **Deliverable:** [`AUD-V-5-001-round5-opening-cases.md`](../../audits/AUD-V-5-001-round5-opening-cases.md)
- **Code:** `tsp/routes/r5_a10/` (`core.py`, `block1_*.py`, `verify_*.py`, `selftest.py`)
- **Selftest:** `.venv/bin/python -m tsp.routes.r5_a10.selftest` → **6/6 checks passed**

## Method (honoured literally)

Block 1 was executed **blind**. Items (i)–(v) were derived by hand and coded in
`block1_*.py` *before* `research/RESEARCH_STATE_ROUND5.md` §4 or
`tsp/mathtools/coarsen.py` were opened. Only then were the verification scripts
(`verify_lead_s4.py`, `verify_coarsen_structure.py`) written. The blind code
needed three self-corrections, all recorded because they are evidence about how
easy these sign errors are:

1. My first sym4 draft put the regime switch at `a = 2b`; enumeration showed the
   true switch is **`a = b`**.
2. My first "pairs inside the all-`b` tour" set was wrong — that tour has only
   **one** `b`-edge pair, not four.
3. `vertex_seq_from_tour` initially returned `n−1` vertices; fixed and asserted.

These are my errors, not the Lead's, and are listed so that a successor can see
the audit was not written backwards from the answers.

## Headline result

**The Round-5 opening cases are half right, and the half that is wrong is the
load-bearing half.**

- §4's numbers for the two 4-node fixtures **reproduce exactly** — under the
  module's definition of `R` as an **integer compression error**, not a
  probability. §4 never states which one it means, and under the natural
  probability reading `R(diag) = 2·min(a,b)` is not even in `[0,1]`.
- §4's **scoping** is wrong in three places: "every single edge has `R = 0`"
  (false for `b < a`), the `2(b−a)⁺` pair law (covers 4 of 15 pairs), and
  "the joint failure needs `b > a` strictly" (the true condition is `a ≠ b`).
- The **structural claim** in `coarsen.py` ("the compressed space **is** a union
  of edge-locked spaces"; "there is **no** decompression error") is **false**.
  The coarse space is a strict subset of the contiguous space whenever a block
  has size ≥ 3: 2 vs 18 tours at `k = 2`, 8 vs 72 at `k = 3`.
- Consequently **`solve_ports` is not exact**, and the decisive witness is a
  tour that is contiguous on both blocks, costs **38**, and is missed by the DP
  which returns **46**.

## What I found that the Lead's selftest cannot

`coarsen.selftest()` uses only blocks of size 2. For a block of size 2 the
"given internal vertex order" is the *only* internal Hamiltonian path, so the
coarse space and the contiguous space coincide and the defect is invisible by
construction. Every size-2 fixture in the round — including the `x=(0,2,3,6)`
merge, `A={0,1}`, `B={2,3}` — validates the merge but has **zero** power to
detect the error. The first fixture with a block of size 3 exposes it
immediately.

## Ledger summary

| verdict | rows (1–24) |
|---|---|
| PASS | 13 |
| FAIL | 6 |
| PARTIAL | 3 |
| NOT REPRODUCED | 1 |

Counting clauses rather than rows: **15 PASS / 6 FAIL / 7 PARTIAL / 1 NOT
REPRODUCED** over 29 clauses. The six FAILs are §4 clauses 5 and 6, the
`coarsen.py` structural claim (11), `solve_ports` exactness (12),
`T5-AUX-001`'s survival table (18), and the assertion direction in the Lead's
own `r5_aux/space_gap.py` (24).

## The Lead's own new probe found the same gap — and its assertion is backwards

While this audit was being written, `tsp/routes/r5_aux/space_gap.py` appeared.
It defines exactly the distinction this audit makes: **S1** = tours traversing
each block contiguously *in a fixed internal order* (that is `solve_ports`),
**S2** = tours traversing each block contiguously *in any internal order*. It
then **crashes**: `AssertionError: S1 is a subset of S2: 438 > 374`, because it
asserts `s2 <= s1` on the grounds that `S1 ⊆ S2` — but containment gives
`min S1 ≥ min S2`, the opposite inequality.

Removing the assertion, the measurement is the round's real Q2 answer:
fixing the internal order costs **up to 138 units** at `n = 9` (blocks `3+3+3`),
on 6 of 12 instances, and nothing on the other 6. Table in
`AUD-V-5-001` §"The Lead's own probe independently confirms the gap".

## `E5-AUX-001`

The new empirical finding's eight exact values and all seven Moebius
coefficients reproduce exactly (`opt=64`; `R=18,18,18,18,18,38,40`;
`m = 18,18,18,−18,−18,2,20`). Its own `## Correction history` correctly retracts
two earlier drafts before any route used them — good practice, and the
`{f,g} 100 → 102` correction is verified. Its α table reproduces exactly.
**One overreach:** the title claims joint locks are "rarely in between", but its
own generic-Euclidean row has 40 % of pairs strictly between — the modal
category. The body says so honestly; the title does not.

The single NOT REPRODUCED is §4's "40 random L1 instances" sweep: no script for
it exists in the tree, and `coarsen.selftest()` runs exactly **one** such
instance. I re-ran a larger version of the same comparison myself
(2000+ instances including non-metric matrices and adversarial partitions) and
`solve_ports` agreed with brute force every time — so the claim's substance
holds as a statement about the coarse space; only its provenance is missing.

## `T5-AUX-001`

Parts 1, 2, 4 and the `8/16 = half` figure **PASS** independent re-derivation
(6 grid cycles, `8/8/8` frequency tiers, 24 of 276 pairs with `c = 0`, maximum
independence guess 1.333). Part 18's survival table **FAILS**: it is a
200-trial Monte-Carlo estimate presented as the reading of an "exact product
law", and the exact values are `(4/5)^r`. The record's `0.590`, `0.470`, `0.265`
at `r = 2,3,5` should be `0.640`, `0.512`, `0.328`. The qualitative exponential
decay survives; the table does not.

I also found a **labelling** defect that is not a mathematical error: the code
prints the backbone as `33 %` (`8/24`, denominator = all grid edges) while the
record says "half" (`8/16`, denominator = tour edges). Both are right; they must
not be quoted interchangeably.

## Standard defect list

| defect | found? | where |
|---|---|---|
| distance rounding convention | no | all audited distances are exact integers |
| tour-reversal equivalence | no | auditor enumeration is canonically reversal-free; `iter_tours` is correct |
| multiple optima | **yes** (§4 scoping) | sym4 tie at `a = b`; `|OPT| = 2/3/1` across regimes makes "every edge has `R=0`" regime-dependent |
| degree-4 decomposition ambiguity | **yes** (structural) | `solve_ports` guesses each block's internal path; an optimal contiguous tour can need the other order |
| lock feasibility | no | `locked_min_ports` exact in 1200 adversarial trials; forced-cycle handling correct |
| approximate bound used as strict pruning | no | no pruning in the audited code |
| mathematical neighbourhood vs actual LKH | n/a | no LKH run in this audit |
| reference-answer leakage | no | no solver, no reference optimum in any audited computation |
| timing validity | n/a | no timing claimed |
| correlation upgraded to mechanism | **yes** | §4 "interaction `I = +2(b−a)⁺ > 0`" is arithmetic on a 3-tour simplex, not a mechanism; `T5-AUX-001`'s "backbone 50 % upper bound" promotes a synthetic-ensemble calibration to an algorithmic target against its own scope warning |
| `R` symbol never defined | **yes** | the root cause of most of the above |

## Verdict on the round

The Round-5 block representation does **not** answer Q2 ("a block representation
that keeps the connection information needed to merge and restore"). The audit
shows the connection information `solve_ports` keeps — the given internal order,
not the block's minimal spanning path — is not sufficient: restoring the tour
requires the internal path, and the DP never searches over it. This is a
**negative result with a proof and a reproducible counterexample**, which the
round prompt explicitly accepts as a product.

What survives and can be quoted: the rectangle `opt` and side-`R` facts, the
diagonal `2·min(a,b)` loss (integer units), the sym4 tour costs, the contiguity
lemma itself, the `O(2^k k^2 p^2)` complexity of the ports DP, the exactness of
`locked_min_ports` on forced edges, and `T5-AUX-001` parts 1/2/4.

## Reproduce everything

```
.venv/bin/python tsp/routes/r5_a10/block1_i_rect.py
.venv/bin/python tsp/routes/r5_a10/block1_ii_four.py
.venv/bin/python tsp/routes/r5_a10/block1_iii_merge.py
.venv/bin/python tsp/routes/r5_a10/block1_iv_v.py
.venv/bin/python tsp/routes/r5_a10/block1_v_dp.py
.venv/bin/python tsp/routes/r5_a10/block1_v_dir.py
.venv/bin/python tsp/routes/r5_a10/verify_lead_s4.py
.venv/bin/python tsp/routes/r5_a10/verify_coarsen_structure.py
.venv/bin/python -m tsp.routes.r5_a10.selftest
```
