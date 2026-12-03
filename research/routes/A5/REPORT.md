# A5 REPORT — Multigrid / spectral decomposition of the residual error

**Route A5, Round 5, 2026-12-03. Owner: a5.**

## Q3 ANSWER: **NEGATIVE**

The residual error of a local optimum does **not** have an identifiable
multi-scale structure in the family measured here.  At every 2-opt optimum of
10 exhaustive clustered instances (`n = 6..10`), the "coarse" (between-cluster)
component of the residual is **exactly zero**: no improvement is available from
reordering clusters, while 3-opt and within-cluster improvements still exist at
5/17 and 4/17 of those same optima.  The coarse operation is not a separate
scale at local optima — it is vacuous there, and significantly *more* vacuous
than a random tour (exact p = 1.1e-12).  The spectral formalisation is also
negative: `xᵀLx` predicts repair cost strictly worse than plain edge count.

The multigrid analogy is **empty at the local optimum**.  It is *not* empty
pre-optimally (coarse moves improve 81% of random tours), but those improvements
are 2-opt-reachable, so they are not a separate scale either.

---

## 1. What was measured (all exact)

Every tour of every instance was enumerated; at each incumbent four move sets
were minimised exactly (integer arithmetic, ties exact):

| move set | definition |
|---|---|
| `g2` | all `n(n-3)/2` 2-opt moves |
| `g3` | every tour at 2-opt distance **exactly** 3 (exhaustive delete-3/add-3, `census._dist3_tours`) |
| `gcoarse` | reorder clusters only: permute cluster occurrences + per-cluster direction, each cluster's internal vertex sequence fixed |
| `gfine` | reorder inside exactly one cluster, all other clusters and the macro order untouched |

Incumbents: **all** 2-opt optima (found by exhaustive scan), the LK-stable
subset, and 12 seeded random tours per instance.

## 2. The census (BRIEF item 1)

`E5-A5-001`.  Regenerate: `.venv/bin/python -m tsp.routes.r5_a5.run_census` (~2.5 min).

| instance | n | kind | tours | 2-opt optima | `g3<0` | **`gcoarse<0`** | `gfine<0` |
|---|---|---|---|---|---|---|---|
| c3x2_e1 | 6 | euclid | 60 | 2 | 1 | **0** | 0 |
| c2x3_e1 | 6 | euclid | 60 | 1 | 0 | **0** | 0 |
| c3x2_l1 | 6 | l1 | 60 | 2 | 0 | **0** | 0 |
| c4x2_e1 | 8 | euclid | 2520 | 1 | 0 | **0** | 0 |
| c4x2_l1 | 8 | l1 | 2520 | 2 | 0 | **0** | 0 |
| c3x3_e1 | 9 | euclid | 20160 | 1 | 0 | **0** | 0 |
| c3x3_l1 | 9 | l1 | 20160 | 2 | 0 | **0** | 0 |
| c3x3_e2 | 9 | euclid | 20160 | 1 | 0 | **0** | 0 |
| c2x5_e1 | 10 | euclid | 181440 | 6 | 4 | **0** | 4 |
| c3x3_2_l1 | 10 | l1 | 181440 | 2 | 0 | **0** | 0 |
| **total** | | | 428 580 | **17** | **5** | **0** | **4** |

**Attribution (the hard requirement).**  The question was whether "reorder
clusters only" ever finds an improvement that no 2-opt or 3-opt move finds from
that incumbent.  **Answer: never — 0 times in 17/17 2-opt optima and 0/17
LK-stable optima.**  (`X5-A5-001` records the failed search.)  The coarse move is
not "weaker" or "cheaper"; at a 2-opt optimum it is *empty*.

At 120 seeded random incumbents `gcoarse < 0` at 97/120 (81%) — the coarse move
has real power on bad tours.  The power vanishes by the time 2-opt descent stops.
That contrast is the whole of the scale question: **the coarse scale is a
property of bad tours, not a residual of good ones.**

## 3. Prediction test + null model (BRIEF item 2)

`E5-A5-003`.  Regenerate: `.venv/bin/python -m tsp.routes.r5_a5.nulls --quick`
and `.venv/bin/python -m tsp.routes.r5_a5.globalnull`.

Three nulls, all exact (full enumeration, no sampling):

- **Cost-matched** (all tours with `c(T')=c(T)`): **degenerate** — sizes 1–2,
  p = 1 everywhere.  The BRIEF's literal null is uninformative at these sizes;
  that is itself a finding.
- **Class-matched** (same cluster-label sequence): sizes 4–216, exact tails
  `7/54 … 7/18`, none below 0.05.
- **Global exact binomial** (the informative one): under H0, the coarse-gain
  sign of a 2-opt optimum is a typical draw from its instance's tour space, with
  `p0` = exact share of tours with `g_coarse ≥ 0`.

**Pooled result over 428 580 tours and all 10 instances:**

    108 378 tours have g_coarse >= 0   =>  p0 = 0.2529
    K = 20 two-opt optima;  ALL 20 have g_coarse >= 0
    exact P(X >= 20 | Binomial(20, 0.2529)) = 1.14e-12
    (n<=9: K=12, p0=0.1451, p=8.7e-11 ;  n=10: K=8, p0=0.2724, p=3.0e-5)

The prediction "the remaining improvement is concentrated in the coarse
component" is **refuted, and reversed**: coarse improvements are significantly
*depleted* at 2-opt optima relative to a random tour.  Caveat carried with the
number: the 10 instances are this route's own suite with a priori cluster
partitions, so the test speaks to "these optima for their instances", not to
clustered TSP in general.

## 4. Spectral formalisation (BRIEF item 3) — negative, and why

`X5-A5-003`.  Regenerate: `.venv/bin/python -m tsp.routes.r5_a5.spectral`.

Graph = 3-NN graph from the distance matrix (no coordinates); vector
`x(v) = #{T-edges at v} − #{T*-edges at v}`; form `E = xᵀLx` (graph-Dirichlet).

| predictor | mean \|Pearson r\| vs `δ` | sign correct |
|---|---|---|
| `xᵀLx` | **0.151** | 3/10 |
| edge count `\|T Δ T*\|` | **0.517** | 10/10 |

The spectral quantity is *worse* than counting edges, with the wrong sign in 7/10
instances.  Mechanism: `xᵀLx` is low-frequency-selective, but at a 2-opt optimum
`T Δ T*` is a sparse set of alternating cycles spread over clusters — high
frequency by construction — so the energy mis-ranks expensive repairs as cheap.
The formalisation has **no testable prediction**; it is recorded as the negative
result rather than pursued.

## 5. Separability rule (BRIEF item 4) — only conjectural

`C5-A5-001` states the family-level claim (C1 coarse depletion, C2 fine/3-opt
repair, C3 separability rule) and, importantly, flags that the census **cannot
separate C3 from C1**: every instance here has geometrically well-separated
clusters, so "coarse is always vacuous at 2-opt optima" is indistinguishable from
"coarse is vacuous because the clusters are separated".  Testing the mixed
regime (`sep/scale = 0.1`) is the first experiment of the next block.

## 6. Instrument finding (Integrity-Alarm H — for the Lead)

`X5-A5-002`: **`tsp.mathtools.local.three_opt` does not enumerate the full 3-opt
neighbourhood.**

| n | distinct neighbours | distance-3 tours emitted | true | missing |
|---|---|---|---|---|
| 6 | 28 | 18 | 20 | 2 |
| 7 | 57 | 42 | 49 | 7 |
| 8 | 101 | **80** | **96** | **16 (16.7%)** |
| 9 | 163 | 135 | 165 | 30 |

The omitted tours are not cut-and-rejoin forms (the "type-4"-like exchanges).
**Impact measured as zero so far:** 0 missed *improvements* in 102 2-opt optima
across 78 clustered instances at n = 7, 8.  So this is a coverage defect, not
(yet) a false-negative test.  It nevertheless invalidates any Round-x claim of
the form "complete 3-opt descent" implemented through
`local.descend(families=("3opt",))`.  **A5 did not edit `tsp/mathtools/`; the fix
and the second-host reproduction belong to the tool owner.**  A drop-in fix is
`tsp/routes/r5_a5/census.py::_dist3_tours`.

## 7. Verdict summary

| BRIEF item | Q3 answer | record |
|---|---|---|
| 1. census, 4 move sets, 3 incumbent classes | **negative**: coarse gain = 0 at every 2-opt optimum; fine/3-opt carry all residual | E5-A5-001 |
| 2. prediction test + null + p | **negative (reversed)**: p = 1.1e-12 *against* coarse concentration | E5-A5-003 |
| 3. spectral formalisation | **negative**: no testable prediction; worse than edge count | X5-A5-003 |
| 4. separability rule | **conjectural only**, and not separated from item 1's effect | C5-A5-001 |
| attribution: coarse-only improvement | **never observed** (0/17 optima) | X5-A5-001 |

**Q3: NEGATIVE.**  The residual error of a local optimum at these sizes is a
single-scale object (fine / 3-opt); the coarse level carries no residual of its
own.  A clean negative with exact numbers.

## Code and reproduction

```
tsp/routes/r5_a5/census.py       move sets, exact 3-opt tour set, selftest
tsp/routes/r5_a5/run_census.py   instances + the 4-potential census
tsp/routes/r5_a5/nulls.py        exact cost-/class-matched nulls
tsp/routes/r5_a5/globalnull.py   pooled exact binomial null
tsp/routes/r5_a5/spectral.py     spectral predictive-value test
tsp/routes/r5_a5/sweep.py        coarse-only sweep (superseded by run_census on the reported frame)
```

Selftest (run and passing):

```
$ .venv/bin/python -m tsp.routes.r5_a5.census
selftest 2: n=6/7/8 best_2opt == brute force
selftest 3: n=7/8 best_3opt == brute force over the distance-3 set
selftest 4: coarse/fine return real tours, gains match costs, invariants hold
selftest 5 (shared tool): distance-3 emitted 80/96
selftest: ALL PASSED
```

The selftest's independent checks are: 2-opt and 3-opt best gains verified
against brute-force enumeration of the respective tour sets; coarse/fine gains
verified to equal the actual cost of the returned tour; and the shared-tool
defect verified against an exhaustive count.
