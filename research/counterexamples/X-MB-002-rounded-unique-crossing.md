# X-MB-002 — EUC_2D reverses an admissible uncrossing at n=4

- **Type:** Counterexample
- **Route:** M-B
- **Owner:** math-geom (Round 3)
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] Small explicit integer witness selected in this block; no priority claim. Rounding convention from the [official TSPLIB FAQ](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSPFAQ.html).
- **Review:** unreviewed
- **Dependencies:** [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md). Resolves the incomplete rounded-distance claim in [T-MB-001(d)](../theorems/T-MB-001-uncrossing.md).

## Statement

For positions $p_0=(0,4), p_1=(2,4), p_2=(4,0), p_3=(4,2)$, the **unique** exact-Euclidean optimum is the simple hull tour `0-1-3-2-0`. The **unique** `EUC_2D` optimum is `0-1-2-3-0`, whose edges $03,12$ cross properly. The exchange to the hull has exact gain $4\sqrt5-6\sqrt2>0$ but integer gain $-1$.

## Assumptions

Four distinct integer-coordinate points; undirected complete graph and tours counted up to rotation and reversal. `EUC_2D` here is exact evaluation of $\lfloor |ij|+1/2\rfloor$ per edge, not rounding after summing a tour.

## Motivation

Merely losing strictness under rounding is not enough to prove that all rounded optima must cross. This witness changes the sign of a legal move and has no tied (noncrossing or other) rounded optimum.

## Derivation

The intersection of $[0,3]$ and $[1,2]$ is $(8/3,8/3)$, at parameters $2/3,1/3$ when traversed from 0 and 1 respectively. The three perfect matchings of $K_4$ are $M_0=\{01,23\}$, $M_1=\{02,13\}$, $M_2=\{03,12\}$. Each tour is the union of two different matchings (the complement in $K_4$ of the third). Their squared edge lengths within each matching are $(4,4),(32,8),(20,20)$, giving the following exhaustive table:

| Tour | Pair of matchings | Exact cost | `EUC_2D` cost |
|---|---|---:|---:|
| `0-1-2-3-0` | $M_0,M_2$ | $4+4\sqrt5$ | **12** |
| `0-1-3-2-0` | $M_0,M_1$ | $4+6\sqrt2$ | 13 |
| `0-2-1-3-0` | $M_1,M_2$ | $6\sqrt2+4\sqrt5$ | 17 |

$4<6\sqrt2<4\sqrt5$ by squaring, which proves exact uniqueness. The first tour admits replacing $03,12$ by $02,13$ while retaining $01,23$; the third tour is not the other matching of that same deletion. The sign reversal is between the first two rows. For rounding, comparisons against half-integers can be done by squaring their nonnegative endpoints: the rounded weights for squared lengths $4,8,20,32$ are $2,3,4,6$. Thus the rounded objective has strictly reversed the order of the first two tours.

## Evidence

The [verifier](../../tsp/routes/mb_geom/verify_round3.py) enumerates all $3!/2=3$ undirected cycles, verifies the rational segment intersection and hull simplicity, and bounds the exact gain in $[0.458990535758,0.458990535762]$. It uses integer square roots and squared half-integer thresholds, no floating point. This witness in fact satisfies the triangle inequality on all 64 ordered triples of labels for its rounded weights ([compact output](../routes/MB/artifacts/round3-uncrossing.json)); the failure does not require a nonmetric rounded matrix. No seeds, other instances, or solver input are needed.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 9 python3 -B tsp/routes/mb_geom/verify_round3.py
```

## Counterexamples

This refutes any proper-crossing prohibition for all `EUC_2D` optima, or even an existential guarantee of a proper-crossing-free rounded optimum. It refutes using the sign of the exact crossing gain alone as a rounded improvement certificate. Four labels are necessary for a proper crossing of label-disjoint edges, so $n=4$ is minimal for this phenomenon.

## Status

2026-12-02: exact analytical four-point certificate and independently implemented arithmetic checks; proof-attempt/proof-sketch pending independent V review.

## Dependencies

[D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md); no reliance on an optimal-tour file or on the old rounded conjecture.

## Implications

Rounded exact solvers cannot soundly drop properly crossing tour pairs by geometry alone; use a gain margin or the actual rounded comparison ([T-MB-006](../theorems/T-MB-006-rounded-uncrossing-margins.md)).

## Open Questions

V should independently compute the six squared weights and all three tours; beyond this fixture, test whether rounding reversal persists under specific geometric restrictions, e.g. equal short edges perpendicular to a prescribed separator.

## Review Notes

Pending V. Exact and rounded uniqueness refer to undirected cycles, not just the checked orientation.
