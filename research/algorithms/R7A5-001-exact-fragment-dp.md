# ALG7-A5-001 — Exact fragment order and orientation by subset DP (Prototype B)

- **Type:** Algorithm
- **Route:** R7A5
- **Owner:** route A5 (Lead-completed; the route's own instrument never passed its
  identity check — see "Instrument status")
- **Date:** 2026-12-07
- **Status:** tested (correct against exhaustive enumeration; its yield is measured in E7-A5-001)
- **Strength:** proved (correctness of the DP); numerical (cost model)
- **Provenance:** [REDISCOVERED] Held–Karp subset DP; the fragment-level state with
  orientation is the standard 2-state extension used for path-TSP/GTSP.
- **Review:** unreviewed
- **Dependencies:** D7-A1-001

## Statement

Given a fragment system `𝔉 = (F_1..F_m)` (D7-A1-001), compute

    OPT(𝔉) = min over (π, o) of Σ_i int(F_i) + Σ_k conn(π_k,o_k,π_{k+1},o_{k+1})

in `O(m² 2^m)` time and `O(m 2^m)` memory by dynamic programming over
`(mask, last fragment, last orientation)`, with the start fragment's orientation
fixed per run and the cycle closed back to its entry port.

## Assumptions

Symmetric distances; `m ≤ 16` in the implementation (guard), practical to
`m ≈ 12` in a seconds-scale budget (measured below).

## Motivation

This is the exact coarse solver of Prototype B and the only component of AMSO
whose optimality is unconditional. Everything the round concludes about
"compression cannot help" depends on it being *exact*, not heuristic.

## Derivation

State `(S, j, o)` = minimum cost of a path that starts at fragment `s` with
orientation `o_s`, covers exactly the fragments in `S`, and ends having traversed
`j` in orientation `o` (so the path's last node is `exit(j,o)`). Transition:
`(S,j,o) → (S∪{k}, k, o')` costs `conn(j,o,k,o') + int(F_k)`. Terminal:
`+ conn(j,o,s,o_s)`. Every arrangement has exactly one such path, so the minimum
is exact.

**Implementation trap found and fixed (both in the route's DP and in the Lead's
independent one).** Two defects of the same family produce `dp < expansion`:

1. closing the cycle to the *other* orientation of the start fragment than the
   one the path was seeded with — the reported `orient` then does not achieve the
   reported value;
2. reconstructing the arrangement from a parent table belonging to a *different*
   start-orientation run (the two runs allocate separate tables; keeping a
   reference to the winner is required).

Both were caught by the "DP value == identity == expansion" assertion, never by
the DP's own arithmetic. A third-party check is not optional here.

## Evidence

Correctness (Lead's independent implementation,
`tsp/routes/r7_common/reference.py::exact_arrangement_dp`):

* `brute_arrangement` enumerates **all** `(m−1)!·2^m` arrangements by explicit
  expansion (no compression algebra); equality with the DP on `n = 10,12,14,16,20`,
  `m = 4…7`, **0 mismatches**.
* DP value == `arrangement_cost_identity` == `arrangement_cost` on every one of
  those cells.
* `python -m tsp.routes.r7_common.reference --selftest` → 0 failures.

Cost model (n = 1000, u1k, 3 reps, median, single core):

| m | states | transitions | median ms |
|---:|---:|---:|---:|
| 4 | 64 | 108 | 0.3 |
| 6 | 384 | 1 300 | 2.0 |
| 8 | 2 048 | 10 780 | 13.9 |
| 10 | 10 240 | 73 764 | 91.8 |
| 12 | 49 152 | 450 604 | 558.9 |
| 14 | 229 376 | 2 555 956 | 3 177 |
| 16 | 1 048 576 | 13 762 620 | ~33 000 |

Regenerate: `taskset -c 19 .venv/bin/python -m tsp.routes.r7_a9.dp_ceiling`
(ceiling table) and the snippet recorded in
`tsp/runs/r7_a9/results/dp_complexity.txt`.

## Instrument status

Route A5's `tsp/routes/r7_a5/segdp.py` **fails its own selftest** and therefore
supplies no number to this round (ROUND7_CHARTER §9). What it does *not* fail is
its arithmetic: the Lead cross-checked `solve_exact` against the Lead's
independent DP on **23 fragment systems** and found **0 disagreements**, including
single-node fragments, random size compositions and `m = 8`:

```
n=40 m=6 -> 2153840 | n=37 m=7 -> 1139314 | n=12 m=6 -> 513966
three-way agreement: a5.solve_exact == a5.solve_bruteforce == reference DP
                     == reference brute force, every arrangement valid
20 further systems (m = 2..8, n = 10..40): a5 == reference in 20/20
```

The selftest's red state (15 of 30 systems, all of the form
`bruteforce arrangement costs X != claimed Y` with `Y < X`, 6 954 800 arrangements
enumerated) is therefore **not** evidence of an unsound DP. Route A5's own
diagnosis, which the Lead's cross-check supports, localises it to the orientation
convention at the `tourlib` boundary: `expand`, `arrangement_cost` and
`arrangement_is_valid` read `orient[pos]` **by position** and test
`int(orient[pos]) > 0`, so an orientation vector indexed by *fragment*, or a `0/1`
vector instead of `+1/−1` (every `0` becomes `−1`, reflecting every fragment),
silently yields a different and costlier tour with no error. The DP's own result
dict carries orientation by fragment; the remaining failures are on
`solve_bruteforce`'s read-back of its winning candidate, i.e. the same convention
bug on the return path.

**Correction history (2026-12-07).** An earlier version of this section (commit
`654dc67`) quoted the sentence *"the DP under-estimates the true optimum in every
reported failure … it is unsound, not merely inconsistent"* and proposed the
start-orientation seeding as the cause. That inference was drawn from the sign of
a comparison printed by a failing selftest, without checking which side of the
comparison was mangled; the cross-check above refutes it. The withdrawn reading
would have misdirected the next block into rewriting a correct DP.

**Consequence for the next block.** `segdp.py` is the *faster* implementation
(vectorised DP, `int32`/`int64` selection guarded against overflow) and is a
candidate replacement for the reference DP inside ALG7-A9-001's loop once its
boundary orientation conversion is fixed and `--selftest` exits 0. Until then the
reference implementation is the instrument of record.

## Scope

The DP is exact **for a fixed fragment system**; it says nothing about fragment
systems that were not tried. E7-A5-001 measures three sources and finds nothing.
