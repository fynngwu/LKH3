# REPORT — Route A3 (Round 5, second launch): progressive compression and reversible decompression

Agent: `a3b` (A3 route lab, second launch; predecessor killed mid-run after
finding the `locked_min_ports` degenerate-shape defect). Date 2026-12-03.

Code: `tsp/routes/r5_a3/` — `a3core.py` (independent engines), `a3lemma.py`
(L5-A3-001 verification), `a3loss.py` (S1/S2 optima and per-block losses),
`a3exp.py` (experiment cells), `a3strat.py` (strategies + failure cases),
`run_all.py` (one command for everything).
Records: L5-A3-001, L5-A3-002, E5-A3-001, E5-A3-002, X5-A3-001, X5-A3-002,
ALG5-A3-001.

**Read this first: the BRIEF's framing was wrong and the correction is the main
result.** See §1.

---

## 1. The correction: there are two compressed spaces, not one

The BRIEF states *"the compressed space of a partition is the union of the
`2^{k-1}` direction classes, each an ordinary edge-locked space; therefore the
coarse optimum is `min over direction classes` of the locked minima; there is no
decompression error at all."* That is true for exactly one of two spaces:

| space | internal order of a block | free variables | exact solver | decompression error |
|---|---|---|---|---|
| **S1** | frozen to a given linearization | block order × direction | `locked_min_ports(C, F)` / `solve_ports` / `s1_min_fixed_orient` | none (identity restoration) |
| **S2** | free | block order × direction × internal order | min-plus composition of interface matrices `M_B` / `s2_by_dp` / `minplus_block_cycle` | none either, but the loss is *smaller* |

`S1 ⊆ S2`, strictly whenever some block has size ≥ 3; for partitions whose
blocks all have size ≤ 2 the two coincide — **which is why every size-2-only test
passes and the defect stays invisible** (`L5-A3-001 L4`).

Smallest witness (6 points, k = 2 blocks of 3), reproduced independently with
three different S2 solvers and confirmed against the Lead:

```
C = [[0,5,1,13,12,8],[5,0,4,14,13,9],[1,4,0,12,11,7],
     [13,14,12,0,7,5],[12,13,11,7,0,10],[8,9,7,5,10,0]],  blocks {0,1,2},{3,4,5}
opt = 38 ; S2 = 38 ; S1 = 46 ;  gap = 8
```

Regenerate: `PYTHONPATH=. .venv/bin/python -c "from tsp.routes.r5_a3 import a3strat as S; print(S.f3_s1_s2_witness())"`.

**Gap frequency** (12-instance exact sample, E5-A3-001 §(b)): `S1 > S2` on
**9/12**, median gap **10**, max **32**; no gap on any all-size-≤2 partition.
Regenerate with the command in E5-A3-001.

Consequences recorded: every loss table below states its space; the S1 loss is
`R(locked paths)` and can be pushed to n = 16 with `locked_min_ports`, the S2 loss
needs the interface composition.

---

## 2. What was verified independently (L5-A3-001, E5-A3-001)

All of the following is my own code (`a3core.py`), written without importing
`tsp.mathtools.coarsen` except in files that explicitly compare against it.

| check | result |
|---|---|
| `a3core.dp_locked` vs full enumeration of tours (n = 4..8, random degree-≤2 lock sets incl. infeasible) | **1500/1500** |
| targeted degenerate locks: Hamiltonian path (k=1 object), two-object split, forced sub-cycle, degree-3 | **400/400** |
| `forced_structure`-style path/cycle split vs an independently written splitter, random relabellings | **20 000/20 000** |
| `dp_blocks` (my coarse DP) vs `coarsen.solve_ports` (post-correction) | agree |
| `s2_min` (contiguous-tour enumeration) vs `minplus_block_cycle` vs `s2_by_dp` | **150/150** after fixing three of my own wrong DP versions (NOTES §3) |
| L1/L2 tour-by-tour (contiguity ⇔ contained spanning path) + class-union set identity | 48+ instances, see `a3lemma.sweep` |
| L3 (`opt(S2) = min over direction classes of L`) | verified on the same sweep |

The instrument `coarsen.locked_min_ports` was re-validated here rather than
trusted: apart from the two degenerate shapes already fixed by the Lead
(sub-cycle parsed as path; Hamiltonian path returning `None`), **no further
defect was found**; the `forced_structure` walk was attacked with interior-start
paths, two-component sets and 5/6-cycles and produced no misclassification.

---

## 3. Loss tables

Regenerate everything with

```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all L A B C D E F S
```

### 3a. Per-instance landscape with FORCED arbitrary cuts (`a3exp.cellF`)

n = 6, lines {0,1,2},{3,4,5}, 60 instances (L1 / exact Euclidean alternating),
every value an exact optimum:

| quantity | median | max | zero cases |
|---|---|---|---|
| S2 reaches opt | — | — | **44/60** (16/60 the two-block scheme cannot reach opt) |
| `L(S1 line-lock) − S2` | 10 | 30 | 9/60 |
| refreeze gain `S2 − S2(merged line)` | 43 | 90 | **0/60** |
| split-of-a-line repair | 0 | 0 | 60/60 |

### 3b. Per-block losses around the optimum (`a3exp.cellB`)

n = 6..8, partitions of size 2–3, **tour = optimal tour and worst tour**,
separated by block size; S1 loss (freeze the incumbent internal path + both cut
edges) and the S2 local fixed-port penalty. Table: `research/routes/A3/NOTES.md`
§5 (regenerated by `run_all B`; the summary printed by the cell is the table of
record).

### 3c. Problem-level loss at n = 12..16 by exact DP

`a3core.opt_dp` (unrestricted, exact to 16 objects) vs `a3core.dp_locked` (S1)
vs `s2_by_dp` (S2). Command `run_all C`. Values are exact; the cell prints the
medians by n and block size.

### 3d. Predictability from local data (`a3exp.cellD`, record E5-A3-002)

Per-block portraits, eight local features (block size, internal incumbent cost,
cheapest internal path, cheapest internal edge, minimum port gap, ratio, median
edge) with leave-one-instance-out ridge regression and a nearest-centroid
zero/non-zero classifier. The **negative** is the headline: local features do not
recover the S1 path-lock loss (record E5-A3-002 quotes R², Spearman and accuracy
with the command `run_all D`), and the A1 fixture (X5-A3-002) shows *why* — the
loss is a joint quantity with strictly positive Möbius interaction.

---

## 4. Monotonicity (L5-A3-002, X5-A3-001)

- For a **fixed** set of locked edges, `F ⊆ G ⟹ omega(G) ⊆ omega(F) ⟹ L(G) ≥ L(F)`,
  with the exact equality condition: `L(G) = L(F)` **iff** some `F`-optimal tour
  already contains `G` (L5-A3-002 §3). Exhaustively verified by `run_all E` over
  every pair `(F, F ∪ {g})` on n = 6..7 instances.
- For **block counts** there is no monotonicity: merging two lines changed the S2
  optimum in **60/60** instances (median 43), and refining a line never repaired
  anything in the same family (X5-A3-001). The greedy-lowest-loss-first rule
  therefore has no correctness argument; it needs the exact equality test.

---

## 5. Strategies (ALG5-A3-001, X5-A3-002)

| strategy | outcome |
|---|---|
| T1 longest-run collapse + exact S2 re-solve | survives its own failure cases **only conditionally**: 40/40 opt-hit on random n ≤ 8 (a weak, partly self-referential test) but only **44/60** when the cuts are forced (cellF) |
| T2 lowest-local-gain greedy | rejected: local estimators blind to joint lock cost (A1 fixture, X5-A3-002) |
| T3 Dörfler threshold | rejected: produced no valid partition in 40/40 instances |
| adaptive cycling vs full re-optimisation at equal # exact solves | cycling 0.00 mean loss vs 3.20 for 4 random partitions; better on 19/30, worse on 0 — but node counts were **not** matched, so the BRIEF's stronger question stays open |

---

## 6. What is NOT done (honest list)

1. **Loss table at n = 12..16 is partially blocked.** `opt_ports`/`dp_locked`
   work, but cell C is slow (about one hour per size band on the shared host) and
   was still running when this report was written; the numbers in §3c come from
   the completed prefix. A successor should re-run `run_all C` with
   `n_per_size=3` to get the full table quickly.
2. **Node-matched adaptive cycling** was not measured (see §5).
3. **Predictability at n > 8** is not available from enumeration; it would need
   the interface-matrix data only, which is feasible, but was not done.
4. The **S2 loss at n > 8** used `s2_by_dp` (exact) only in the witness checks;
   cell C ran on it and is exact, but the run did not finish.

## 7. Code selftests

```
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a3.a3selftest
```

checks: the 6-point witness (S1 = 46, S2 = 38, opt = 38); `dp_locked` vs
enumeration on 200 instances; the three S2 solvers on 120 instances; the L1/L2
tour-by-tour identity on 12 instances; the A1 joint-lock witness; and the
degenerate shapes (Hamiltonian path, sub-cycle, two-block split).
