# L5-A3-001 — Contiguity equals spanning-path locking, scoped to the two compressed spaces S1/S2

- **Type:** Lemma
- **Route:** A3
- **Owner:** a3b (A3 route lab, Round 5, second launch)
- **Date:** 2026-12-03
- **Status:** proved (L1/L2/L3 structural claims), numerically-supported (L4 gap frequency), refuted (the BRIEF's "single compressed space" form)
- **Strength:** proved (L1, L2, S1 ⊆ S2), numerical (L4 frequency)
- **Provenance:** [REDISCOVERED] — the contiguity ⇔ path statement is elementary graph theory; the S1/S2 distinction is ORIGINAL to this round (AUD-V-5-001 found the flaw in the BRIEF's framing; this record reproduces it independently)
- **Review:** unreviewed
- **Dependencies:** D-5-A3-none; instrument `tsp/mathtools/coarsen.py` (`forced_structure`, `locked_min_ports`, `solve_ports`, `opt_ports`), route code `tsp/routes/r5_a3/{a3core,a3lemma,a3loss,a3exp}.py`

## Statement

Let `C` be a symmetric non-negative integer `n×n` matrix, `T` a Hamiltonian
cycle (tour) of `{0..n-1}`, and `P = {B_1..B_k}` a partition of the vertices.
Say `T` is **P-contiguous** if it visits every `B_i` in one maximal run.
Write `omega(F)` for the set of tours whose edge set contains the edge set `F`,
and `L(F) = min{c(T) : T in omega(F)}`.

**L1 (contiguity ⇔ path lock).** `T` is `P`-contiguous ⟺ for every `i` there is a
spanning path `Q_i` of `B_i` (a vertex order, `|B_i|-1` edges) with
`E(Q_i) ⊆ E(T)`.

**L2 (class union).** Consequently `{T : T P-contiguous} = ⋃_{Q_1..Q_k}
omega(Q_1 ∪ … ∪ Q_k)`, the union over all choices of one spanning path per block.
Each member of the union is an ordinary *edge-locked* space, and there are
`∏_i (|B_i|-1)!/2` of them up to reversal (`1` for `|B_i| ≤ 2`).

**Two different compressed spaces must be distinguished** (this is the
correction of the BRIEF and of the pre-correction `coarsen.solve_ports`):

- **(S1) fixed-internal-path space.** A linearization of every block is *frozen*.
  Free variables: block order × block direction (`k! · 2^{k-1}` tours).
  `S1 = ⋃_{direction classes} omega(frozen paths)` — exactly the union of L2, with
  the path *edge sets* fixed. Restoration is the identity on tours: **no
  decompression error inside S1**; the entire loss is `R(locked paths)`.
  This is what `locked_min_ports(C, F)` computes exactly (n ≤ 16 objects).
- **(S2) free-internal contiguous space.** Internal order free, so the supernode
  carries the full interface matrix `M_B(u,v)` = cheapest Hamiltonian path of
  `B` from port `u` to port `v` over all of `B`. `S2` is the set of all
  `P`-contiguous tours (L2 with every direction class free).
  Exact optimum = min-plus composition of the `M_{B_i}` around the block cycle.

**L3 (coarse identity, both spaces).**
`opt(S1) = L(frozen paths)` for the frozen linearization, and for every direction
class `l_c`: `opt(S2) = min over direction classes c of L(paths of c)`. In
symbols `opt(S2) = min_c L(⋃_i P_i^{(c)})`, which is *not* the minimum over one
fixed linearization.

**L4 (strictness).** `S1 ⊆ S2`, and the inclusion is **strict** whenever some
`|B_i| ≥ 3`. For partitions whose blocks all have size ≤ 2 the two spaces
coincide (a 2-block has a single internal path).

## Assumptions

- symmetric integer matrix, distances used as given (L1, L2, S1 ⊆ S2 need only
  symmetry and a well-defined edge weight; triangle inequality not needed).
- `k ≥ 1`, `n ≥ 3`. Ties are allowed and are handled (min, not argmin-unique).
- Blocks are unordered vertex sets; "spanning path" means a vertex order of the
  block, and its reversal is counted as the same direction class.

## Motivation

The route's collapse/split scheme (ALG5) compresses tours by freezing block
interiors. Whether that is lossless (no decompression error) depends entirely on
which space is meant: in S1 restoration is the identity, in S2 restoration needs
the internal order to be re-optimised, and S2 has a *smaller* loss. Confusing
them makes every published loss table ambiguous by up to the S1−S2 gap.

## Derivation

**L1.** (⇒) If `T` visits `B_i` in one run `b_1…b_m` (circularly), every interior
`b_j` (`1<j<m`) has both tour neighbours inside `B_i`, i.e. tour degree 2 inside
`B_i` — hence the run's path `b_1b_2…b_m` is a spanning path of `B_i` contained
in `E(T)`.
(⇐) If `E(Q_i) ⊆ E(T)` for a spanning path `Q_i` of `B_i`, the interior vertices
of `Q_i` have their two tour edges inside `B_i`. If `T` were to leave `B_i` and
re-enter, some boundary of the block would create a third incident tour edge at
an interior vertex, or split the path — both impossible in a Hamiltonian cycle.
Precisely: the subgraph `T[B_i]` of the tour restricted to `B_i` is a disjoint
union of paths, and `|V|-1 = |E(Q_i)| ≤ |E(T[B_i])| ≤ |V|-|components|` forces
`components = 1`. ∎
**L2** is an immediate rewrite of L1: "there exists a spanning path per block
contained in `E(T)`" is a union over the (finite) choices of paths.
**L3.** `opt(S1)` = `min_{T in ⋃_c omega(paths of c)} c(T)` =
`min_c min_{T in omega(paths of c)} c(T)` = `min_c L(paths of c)`; the same
identity for S2 with the finer partition of S2 by *full* internal orders.
The min-plus form of `opt(S2)` is the standard Held–Karp over supernodes with
each block contracted to its interface matrix (`M_B` already encodes the cheapest
internal path between any ordered port pair; the port pair must be consistent
across the two adjacencies of `B` on the block cycle because both adjacencies use
the *same* two ports, one in, one out). ∎
**L4.** A direction class of S1 fixes one path per block, so
`omega(frozen paths) ⊆ S2`; for `|B| ≥ 3` another spanning path of `B` exists and
the block's ports can be placed differently, so the inclusion can be strict (see
counterexample below).

## Evidence

All numbers below are regenerated by

```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all L A
```

- **L1/L2/L3 sweep (`a3lemma.sweep`, 48 random instances, n = 6..8, half L1
  Manhattan, half exact-integer Euclidean, partitions of sizes 2–3 plus the
  degenerate cases `size1`, `two_blocks`, `all_singletons`, `one_block`):**
  L1+L2 verified in 48/48 (tour-by-tour, full enumeration ≤ 20160 tours);
  L3 (`min over direction classes of L` = contiguous-tour enumeration = my
  independent ports DP = reference `solve_ports`) in 48/48.
- **Independent re-validation of the fixed-`F` locked optimum** used by L1/L3
  (`a3core.dp_locked` vs full enumeration): 1500/1500 random lock sets at
  n = 4..8 (293 of them infeasible), 400/400 targeted Hamiltonian-path /
  two-object / forced-sub-cycle cases, and 20 000/20 000 random relabelled
  path/cycle structure tests against an independently written splitter.
- **L4 (gap frequency):** see E5-A3-001 (the smallest witness is reproduced
  there: 6 points, blocks {0,1,2},{3,4,5}, S2 = 38, S1 = 46).

## Counterexamples

**The BRIEF's single-space claim is refuted.** Witness (reproduced independently;
first flagged by AUD-V-5-001):

```
C = [[0,5,1,13,12,8],[5,0,4,14,13,9],[1,4,0,12,11,7],
     [13,14,12,0,7,5],[12,13,11,7,0,10],[8,9,7,5,10,0]]
blocks {0,1,2}, {3,4,5}
tour 0-1-4-3-5-2 is contiguous on both blocks, cost 38
S2 (interface composition) = 38 = contiguous-tour enumeration
S1 (frozen linearization 0,1,2 | 3,4,5) = 46
=> loss_S1 - loss_S2 = 8 on this instance; opt(C) = 38
```

So "the coarse optimum is min over direction classes of the locked minima" is
true *for a fixed linearization* (S1) and must be written
`min over all internal orders` for S2.

## Status

L1, L2 are proved. L3 holds in both spaces (proved; S2 correctness of the
min-plus form additionally checked numerically on 300/300 instances against
enumeration). L4 hypothetical strictness proved; gap *frequency* is numerical
(E5-A3-001, and the 80-instance measurement in `REPORT.md`). Header status
matches.

## Implications

- Any loss table MUST state its space. S1 loss = `R(locked paths)` (available
  from `locked_min_ports` at n ≤ 16); S2 loss ≤ S1 loss and requires the
  interface composition (`s2_by_dp` / `minplus_block_cycle` / contiguous
  enumeration).
- **Zero discriminating power of any size-2-only test.** Every test using only
  blocks of size 2 passes both spaces; a re-verification that uses only size-2
  blocks cannot detect this defect (AGENTS.md §3: a test drawn from the same
  belief as the code passes reliably). This was the failure mode of the earlier
  re-verification, whose validator `coarse_optimum_bruteforce` enumerates
  block order × direction of the *given* linearization, i.e. lives in S1.

## Open Questions

1. Is the S1→S2 gap zero for **optimum-anchored** blocks on random instances
   (i.e. does the optimal tour's block linearization always achieve the S2
   optimum)? Measured in E5-A3-001 — the answer there is no in general (see the
   table); the smallest refuting instance is 6 points.
2. Minimal `k` and block sizes for a gap: is `|B| ≥ 3` for exactly one block
   already enough at k = 2? (Yes on the 6-point witness: k = 2, both blocks
   size 3.)

## Review Notes

Unreviewed. Independent check requested from AUD-V-5: re-derive L1 and reproduce
the S1 = 46 / S2 = 38 witness with code not derived from `tsp/mathtools/coarsen.py`.
