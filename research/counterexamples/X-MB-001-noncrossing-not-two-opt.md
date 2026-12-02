# X-MB-001 — A simple planar tour need not be 2-opt-local

- **Type:** Counterexample
- **Route:** M-B
- **Owner:** math-geom (Round 3)
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] Explicit base instance from Round 2 [T-MB-001(c)](../theorems/T-MB-001-uncrossing.md), independently recertified; the single-coordinate change below is a Round 3 repair, not a priority claim.
- **Review:** unreviewed
- **Dependencies:** [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) for exact length and 2-opt conventions; the old coordinates are reproduced in full below.

## Statement

For the eight integer points (labels in array order)

```
[(100,100),(700,100),(800,600),(400,700),(100,600),(400,300),(220,180),(580,180)]
```

the tour `T = (0,1,2,3,4,7,6,5)` has no proper crossing but is **not simple**. Changing point 6 from `(220,180)` to `(220,179)` makes `T` simple. In both instances the same admissible move to `U = (0,1,2,3,4,5,6,7)` strictly improves `T` by the same exact amount. Closure back to 0 is implicit in these tour lists.

## Assumptions

Undirected cycles, complete graph; distinct integer-coordinate positions; Euclidean lengths are exact square roots, not rounded. This compares two feasible tours, not the identity or multiplicity of any global optimum.

## Motivation

Absence of proper crossings is necessary for exact 2-opt-locality; it is not sufficient. Certifying actual simplicity requires checking contacts and overlap, not just testing for strict orientation sign changes.

## Derivation

The removed edges are $47,50$ in traversal order, and the inserted edges are $45,70$ (the reversal of the `7,6,5` segment). The gain is

$$\sqrt{406800}+\sqrt{130000}-\sqrt{180000}-\sqrt{236800}>637+360-425-487=85,$$

where each bound follows by squaring its integer endpoint. None of these four distances involves point 6; this proves the gain is unchanged by the perturbation.

In the original instance $p_6=p_0+\tfrac25(p_5-p_0)$ and $p_7$ is not on that line. Hence the label-disjoint pair $05,67$ meets at a noncollinear T-junction and the adjacent pair $05,56$ overlaps along $[5,6]$. For the remaining segment checks, solve $p_a+t(p_b-p_a)=p_c+s(p_d-p_c)$ by rational elimination. When the direction determinant is nonzero, a contact requires $t,s\in[0,1]$ and a proper crossing requires $t,s\in(0,1)$. For collinear pairs project on a nonconstant coordinate and compare the two closed intervals. For `T` this yields 19 disjoint pairs with no contact, one T-junction, seven adjacent pairs meeting only at their common endpoint, and one adjacent overlap. After changing point 6, all 20 disjoint pairs have no contact and all eight adjacent pairs meet only at their common endpoint. `U` is simple at both placements.

## Evidence

The independent [Round 3 verifier](../../tsp/routes/mb_geom/verify_round3.py) does the rational intersection checks, unlike Round 2's four orientation signs. It fixes the start at 0 and chooses one traversal per reversal pair, checking all $7!/2=2520$ undirected cycles at $n=8$ for the original placement; the 20 2-opt neighbours are obtained by the edge-set criterion $|T\setminus T'|=2$, not by a reversal generator. For a squared edge length $s$, `isqrt(s*10**24)` gives the lower endpoint at scale $10^{12}$, with the next integer as upper endpoint unless equality holds. Those bounds certify that the original placement's unique best **2-opt neighbour** is `(0,4,3,2,1,7,6,5)` (not a claim that it is globally optimal). The original cost enclosures are:

| Tour | Lower | Upper |
|---|---:|---:|
| `T` | 3413.137232776196 | 3413.137232776202 |
| `U` | 3325.658427601505 | 3325.658427601511 |
| Unique best neighbour of `T` | 2819.550535030677 | 2819.550535030683 |

The exact splice gain in either placement lies in $[87.478805174689,87.478805174693]$. No seed, solver or TSPLIB dataset is used. Compact [exact output](../routes/MB/artifacts/round3-uncrossing.json); rerun from repo root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 9 python3 -B tsp/routes/mb_geom/verify_round3.py
```

The [Round 2 verifier](../routes/MB/artifacts/verify_t_mb_001c.py) was also rerun; it does not detect the two contacts and chooses the smallest lower bound without checking separation from the other neighbours. Neither limitation is inherited here.

## Counterexamples

This record refutes “simple (or merely proper-crossing-free) implies 2-opt-local.” The original unperturbed tour cannot witness the stronger premise of simplicity.

## Status

2026-12-02: explicit gain proved by integer bounds and simplicity certified by exhaustive exact finite predicates at both placements; proof-attempt/proof-sketch pending independent V review.

## Dependencies

[D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) for admissibility, the historical instance in [T-MB-001](../theorems/T-MB-001-uncrossing.md), and elementary segment intersection and integer square-root bounds.

## Implications

A checker that only detects proper crossings is not a certificate of a simple embedding; neither type of geometric check replaces the 2-opt inequalities.

## Open Questions

V should reproduce the two contacts and the perturbed simplicity without the MB code; try a small strictly interior fourth point in a triangular hull for a minimal-cardinality simple witness.

## Review Notes

Pending V; distinguish checking two coordinates for simplicity from the all-cycle enumeration done only for the original placement.
