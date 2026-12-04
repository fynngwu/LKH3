# B2 — handoff (end of Round 6 block 1)

- **Route:** B2 · **Owner:** b2-graph · **Date:** 2026-12-04
- **State:** block complete. Read `research/routes/B2/REPORT.md` first, then the domain report, then the records named in §2 below.

## 1. Files written (all inside the B2 write scope)
```
research/domains/B2-graph-algorithms.md
research/knowledge/K6-B2-001-committed-candidate-graph-structure.md
research/knowledge/K6-B2-002-dynamic-connectivity-under-2opt.md
research/knowledge/K6-B2-003-petersen-parity-and-ga-counterexample.md
research/knowledge/K6-B2-004-spanning-tree-moment-certificate.md
research/knowledge/K6-B2-005-effective-resistance-importance.md
research/knowledge/K6-B2-006-modularity-community-partition-chooser.md
research/knowledge/K6-B2-007-nested-dissection-ordering.md
research/knowledge/K6-B2-008-expander-decomposition-boundary.md
research/knowledge/K6-B2-009-local-clustering-audit.md
research/knowledge/K6-B2-010-degeneracy-peeling-classifier.md
research/knowledge/K6-B2-011-multilevel-coarsening-screened.md
research/knowledge/K6-B2-012-contraction-hierarchies.md
research/knowledge/K6-B2-013-cut-trees-gomory-hu-stoer-wagner.md
research/knowledge/K6-B2-014-label-propagation-feature.md
research/knowledge/K6-B2-015-low-stretch-tree-blocks.md
research/hypotheses/H6-B2-001-community-hierarchy-partition-chooser.md
research/hypotheses/H6-B2-002-cut-structure-hardness-predictor.md
research/hypotheses/H6-B2-003-tour-leverage-kirchhoff-certificate.md
research/hypotheses/H6-B2-004-dynamic-connectivity-is-inert.md
research/routes/B2/REPORT.md, HANDOFF.md
tsp/routes/r6_b2/probe_committed_spectrum.py, ga_gadget.py, __init__.py
research/knowledge/INDEX.md, research/hypotheses/INDEX.md   (appended rows only)
```
Git-ignored artifacts: `tsp/routes/r6_b2/data/raw/probe_committed_spectrum.json`, `.../ga_gadget.json` (their summary tables live in REPORT.md §3 and in the records).

## 2. If you are the next B2 agent, read in this order
1. `research/routes/B2/REPORT.md` §3 (the measured table) and §4 (answers to the brief).
2. `K6-B2-001` §2 and §6 — the graph model and why the cycle space is tour-invariant.
3. `K6-B2-004` §2 — the certificate, including the non-monotonicity caveat.
4. `H6-B2-004` — the cheapest experiment in the route (≤ 5 CPU-min); run it first if any CPU is granted.

## 3. Next actions, in order of (value / cost)
1. **H6-B2-004 (≤ 5 CPU-min, no LKH runs needed if trial logs exist).** Fraction of accepted 2-opt moves cutting a bare bridge; predicted 0 at `k=2`. Needs `R4_TRIAL_FILE` logs; check `tsp/runs/` and `vendor/builds/r4-src/LKH` availability first. *If the logs are not reconstructible, this becomes an instrumented run and must wait for block 2.*
2. **K6-B2-004 stage 1 (≤ 10 CPU-min, no LKH).** Foster identity on a *sampled* (Wilson) estimator, then the control test "does a random $H$ give $\hat p>0$". This is the gate for H6-B2-003; if it fails, drop K6-B2-004 to `screened-out`.
3. **H6-B2-001 (≤ 30 CPU-min, no LKH).** Community hierarchy vs geometric partition at equal block count, exact `CONTIG` DP. Uses `tsp/mathtools/coarsen.py` unchanged.
4. **H6-B2-002 (block 2 only; needs LKH runs).** Cut-structure hardness predictor. Before spending, substitute the `nn_ratio` proxy already in `data/raw/tsplib/INDEX.json`.

## 4. Open questions left deliberately
- **Clustered/holey geometry is untested.** Every `[MEASURED]` row is Euclidean-family (EUC_2D, ATT). The classifier's interesting classes (`disconnected`, bridges) were only demonstrated by the artificial `k=1` control. A clustered instance with a verified reference tour does not exist in the mirror; generating one and running P1 on it is the smallest thing that would change K6-B2-001's scope claim.
- **Rotation-set maintenance** is the remaining suspect for the 8–13 ms/trial and is *not* a graph-algorithms object; it has not been profiled by anyone in this round (checked: no record in B2's coverage, no other route names it).
- **The ball certificate's honest strength.** If trees avoiding $H$ are common, the certificate never fires; the control test settles it. Until then the gradient/random-walk alternative (B9's object) is the fallback.
- **Gomory–Hu as an oracle** at $n\le150$ is a cheap way to validate any partition generator (modularity, local audit, low-stretch veto) against the canonical cut hierarchy — nobody has done it.

## 5. Known traps in this code (already fixed once)
- `probe_committed_spectrum.py`: build the adversarial graph with `include_tour=False` **before** deleting tour edges; otherwise the union-find sees tour adjacency and nothing disconnects (this bug produced a false "1 component" row in the first runs).
- `probe_committed_spectrum.py`: the cut-vertex DFS must report bridges separately — a bowtie (two triangles on a bridge) has a bridge and no cut vertex.
- `tsp/routes/r6_b2/__pycache__` has served stale bytecode after in-place edits twice this session; `rm -rf tsp/routes/r6_b2/__pycache__` before trusting a rerun.
- `data/raw/tsplib/tours/` holds only 20 reference tours; `fl1400`, `u574`, `dsj1000` have none, and `pa561` is EXPLICIT (this probe's reader does not handle EXPLICIT).
