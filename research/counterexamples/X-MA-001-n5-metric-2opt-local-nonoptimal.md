# X-MA-001 — Five-point metric with a non-optimal 2-opt-local tour

- **ID:** X-MA-001 (the `n5-metric-…` slug; retained)
- **Type:** Counterexample
- **Route:** M-A
- **Owner:** EXT1-01 supplied the matrix; independently rechecked by MA Round 3
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] (specific witness supplied by the external reviewer in [EXT1-01](../audits/EXT-2026-12-02-external-review-1.md#ext1-01-m-a-confirmed-by-lead--degree-error-in-d-ma-001); no priority claim)
- **Review:** unreviewed
- **Dependencies:** [D-MA-001](../definitions/D-MA-001-alternating-cycle-decomposition.md), [D-MA-002](../definitions/D-MA-002-cycle-exchange-neighborhood.md)

## Statement

On `V={0,1,2,3,4}`, take the symmetric metric

    0  10  10  20  20
    10  0  10  10  20
    10 10   0  10  10
    20 10  10   0  10
    20 20  10  10   0

`T=01234` costs 60, its five 2-opt neighbours cost at least 60, and `S=01342` is the unique optimum at 50. The `T△S` support is not simple but is one cyclic alternating trail (under either of two different transition systems). The matrix is metric, **not** Euclidean.

## Assumptions

Undirected simple Hamiltonian cycles on `K_5`. A tour string closes to its first vertex. Ties are allowed under locality. Distances 10 or 20 satisfy every triangle, equality allowed.

## Motivation

A repeated-vertex alternating move can escape both at-most-2 and strict simple-cycle locality. Two cyclic walk orders need not be two edge-set pieces or even two distinct support partitions.

## Derivation

All 12 undirected tours, canonicalised by first vertex 0 and second less than last:

| tour | deletions from `T` | cost |
|---|---:|---:|
| `01234` | 0 | 60 |
| `01243` | 2 | 60 |
| `01324` | 2 | 60 |
| `01342` | 3 | 50 |
| `01423` | 3 | 70 |
| `01432` | 2 | 60 |
| `02134` | 2 | 60 |
| `02143` | 3 | 70 |
| `02314` | 3 | 70 |
| `02413` | 5 | 70 |
| `03124` | 3 | 70 |
| `03214` | 2 | 80 |

The tour set is complete because there are `(5−1)!/2=12` undirected cycles. No simple alternating exchange on five vertices can have length more than four, so `N_cyc=N_{≤2}` here. The difference has red `04,12,23`, blue `02,13,24` and degrees `(2,2,4,2,2)`. At vertex 2, the two allowed opposite-colour pairings are `(02,12),(24,23)` and `(02,23),(24,12)`; they give `0-2-1-3-2-4-0` and `0-2-3-1-2-4-0` respectively. They are not reversals; each uses all six edges. Every nonempty cyclic alternating trail requires at least four edges, so the only support partition is the one with one piece. Its gain is `−10` under either walk. The trail uses two distinct red edges (`12,23`) at vertex 2, so the set of red edges is not a matching.

For `x=(-1,1,0,-1,1)`, `Σ_i x_i=0` but `Σ_{ij} x_i x_j c_{ij}²=200>0` by substitution. For Euclidean distances that expression would equal `−2||Σ_i x_i p_i||²≤0` after expanding squared norms; hence no Euclidean realisation of this matrix in any dimension. This does not exclude a different Euclidean five-point instance.

## Evidence

[Independent stdlib check](../../tsp/routes/ma_graph/repro_ext1.py) and [integer output](../../tsp/routes/ma_graph/repro_ext1.json). Rerun `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 8 .venv/bin/python tsp/routes/ma_graph/repro_ext1.py --repro`; append `--write` to refresh the artifact. No reference solver or prior optimum is an input.

## Counterexamples

This instance refutes old L-MA-002 at at-most-2 and strict simple-cycle locality. It also refutes `N_{≤3}⊆N_cyc` and the “red matching” claim for trails. It is **not** a counterexample for at-most-3 or unrestricted one-trail locality; the cheaper tour is immediately available there.

## Status

`proof-attempt` (2026-12-02): exact finite certificate and non-Euclidean calculation written out; pending V.

## Dependencies

D-MA-001 provides the partition terminology; D-MA-002 defines the families. [L-MA-003](../lemmas/L-MA-003-exact-thresholds-delta-star.md) proves minimal scale and explains the actual K5 at-most-3 proof.

## Implications

Distinguish a specific target's gain, this witness's total-edge-normalized ratio (`10/130`), and the maximal ratio over all costs and all far targets (L-MA-003). This is one negative piece, not two negative pieces summed together.

## Correction history

> The two vertex sequences once quoted as "two decompositions" are one trail in two directions.

> The **transition systems** (pairings of the four `D`-edges at vertex 2 into opposite-colour
> pairs) number `2`: `{02,24} & {12,23}` and `{02,12} & {24,23}`.

> 3. Superposition: at `n = 5` **both** trails of `D` have gain `-10`
>    (`g(C) = c(C∩T*) - c(C∩T) = 10 - 20`), and they are edge-disjoint

> `N_3` is all 12 tours,
> so "3-opt-local" is a property of the optimum only.

The first quoted pair of pairings included a same-colour pairing. The two actual orders are not reversals and have the **same** edge support; they cannot be added as separate moves. Alleged partial 5-cycles in the prior report were not cyclically alternating closed trails. The unit denominator is 130, not 140. Replacements: corrected D-MA-001; [X-MA-002](X-MA-002-neighbour-cone-distinguishers.md) for the far K5 complement and a different K6 missing direction; [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md) for genuine two-piece superposition. The older Lead and local scripts are not independent evidence for the reversal claim.

## Open Questions

Does any Euclidean five-point instance witness this strict simple-cycle obstruction? A finite search over rational coordinates would not settle nonexistence.

## Review Notes

V: recompute the cost table, pairing inverse and zero-sum squared-distance form by hand or via an independent tool.
