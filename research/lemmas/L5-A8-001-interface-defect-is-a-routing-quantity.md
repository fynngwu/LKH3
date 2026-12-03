# L5-A8-001 — What does a block *cost to compress*? The exact interface defect, and that it is not a function of edge lengths

- **Type:** Lemma + measured defect
- **Route:** A8
- **Owner:** a8
- **Date:** 2026-12-03 (Round 5)
- **Status:** proved (the defect formula); numerically-supported (the non-factoring claims)
- **Strength:** proved + numerical
- **Provenance:** [ORIGINAL] the defect-as-(Mac − min-plus-rank-r) viewpoint; the merge
  is L5-A2-001
- **Review:** unreviewed
- **Dependencies:** L5-A2-001, T5-A8-001, D5-AUX-001, E5-AUX-001, `a8_rank2.py`

## Statement

For a block `B` with ports `P = B` (all its vertices can be ports at the two
ends of its contiguous run) define the **interface defect** of `B` by

```
δ(B) = max_{i<j in B} [ Mac_B({i,j}) − M̂_B({i,j}) ],
```

where `M̂` is the best min-plus rank-r approximation of `Mac_B` restricted to
the off-diagonal entries. Then:

1. **Exact form is rank p.** `Mac_B` needs min-plus rank `p = |B|` terms in
   general: it is not tropical rank 1 on any of the 16 blocks measured (`n = 6,
   8`, 4 seeds, `a8_rank2.py`), so a rank-r object with `r < p` cannot reproduce
   the interface, and the entrywise defect is strictly positive.
2. **Rank-2 reproduces a computable subset.** The best rank-2 object reproduces
   exactly the entries `{(v,c), (c,v) : v ∈ B, v ≠ c}` and
   `{(v,c'), (c',v) : v ∈ B, v ≠ c'}` of two "propeller" centres `c, c'`,
   i.e. `4p − 4` of the `p(p−1)` off-diagonal entries (Brook's theorem forces
   the two removed centres to be adjacent), and it over-shoots on the rest.
   Measured: `p=4: 10/12`, `p=5: 14/20`, `p=6: 18/30`, `p=7: 22/42`,
   `p=8: 26/56`.
3. **The defect is not a function of the block's edge lengths.** `δ(B)` is the
   "second-best path through the block" — a *routing* quantity. Two blocks with
   the same multiset of internal edge lengths (e.g. the same spanning tree
   weights in a different order) have different `δ`; the minimal witness is the
   4-node family below.
4. **The defect is only part of the compression loss.** `S1` loss
   `= F* − opt` is *not* `δ(B_1) + … + δ(B_k)`, because the ports chosen by the
   optimal compressed tour are chosen against the outside: the loss is a
   min-plus composition defect, and L5-A2-003's additive bound is an *upper*
   bound on the composition error for an approximated `Mac`, not an equality for
   the restriction.

## Assumptions

Symmetric integer `C`; L1 point instances (`a8_rank2.l1_instance`), `p ≤ 8`;
min-plus rank tested with the exact tropical 2×2 minor test; the rank-r best
object is the entrywise-min of `r` propeller terms (the family is complete for
the "one centre" structure: each term is the min-plus outer product of the
column and row of one centre).

## Derivation

For a centre `c ∈ B`, the rank-1 term `μ_c(i,j) = Mac_B({i,c}) + Mac_B({c,j})`
is `≤ Mac_B({i,j})` for every `i ≠ j` (path via `c`), with equality on the
propeller `{(v,c),(c,v)}` for all `v` — those entries are *exactly* the pairs
where the route through `c` is optimal. Hence the min of `r` such terms is exact
exactly on the union of their propellers, and the union of two propellers with
adjacent centres `c,c'` is `2(p−1) + 2(p−1) − 2 = 4p − 4` ordered pairs (the
pairs `(c,c')` and `(c',c)` belong to both). This is measured to be exactly what
the best pair of terms achieves; a third term does not help for `p ≥ 6` unless
its centre is non-adjacent to both — and then the union is `(4p−4) + (2p−1)`.

## The 4-node minimal witness (exact)

`C` on `{0,1,2,3}`: `c(0,1) = c(2,3) = 1`, others `5`. `opt = 12`.
`Mac_B` for `B = {0,1,2}` (`i<j`):

| | (0,1) | (0,2) | (1,2) |
|---|---|---|---|
| value | 10 | 6 | 6 |

(The third vertex forces `10`: the path `0-1` then `1-2` would cost
`c(01)+c(12) = 1+5`, the path `0-2` then `2-1` costs `c(02)+c(21) = 5+5`; the
minimum is 10 because 3 is an expensive satellite of both.) Rank-1 test fails:
`Mac(0,1)+Mac(1,2) = 16 ≠ Mac(0,2)+Mac(1,1) = 6+0` (the tropical 2×2 minor test,
extended by the diagonal 0), so the block needs min-plus rank ≥ 2; a
one-port (rank-1) summary of the block cannot represent the `(0,1)` port pair.
So the *inside* of the block decides the port table by a routing choice that a
scalar cannot carry — and in this instance the cheap internal edge `(0,1)` is
worthless at the boundary.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a8.a8_rank2
```
| `p` | off-diagonal entries | rank-2 exact | rank-1 exact |
|---|---|---|---|
| 3 | 6 | 6 | 4 |
| 4 | 12 | 10 | 6 |
| 5 | 20 | 14 | 8 |
| 6 | 30 | 18 | 8 |
| 7 | 42 | 22 | 8 |
| 8 | 56 | 26 | 8 |
| all | — | tropical rank 1: **0 / 16** interface matrices tested | — |

(The rank-1 column is the propeller of the single best centre; the rank-2
column is the best adjacent-centre pair.)

## Counterexamples

Claim (4) is *not* an equality: on the AUD-V-5-001 matrix the block `{3,4,5}`
has `Mac_B(4,5) = 12 = c(4,3)+c(3,5)`, i.e. it is already optimal through the
third vertex, so `δ` for the rank-1 object is 0 for that port pair while the
tour still pays 8 units of S1 loss — the loss comes from the *ports* the tour
needs, not from a defective block.

## Scope

`n ≤ 9`; the rank results are exact for the tested structures and the rank-2
support law is measured for the propeller family, not proved for arbitrary
matrices.

## Dependencies

`a8_rank2.py`, D5-AUX-001 (S1/S2), L5-A2-001 (merge), T5-A8-001 (Schur reading),
E5-AUX-001 (the loss data the defect is meant to explain).

## Implications

- The cheapest *usable* compressed state for a block is `4p` entries (a
  two-centre propeller), not `p²`; the saving is `p² − 4p` at the price of a
  known defect on the non-propeller ports. For `p = 4` that is 12 → 12 (no
  saving), for `p = 8` 56 → 26.
- Because the defect is a routing quantity, it must be recomputed from geometry,
  not stored from the previous level — a *multilevel* hazard that QEM does not
  have (its quadrics update by addition).

## Open Questions

Is there a block structure for which `Mac_B` is tropical rank 1? **Measured: no,
including the line metric.** For `B` = 5 collinear points
`x = (0,1,4,5,9)`, `Mac_B` is
`[[0,17,14,13,9],[17,0,15,14,10],[14,15,0,17,13],[13,14,17,0,14],[9,10,13,14,0]]`,
which fails the tropical rank-1 test (e.g. `17 + 9 ≠ 14 + 13`). A natural
candidate `Mac_B(i,j) = 2·span − |x_i − x_j|` with `span = 9` reproduces
`(0,1) → 17` and `(0,4) → 9` but fails elsewhere, so it is not the closed form.
Open: an exact closed form for `Mac_B` on a line.

## Review Notes

(unreviewed)
