# B4 — Numerical mathematics, multiscale methods and scientific computing

- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Technique profiles:** K6-B4-001 … K6-B4-015 (15; deep dives 001, 003, 004, 007, 011, 012)
- **Hypotheses:** H6-B4-001, H6-B4-002, H6-B4-003
- **Probes run:** **none.** The one-bounded-probe budget was attempted with
  `tsp/routes/r6_b4/coarsezero.py` (specification and selftest in the repo); every
  completed invocation produced no output file or stdout, so **no number from it is
  cited anywhere**. The decisive experiment for H6-B4-002 needs LKH runs, which this
  block forbids. See `research/routes/B4/REPORT.md` §5.

## 0. Scope and boundary
Covered: multigrid/AMG (coarsening, interpolation, compatible relaxation), domain
decomposition, AMR and a-posteriori error control, continuation/homotopy, operator
splitting (folded into K6-B4-009), trust-region control, FMM / hierarchical matrices,
multiscale coarse spaces, parareal/PinT, quality-diversity memory.
Left to other routes: mesh simplification/QEM (B5, closed in Round 5); spectral graph
clustering and graph algorithms (B2); wavelets as a *signal transform* (B11 — here they
appear only as preconditioners/coarse spaces, K6-B4-015); statistical-physics sampling
(B9); time-parallel *search reuse* incl. D*Lite (B7).
Out of reach this block: any measured multilevel performance claim (needs LKH runs).

## 1. Why this field matters for the TSP
**Paragraph 1 — the shared computational shape.** Numerical solvers face problems where a
local relaxation converges fast on most error components and stalls on a few that live at
a coarser scale; the field's answer was to *measure* which components stall and to build a
second level that handles exactly them. The TSP's descent has the same shape at the
surface: 2-opt handles most of a tour and stalls in optima whose residual is 3-opt
shaped. **Testable claim:** if the "stalled component" of a TSP local optimum can be
identified and represented, a second level can act on it; the programme measured that
the component is fine-scale and not coarse (`C5-A5-001`), so the testable version is
whether a *different* second level (ports, not cluster order) finds it.

**Paragraph 2 — what the programme already refuted, precisely.** `E5-A5-001` measured,
exactly, at all 17 two-opt optima of 10 clustered instances (428 580 tours), that the best
gain of "reorder clusters only, internal orders fixed" is **0**, and `E5-A5-003`'s pooled
exact binomial null puts the probability of that under "optima are typical tours" at
1.14e-12. `X5-A5-003` measured that a graph-Dirichlet energy of the tour-difference vector
predicts repair cost **worse** than edge count. `E5-A8-003` showed multilevel coarsening is
**exact containment** in a restricted (S1) objective, so the coarse move is contained in the
fine move set. **Testable claim:** these kill the *correction* and the *spectral descriptor*,
not the *allocation* and not the *prolongation*.

**Paragraph 3 — what survives.** Three mechanisms never measured: (i) an a-posteriori
estimator used only as a **rank/budget allocator** — AMG itself abandoned certified bounds
and judges coarse spaces by a measurable two-level quantity (K6-B4-001/002), so a
"concentration+stability" estimator needs no improving coarse move; (ii) a
**restriction/prolongation pair derived from the tour** — cut at the tour's own long edges,
prolong through multi-port interfaces (T5-A2-002), so every coarse state is a tour by
construction (K6-B4-004); (iii) **noise-robust controllers** (trust region, forcing terms)
that decide how far/how deep to search from predicted-vs-achieved ratios (K6-B4-012/009).
**Testable claim:** each is measurable without any coarse-move claim.

**Paragraph 4 — why the field's success stories do not transfer directly.** The
successes (multigrid on meshes, FETI on structures, FMM on particle systems) all rest on a
**small interface**: a mesh element touches finitely many others, a well-separated cluster
has low-rank interactions. A tour chunk has an unbounded interface (every vertex of one
chunk may be adjacent to any vertex of the next) — `E5-A8-003`'s own diagnosis — so the
coarse object must be a `p × p` port table, not a scalar. **Testable claim:** the
information cost of the port table, not the search, decides whether anything transfers;
K6-B4-006 is screened-out exactly on this.

## 2. Technique inventory
| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B4-001 | AMR a-posteriori estimator as allocator | rank regions by a local defect, Dörfler-mark the top θ, spend trials there | production | BUDGET, CLASSIFY | 20 | deep-dive, nominated |
| K6-B4-002 | Compatible relaxation / coarse-space quality | measure a two-level factor before trusting a coarse space | research | COARSE, DECOMP | 14 | deep-dive |
| K6-B4-003 | Optimal interpolation / BAMG | fix the split, optimise the transfer; bootstrap the basis | research | COARSE, SUBSOLVE | 12 | deep-dive |
| K6-B4-004 | Tour-derived coarse space (ports) | cut the tour at its long edges; prolong through port tables | research | COARSE, MERGE | 11 | deep-dive, nominated |
| K6-B4-005 | AMR refine/coarsen anytime | nested segments, 2:1 balance | production | DECOMP, COMPRESS | 10 | profiled |
| K6-B4-006 | Domain decomposition / Schwarz | local exact solves + interface state | production | DECOMP, RESTORE | 8 | screened-out |
| K6-B4-007 | FMM / hierarchical distance | low-rank far-field blocks | production | CAND, COMPRESS | 13 | deep-dive (CAND screened) |
| K6-B4-008 | Continuation / homotopy | track a branch across a parameter sweep | textbook | PERTURB, GLOBAL | 6 | profiled |
| K6-B4-009 | Inexact Newton forcing terms | relax inner tolerance with outer progress | production | SUBSOLVE, BUDGET | 14 | profiled |
| K6-B4-010 | VNS / bubble neighbourhood | block exchange | research | LOCAL, PERTURB | 1 | screened-out |
| K6-B4-011 | Parareal / PinT | iterate slab interfaces with a coarse propagator | research | COARSE, SUBSOLVE | 5 | deep-dive |
| K6-B4-012 | Stochastic trust region | radius from predicted/achieved ratio, dynamic accuracy | research | BUDGET, PERTURB | 17 | deep-dive, nominated |
| K6-B4-013 | Quality-diversity archive | archive keyed by behaviour descriptor | production | MEMORY, RESTART | 10 | deep-dive |
| K6-B4-014 | Gauss–Southwell / compatible coarsening | sift C/F by measured relaxation effect | research | DECOMP, COARSE | 11 | profiled |
| K6-B4-015 | Algebraic distance / wavelet precond. | geometry-free nearness, aggregated basis | research | DECOMP, COMPRESS | 4 | screened-out |

Priorities are the charter's formula; each record shows its arithmetic.

## 3. Deep dives — the reasoning, not the record
**3.1 What the multigrid analogy claims, and which third each negative kills.** The
analogy makes three separable claims. (A) *Correction*: a coarse move improves tours that
local search cannot. `E5-A5-001` kills A for one coarse move set at 2-opt optima — exactly,
exhaustively, with an exact null; `E5-A8-003` explains it structurally (the coarse move is
contained in S1, and S1 ⊇ the 2-opt reachable set at a local optimum in the measured
family). A is **not** killed for move sets that re-decide ports, because those are not
the fixed-internal-order coarse move — this is the boundary of E5-A5-001's evidence and the
subject of H6-B4-002's T1. (B) *Descriptor*: a spectral/energy functional identifies where
the residual is. `X5-A5-003` kills B as a predictor of repair cost in the tested family.
(B) survives only in forms that are not Laplacian energies of the vertex-incidence
difference: trial-outcome statistics (K6-B4-001) and cycle-length profiles (X5-A5-003's own
named successor). (C) *Hierarchy*: nested coarse levels each exactly represent the fine
problem. `E5-A8-003` shows the hierarchy is exact only on the restricted objective; the
port table is what the restricted objective needs to become useful (K6-B4-003/004).
**What none of them touches:** allocation (the estimator's use), stability of the
estimator set, and the *measurement* of coarse-space quality (K6-B4-002) — three
questions about *where and how much* rather than *whether the coarse move helps*.

**3.2 The budget allocator is not a coarse correction.** AMR and AMG diverge here in the
origin field: AMG needs the coarse solve to damp the error; AMR only needs the estimator to
*rank*. 1703.10240 makes the point that coarse-grid quality is a computable two-level
number; 2105.13280 makes the complementing point that finding the best split is NP-hard, so
practice judges rather than optimises. Transferring, the TSP question becomes: *does the
segment defect concentrate?* If yes, an allocator that spends trials in the top decile is
strictly better than uniform spending whenever the defect is not uniform — and the
closed "trial scheduling" line (a clock-based scheduler) is a different object.

**3.3 Why the tour-derived partition is the only hierarchy with `P∘R = id`.** Any partition
supplied from outside must be *honoured* by the tour (arcs unsplit) for the coarse state to
be lossless; the measurement of honouring is the run count. Choosing the partition as the
set of arcs between the tour's own longest edges maximises the chance that the incumbent
honours it, and when it does not the loss is measurable (runs per arc). The prolongation
then must be multi-port, because a chunk with a fixed internal order is
E5-A8-003's restricted objective; T5-A2-002's port universe (2/10/76/764 states for
2/4/6/8 ports) is the exact cost of re-deciding connections, and the free-port defect is
the known obstruction that keeps it from being a Schur complement (T5-A8-001(4)).

**3.4 Noise-robust control is the field's transferable product.** Trust-region methods and
inexact Newton share one idea: *let the outer progress decide how much precision the inner
work needs* (1609.07428, 2009.13478). TSP trials have deterministic outcomes but
noise-dominated predictions, so the trust-region ratio becomes a measurable object
(predicted lacing-α gain vs achieved gain). Its value is a controller that does not
need a correct model — the same property that lets `E5-A5-001`'s base rate (coarse moves
improve 97/120 random incumbents but 0/17 optima) be used as *signal about maturity*
rather than as a claim about optima.

**3.5 Why FMM is the wrong tool for candidates but maybe right for merges.** B1's
Delaunay/α candidate generation is exact and cheap (`PRIOR_COVERAGE.md`: 0.10 s at 5k,
dual bound matching α to ≤ 0.001 %), so an *approximate* nearest-neighbour structure adds
nothing. 2407.04686's query counts are the relevant modern result, but our matrices are
implicit and free to build under the n ≤ 5000 cap; the compressed block's value would be
in *merge* evaluations (`O(|X||Y|)` crossings), not in candidates.

**3.6 The discriminator: property of the move set or a law?** The programme's honest
question is not "does multigrid work" but "is the coarse zero a theorem about 2-opt or about
local optimality". The designed experiment (H6-B4-002 T1) is a *contrast* on the same
instances: compute the port-restricted coarse gain at (i) 2-opt optima — E5-A5-001's family
— and (ii) optima that are also stable under a *different* move family (or-opt / exhaustive
distance-3). If the zero persists in (ii), it is a law about local optimality and the entire
multilevel line is closed for good; if it breaks, the zero is a property of the 2-opt move
set and the multilevel mechanism has a legitimate, narrow, pre-optimal regime.

## 4. Prior TSP work
Tried and failed: coarse reordering as a move space (`E5-A5-001`, exact); multilevel
coarsening as a solver (`E5-A8-003`, exact containment); spectral energy as a repair-cost
predictor (`X5-A5-003`, exhaustive small-case); progressive splits (`E5-A8-002`); QEM
loss algebra (`E5-A8-001`); the Sobolev tour form (retracted, `research/routes/MG/CORRECTION-2026-12-01.md`).
Tried in adjacent fields: AMG for optimal transport on graphs (2009.13478 — works there
because the operator is a weighted Laplacian, which a tour is not).
Never tried (searched this session on arXiv): AMR-style a-posteriori allocation in a
local search; tour-derived multi-port coarse spaces; compatible relaxation as a TSP
coarse-space *measure*; trust-region perturbation control.

## 5. Cross-links to Rounds 1–5
`E5-A5-001`/`C5-A5-001`/`E5-A5-003` are the records this report must be read against; it
**agrees** with them and states explicitly which claims it does not revive (§3.1). It
**contradicts nothing** in `X5-A5-003` — but notes that its own "open questions" list the
cycle-length profile test as the successor, and K6-B4-013 uses that as its descriptor.
`E5-A8-003`, `T5-A2-001`, `T5-A2-002`, `T5-A8-001` supply the exact machinery K6-B4-004
needs; `X5-A2-002` warns that fixed-path classes are strictly worse, which is why
K6-B4-004 uses new ports on bondaries and takes the internal order from the tour only
as a *starting point*. `E5-AUX-001`/`X5-A3-001` are the partition-quality evidence that
justifies not optimising the partition (K6-B4-014).

## 6. Top-3 nominations
1. **K6-B4-001 / H6-B4-001 — a-posteriori allocator (priority 20).** Cheapest decisive
   test is a *statistical* one on existing trial logs (does the segment score concentrate?);
   gain is budget, not tour quality; it is the only mechanism here that survives all three
   negatives by construction.
2. **K6-B4-004 / H6-B4-002 — tour-derived multi-port coarse space (priority 11).** Its T1
   half is a pure enumeration and immediately decides property-vs-law, which is the
   question the programme cannot leave open; its T2 half is the only real multilevel shot.
3. **K6-B4-012 / H6-B4-003 — trust-region perturbation-strength controller (priority 15).**
   Decisive cheap test = predictor/gain correlation on the trial stream; if the correlation
   is there, the controller is implementable in a day.

## 7. Rejected candidates
- **Domain decomposition as a solver** (K6-B4-006, screened-out): the tour interface is
  `p × p`, not small; exact block re-solves are the closed exact-window-LNS line (0 ppm).
- **FMM / H-matrix as a candidate generator** (K6-B4-007, screened): Delaunay/α already
  exact and cheap; approximation buys nothing.
- **Continuation / homotopy** (K6-B4-008): no smooth object to continue; overlaps the
  closed progressive-split line; no authoritative source fetched.
- **VNS / bubble block exchange** (K6-B4-010, screened): reduces to coarse reordering,
  closed in `E5-A5-001`; no source retrieved.
- **Algebraic distance / wavelet preconditioners** (K6-B4-015, screened): spectral
  handling of the tour measured negative (`X5-A5-003`); the tour is a free geometry
  source; no source fetched.
- **Parareal** (K6-B4-011): kept as a deep dive only for its *theory* (tight two-level
  bounds); the coarse-propagator precondition has no TSP analogue.
- **Quality-diversity archive** (K6-B4-013): kept at low priority; descriptor is the
  untested cycle-length profile; closest closed line is stall-triggered restart.

## 8. Sources fetched
1. https://arxiv.org/abs/2110.02160 — Chamoin & Legoll review of a-posteriori error
   estimation: estimator families, the equilibrium concept, goal-oriented estimation.
2. https://arxiv.org/abs/1703.10240 — optimal vs ideal interpolation, sharp coarse-space
   measure lower-bounding the two-grid rate, bootstrap AMG with sparse interpolation.
3. https://arxiv.org/abs/2105.13280 — coarse/fine partitioning as constrained combinatorial
   optimisation, NP-complete; simulated-annealing coarsening vs greedy.
4. https://arxiv.org/abs/2407.04686 — HODLR approximation from matrix–vector products;
   query counts and lower bound as quoted in K6-B4-007.
5. https://arxiv.org/abs/2010.11879 — tight two-level convergence of linear Parareal/MGRIT:
   error propagation as 1/σ_min of a block bidiagonal operator.
6. https://arxiv.org/abs/2203.16069 — unified PinT framework on the Dahlquist problem;
   superlinear eventual convergence of Parareal/PFASST/MGRIT/STMG.
7. https://arxiv.org/abs/1609.07428 — stochastic trust region via submartingales; dynamic
   accuracy, no variance restriction, O(eps^-2) stopping-time bound.
8. https://arxiv.org/abs/2009.13478 — optimal transport on graphs via inexact Newton plus
   AMG solves; number of linear systems O(1)…O(M^0.36).
9. https://arxiv.org/abs/2312.15048 — multigrid ansatz for VQAs (read; supports only the
   observation that "multigrid over a discrete hierarchy" is being tried outside PDEs).
10. The arXiv listing pages `https://export.arxiv.org/api/query` and the author/abstract
    pages fetched while *searching* were search plumbing and id-checking only (several
    candidate ids turned out to be unrelated physics/ML papers); they support no claim in
    this route.
URLs tried and found **not** to be the sources sought (so a successor need not repeat
the search): `https://www.cs.ubc.ca/~rbridson/docs/ariel-gd.pdf` and
`https://www.cs.ubc.ca/~rbridson/docs/grinspun-dqce.pdf` returned 404; the dblp search
was blocked by a bot check the query returned nothing usable.

## 9. Unverified background
- `[LIT-UNVERIFIED]` Trottenberg, Oosterlee & Schuller, *Multigrid*: V/W/F cycles, coarse-
  grid-correction vs smoothing decomposition, the two-grid error formula.
- `[LIT-UNVERIFIED]` Dörfler marking and quasi-optimality results for AMR.
- `[LIT-UNVERIFIED]` Eisenstat–Walker forcing-term rules for inexact Newton.
- `[LIT-UNVERIFIED]` Beardwood–Halton–Hammersley TSP constant (quoted nowhere as a number).
- `[LIT-UNVERIFIED]` MAP-Elites / quality-diversity definitions (K6-B4-013 has no fetched
  source).
- `[LIT-UNVERIFIED]` Bubble/VNS mixed neighbourhood definitions (K6-B4-010 likewise).
