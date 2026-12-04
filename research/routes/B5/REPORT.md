# B5 route report — Round 6, block 1 (CDM)

- **Route:** B5 — 3-D modelling, computer graphics and geometric processing
- **Owner:** b5-graphics · **Date:** 2026-12-04
- **Status:** block delivered; not committed (Lead commits at the block boundary)

## 1. What was produced

| deliverable | files | count |
|---|---|---|
| domain report | `research/domains/B5-3d-graphics.md` | 1 (300 lines) |
| technique profiles | `research/knowledge/K6-B5-001…012` | 12 (6 deep dives: 001, 002, 003, 004, 007, 009) |
| transfer hypotheses | `research/hypotheses/H6-B5-001…003` | 3 |
| probe | `tsp/routes/r6_b5/b5_probe.py`, `tsp/routes/r6_b5/__init__.py` | 1 probe (6.2 s, 294 MB, 3 dev instances) |
| index rows | `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md` (appended) | 12 + 3 rows |

Priority table (charter formula, arithmetic in each header):

| ID | priority |
|---|---|
| K6-B5-001 | +6 |
| K6-B5-002 | +10 |
| K6-B5-003 | +13 |
| K6-B5-004 | +23 |
| K6-B5-005 | +11 |
| K6-B5-006 | +12 |
| K6-B5-007 | +11 |
| K6-B5-008 | +9 (screened-out; formula has no "closed" axis) |
| K6-B5-009 | +15 |
| K6-B5-010 | +8 (screened-out) |
| K6-B5-011 | +9 (screened-out) |
| K6-B5-012 | +10 (screened-out) |
| H6-B5-001 | +11 |
| H6-B5-002 | +10 |
| H6-B5-003 | +16 |

## 2. Positions on the brief's four open questions

| question | position | where | falsifier |
|---|---|---|---|
| (a) segmentation as a global partition generator | **half-transfer**: the *gate family* transfers, the partition does not; feed it to exact search, not to a loss model | K6-B5-001, §3.1 of the report | stock gate recall < 99 % on dev (measured 0.9967–1.0: passes); partition loss reduction < 2 % (H6-B5-001) |
| (b) feature-preserving simplification as a lock rule | **transfer the veto, not the loss**; the only usable feature is tour-corner angle (tour-dependent) or extreme-point angular gap (>180°: 7/15/8 nodes) | K6-B5-009 | CONTIG-loss gain over frequency lock < 2 % |
| (c) BVH/SAH as a candidate index | **gate transfers, hierarchical recall guarantee does not**; strict RNG is a deletion certificate, not a container; candidate line stays closed | K6-B5-003, report §3.3 | RNG tour recall 0.83 on `fl1400` — already falsified as a container; survives only as certification |
| (d) registration/ICP as recombination | **yes, with the transform group replaced by order moves**; correspondence provides the insertion position, the tour update prices it | K6-B5-004, H6-B5-003 | ≥ 8/10 pairs unchanged after 4 sweeps, or all gains are 2-opt |

Answers to the brief's five questions, in one line each:

1. Done (table above). 2. **No** such local signature was found that is tour-independent; the
   tour-corner angle is the closest and it is tour-dependent (K6-B5-009 §6). 3. An "ICP for tours"
   exists and is cheap per move, but it does **not** beat edge-set differencing — it *is* edge-set
   differencing, operationalised (K6-B5-004 §3); whether it beats the *undirected* graph of
   differences is H6-B5-003. 4. The tour analogue of mesh connectivity is the **block family**
   (contiguity), and it is exactly the information a point-set view destroys: `T5-A2-001`'s ports
   are the connectivity, `S2 − S1` is what the point view keeps. 5. Hierarchical gate families are
   scale-free by construction but the probe shows `G_10` already contains the good tour at
   `d1655` and `d1291` (0.97/0.92 of `OPT` confined), not at `fl1400` (0.79) — so a hierarchy is
   *instance-dependent* in value, not a free win.

## 3. Probe (the block's only computation)

Command:

```
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  .venv/bin/python -m tsp.routes.r6_b5.b5_probe
```

| instance | wall | n | RNG | G_10 | tour in RNG | tour in G_10 | RNG gated | cost_at_k(G_10)/OPT |
|---|---|---|---|---|---|---|---|---|---|
| fl1400 | 2.16 s | 1400 | 2183 | 8237 | 0.834 | 0.992 | 0.9967 | 0.790 |
| d1655 | 2.15 s | 1655 | 2377 | 9456 | 0.927 | 0.994 | 1.000 | 0.968 |
| d1291 | 1.26 s | 1291 | 1801 | 7313 | 0.958 | 0.983 | 1.000 | 0.923 |

Whole run: 6.2 s wall, 294 MB maximum resident set size. JSON: `tsp/routes/r6_b5/data/b5_probe.json`
(matched by `.gitignore` §tsp/routes/*/data/). Regeneration is the command above; the report's §5
table is the git-tracked summary (data policy: summaries in git).

**Probe integrity history (kept deliberately).** Three defects were found and fixed inside the
probe before the numbers above:

1. Empty RNG on 3/3 instances: `argpartition(D, m+1)[:, 1:m+1]` on a sparse matrix includes the
   self-index; fixed by comparing sender ids (`seen[a,b]`, `a < b`) — **still empty**, so not the
   cause.
2. Real cause: the `(n, m, m)` witness count assumed every undirected pair `(knn(0,i), knn(0,j))`
   is examined from node 0's row — true only for pairs that are each other's neighbours *of node
   0*, false in general — and the `acc == 0` test read a wrapped/wrong counter. Fixed by the exact
   loop over knn slots with an explicit `int(...)` comparison, plus an independent
   `rng_bruteforce_check` that must find 200/200 **non**-RNG pairs among 2-NN candidates (60 % of
   2-NN pairs are correctly not RNG). Soundness then became measurable: 1 000/1 000.
3. `m = 12` made the truth-truncation assumption wrong on fl1400 (a vertex with 12 neighbours
   closer than its 8th NN); `RNG_POOL = 8` was adopted so the implemented code *is* the tested code.

Consequence: **do not reuse any RNG number from an earlier B5 draft or log; the ones above are the
only valid ones**, and the first "probe" (0 RNG everywhere) is a textbook example of the
AGENTS.md rule that an implausible boolean (`0 of 8 237`) is the tool, not the theory.

**Post-probe diagnostics (inline, not a committed script, stated as such).** Tour-corner sharpness
(angle at the tour vertex between its two tour edges, `< 130°`): 314 / 71 / 594 nodes on
fl1400 / pr1002 / d1291 (22.4 / 7.1 / 46.0 %). Extreme-point angular gap `> 180°`: 7 / 15 / 8 nodes.
Symmetric-NN degree-2 nodes (a candidate boundary proxy): 6 / 3 / 2. Regenerate with the recipe below
(no LKH run; costs seconds):

```
.venv/bin/python - <<'PY'
import numpy as np
from tsp.mathtools.tourio import load_instance, instance_matrix, read_tour_file
for nm, tp in [('fl1400','tsp/routes/r4_ge/data/ref/fl1400.tour'),
               ('pr1002','data/raw/tsplib/tours/pr1002.tour'),
               ('d1291','data/raw/tsplib/tours/d1291.tour')]:
    inst = load_instance(nm); D = instance_matrix(inst); xy = np.asarray(inst.coords, float)
    T = read_tour_file(tp); n = len(T)
    sharp = np.zeros(n, bool)
    for i in range(n):
        u, a, b = T[i], T[i-1], T[(i+1) % n]
        e1, e2 = xy[u]-xy[a], xy[b]-xy[u]
        sharp[u] = np.dot(e1, e2) / (np.linalg.norm(e1)*np.linalg.norm(e2)+1e-12) > 0.7
    print(nm, int(sharp.sum()), n, round(100*sharp.mean(), 1))
PY
```

## 4. Top-3 nominations for block 2

1. **H6-B5-003 — tour alignment as registration (+16).** The only graphics mechanism here whose
   per-move cost is `O(|B|)` and whose objects (two cyclic orders) are exactly a recombination's.
   Cheapest decisive test: 10 same-budget pairs per instance, 4 sweeps, equal-update 2-opt control.
   Risk: basin trap / slow 2-opt, both with pre-registered kill observations.
2. **H6-B5-002 — atlas-restricted 1-tree prune (+10).** The only nomination that produces a
   *proof* (valid lower bound under a subgraph restriction); the probe shows `G_10` is a weak
   pruner (bound = confined tour cost on 3/3), so the pre-registered 30 % is a deliberate stress
   test.
3. **H6-B5-001 — gate partition + feature lock (+11).** Goes at the programme's own bottleneck
   (partition dominates the loss, `E5-AUX-001`); costs ≤ 5 CPU-min with the ports DP; explicitly
   labelled the most likely to fail on its partition half.

Ranks 4–6 (not nominated but watch): K6-B5-009 (feature lock as a `CONTIG` forced-edge set),
K6-B5-005 (repair discipline), K6-B5-006 (cell baseline as control).

## 5. What could not be verified

- Original sources for: tandem meshes / safe-cones (no fetched paper; ScienceDirect 403 for the
  nearest), Garland–Heckbert (only the author page, not the paper), Hoppe PM (only the project
  page), Edgebreaker, HKS, SAH (only via Wikipedia's Crofton page), Besl–McKay (only via the
  Wikipedia ICP page), OpenMesh GitHub (404; licence read from the RWTH GitLab URL instead).
- The `[LIT]` label on the Crofton additivity and on the ICP four-step loop rests on those
  Wikipedia pages only.
- No licence was read for SciPy/numpy (system packages, not vendored).
- No benchmark numbers of any kind are quoted from the graphics literature.

## 6. Contradictions this route raises

1. With the brief: **the partition is not the highest-value object** unless it is a *gated* family
   (report §3.1, H6-B5-001's explicit "most likely to fail" note).
2. With a natural reading of `E5-AUX-001`'s "partition dominates": the dominance was measured at
   `k = 3` with cell-like partitions; the probe's `G_10` confined-tour ratios (0.79 / 0.97 / 0.92)
   suggest the "good tour lives in a 10-NN graph" claim is **instance-family dependent**, which
   `E5-AUX-001` did not test (different instance families there).

## 7. Cross-links

- Prior records read and cited: `D5-A8-001`, `E5-A8-001`, `E5-A8-002`, `E5-A8-003`, `E5-AUX-001`,
  `X5-A3-002`, `T5-A2-001`, `D5-AUX-001`, `E5-A5-001`, `E4-RE-002`, `E4-DU-001`, `E4-RK-001`,
  `E4-QV-002`, `X5-A5-003`, `L5-A2-001/003`, `L5-A3-001/002`, `T5-A7-001`, `L5-A4-001`,
  `research/notes/r2-block-lns.md`, `research/notes/lead-round4-candidates.md`.
- Files: `research/domains/B5-3d-graphics.md`, `research/knowledge/K6-B5-*.md`,
  `research/hypotheses/H6-B5-*.md`, `research/routes/B5/{BRIEF,REPORT,HANDOFF}.md`,
  `tsp/routes/r6_b5/b5_probe.py`.
