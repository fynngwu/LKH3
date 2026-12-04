# K6-B9-001 — Population annealing with resampling (fixed-trial-budget restart stack)

- **Domain:** statistical physics / sequential Monte Carlo
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (physics; never applied to TSP)
- **Modules:** GLOBAL, RESTART, BUDGET, PERTURB
- **Scores:** gain=4 match=4 scope=4 overhead=2 difficulty=4 maturity=4 novelty=5 cheap=4 → priority=15
- **Sources:**
  - <https://arxiv.org/abs/1508.05647> (Wang, Machta, Katzgraber, *Population annealing: Theory and application in spin glasses*) — §II.A resampling weights and residual sampling, §II.B parallel-tempering comparison, §IV.A error measures (family size, R/ρ_f, R/ρ_s), §V statistical vs systematic error scaling. Read as PDF in this session.
  - <https://arxiv.org/abs/2102.06611> (Weigel, Barash, Shchur, Janke, *Understanding population annealing Monte Carlo simulations*) — error analysis and benchmark against PT (abstract).
  - <https://arxiv.org/abs/2305.19994> (Gessert, Janke, Weigel, *Resampling schemes in population annealing*) — resampling isolated from the rest of the schedule (abstract).
  - local `tsp/baselines/eax/NOTES.md` — the EAX baseline this must escape (Apache-2.0 vendored copy; licence text read).

## 1. Origin problem and history
*[LIT]* Population annealing (PA) is a sequential Monte Carlo method for the equilibrium sampling of systems with rough free-energy landscapes, introduced as a population-based sibling of simulated annealing: a population of replicas is carried down a temperature ladder, resampled by Boltzmann weight at each step and then thermalised. It is positioned against parallel tempering, the state-of-the-art MCMC method for spin glasses, and is reported as comparably efficient with different strengths and weaknesses `[LIT]` 1508.05647 abstract/§I. Its decisive property is *parallel scaling*: the replicas are independent given the population, so the method maps onto machines of the largest size `[LIT]` 2102.06611 abstract. It displaced nothing; it is an organisational change to a sampler, which is precisely why the TSP programme — whose bottleneck is organisation, not local rules (charter §0) — has a reason to look.

## 2. Core mechanism and data structure
*[LIT] for the physics; [HYP] for the TSP object.*
Physics object: R replicas, each a spin configuration; inverse temperatures β_{N_T−1} < … < β_0. At each step:
1. Each replica j is thermalised for N_S sweeps (Metropolis).
2. Weights τ_j(β,β') = R·e^{−(β'−β)E_j} / Q(β,β'),  Q(β,β') = (1/R̃)Σ_j e^{−(β'−β)E_j}, so Σ_j τ_j = R (Eqs. 1–2).
3. Resample: replica j is copied n_j times with E[n_j] = τ_j, n_j ∈ {⌊τ_j⌋, ⌈τ_j⌉} with probability (τ_j − ⌊τ_j⌋) for the ceiling (variance-minimising residual scheme; other schemes are multinomial or Poisson).
TSP adaptation actually proposed here (re-implementable; not in the source):
- A replica state is (incumbent tour `T_j`, LKH trial counter within a segment, internal pseudo-random stream). Memory O(R·n) ints.
- "Cost" at step b is the incumbent length c_j (floats; TSPLIB integer lengths are a separate precondition problem, §6).
- Segment length is S LKH trials per replica per step, so one PA step costs R·S trials regardless of resampling.
- **Pull-back move (TSP-specific, the reason PA is not a rename of "restarts"):** LKH-1 knows when the current trial has produced a *new unique local optimum* (the `Backbone`/`Next` pointer changes to a tour not yet seen in the trial). At that event, every replica whose cost exceeds the event's cost by more than one waygain step receives a copy of the tour and a reset of its trial counter. This is a *diversity-reducing* move at a structure-revealing time; it is the TSP analogue of "resample the population onto the configuration that carries the partition-function mass".
- Diagnostics: family size ρ_f (largest fraction copied from one initial replica) and R/ρ_f, R/ρ_s, R/ρ_t `[LIT]` §IV.A — these are exactly the quantities that decide whether the resampling has collapsed the population.

## 3. Why it wins
*[LIT]* PA's win is *not* per-replica power. Its statistical error scales as R^{−1/2} and its systematic error (bias from resampling correlations and from missing the low-energy tail at finite R) as 1/R `[LIT]` §V; the paper argues that for a single system the systematic error is dwarfed by the statistical error, which is what makes the population the effective sample size. R/ρ_f, R/ρ_s, R/ρ_t give an *upper bound* on the effective number of independent measurements at the end of the schedule `[LIT]` §IV.A. In TSP terms: independent LKH restarts are an iid estimator whose variance cannot be reduced without more trials; a resampled restart stack concentrates trials on the replicas that survive the ladder, which is a variance reduction at a *fixed* trial count. This is the one mechanism the EAX baseline does not have (EAX recombines, it never weights and kills).

## 4. Complexity
*[LIT-UNVERIFIED] where marked; [HYP] otherwise.* Time per PA step: R·S·(trial cost) + O(R log R) for the weights. With cheap gains at the trial level the LKH trial cost dominates; at n≈2.4k a trial is 8–13 ms in this programme's measurements (PRIOR_COVERAGE §B12, carried as `[MEASURED]` in the programme, not re-measured here). Space: O(R·n) for tours (R=8, n=5000: 8·5000 ints = 160 KB), plus LKH's own O(n·k) candidate state per replica, so O(R·n·k) total. The constants that matter: R (the effective sample size the error scaling gives you) and ρ_f (how much of R survives resampling); for TSP the pull-back rate is the third.

## 5. Implementations
- The physics implementations are not usable here (spin lattices). No public PA-for-TSP implementation was searched for and none is cited.
- The TSP-specific pieces must be written: the replica bookkeeping is ~200 lines over the LKH trial loop; the pull-back hook needs the trial's "new unique optimum" flag, which LKH-1 exposes as the change of the trial's backbone path — this has to be verified in `vendor/lkh3-official/SRC/` before any prototype (not done in this block; no LKH runs allowed).
- Reference instrument for the control: EAX baseline (`tsp/baselines/eax/`, Apache-2.0, licence read) is *not* part of the proposal; it is the comparator that defines the fate a population method must escape.

## 6. Preconditions and known limitations
*[LIT] the physics preconditions, [HYP] their TSP failure modes.*
1. An equilibrium Gibbs measure must exist at each β. A deterministic descent has none. → The TSP adaptation is *structural*: "temperature" is a reweighting parameter and the claim is that the family-size R_eff of the final population is larger than for independent restarts, not that any β is equilibrated. Recorded as a deviation, not smoothed.
2. The weight must be a smooth functional of the statistic across a step. Integer TSPLIB lengths make e^{−Δβ c} chunky; resampling then produces exact copies with zero information. → Use float lengths for weighting and the *paired-difference* form (weight ∝ e^{−Δβ(c_j − c_min)} clipped at e^{−Δβ·0}) so that ties do not all get weight 1.
3. The population must not collapse (ρ_f → 1). Physics mitigates with enough sweeps between resamplings; in TSP that is S·(trial cost), so S is the budget knob — and the EAX note that "init is charged to the clock" is the warning that S must be large enough that the segment does real work.
4. On rolled-out constant-offset instances every 2-opt move is a tie (K6-B9-005, probe), so a generator that rounds distances too coarsely makes any population collapse to its first member.

## 7. TSP sub-problem match
RESTART (how a sequence of independent runs is organised), BUDGET (where trials go), PERTURB (the pull-back is a copy from a structured state), GLOBAL (it is the outer loop). It computes: the final population's minimum and its R_eff, at a fixed total trial count, plus the resampling schedule. It does **not** compute a candidate rule or an acceptance rule — both closed lines.

## 8. Transfer: whole algorithm or mechanism only
**Mechanism only.** Anti-annealing (raising β toward the optimum) maps to LKH's cost function trivially; the ladder and the weights do not transfer literally because there is no free energy. What survives: the *population + weights + resampling + R_eff diagnostic*. What does not: the equilibrium guarantee, the free-energy estimator, and the claim of diminishing systematic error as 1/R (unproven for a descent).

## 9. Target instance families
EUC_2D and TUNABLE-instances; n 1k–5k; uniform/clustered/grid at equal trial budget. At 20k the O(R·n) memory is still trivial but LKH's preprocessing dominates a short budget (PRIOR_COVERAGE §B12), so the regime of interest is the small-budget one (C-MF-002 says tour diversity exists at B=5, not at B=30).

## 10. Integration with LKH or our stack
Standalone wrapper: R LKH processes (or one process with `RUNS=R`, one segment at a time), each driven with `MAX_TRIALS=S`, `TIME_LIMIT` inert, `TRACE_LEVEL=2`, `STOP_AT_OPTIMUM=NO`; the wrapper reads each replica's incumbent after S trials, applies weights/resampling, and the pull-back hook requires the trial's new-unique-optimum event — which in the measured instrument is the `.tour`/backbone change and is *not* visible in the TRACE_LEVEL=2 log. Without that hook the prototype is plain iid restarts and is discarded (that would be EAX's fate by construction).

## 11. Expected gain and its source
*[HYP]* Predicted effect: at a fixed 240-trial budget, the best-of-population *variance over 20 seeds* reduced by 5–20 % relative to 10 independent 24-trial restarts, with the mean best-of-population improved by 0.3–1.5 ppm on at least 2 of 3 dev instances. Physical source: fewer *independent* random choices are spent (R_eff of the population exceeds the number of restarts whose trajectory survives), not a better tour per trial.

## 12. Expected cost
Preprocessing: none beyond LKH's own. Per step: R·S trials + O(R) bookkeeping. Memory O(R·n·k). Amortisation: repeated at every step (N_β steps), so the overhead is N_β·O(R log R) — negligible against N_β·R·S trials. At n=5k, R=8, S=6: 48 trials per step at ~10 ms = 0.5 s per step.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | u1k, c1k, g1k (dev only) |
| control | 10 independent 24-trial LKH runs, no resampling, same total trials |
| treatment | R=8, S=3 per step, 10 steps, residual resampling with pull-back |
| budget | 240 trials per seed (≈ 6 s/seed at 25 ms/trial on this host under load) |
| seeds | 20 paired |
| success threshold | Var(best-of-10) reduced ≥ 5 % AND mean best-of-10 not worse by > 0.1 %, on ≥ 2/3 dev instances |
| cost | ≤ 40 CPU-min |
| artifact | `tsp/routes/r6_b9/pa/` |

## 14. Prior TSP attempts
**Population methods on TSP:** EAX (Nagata–Kobayashi; vendored Apache-2.0) is the measured one — O(n²) memory, init charged to the clock, does not beat LKH at equal quality in the measured cells (PRIOR_COVERAGE §B9). MT-EAX (2026, fetched) shows that at a strict budget the *generation-scaled* split saves compute early but "the advantage is fully eroded by generation 200", and population scaling is negative ("population starvation"). No population method with **resampling by importance** (i.e. killing replicas) was found on TSP: searched "population annealing TSP", "sequential Monte Carlo TSP", "resampling TSP heuristics" in this session's arXiv API queries and found none. **Not the same line as EAX:** EAX's operator is crossover (a new tour from two parents); PA's operator is a weight-and-kill (a new population from the same tours). The failure modes are different: EAX fails on memory and startup; PA fails if R_eff ≈ 1.

## 15. Risks and kill criteria
1. **Collapse:** R_eff ≈ 1 after two resamplings because LKH's first segment dominates → stop.
2. **No escape from EAX's fate:** variance reduction < 5 % on all three instances at 240 trials → the mechanism is inert at the budget where it is affordable; stop and record.
3. **Pull-back hooks are not exposed** by the LKH trial loop without a source patch that changes trial semantics → the prototype becomes iid restarts and must be abandoned (a patch that changes trial semantics is a different experiment and needs its own control).
