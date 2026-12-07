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

Route A5's `tsp/routes/r7_a5/segdp.py` **fails its own independent check** and is
therefore not the instrument behind any number in this round.

The final measured state of that selftest (2026-12-07, after the route's last
edit; command and output below) is sharper than the first failure mode and worse:

```
FAIL: sys27 r7_uniform_40_s11 m=6: bruteforce arrangement costs 2211075 != claimed 2113764
FAIL: sys28 r7_clustered_37_s12 m=7: bruteforce arrangement costs 1148533 != claimed 898489
FAIL: sys29 r7_uniform_12_s13 m=8: bruteforce arrangement costs 711209 != claimed 478987
selftest: 30 exact-vs-bruteforce systems compared (6954800 arrangements enumerated),
          30 cross-checked against reference.exact_arrangement_dp,
          60 relaxation lower-bound cells, 15 failure(s)
```
```
OMP_NUM_THREADS=1 taskset -c 21 .venv/bin/python -m tsp.routes.r7_a5.segdp --selftest
exit 1, 15 failure(s) of 30 systems
```

The direction matters: `claimed < brute force` in every reported failure, i.e. the
DP **under-estimates the true optimum** — it is *unsound*, not merely inconsistent
with its own reconstruction (the earlier `dp=693904 expanded=759899` signature).
An under-estimate cannot come from a wrong parent walk alone; it means the
transition set admits something infeasible. The candidate in the code is the
start-fragment seeding (`dp[1 << start, 2*start] = 0` seeds one orientation cell
while the closure term `close = C[:, :, start, 0]` and the `open_cost` self-loop ban
`open_cost[r, 2*i:2*i+2] = FAR` are both indexed on the flat `2*i + o` cell axis):
a path can close against a start orientation it did not use, which should be
prevented rather than merely not-witnessed. The Lead's implementation avoids this
by running the DP once per start orientation and closing against that orientation
(ALG7-A5-001, derivation).

Its selftest is also what forced the two traps above into the open, and it is the
reason the round ever had a brute-force arrangement oracle at all. The route
reported no numbers, per ROUND7_CHARTER §9; the fix is a few lines in the seeding
and closure, listed as item 3 in `research/routes/R7A9/HANDOFF.md`.

## Scope

The DP is exact **for a fixed fragment system**; it says nothing about fragment
systems that were not tried. E7-A5-001 measures three sources and finds nothing.
