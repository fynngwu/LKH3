# B9 — Statistical physics, probability, complex systems — working notes (Round 6)

Route agent: b9-statphys. Started 2026-12-04. Live notebook; appended as work proceeds.

## Rule zero (from the Round-6 dispatch)

A route died at startup earlier in this round and lost everything. Every file is written
to disk the moment it is complete, in this order: NOTES.md → domain report → knowledge
records → hypotheses → REPORT.md/HANDOFF.md → index appends. No draft is held in context.

## Mission

Domain report for statistical physics / probability / complex systems, 12-16 knowledge
records (>=5 deep, re-implementable), 2-3 hypotheses, route report + handoff. Constraints:
tags [LIT]/[DOMAIN]/[HYP]/[MEASURED]; at least half the deep dives carry a fetched
authoritative source plus a §5 repo+licence actually read; unfetched material goes to
"## 9 Unverified background" as [LIT-UNVERIFIED] with no numbers; no invented DOI/arXiv
id/licence/benchmark number. No LKH runs; at most one <=2-minute single-process probe
(OMP_NUM_THREADS=1, <=3 dev instances) if it decides a ranking.

## The negative history this route must fit, not route around

The programme's statistical-physics record is mostly negative. Restating it here so the
records and hypotheses are constrained by it rather than by a fresh start:

1. **mf-inf** (research/notes/mf-inf.md): the record-order hazard law with tie- and
   stop-aware nulls. The old law and the "age verdict" are **not established**. Any new
   predictor therefore inherits a null-model obligation: a tie-aware null must be
   specified before any hazard number is quoted.
2. **C-MF-002 / C-MF-003**: replica-overlap conjecture; "age is not a state variable"
   was **refuted**. Consequence: no record may treat a single age/order/temperature
   coordinate as a state variable; state must be a distributional or structural object.
3. **md-dyn** (research/notes/md-dyn.md): basin connectivity, K(n), barriers. Basin
   structure exists but its predictive surface for perturb-and-descend is not yet shown.
4. **T5-A7-001 and E5-A7-002**: zero-gain exit vs double bridge at matched move count:
   P(return) 0.553 vs 0.124. Move *choice* mechanisms are not interchangeable even at
   equal cost; any perturb scheme must state its measured return probability.
5. **E5-A5-001**: coarse structure empty at 2-opt optima — coarse-grained signatures
   must be tested against a fine-grained control.
6. **EAX baseline**: a population method already measured; cannot beat LKH at equal
   quality in the measured cells; O(n^2) memory. Any population or annealing proposal
   must explain why it escapes EAX's fate. The only escape arguments available are:
   (a) variance reduction at a *fixed* trial budget (LKH has no variance control);
   (b) the memory cost is stated and bounded (e.g. O(n) per replica, fixed replica count);
   (c) the method is a *sampler* (generating a distribution over tours), not a candidate
   ranker — candidate ranking is closed (E5-A5-001).

## Open physics questions (from charter; the only ones this route may pursue)

Q1 Population annealing (PA) with resampling at a fixed trial budget vs independent
   restarts — variance reduction is the mechanism; LKH has none.
Q2 Replica exchange (parallel tempering) across temperatures at fixed budget, with the
   memory cost stated.
Q3 Cross-entropy over EDGE distributions as a tour *sampler* (not candidate ranking).
Q4 Disconnectivity graphs as a basin hierarchy predicting which perturb-and-descend
   moves pay.
Q5 The correct null model for any new predictor (reuse M-F's machinery).

## Position decisions

- Q1 and Q2 are the only two questions with a defensible mechanism that EAX does not
  already provide (variance reduction; memory-bounded). They become the headline records.
- Q3 survives only as a sampler with a measurable trip-distribution contract; as a
  ranker it repeats a closed result.
- Q4 is admitted only with a null model in the T5-A7 sense; otherwise it is unverifiable.
- Q5 is a *prerequisite* record, not a side note — every other record cites it.

## Progress log

- [x] Reading list (below)
- [x] Domain report `research/domains/B9-statistical-physics.md` (160 lines)
- [x] Knowledge records K6-B9-001…016 (6 deep-dive, 9 profiled, 1 screened-out)
- [x] Hypotheses H6-B9-001…003
- [x] REPORT.md / HANDOFF.md
- [x] INDEX appends (knowledge 16 rows, hypotheses 3 rows)

## Reading list check-off

- [x] AGENTS.md
- [x] research/ROUND6_CHARTER.md
- [x] research/domains/PRIOR_COVERAGE.md (B9 section)
- [x] research/RESEARCH_STATE_ROUND6.md
- [x] research/routes/B9/BRIEF.md
- [x] research/templates/TECHNIQUE_PROFILE.md
- [x] research/templates/TRANSFER_HYPOTHESIS.md
- [x] research/templates/DOMAIN_REPORT.md
- [x] research/notes/mf-inf.md
- [x] research/notes/md-dyn.md
- [x] C-MF-002, C-MF-003
- [x] T5-A7-001, E5-A7-002, E5-A5-001

## 2026-12-04 13:2x — sources fetched (what each supported)

All fetched in this session with `curl -sSL`; abstracts via `arxiv.org/abs`, full text via
`export.arxiv.org/pdf`, then `pdftotext`. No DOI or licence is quoted unless the page said it.

| URL | what it supported |
|---|---|
| https://arxiv.org/abs/1508.05647 (+ PDF) | PA algorithm (Wang, Machta, Katzgraber 2015): resampling weight tau_j = R e^{-(beta'-beta)E_j}/Q, residual resampling, family size / R_eff(R/rho), statistical error ~ R^{-1/2} vs systematic ~ 1/R, PA~PT efficiency. §II.A, §IV.A, §V. |
| https://arxiv.org/abs/2102.06611 | PA error analysis and benchmark against PT (Weigel, Barash, Shchur, Janke 2021). |
| https://arxiv.org/abs/2305.19994 | resampling schemes in PA, isolated from MCMC (Gessert, Janke, Weigel). |
| https://arxiv.org/abs/1503.01842 + https://cran.r-project.org/web/packages/CEoptim/index.html + .../DESCRIPTION | CE method: elite quantile gamma_t, MLE update on elites, parameter smoothing v_t = alpha v~_t + (1-alpha) v_{t-1}, "once a success probability reaches 0 or 1, it can no longer change", rarity 0.01-0.1, N_e ~ 10d; CEoptim 1.3, License: GPL (>= 2.0). |
| https://arxiv.org/abs/2403.01320 (+ PDF) | Disconnectivity graphs for combinatorial optimisation in Ising machines: leaves = local minima, branch heights = lowest barrier; sampling by recording max(E_a,E_b) on performed transitions; saddle reclassification. |
| https://arxiv.org/abs/2608.12772 (+ PDF) | MT-EAX (2026): compute savings vs EAX only at generation scaling (P/k per instance, k*G generations), advantage "fully eroded by generation 200"; population scaling negative ("population starvation"); n=100 linear/uniform/normal 1000-node generated instances. |
| https://arxiv.org/abs/2308.07347 | Ensemble of LKH/EAX/EAX-MGA: ensemble beats single solvers; 2000-85900 cities. |
| https://arxiv.org/abs/2003.11902 | GPU MMAS: MMAS + 2-opt solution construction rates and up to 18,512-node instances (domain capability only). |
| https://arxiv.org/abs/2203.02228 | FACO large TSP instances; ACO reaches within 1% on 100k-200k TSP-Art instances in <1h of 8-core CPU (domain capability only). |
| https://arxiv.org/abs/2403.05877 | Basin hopping vs CMA-ES/DE/PSO at fixed evaluation budget (domain capability). |
| https://arxiv.org/abs/2401.03237 | Landscape-smoothing ILS + parallel cooperative variant on TSP/UBQP (domain capability). |
| https://arxiv.org/abs/0710.5403 | Spin-glass energy-landscape networks built by exact enumeration (barrier network) (domain). |
| local: tsp/baselines/eax/NOTES.md + LICENSE (Apache 2.0, read) | EAX baseline facts used everywhere: O(n^2) memory (8.15 (n/1000)^2 + 52 MB fit), initPop charged to the CPU clock, u5000 DNF at 5 s, n=11,000 largest valid run, u1000 20 s = 2309333 (two-seed mean 2309333). |

## Probe (the one allowed) — decided a ranking and found two defects before it could

`tsp/routes/r6_b9/probe_d_w_times.py all`, single process, 24.8 s, instances n8 generator
s7/s8 (uniform+clustered) and u1k/c1k. Artifact `tsp/routes/r6_b9/data/probe_d_w.json`.
Defect log (both at the *bottom* of the stack, both would have published a false ordering):

1. run 1: `build_d` set the diagonal to +inf, then rounded `inf*scale` to 0 — every diagonal
   distance became 0; cost of every tour = 0 up to rounding noise.
2. run 2: the k-neighbour descent updated its `POS` (vertex -> position) array only after
   an Or-opt move, not after a 2-opt move, so subsequent 2-opt deltas were computed from
   stale positions; `c(T0)` came out as 2 on a 1000-city instance and "descent" raised cost.
   Fixed by `set_pos(tour)` after every accepted move; after the fix the descent reaches a
   verified local optimum (0 negative candidate gains, best Or-opt delta 0).

Reading of run 3: at n=1000 a single double bridge + <=60-move descent never returned to
T0 (0/20 u1k, 0/20 c1k) and was cost-increasing in 13/20 and 17/20; three bridges gave
P0 = 0/20 and pworse = 1.0. At n=8 on the same generator P0 = 1.00 (the unique local
optimum is the global one). The E5-A7-002 P(same) ordering is a small-n phenomenon.

## 2026-12-04 14:0x — AUD-V-6-001 correction (H6-B9-002)

The audit found the inference drawn from the probe was not identified by it. Accepted in full.

1. The probe changes three factors at once (instance family, start state, n); nothing in it adds a
   constant offset, so "constant-offset artefact" is unsupported.
2. The zero-gain arm is never run at n=1000, so no two-exit comparison exists at scale.
3. The artifact's improving tail (pbetter 0.35 u1k, 0.15 c1k) was dropped from §1 Arg 3; with it, the
   pre-registered "ordering survives if P0 <= 0.35" rule fires by equality (0.35, 0.15 <= 0.35) ->
   degenerate rule, not a decisive one. Two lessons: (a) a rule must be stated on a pair
   (P0, pbetter), not on P0 alone; (b) a threshold that can be met by equality is not a test.
4. The probe is a different experiment from E5-A7-002 (own generator, one NN start per instance);
   its n=8 cells land in E5-A7-002's degenerate class (item 4, P(SAME)=1.000), so it neither
   contradicts nor supports the transfer.

Corrections written in place: H6-B9-002 (Statement/Mechanism/Prediction/Falsification/experiment
rewritten as a re-measurement proposal + "## Correction history" quoting the old sentences, priority
15 -> 13 because the cheapest decisive test now needs the r5_a7 generator and three arms); domain
report §1 Arg 3 (both P0 and pbetter), §5 cross-link, §6 nomination 3, §5 ownership wording;
K6-B9-005 (scale comparison limited, offset experiment does not exist yet), K6-B9-016 (null-design
lesson), REPORT.md (Why it matters, negative-history table, §6), HANDOFF.md (correction log + the
re-measurement design; the old "re-run probe at n=2392" plan is withdrawn), hypotheses INDEX row.

Probe data unchanged: `tsp/routes/r6_b9/data/probe_d_w.json` still VALID; 0/20 returns at n=1000
with 13/20 and 17/20 cost increases and 7/20, 3/20 improvements; 4/4 n=8 cells P0 = 1.00.
