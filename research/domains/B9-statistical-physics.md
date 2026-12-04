# B9 — Statistical physics, probability and complex systems

- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Technique profiles:** K6-B9-001 … K6-B9-016 (16: 6 deep-dive, 9 profiled, 1 screened-out)
- **Hypotheses:** H6-B9-001, H6-B9-002, H6-B9-003
- **Probes run:** one. `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b9/probe_d_w_times.py all` — 24.8 s single process, 4 cells on ≤3 dev instances (u1k, c1k, plus n=8 generators), artifact [probe_d_w.json](<../../tsp/routes/r6_b9/data/probe_d_w.json>). It decided a *ranking* (§1 Arg 3, H6-B9-002) and is the only [MEASURED] source in this report.

## 0. Scope and boundary

*Scope statement; no evidence tag applies.* Covers: population annealing and sequential Monte Carlo genuinely used as a solver architecture; replica exchange / tempering; cross-entropy and estimation-of-distribution methods over **edge** distributions; disconnectivity graphs and energy-landscape analysis; basin hopping and iterated-local-search restart laws; simulated and threshold annealing; record-theory null models and extreme-value / hazard statistics; spectrum analysis of search trajectories; landscape smoothing and coarse-graining (multi-objectivisation); reservoir sampling; random-graph and configuration-model generators.

Left to other routes: record-order hazard **statistics and entropy conventions** → M-F (closed; cited, never redone); basin connectivity and exact barrier computation → M-D (closed; cited); ML-learned distributions and instance embeddings → B10; multiscale numerical coarsening besides the TSP-specific landscape-smoothing variant → B4; SAT local search and clause weighting → B8; ant-colony as a *construction* operator → screened out here (§7) because it is an `INIT` mechanism with no mechanism-level answer to the candidate-ranking closure. Out of reach this block: any LKH timing run (charter §6), so every performance claim is `[HYP]` with a pre-registered experiment.

## 1. Why this field matters for the TSP

*Evidence in this section: [MEASURED] for the probe rows; [LIT] for the two fetched PA/EAX sources; [HYP] for every transfer claim.*

**Argument 1 — the field's central object is exactly the object LKH approximates.** Statistical physics computes expectations under a Boltzmann measure on a huge state space by *sampling*; LKH computes a single near-optimal point by *descent*. The programme has spent five rounds improving the descent and found that the remaining bottleneck is the *organisation* of computation, not a local rule (charter §0). Sampling theory contributes exactly organisational devices — how to allocate a fixed trial budget across a population, when to resample, which quantity is being estimated and with what variance — and one of them (resampling) is provably missing from LKH: LKH restarts are independent and identically distributed. `[LIT]` PA's statistical error scales as R^{-1/2} in the population and its systematic bias as 1/R (Wang–Machta–Katzgraber §IV.A, §V), and its efficiency is calibrated *against* parallel tempering, the state-of-the-art reference. `[HYP]` If a resampled population of LKH length-segments reduces the variance of the best-of-population under a fixed trial budget by ≥5 % in half the seeds, that is a mechanism LKH lacks; otherwise the EAX fate (a population method that cannot win) is inherited and the line dies. EAX already tested "population" without "resampling": it recomposes offspring (crossover), never kills replicas by importance.

**Argument 2 — the programme's statistical-physics history is negative, and the negatives are informative.** `C-MF-003` (age is not a state variable) was refuted as a *test*, and the record-order hazard law is not established (`T-MF-001`, `mf-inf`); `C-MF-002` (replica overlap) is a sample description, not a support-size statement. `E5-A5-001` shows coarse structure empty at 2-opt optima. What survives from this history is *methods discipline*: any new predictor must be tested against a tie- and stop-aware null (`T-MF-001`), and any statistic that is constant on the object it claims to describe (B2's probe finding for cycle-space statistics) cannot rank. `[HYP]` Consequently, the strongest physics contribution this round is not a new state variable but a **null model** and a **measurement of the actual transition kernel** — both of which the negatives never produced. That is H6-B9-003 and the probe below.

**Argument 3 — the transition law D(w), not the landscape picture, is what the negative results were missing.** E5-A7-002 measured P(same) for five exit operators on n ≤ 9 pairs. Every perturb-and-descend proposal since (kicks, zero-gain exits, backbone exits) is implicitly a claim about D(w), the cost increment of entering a basin's lower set from the current tour. `[MEASURED]` On this route's n=1000 cells a single double bridge followed by a ≤60-move 2-opt/Or-opt descent returned to the starting local optimum 0/20 (u1k) and 0/20 (c1k), was cost-increasing in 13/20 and 17/20 seeds, and **improved in the remaining 7/20 and 3/20** (p_better 0.35 and 0.15); with three bridges it was 0/20 returns and 20/20 cost increases. On the same generator at n=8 the return probability is 1.00 on 4/4 cells, which is exactly E5-A7-002 item 4's degenerate class ("29/36 groups degenerate", P(same) = 1.000), not its non-degenerate one. **This is not a test of E5-A7-002 and does not identify constant offsets as the cause** (if offsets matter at all, the test is the granularity sweep H6-B9-002 §13 now specifies, not this probe):** the probe changes instance family, start state and n together, applies no offset, and never runs the zero-gain arm at n=1000, so the two exits have never been compared at scale. `[HYP]` What it does show is that the measured exit kernel is not scale-free on one fixed descent cap (the cap binds: mean 53.6 of 60 moves on a single u1k kick), so the E5-A7-002 ordering (kick 0.124 < zero-gain 0.553) does not extrapolate and must be re-measured at n ≥ 2000 with its own generator, a zero-gain arm and a tie-break control (H6-B9-002, after AUD-V-6-001).

**Argument 4 — tempering's real object is the *distribution* over tours, which is why it must be aimed at the sampler, not the solver.** Replica exchange in statistical physics is accepted on a swap with probability min(1, exp[(beta'-beta)(E'-E)]) and works only after a round trip; its purpose is equilibration, not an improving point. `[LIT]` In LKH the analogue of "temperature" is the trial-level gain threshold and the restart rule, and the programme already knows that acceptance-rule changes inside one search are the weakest place to look (rounds 1–5). `[HYP]` The transferable object is the **ensemble** over seeds/temperatures: a sampler whose between-seed distance is controlled, used as an input to a diversity-aware merge or a restart-budget allocation. That is a `RESTART`/`BUDGET` mechanism, not a `GLOBAL` one, and it cannot win by producing a single better tour.

## 2. Technique inventory

*Inventory; scores live in each record.*

| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B9-001 | Population annealing with resampling | weight replicas by length at each cost step, resample, ensemble-anneal a restart stack at fixed trial budget | production | GLOBAL, RESTART, BUDGET, PERTURB | +15 | deep-dive |
| K6-B9-002 | Parallel tempering / replica exchange | K concurrent searches at different acceptance temperatures, exchange neighbouring replicas | production | GLOBAL, RESTART, BUDGET | +7 | profiled |
| K6-B9-003 | Cross-entropy over edge distributions as a tour *sampler* | elite-MLE over n×n edge marginals, sample forests/tours, contract to a weighted tour distribution | production | INIT, CAND, MEMORY | +10 | deep-dive |
| K6-B9-004 | Disconnectivity graphs as a basin hierarchy | merge basins at increasing cost thresholds, read which perturb moves cross which branches | research-frontier | PERTURB, MEMORY, CLASSIFY | +9 | deep-dive |
| K6-B9-005 | Record theory: null models, tie- and stop-awareness | record null C(t-a,k)/C(t,k) on exchangeable per-trial statistics as the only admissible significance test | research-frontier | MEMORY, BUDGET | +12 | deep-dive |
| K6-B9-006 | Basin hopping / monotonic sequence basins | perturb-and-descent accepting only strict improvements of the running record; restart law from the basin occupancy | production | GLOBAL, PERTURB, RESTART | +13 | deep-dive |
| K6-B9-007 | Simulated annealing / threshold accepting | accept worsening moves under a schedule; threshold instead of exponential rule | production | GLOBAL, RESTART | +9 | profiled |
| K6-B9-008 | Landscape smoothing (HC) / multi-objectivisation | optimise a convex toy tour + local search objectives jointly, anneal the weight to 0 | research-frontier | INIT, COARSE, BUDGET | +8 | deep-dive |
| K6-B9-009 | Sequential Monte Carlo / particle filters for anytime estimation | resample a particle cloud on cost, estimate a quantum/expected best-of-budget via weights | research-frontier | BUDGET, RESTART | +7 | profiled |
| K6-B9-010 | EPS / constant-heat-capacity tempering and selective tempering | a single heat capacity c instead of a schedule; selection of a subpopulation to temper | research-frontier | GLOBAL, BUDGET | +5 | screened-out |
| K6-B9-011 | Extremal optimisation and extremal mixtures | deterministic worst-component mutation until stagnation, then full reset | production | PERTURB, RESTART, MEMORY | +8 | profiled |
| K6-B9-012 | Spectral analysis of search trajectories | fit the cost-vs-eval curve's envelope to PPAR elbows / spectral components to predict stagnation | research-frontier | BUDGET, RESTART, SELECT | +6 | profiled |
| K6-B9-013 | Metropolis-hat / sequential K-pop version selection | compare K local-search trajectories by Metropolis at paired checkpoints | research-frontier | BUDGET, SELECT | +6 | screened-out |
| K6-B9-014 | Marginal–joint entropy reconciliation (sampler) | report H_marg/H_joint/N_eff with the L-MF-001 conventions for any ensemble the solver keeps | research-frontier | MEMORY, CLASSIFY | +9 | profiled |
| K6-B9-015 | Weighted reservoir sampling on edges | single-pass O(n·k) edge sample with exact inclusion probabilities | production | CAND, MEMORY | +11 | profiled |
| K6-B9-016 | Configuration-model generators | geometry-free random instances with prescribed edge structure, for null calibration | production | CLASSIFY | +8 | profiled |

Priority = gain+match+maturity+cheap+novelty−overhead−difficulty; the arithmetic is in each record header.

## 3. Deep dives

*Evidence: [LIT] where a fetched source is cited; [MEASURED] for the probe table; [HYP] for transfers.*

### 3.1 Population annealing at a fixed trial budget (Q1) — K6-B9-001, H6-B9-001

Mechanism, as redesigned for TSP (not Ising): a replica is an LKH length-segment state (incumbent tour + internal pseudo-random sequence). At inverse-temperature step β, each replica j has length c_j and weight τ_j = T e^{-(β'-β)c_j}/Q with Q the population mean of e^{-(β'-β)c_j} `[LIT]` (§II.A sets τ exactly this way for energy E_j). Resample with residual sampling (floor + one proportional round) so each replica's copy count has mean τ_j and minimal variance `[LIT]` (same paragraph). Between steps run a fixed number of LKH trials. The TSP-specific move that makes PA meaningful: **at a reparenting event (the LKH `Backbone`/`Next` pointer at a new unique optimum) burst-copy the other replicas' state**, i.e. additive diversity at a structure-revealing time, not at a fixed temperature. Why it could win: PA's advantage is not per-replica power but *variance control* — the population estimate has statistical error R^{-1/2} while bias is 1/R `[LIT]`, and PA is benchmarked as *comparable* to parallel tempering rather than to a single chain. Why it may not: (a) the LKH `COD` search is not an ergodic MCMC chain, so "equilibrium at β" is not defined, and the weight e^{-Δβc} may be dominated by a single family (`[LIT]` family size / R_eff measures: ρ_f, ρ_s, ρ_t); (b) a restart is a legitimate "resample" and EAX already restarts `[MEASURED]` EAX notes gotcha 4. Precondition that fails on Euclidean TSP: the annealing schedule needs a Boltzmann gap that is smooth in the statistic; tour length is integer-valued in TSPLIB, so the gap is chunky and resampling produces exact copies by construction. That is why the hypothesis is gated on the *pull-back* move (§3.1.1) and not on plain PA. Memory: O(R·n) tours, R ≤ 16, ≤ 3 MB.

### 3.2 Cross-entropy over edge distributions as a tour sampler (Q3) — K6-B9-003

The closed line (E4-RK-001 / E4-AUX-001, B10) learnt a *ranking* over edges fed into LKH's candidate set. The CE object is different: a distribution Q over tours, parameterised by edge marginals p_{ij}, updated by elite-MLE `[LIT]` (§3.2 of CEoptim paper: for the categorical case p_ij is the elite frequency). The decisive difficulty is the one the paper itself names: independent-component sampling never yields a tour; "once a success probability reaches 0 or 1, it can no longer change" `[LIT]`, and the paper's smoothing v_t = α ṽ_t + (1-α) v_{t-1} exists to prevent that. Implementation that is TSP-native: sample a spanning tree under Q (Gumbel/Wilson with weights log p), close the tree by a walk, or contract marginal probabilities into the **Ellacott/MST-like lower-bound gadget** — instead, run "tour sampled from weighted candidate lists by rejection" with p repaired to the α-proportional list. The sampler claim: the output is not a tour but (i) a *feature* — the marginal's weighted between-cluster mass — and (ii) an **input distribution for the restart/tempering stack**, where the offer is that diverse seeds replace random seeds. Why it can win against EAX: it does not search; it *biases the seed distribution* of the restarts, and its cost is O(n²) only for the marginal contraction if done by candidate lists it is O(kn) per update. Precondition failing on TSPLIB: elite sets of size ~10d, d = n², are impossible; d must be the candidate-edge set, k n. That deviation from the paper is the whole adaptation and is what §13 tests.

### 3.3 Disconnectivity graphs as a basin hierarchy (Q4) — K6-B9-004

DG: leaves are local minima, branches join at the lowest barrier at which two basins merge `[LIT]` 2403.01320 Fig. 1 and surrounding text; for sampled landscapes the paper records max(E_a,E_b) on each performed transition and reclassifies a "minimum" as a saddle when a zero barrier is found. On TSP the exact barrier matrix exists only for n ≤ 10 (M-D, T5-A7-001) and the paper's own sampling route is the only scalable one. Re-implementation for the solver: maintain a union-find over the *tour set visited by the search* keyed by cost; each perturb move records the merge threshold the kicked tour's descent crossed; the hypothesis is that the DG's top branches (between the largest basins) define a **restricted kick region** — perturb only edges that lie on a minimax path between the two largest branches. Why it may fail: `[MEASURED]` in this route's probe (and T5-A7-001 item 2) barriers between equal-cost minima collapse to 0 once Or-opt is admitted, so the hierarchy may have no nontrivial branches at all in the meaningful plateau layer; `[LIT]` 2403.01320's own conclusion is that QUBO landscape properties *cause* the subpar performance of quadratic machines, i.e. DG is diagnostic, not corrective. Null model: permuted DG (same leaf costs, random adjacency between branches). Memory: O(#leaves) plus O(1) per transition; the leaves are tours, so cap the venue at the last 10⁴ distinct incumbents.

### 3.4 The null model for any new predictor (Q5) — K6-B9-005, H6-B9-003

`T-MF-001` supplies the exact tie-and-stopping-aware test and the programme requires this route not to rebuild it. What this route adds is the **template** for every other B9 record and the arithmetic that makes the probe below interpretable. Two objects: (i) *record statistics* — for a new per-trial score x_t with known exact tie class, the null is the conditional bag replay `[LIT]` T-MF-001 (first-minimum null P(L>a)=C(t-a,k)/C(t,k)); (ii) *transition-kernel statistics* — for an exit operator, the null is the operator's own D(w) under **constant-offset perturbed instances** (all distances + c), which makes every non-identity 2-opt move a tie; measured on this route's generator this reproduces P(same) = 1.00 at n=8 yet 0/20 at n=1000, which is the demonstration that a small-n "operator quality" result cannot be transferred without the null. `[MEASURED]`. This is why every H6 in this route names a null.

### 3.5 Replica exchange at fixed budget and its memory cost (Q2) — K6-B9-002

K LKH instances, one per temperature level; temperature in LKH is not a number but a policy (α, acceptance rule, `RUNS`-per-trial). Exchange probability between neighbours at synchronisation points is min(1, exp[(β'-β)(c'-c)]) `[LIT]` (§II.B of 1508.05647). What "structure borrowing" could mean here: exchange the *tour*, not the LKH state, so the memory is K·n ints = O(Kn) (K=8, n=5000: 160 KB) — cheap, and in contrast to EAX's O(n²). Why it is ranked below PA: exchange needs a *shared state space* over which two temperatures are comparable; in LKH the tour is comparable but the internal tour tree is not, and the acceptance ratio is dominated by cost differences of order 1 in integer units. This is the same null-arithmetic problem as §3.4. Rank +7: profiled, not nominated.

### 3.6 Basin hopping / monotonic sequence basins restart law — K6-B9-006

**The PA adaptation, stated as an algorithm (re-implementable).** State: R replicas, each a pair (tour, LKH trial index within segment). Repeat for each of N_β cost steps: (1) for each replica run S trials of LKH-1 with kicks disabled; (2) compute τ_j from the lengths (Eq. 1 arithmetic of §3.1) and resample by residual sampling; (3) **pull-back move**: if any replica ended a segment at a new unique local optimum (the LKH `Backbone`/`Next` pointer changed in that segment), copy its tour into every replica whose length exceeds its own by more than one candidate-gain step, and reset those replicas' trial counters. Output the population minimum and the family-size R_eff (R/ρ_f) as diagnostics. Control: same R, same N_β·S trials, no resampling, no pull-back. The reason the pull-back is not a free lunch: it is a diversity *reduction* at a structure-revealing time, and its value is exactly what the equal-cost-plateau measurement (probe §1 Arg 3) decides — if the plateau is wide at n ≥ 2000, copying at a new optimum is copying into the same plateau, and the effect is zero.

Basin hopping keeps a single incumbent and a record; its restart rule (when to abandon the current record) is the analogue of "monotonic sequence basins" in energy-landscape terms and its only free decision is the metadynamics of the record. `[LIT]` 2403.05877 shows basin hopping is competitive with CMA-ES at fixed evaluation budget on BBOB — in its own field. On TSP, basin hopping is *already* iterated local search with acceptance `better` — i.e. LKH's kick loop with a stricter acceptance. So the transferable mechanism reduces to the restart law, which is `E5-A7-002`'s cost-preserving cell, and to the double-bridge kick, which is measured. Marked deep-dive because the re-implementation is the control for §3.2–3.4 experiments.

## 4. Prior TSP work

*[LIT] where fetched; [MEASURED] for the local baseline.*

- **Population methods on TSP.** EAX (Nagata–Kobayashi lineage, vendored `GA-EAX-restart`, Apache-2.0) is the measured population method: O(n²) memory (fitted `8.15(n/1000)² + 52` MB from `tsp/baselines/eax/NOTES.md`), initialisation charged to the CPU clock (u5000 init ≈10.5–14 s; DNF at 5 s), and it reaches the known optimum on pr1002/pr2392 in 60 s but does not beat LKH at equal quality in the measured cells `[MEASURED]`, as recorded in PRIOR_COVERAGE §B9. This route's judgement: a population proposal is only new if its *fixed-budget variance* is the mechanism (§3.1).
- **MT-EAX (2026)** `[LIT]`: at a strict compute budget, splitting one EAX population across instances (generation scaling) saves compute early, but "the advantage is fully eroded by generation 200", and population scaling is *negative* ("population starvation"). This is direct evidence that a population is not a lever for final quality at matched population count, and it is the strongest external argument against routing around EAX.
- **Ensembles** `[LIT]` 2308.07347: an ensemble of LKH/EAX variants beats each single solver over 2,000–85,900 cities. This is the *portfolio* claim, not the *resampling* claim, and belongs to B10's selector.
- **Ant colony** `[LIT]` 2003.11902 (MMAS + 2-opt) and 2203.02228 (FACO, 1 % on 100k–200k TSP-Art in <1 h of 8-core CPU). Prior TSP work, strong in its own regime; screened out here (§7).
- **Why this route owns the E5-A7-002 re-measurement (not its re-reading) and not M-F or M-D.** M-F owns record-order statistics (D-MF-001, `hazard_causal.py`) and M-D owns the exact barrier/transition machinery (`descent.py`, `barrier.py`); neither owns the *cost-increment law of an exit operator at solver scale*, which is a probability statement about a transition kernel and is this route's object. The re-read uses neither's instrument: it is a standalone generator (below) precisely so that a disagreement between it and `tsp/mathtools/local.py` is informative rather than shared.
- **Inside this programme** `[MEASURED]`: E5-A7-002 (matched-move-count exits), T5-A7-001 (exact barriers), E5-A5-001 (coarse structure empty at 2-opt optima), E-MF-003/E-MF-008 (hazard held-out scores), E-MD-001/002/003 (exact landscapes).

**The four negatives, fitted rather than routed around.** (i) `E5-A5-001` (coarse structure empty at 2-opt optima) is the *positive* prediction of §3.4: coarse structure is empty because the plateau dissolves coarse moves — so any DG or CE feature computed at a *coarse* level has zero variance at a 2-opt optimum and cannot be a predictor; the features must be computed on plateau *labels* (which basin, which branch) not on coarse *costs*. (ii) `T5-A7-001` and `X-MD-002` fix the correct comparison unit for §3.3: equal-cost pairs, not equal-distance pairs. (iii) `C-MF-002`'s N_eff ≈ 1 at 30 s budgets means a tempering ensemble at 30 s is one tour plus copies — so §3.5's exchange must be run at 2–5 s, where C-MF-002 says diversity exists (u5k K=16 at B=5). (iv) The EAX fate is escaped only by a mechanism with a variance argument (§3.1) or a memory argument (§3.5); any proposal whose argument is "more search" is EAX.

## 5. Cross-links to Rounds 1–5

*Mapping only.*
- `C-MF-002` (replica overlap) is the only measured ensemble statement; its Round-3 disposition (not a support-size statement) is accepted, and K6-B9-014 fixes the reporting convention.
- `C-MF-003` and `T-MF-001` fix what a null must look like; K6-B9-005 is the template and *does not* redo them.
- `E5-A7-002` is **not** re-read by the probe (§1 Arg 3, corrected under AUD-V-6-001): the probe's n=8 cells fall in E5-A7-002's own degenerate class and its n=1000 cells compare one exit against the start, not two exits against each other, so it neither supports nor contradicts E5-A7-002. What it adds is that the kernel is not scale-free on a fixed descent cap, and that any n ≥ 2000 transfer needs a like-for-like re-measurement (H6-B9-002).
- `E5-A5-001` is consistent with §3.3: coarse (between-cluster) moves are empty at 2-opt optima, so DG branch structure lives in the plateau, not in the cluster ordering.
- `X-MD-002` (equal-kick-cost, different destination) is the microscopic object D(w) must be measured on.

**What this route cannot close, and says so.** (a) A DG at n ≥ 1000 has never been built; the only scalable construction is sampling-based `[LIT]` 2403.01320 and its validity on a plateau-dominated landscape is untested. (b) Population annealing's precondition (a Boltzmann equilibrium at each β) is undefined for a deterministic descent; the algorithm in §3.6 is a *structural* adaptation whose correspondence to PA is unproven — that is recorded as such in K6-B9-001 §8 rather than smoothed over. (c) The probe reached n=1000, not the n ≥ 2000 pre-registered branch, so the transfer claim in §1 Arg 3 is "suggestive", and H6-B9-002 exists to make it decisive.

## 6. Top-3 nominations

1. **H6-B9-003 — null model for new predictors (K6-B9-005).** Cheapest decisive experiment: re-score one new statistic (the DG branch-crossing label) on existing trial logs against the T-MF-001 replay null. Expected value: it is a *gate* every other hypothesis passes through; without it the next rounds repeat M-F's history. Cost: ≤5 CPU-min, no LKH runs.
2. **H6-B9-001 — population annealing with resampling at fixed trial budget (K6-B9-001).** Decisive experiment: R=8, T=24 trials per replica vs 8×24 independent, u1k/c1k/g1k, 20 seeds, paired; success = best-of-population variance reduced ≥5 % at equal mean. Expected gain 0.3–1.5 ppm. It is the only proposal here that names a mechanism LKH lacks *and* whose EAX rebuttal is explicit.
3. **H6-B9-002 — measured D(w) as the control for perturb-and-descend (K6-B9-004).** After AUD-V-6-001 the probe does **not** falsify anything: it shows the kernel is not scale-free on a fixed descent cap. The successor experiment re-measures at n ≥ 2000 with the r5_a7 generator, the zero-gain arm and a tie-break control; it is cheap and it decides whether the E5-A7-002 values (0.124 / 0.553) can be used as controls by H6-B6-002, H6-B6-003 and H6-B7-003.

## 7. Rejected candidates

- **Metropolis-hat / sequential K-pop (K6-B9-013):** screened out. It needs K *independent* trajectories to be compared fairly; at fixed budget that is exactly the budget split the probe shows is dominated by one good seed, and the paper's own setting is ranking configurations, which the programme has closed as a line (`E4-RK-001`).
- **Ant colony as a constructor:** screened out. Pheromone is a static α replacement in mechanism (BRIEF Q6); no measured mechanism distinguishes it from LKH's α, its best reported TSP results are at 100k–200k nodes where LKH's own candidate machinery is far stronger, and it cannot be tested within the ≤2-minute probe.
- **Threshold accepting as a standalone search:** profiled only. It is an acceptance rule (rounds 1–5's weakest surface); the one transferable idea — a deterministic threshold instead of exp(−Δ/T) — is already `REQ`/`α` in LKH.
- **Extremal optimisation / extremal mixtures as a kick generator:** profiled only; it is a perturbation rule, and E5-A7-002 measures perturb rules at matched cost.
- **EPS / selective tempering (K6-B9-010):** screened out as unverifiable in *this* field — no fetched source states the algorithm, its licence or its measured effect, so it would enter the record as [LIT-UNVERIFIED] with no number, and the mechanism (a fixed heat capacity instead of a schedule) is a schedule parameter of LKH's acceptance rule, the surface rounds 1–5 found weakest.
- **Spectral/PPAR stagnation prediction:** profiled only; a restart predictor that must be evaluated *before* the run reaches the point it predicts, i.e. a lead-time problem B10 owns.

**Rejected at the level of the whole field, not a technique.** A physics proposal that asks LKH for a *state variable* (age, temperature, overlap, basin id) is the `C-MF-003` failure mode and is not admitted unless the variable has a transition-kernel law at solver scale (H6-B9-002). A physics proposal that asks for a *budget organiser* (resampling, restart allocation, ensemble control) is admitted, because that is the only surface the EAX baseline and MT-EAX leave open. The dividing line is therefore "state" vs "allocation", and it is stated once here so that successors can apply it without re-litigating.

## 8. Sources fetched

Every URL below was fetched in this session (curl + pdftotext); "supported" names the claim it is cited for. Sources per record are repeated in each K6 record's header.

| URL | supported |
|---|---|
| <https://arxiv.org/abs/1508.05647> and PDF | PA weights/resampling/error scaling, PT swap probability, efficiency statement (§2, §3.5) |
| <https://arxiv.org/abs/2102.06611> | PA error analysis and PT benchmark |
| <https://arxiv.org/abs/2305.19994> | resampling schemes, isolated |
| <https://arxiv.org/abs/1503.01842> and PDF | CE algorithm, elite MLE, smoothing, degeneracy warning |
| <https://cran.r-project.org/web/packages/CEoptim/index.html>, <https://cran.r-project.org/web/packages/CEoptim/DESCRIPTION> | CEoptim 1.3, License: GPL (>= 2.0) |
| <https://arxiv.org/abs/2403.01320> and PDF | DG definition and sampling procedure |
| <https://arxiv.org/abs/2608.12772> and PDF | MT-EAX: erosion by generation 200, population starvation, n=1000 generated instances |
| <https://arxiv.org/abs/2308.07347> | ensemble of LKH/EAX beats singles |
| <https://arxiv.org/abs/2003.11902> | GPU MMAS domain capability |
| <https://arxiv.org/abs/2203.02228> | FACO large-TSP capability |
| <https://arxiv.org/abs/2403.05877> | basin hopping competitive at fixed budget |
| <https://arxiv.org/abs/2401.03237> | landscape smoothing ILS |
| <https://arxiv.org/abs/0710.5403> | exact barrier networks in spin glasses |
| local `tsp/baselines/eax/NOTES.md`, `LICENSE` | EAX memory, init cost, Apache-2.0 licence |

Unfetched/standard references are in §9.

## 9. Unverified background

- [LIT-UNVERIFIED] Kirkpatrick, Gelatt, Vecchi, simulated annealing (1983), *Science* — the origin of annealing acceptance rules; not fetched.
- [LIT-UNVERIFIED] Černý, thermodynamical approach to the TSP (1985) — SA applied to TSP; not fetched.
- [LIT-UNVERIFIED] Dueck & Scheuer, threshold accepting (1990), *J. Comput. Phys.* — not fetched.
- [LIT-UNVERIFIED] Hukushima & Nemoto, exchange Monte Carlo (1996) — the PT origin; not fetched.
- [LIT-UNVERIFIED] Rubinstein & Kroese, *The Cross-Entropy Method* (2004) — the book, not fetched; only the CEoptim paper was.
- [LIT-UNVERIFIED] Wales, *Energy Landscapes* (2003) — disconnectivity graph origin; not fetched.
- [LIT-UNVERIFIED] Boese & Kahng, basin hopping for TSP (1994) — not fetched.
- [LIT-UNVERIFIED] Resende & Werneck, "A hybrid multi-start heuristic for the TSP" (1997) — the GRASP-with-restarts origin; not fetched.
- [LIT-UNVERIFIED] Dorigo, Maniezzo, Colorni, ant system (1991/1996) — not fetched.
- [LIT-UNVERIFIED] Boettcher & Percus, extremal optimisation (2000) — not fetched.
- [LIT-UNVERIFIED] Arnold & Beyer, "On the effects of outliers on evolutionary optimization" (2002) — landscape smoothing origin; not fetched.
- [LIT-UNVERIFIED] Helsgaun, "An effective implementation of the Lin–Kernighan TSP heuristic" (2000) — LKH's own α/acceptance semantics; not fetched this session (the local `vendor/lkh3-official` source is the operative reference).
