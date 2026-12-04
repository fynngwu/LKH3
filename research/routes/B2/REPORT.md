# B2 — graph algorithms and network science: route report (Round 6, block 1)

- **Route:** B2 · **Owner:** b2-graph · **Date:** 2026-12-04
- **Domain report:** `research/domains/B2-graph-algorithms.md`
- **Profiles:** 15 (`K6-B2-001` … `K6-B2-015`)
- **Hypotheses:** 4 (`H6-B2-001` … `H6-B2-004`)
- **Code:** `tsp/routes/r6_b2/probe_committed_spectrum.py`, `tsp/routes/r6_b2/ga_gadget.py`
- **Artifacts:** `tsp/routes/r6_b2/data/raw/probe_committed_spectrum.json`, `.../ga_gadget.json` (git-ignored; summary tables are reproduced in the records and below)

## 1. What was produced

| item | count | where |
|---|---|---|
| domain report | 1 | `research/domains/B2-graph-algorithms.md` |
| technique profiles (all 15 sections) | 15 | `research/knowledge/K6-B2-*.md` |
| — deep dives | 4 | K6-B2-001, 002, 003, 004 |
| — profiled (complete, shorter) | 10 | K6-B2-005, 006, 007, 008, 009, 010, 012, 013, 014, 015 |
| — screened out | 1 | K6-B2-011 (multilevel coarsening) |
| transfer hypotheses | 4 | `research/hypotheses/H6-B2-*.md` |
| probes | 1 (permitted) + 1 exact enumeration | see §3 |
| fetched sources | 28 URLs, 24 usable | list in domain report §8 |

The brief asked for 2–3 hypotheses; four were written because H6-B2-004 is a **pre-registered negative** (it closes "dynamic graph maintenance" at a cost of ≤ 5 CPU-min) and does not compete for budget the way a positive does.

## 2. Deliberate deviations from the default reading of the brief

1. **The domain's centre of gravity changed.** The brief listed 13 seed areas; after the probe, the records that can carry `[MEASURED]` support are the ones about the *committed candidate graph* (K6-B2-001/002/004) and the parity gate (K6-B2-003). Everything geometric or partition-flavoured is `profiled` with `[HYP]` only. This is because the probe produced one strong fact and one strong warning (below), and both cut *against* several seeds (expander decomposition, coarsening, contraction).
2. **Four hypotheses rather than three**, as above.
3. **No `X6-` record was minted.** A mirror-unit LP counterexample was drafted and deleted: its LP-agreement claim was not verified this session, and an unverified counterexample is worse than a missing one.
4. **3 dev instances are `att532` / `pr1002` / `d1291`, not the instances the other routes use.** The reason is mechanical: the probe needs a tour file to represent "the best tour found" and LKH may not run this block; these are the three largest TSPLIB instances in `data/raw/tsplib/tours/` with coordinates. Every figure computed from them is a *graph statistic of the instance*, not a solver result, so the choice does not import a bias from LKH. All three are Euclidean-family (EUC_2D, EUC_2D, ATT).

## 3. Probes

**P1 — committed candidate graph structure and leverage** (`probe_committed_spectrum.py`; 12.6–14.6 s across reruns, single process, `OMP_NUM_THREADS=1`, no matrix above $n^2$ with $n\le1291$).

| instance | k | adversarial m (cycle rank) | adversarial class | tour-added m (rank) | bridges | $\lambda_2 n$ | tour leverage share | Foster $\sum\mathrm{lev}$ |
|---|---|---|---|---|---|---|---|---|
| d1291 | 2 | 2914 (0) | connected tree | 4205 (2915) | 0 | 35 363.98 | 0.0008 | 1290.0 |
| pr1002 | 2 | 2449 (0) | connected tree | 3451 (2450) | 0 | 70 892.73 | 0.0020 | 1001.0 |
| att532 | 2 | 1331 (0) | connected tree | 1863 (1332) | 0 | 11 735.38 | 0.0038 | 531.0 |
| att532 | 1 | 589 (0) | **disconnected, 475 comps** (adversarial only) | 1121 (590) | 0 | 4.344 | 0.9305 | 531.0 |

Regenerate:
```
cd /home/wufy/projects/LKH3 && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r6_b2.probe_committed_spectrum
```

**P2 — GA trickle gadget** (`ga_gadget.py selftest`; exact enumeration over 8-vertex tours, < 1 s).
`optimum_c0 = 8`, `optimum_c1 = 35`, `delta = 27`, `beat_edges_used = {(0,1),(0,7)}`, `base_optimum_2opt_gain_on_beat_instance = 0.0`.

### What P1 decided (this is why the probe was allowed)
- **It ranked K6-B2-002 down and H6-B2-004 into existence.** 0 bridges at `k=2` means "dynamic connectivity" has no work to do — the OPEN line in PRIOR_COVERAGE is closed by prediction, testable in 5 CPU-min.
- **It killed the "treewidth at scale" extrapolation.** The cycle space has rank 0 without the tour and rank $n$ with it, for *every* tour. Cycle-space statistics are tour-invariant. K6-B2-001 was re-scoped from "structure predictor" to "structure classifier + hardness prior".
- **It moved the centre of gravity to K6-B2-004.** The tour's leverage share (≤ 0.4 %) shows resistance ranks candidate-graph bridges, not tour edges — i.e. it is a genuinely different quantity from $\alpha$, not a rescaling.
- **Integrity check passed:** Foster's identity exact to 1e-12 relative on all three instances.

## 4. Answers to the brief's six questions

1. **Provably weak coupling and a small boundary at $n\ge1$k?** No. Measured: the candidate graph is 2-connected with 0 bridges and $\lambda_2 n \ge 1.1\times10^4$; the only *proved* decomposition with a bounded interface is the port-state DP (`T5-A2-001`/`T5-A2-002`), and the parity route to a smaller interface is blocked (K6-B2-003). The boundary-size theorems do not survive contact: expander-decomposition overhead is bounded below by $\Omega(\log n)$ (2602.15015). [MEASURED for the graph; LIT for the bound]
2. **Are effective-resistance edges and α-edges the same edges?** No. α is a path-max on the minimum 1-tree; $R_{\mathrm{eff}}$ is a harmonic sum over all paths of the candidate graph. Measured: the tour occupies ≤ 0.38 % of the top-$n$ leverage edges. So resistance is *not* a better candidate score for the tour — it is a different object (structural bridge importance). Why the Round-4 scores failed is unchanged: they were proxies for edge length on a graph the tour could not use. K6-B2-005 is `profiled`, not nominated, on this ground.
3. **Does multi-resolution community structure give a usable MERGE hierarchy?** Untested (block-1 evidence is structural only), but it is the strongest remaining partition generator: modularity is the only seed whose objective coincides with "what a block wants" and whose failure modes are visible (resolution limit, one giant cluster). H6-B2-001.
4. **Can incremental graph algorithms collapse the per-trial cost?** Not by connectivity. Measured 0 bridges ⇒ the connectivity certificate is inert (H6-B2-004, pre-registered negative). What remains of the 8–13 ms is rotation-set maintenance, which is not a graph-algorithms object.
5. **What does treewidth buy at $n=1$k?** Nothing, and the $n\le12$ measurement was arithmetic: a tour difference is one or two alternating cycles, so its dependency graph has treewidth 0–1 *by construction*. At $n\ge532$ the candidate graph is a tree plus the tour. Treewidth of the committed graph is $\ge2$ but the object a DP would need (the *interface* of a block) is a port state, not a bag.
6. **An $O(n\log n)$ hardness invariant?** Candidates: $\lambda_2 n$, bridge count, leverage share, cut spectrum, degeneracy. The probe shows a two-order-of-magnitude spread in $\lambda_2 n$ *within one instance family*, so the invariant exists as a quantity; whether it predicts LKH's gap is H6-B2-002 (block 2, needs LKH runs).

## 5. Top-3 nominations
1. **K6-B2-004 / H6-B2-003 — Kirchhoff / tree-ensemble ball certificate** (`SUBSOLVE`, `GLOBAL`, `RESTART`; priority +15). Decisive test ≤ 5 CPU-min on trial logs: post/pre no-improvement ratio ≥ 3 with a shuffled-certificate control in [0.8, 1.25]. Only surviving graph signal that is not tour-invariant (measured), with Foster's identity as a free correctness check.
2. **K6-B2-006/009 / H6-B2-001 — community-hierarchy partition chooser** (`DECOMP`, `COARSE`; priority +14 / +13). Decisive test ≤ 30 CPU-min, no LKH: exact `CONTIG` DP loss vs the Round-5 geometric partition at equal block count. Targets the programme's highest-value OPEN line with the existing exact referee.
3. **K6-B2-002 / H6-B2-004 — retire "dynamic connectivity" with a measured zero** (`LOCAL`; priority +8). Decisive test ≤ 5 CPU-min from existing trial logs. Negative expected; its value is to redirect attention to rotation sets and to close an OPEN line for almost no CPU.

## 6. What could not be verified
- Every LKH-internal claim (segment bookkeeping, `Flip_SL.c`, candidate symmetrisation, the 8–13 ms/trial figure, the `R4_TRIAL_FILE` log format): not read this session, marked `[LIT-UNVERIFIED]`, and no record depends on it for a decision.
- Licences other than NetworkX (3-clause BSD, read): METIS, KaHIP, Scotch, RoutingKit, leidenalg, python-louvain — **no licence is asserted for any of them**.
- Petersen's theorem and the Petersen family: textbook, not fetched, no numbers quoted.
- The modularity resolution limit: not fetched; stated qualitatively.
- The claim "no tree avoids $H$ ⇒ no cheaper tour in the ball" is *not* proven; it is the `[HYP]` at the centre of H6-B2-003 and its experiment does not require it (it tests the failure ratio directly).
- Whether the probe's Euclidean dev instances generalise to clustered/holey families: not tested (no clustered instance has a reference tour in the mirror).
