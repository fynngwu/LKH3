# X-MD-002 — Equal double-bridge kick cost, different best-2-opt destination

- **Type:** Counterexample
- **Route:** M-D
- **Owner:** route-md (Round 3)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] this finite Round 3 witness construction; no priority claim for the non-identifiability observation.
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** [D-MD-002](../definitions/D-MD-002-descent-maps-basins.md), [D-MD-006](../definitions/D-MD-006-kick-conventions.md), [D-MD-007](../definitions/D-MD-007-perturbation-destination-law.md)

## Statement

For one fixed `n=9` strict symmetric integer metric, one fixed 2-opt attractor `a`, and the uniform disjoint-cut double bridge of D-MD-006 with unchanged segment directions, two possible post-kick tours have cost **299**, hence identical raw excess **+28** over `c(a)=271`. Best 2-opt from one returns to `a`; from the other it terminates at a different strict attractor of cost **268**. These are exactly the two cost-299 kicks, so return and strict improvement each have conditional probability `1/2`. Raw gain alone cannot determine destination or the strict improvement indicator.

## Assumptions

Undirected canonical tours, unrounded integer costs, full 2-opt best improvement and the fixed move order of D-MD-001, `ε=0` (equivalently any fixed `0≤ε<1` here). No Euclidean embedding assumed. The improving choices on the two matched traces have unique minima, so tie order does not account for the difference. No acceptance rule is involved.

## Motivation

Give an exact matched-cost control within a single instance, source and actual perturbation operator, rather than a cross-instance correlation or a claim that all gain features are useless.

## Derivation

On vertices `0,…,8`, distances above the diagonal in lexicographic order of pairs `(i,j)` are:

```text
31 25 41 48 26 30 32 25
26 46 29 47 36 32 28
35 39 47 36 33 37
33 36 32 31 36
35 32 34 48
41 38 32
43 39
38
```

Set the diagonal to zero and reflect. All off-diagonal weights lie in `[25,48]`, so every triangle with distinct vertices is strict. Let `a=058127346` (tour digits close back to 0). Index cut edges by their start position, zero-based. The cuts `(0,2,4,7)` each separate nonempty paths of length at least two vertices and give kick `068521437`; cuts `(1,3,5,7)` give `053427816`. They use disjoint cut endpoints within each move and are not Round 2 connected-support kicks. The complete branch certificate is:

| Branch | Tour | Cost | Cheapest 2-opt neighbour | Second-cheapest neighbour cost |
|---|---|---:|---:|---:|
| return | `068521437` | 299 | 283 | 284 |
| | `021437586` | 283 | 275 | 280 |
| | `021857346` | 275 | 271 | 274 |
| | `058127346` | 271 | 274 | 274 |
| improve | `053427816` | 299 | 287 | 289 |
| | `027816435` | 287 | 276 | 279 |
| | `027346185` | 276 | 268 | 271 |
| | `027364185` | 268 | 271 | 273 |

At every step the next listed tour is the unique cheapest neighbour, and the last row of each branch is fixed. To verify the table, sum the nine weights around each tour and examine all 27 legal neighbour pairs; the verifier also obtains the entire neighbourhood of each visited tour by scanning `X_9` for tours missing exactly two old edges (the canonical legal 2-opt relation). Enumerating the cuts gives nine distinct segment kicks, exactly two of cost 299. Thus for any cost-only rule that must decide return versus improve at this source, its conditional classification error at 299 is at least `1/2` (in fact exactly `1/2` for binary predictions independent of the ticket given cost).

## Evidence

[Exact integer verifier](../../tsp/routes/md_dyn/round3_checks.py), mode `witness`. It enumerates all **20,160** undirected `n=9` tours as the neighbour-check domain and independently compares reversal-generated and edge-difference-generated neighbourhoods on the visited states. It does not need a reference optimum or certify that the cheaper terminal is global. For the complete uniform kick row, destination multiplicities are `4` for `a`, `2` for `027364185`, `2` for `054637218`, `1` for `063721458`.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 11 .venv/bin/python -B tsp/routes/md_dyn/round3_checks.py witness
```

Instance found by a bounded exploratory scan on CPU 11: Python `Random(seed).randrange(25,50)` in the displayed pair order, 20 fixed random starts (seed 373) per `n`, 250 seeds at most per `n∈{8,9}`. Hit at `n=9, seed=15`; the explicit matrix and deterministic certificate do not depend on the search. An earlier identity-source scan at `n=8` (100,000 bounded seeds, weights `10..19`) did not find the strict matched witness; neither search is an `n=8` nonexistence result.

## Counterexamples

This is the counterexample. It also distinguishes two deterministic policies supported on the same kick set that have identical raw-gain distributions but different proposal rows (choose one or the other matched ticket). It does not assert independence of gain and destinations, impossibility of a probabilistic calibrated predictor, or minimal witness size.

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Exact finite nine-ticket control and the matched-cost pair; no Euclidean claim or minimality.

## Dependencies

D-MD-002 for best-improvement terminal map and eligibility, D-MD-006 for disjoint-cut segment exchange, D-MD-007 for conditioning and meaning of `Q`.

## Implications

Even equal excursion costs at fixed perturbation support are not equal proposals. Least-cost-kick tie breaking requires information besides raw gain if it aims to distinguish destinations. No comparative solver benchmark or performance benefit implied.

## Open Questions

Seek a geometric analogue (exact Euclidean with analytically matched level), or a certificate at `n=8` rather than a seed scan. Test whether low-order structural features can separate same-cost destinations within a fixed support; do not pool with the legacy kernel.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Exact finite nine-ticket control and the matched-cost pair; no Euclidean claim or minimality.
