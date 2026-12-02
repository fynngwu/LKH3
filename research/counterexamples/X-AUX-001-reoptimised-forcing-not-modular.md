# X-AUX-001 — Reoptimised forced 1-tree bounds are neither submodular nor supermodular

- **Type:** Counterexample
- **Route:** AUX (Lead's independent check for M-E)
- **Owner:** Lead
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] elementary set-function obstruction; no literature priority claimed for this instance
- **Review:** reviewed-by-AUD-V-002 (PASS, exact certificate and minimum size)
- **Dependencies:** D-ME-001 (rooted 1-tree and prices only), T-ME-001 (weak bound with forcing)

## Statement

Fix root `v`. Write `L_π(F)` for the minimum price-transformed weight of a
`v`-rooted 1-tree containing all of `F`, minus `2Σπ`; let `H(F) = sup_π L_π(F)`.
Even on a strict four-vertex metric and sets whose union is contained in a
Hamilton cycle, `H` is neither supermodular nor submodular. Both failures
persist if one also maximises over roots, or takes the maximum over the finite
common price bank shown below. For complete graphs, `n=4` is minimal (`n≥3`).

## Assumptions

Undirected complete symmetric TSP, exact integer costs and displayed prices;
optimisation is over arbitrary real vertex prices in the full result. A
`v`-rooted 1-tree is a spanning tree on the nonroot vertices plus two distinct
edges incident to `v`. Both tested unions are Hamilton-feasible, so conventions
on infinite values are irrelevant.

## Motivation

A statement about structural increments at a *common* price cannot be assumed
after separate ascent in different forced subproblems. This is material to
combining reduced-cost and branch-completion information, not just notation.

## Derivation

Use root `0` and the three perfect-matchings of `K4`:

- `M0={02,13}` has weight 4 on each edge;
- `M1={01,23}` has weight 3 on each edge;
- `M2={03,12}` has weight 2 on each edge.

Every triangle uses one edge of each weight, and `4<3+2`. The three tours are
unions of two matchings, with costs 10 omitting `M0`, 12 omitting `M1`, and 14
omitting `M2`. Write `e=02`, `f=13`, `u=01`. For any forced Hamilton cycle
`T`, the price term cancels at every vertex, so `H(F) ≤ c(T)`. This proves the
upper-bound column below by taking the cheapest of those three tours that
contains `F`. To certify each lower value, use the displayed price vector.
The two independently minimised parts are listed separately. On K4 the
nonroot part is simply the cheapest allowed pair of edges of its triangle.

| `F` | `(π0,π1,π2,π3)` | root pair | nonroot pair | `−2Σπ` | `L_π(F)` | cheapest forced tour |
|---|---|---:|---:|---:|---:|---:|
| `∅` | `(0,0,0,0)` | 5 | 5 | 0 | 10 | 10 |
| `{u}` | `(0,0,0,0)` | 5 | 5 | 0 | 10 | 10 |
| `{e}` | `(0,0,1,0)` | 7 | 7 | −2 | 12 | 12 |
| `{f}` | `(0,0,−1,0)` | 5 | 5 | 2 | 12 | 12 |
| `{e,f}` | `(0,0,0,0)` | 6 | 6 | 0 | 12 | 12 |
| `{u,e}` | `(0,0,0,−2)` | 7 | 3 | 4 | 14 | 14 |

With `A={e}`, `B={f}`, the mixed difference `H(A∪B)+H(A∩B)−H(A)−H(B)` is
`12+10−12−12=−2`, against supermodularity. With `A={u}`, `B={e}` it is
`14+10−10−12=2`, against submodularity. The same upper bound holds for every
root and price, so the two modifications in the statement retain all listed
values. On `K3`, the unique rooted 1-tree is the unique tour for every root and
all force sets, so the function is constant.

## Evidence

Deterministic integer enumeration of all 9 rooted 1-trees and 3 undirected
tours. No random seeds or external optimum. Data:
[forced_dual_k4.json](../notes/artifacts-round3/forced_dual_k4.json).
Run from repository root (one CPU, no external dependencies):

```sh
taskset -c 18 python3 research/notes/artifacts-round3/forced_dual_k4.py
```

## Counterexamples

This record is the counterexample. It does **not** assert a failure of a
fixed-price supermodularity result. In the first pair the interactions appear
only after optimising prices: the two forced edges affect different parts of
any fixed-price rooted 1-tree. Even exact forced tour costs exhibit both signs
here, so neither failure is due to a dual gap.

## Status

Proved, 2026-12-02; [AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md)
independently checked the complete integer certificates, both mixed-difference
signs, and minimal size. The finite bank is an existence counterexample,
not a claim that all price banks lose the property.

## Dependencies

D-ME-001 for the chosen root convention; T-ME-001's feasibility argument
extends to every forced set. Does not use LKH's definition of α-nearness.

## Implications

`H(∅)+Σ_e[H({e})−H(∅)]` is not a valid joint lower bound: it yields 14 for the
first pair, but a legal tour containing both costs 12. Evaluating the *whole*
force set at each common price and taking a maximum is valid; adding gains
already maximised separately is not. This concerns completion states, and
places no constraint on which structures a heuristic may traverse.

## Open Questions

In larger instances, what fraction of useful low-order certificates hold at
one shared price versus requiring a small bank of prices? Measure against
independently contracted exact queries and feasible incumbent UBs, without
feeding reference values to a search run.

## Review Notes

[AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently reconstructed the six bounds and checked that the two failures persist across the specified bank and root variants. The script above remains the author's test, not the audit.
