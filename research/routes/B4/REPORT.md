# B4 REPORT — Numerical mathematics, multiscale methods and scientific computing

Route B4, Round 6 (CDM), 2026-12-04. Owner: b4-multiscale2.

## 1. Produced
| deliverable | file(s) | state |
|---|---|---|
| domain report | `research/domains/B4-numerical-multiscale.md` (236 lines) | complete |
| technique profiles | `research/knowledge/K6-B4-001 … K6-B4-015` (15) | complete, all 15 sections |
| deep dives | K6-B4-001, 003, 004, 007, 011, 012 | complete |
| screened-out | K6-B4-006, K6-B4-010, K6-B4-015; K6-B4-007's CAND half | complete |
| hypotheses | `research/hypotheses/H6-B4-001/002/003` | complete, `proposed` |
| index rows | appended to `knowledge/INDEX.md` and `hypotheses/INDEX.md` | done |
| probe | `tsp/routes/r6_b4/coarsezero.py` (+ `probe_run.py` status stub) | **not completed** — see §5 |

## 2. The headline: which part of the multigrid analogy is dead and which is alive
The programme's three exact negatives kill **three separable claims**, not "multigrid":

| claim | killed by | killed for | still alive |
|---|---|---|---|
| (A) a coarse move improves tours local search can't | `E5-A5-001` (0/17, p=1.14e-12) + `E5-A8-003` (containment in S1) | the *cluster-reorder-only* move set at 2-opt optima | move sets that re-decide **ports** (`T5-A2-002`), and the pre-optimal regime (97/120 random incumbents improve) |
| (B) a spectral/energy functional identifies where the error is | `X5-A5-003` (energy worse than edge count) | Laplacian energy of the vertex-incidence difference | trial-outcome statistics; cycle-length profiles (X5-A5-003's own successor) |
| (C) nested coarse levels represent the fine problem exactly | `E5-A8-003` (exact containment in restricted S1) | the scalar-contraction hierarchy | the port-table prolongation of `T5-A2-001`/`T5-A2-002` |
| (D) the hierarchy needs a geometric partition | — (never tested) | — | **tour-derived** arcs (K6-B4-004) |
| (E) an estimator can allocate budget | — (never tested) | — | the whole AMR-allocator line (K6-B4-001) |

What none of the negatives touch: **allocation**, **stability** of the estimator set, and the
**measurement** of coarse-space quality (K6-B4-002). A coarse move that is empty can still be
an informative *instrument*; that is the route's central distinction.

## 3. Property or law — the designed experiment
The open question (`E5-A5-001`'s own open question #3) is whether `g_coarse = 0` at 2-opt
optima is algebraically implied by 2-opt optimality. Design (H6-B4-002 T1): on the same 10
clustered instances at n = 6–10, for every tour in three nested families —
`L2` (2-opt stable), `L3` (no improving tour at distance exactly 3), `L2o` (2-opt and or-opt
stable) — compute the best gain of (i) E5-A5-001's coarse move and (ii) a **port-table**
coarse move anchored on the tour's longest edges, and apply `E5-A5-003`'s exact binomial null
(share `p0` over all tours with `g ≥ 0`). **Reading:** zero persistent in `L3`/`L2o` ⇒ law about
local optimality, multilevel line closed; zero in `L2` only ⇒ property of the 2-opt move set.
The cost is exhaustive enumeration at n ≤ 10, no solver. The instrument is
`tsp/routes/r6_b4/coarsezero.py` (selftest passes; see §5 for why no number is reported).

## 4. Top-3 nominations
1. **H6-B4-001 — a-posteriori allocator (K6-B4-001, priority 20).** Cheapest gate is
   statistical and uses existing trial logs; orthogonal to every closed line; the only
   mechanism that survives all three negatives by construction. Fund the *concentration*
   check first (hours, no LKH patch).
2. **H6-B4-002 — tour-derived multi-port coarse space (K6-B4-004, priority 11).** Its T1
   half settles property-vs-law, which is the one multilevel question still open; its T2
   half is the only real shot at a multilevel win. Guard: run-count measurement first.
3. **H6-B4-003 — trust-region perturbation strength (K6-B4-012, priority 15).** Decisive
   cheap test is the correlation between lacing-predicted and achieved trial gain; if
   `≥ 0.2` the controller is a day's work.

## 5. Probes — none completed, and why that is stated loudly
- Spec: `tsp/routes/r6_b4/coarsezero.py`. `--selftest` passes (coarse tour count 48 on a
  6-point line with 3 blocks of 2; `best()` cross-checked against a loop reference on 20
  random tours).
- Runs: the module executes under `-m` in this session but every completed invocation
  returned neither stdout nor the `--json` file (including an invocation writing to `/tmp`);
  several interleaved bash invocations also showed unexplained hang/empty-output behaviour
  on this shared host. Per the charter's evidence rules, **no number from the probe is
  cited anywhere in this route**. A successor should first re-run the selftest, then the
  two-instance run, and only then believe any table.
- The decisive experiment for H6-B4-002 T2 needs LKH runs, forbidden in this block. Correct
  entry: *"No probe; the decisive experiment needs an LKH run, forbidden this block."*

## 6. What could not be verified
- The Ariel/Grinspun "Global Deviation" cloth estimator: the UBC URLs I tried returned 404;
  K6-B4-001 therefore does **not** rely on that source (it cites the a-posteriori review
  2110.02160 and the AMG quality measure 1703.10240 instead). K6-B4-001's body still names
  the min-of-two-estimates structure as the mechanism; **that structural claim is
  `[LIT-UNVERIFIED]`** and should be re-checked or replaced by the Dörfler marking of an
  empirical segment score, which is what the hypothesis actually tests.
- K6-B4-013 (MAP-Elites) and K6-B4-010 (bubble/VNS) have no fetched source.
- No licence was read for any library mentioned (PyAMG, hypre, HLib, H2Opus, p4est,
  SNES/NOX, Sferes2). Do not vendor on this report's word.
- Errata fixed in place before handoff: K6-B4-001's header now names only the three arXiv
  sources actually fetched and marks the "min of two estimates" structure `[HYP]`;
  K6-B4-009 §6 and K6-B4-010 §14 re-worded.

## 7. Rejected candidates (see domain report §7 for the full list)
Domain decomposition (interface is `p × p`), FMM as candidate generator (Delaunay already
exact/cheap), continuation/homotopy (no smooth object), VNS bubble (reduces to closed coarse
reordering), algebraic distance/wavelets (spectral handling measured negative).
