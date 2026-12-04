# K6-B9-006 — Basin hopping / monotonic sequence basins and the record-restart law

- **Domain:** statistical physics / global optimisation on energy landscapes
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (chemistry); on TSP it is the ILS control
- **Modules:** GLOBAL, PERTURB, RESTART, MEMORY
- **Scores:** gain=2 match=5 scope=4 overhead=2 difficulty=2 maturity=5 novelty=1 cheap=5 → priority=13
- **Sources:**
  - <https://arxiv.org/abs/2403.05877> (Baioletti, Santucci, Tomassini, *A Performance Analysis of Basin Hopping Compared to Established Metaheuristics for Global Optimization*) — basin hopping competitive with CMA-ES at *fixed number of function evaluations* and better on cluster-energy problems (abstract). Read in this session.
  - <https://arxiv.org/abs/0710.5403> — landscape networks built from exact minima enumeration (abstract).
  - local `research/empirical-findings/E5-A7-002-matched-move-count-migration.md`, `research/theorems/T5-A7-001-exact-minimax-barriers-between-optima.md`, `research/notes/md-dyn.md` — the measured TSP analogues (read).
  - [MEASURED] `tsp/routes/r6_b9/data/probe_d_w.json` — this route's D(w) probe at n=1000.

## 1. Origin problem and history
*[LIT]* Basin hopping is a simple global optimiser from physical chemistry: take a local minimum, perturb it (a "hop"), re-minimise, accept or reject by a record rule. Its recent statistical evaluation at *fixed evaluation budget* against differential evolution, PSO and CMA-ES found it "almost as good as CMA-ES" on BBOB and better on two hard cluster-energy problems `[LIT]` 2403.05877. Its TSP descendant is the iterated local search loop LKH-1 already runs: kick (double bridge), local search, accept if better.

## 2. Core mechanism and data structure
Record structure: the running best cost and the incumbent; the decision surface is (i) the perturbation, (ii) the acceptance (only a strict improvement is kept), (iii) the restart rule. "Monotonic sequence basins" is the landscape-theoretic reading: the search is a walk on the sublevel sets of the cost, and a monotone sequence of basins is a chain in the merge-tree (K6-B9-004). The only free parameter that this record claims anything new about is the **restart law**: abandon the incumbent when the *basin occupancy* (number of consecutive descents that returned to the same basin, or the observed return probability) implies that the current basin's expected remaining occupancy is exhausted. Re-implementable rule (this record's contribution): keep a running estimate p̂ of the per-kick return probability in the current basin; restart (re-seed with a new construction tour) when the posterior probability that ≥ τ more kicks succeed falls below δ, e.g. τ = 20, δ = 0.5, with a Beta(α, β) posterior; α, β seeded flat. Memory: O(1) beyond the incumbent tour.

## 3. Why it wins
*[LIT]/[HYP]* In its own field the win is "quick and reliable results on an unknown problem" `[LIT]` 2403.05877 — i.e. the method invests nothing in a model. On TSP there is nothing to model that LKH has not already modelled (the LKH trial *is* kick + local search + acceptance), so the transferable content reduces to the restart law and to the *measurement* of p̂ itself. This is why the record is scored novelty=1 and is still a deep dive: it is the control that any PA/CE/DG proposal must beat at equal budget, and the probe [MEASURED] shows p̂ at n=1000 is ≈ 0 for a double bridge, i.e. the record-restart rule degenerates to "never restart until the budget ends".

## 4. Complexity
Per kick: one double bridge O(1) + a local search (probe: a ≤60-move 2-opt/Or-opt descent). The probe's θ budget is what matters: [MEASURED] mean_moves = 53.6 of a 60 cap for u1k, i.e. the descent is *not* converged at 60 moves from a single kick at n=1000 — a cost model any perturb proposal must state.

## 5. Implementations
LKH-1 itself (`vendor/lkh3-official/SRC/`) contains the kick + acceptance loop; the restart law here is a wrapper. The probe's generator + budgeted descent (`tsp/routes/r6_b9/probe_d_w_times.py`) is a 60-move-cap version at n=1000 in numpy, 24.8 s for 40 kicks + 4 n=8 exact cells — good enough for the null, not for a solver.

## 6. Preconditions and known limitations
1. Acceptance by strict improvement is required for the record law to be a chain; zero-gain acceptance breaks monotonicity and is a different object (T5-A7-001 shows Or-opt makes barriers zero, so the chain is legitimate on the 2-opt+Or-opt move set).
2. The return-probability estimate needs ≥ 10 kicks per basin; at n ≤ 9 with degenerate instances every kick returns and p̂ = 1 (E5-A7-002 item 4, and the probe's n=8 cells).
3. The kick must not be the *only* operator; if p̂ ≈ 0 everywhere the rule never fires.

## 7. TSP sub-problem match
GLOBAL (outer loop), PERTURB (kick), RESTART (the law), MEMORY (p̂ per basin). Note that MEMORY here is a *scalar per basin*, not per vertex — the closed "history features per vertex" line is not reopened.

## 8. Transfer: whole algorithm or mechanism only
**Mechanism only** (the record-restart law and p̂). Whole-algorithm transfer is LKH-1's kick loop, already present.

## 9. Target instance families
1k–5k, all families. At n ≤ 9 the operator comparison is degenerate (probe, E5-A7-002 item 4).

## 10. Integration with LKH or our stack
A wrapper over `RUNS=R` with `Time.total`-driven restarts: the restart law must be expressible in terms of features LKH already prints (number of non-improving trials). The p̂ estimate can be read from the TRACE_LEVEL=2 log (improving/non-improving lines) provided the parser is the audited one (E-MF-002: LKH prints no ordinal on non-improving trials; any parser that assumes it does is void).

## 11. Expected gain and its source
*[HYP]* Predicted: at 60 s on u1k/c1k, a record-restart law that fires only when p̂ < 0.02 buys 0–0.3 % by giving the second half of the budget a new construction instead of a plateau-locked kick loop. Direction: ≤ 0.3 %, most likely 0. The source of any gain would be budget reallocation, not better tours.

## 12. Expected cost
O(1) per kick; the restart itself costs the construction (a fresh LKH run's initial phase).

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | u1k, c1k, g1k |
| control | LKH default restart rule at the same budget |
| treatment | record-restart law with τ=20, δ=0.5 |
| budget | 10 s and 60 s each |
| seeds | 8 |
| success threshold | median cost strictly lower by ≥ 0.1 % on ≥ 2/3 instances at 60 s, and no loss at 10 s |
| cost | ≤ 30 CPU-min (LKH runs; block 2 only) |
| artifact | `tsp/routes/r6_b9/ils_restart/` |

## 14. Prior TSP attempts
The ILS loop is LKH's own; matched-move-count exits were measured by E5-A7-002; `research/notes/r1-anytime-scheduling.md` (cited in the hypotheses INDEX as a restart negative) records that cheaper trials did not buy quality. **Not the same line:** those measured the *exit operator*; this measures the *restart trigger* under a return-probability law. The HS-near restart negative in the programme (H6-B8-003 note) is about EMA triggers; this law is a Bayesian occupancy trigger and must be compared to that, not re-proposed as better without data.

## 15. Risks and kill criteria
1. The law never fires because p̂ ≈ 0 (probe at n=1000 suggests exactly this) → the record closes with "restart law inert at n ≥ 1000".
2. LKH's own restart already fires when it should (the default is time-based) → no room.
3. Parsing error in the improvement count (the E-MF-002 defect) invalidates p̂ → must use the audited decoder.
