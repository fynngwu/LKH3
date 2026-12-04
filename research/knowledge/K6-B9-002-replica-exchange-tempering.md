# K6-B9-002 — Replica exchange (parallel tempering) at fixed budget

- **Domain:** statistical physics / Markov chain Monte Carlo
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (physics); unmeasured on TSP
- **Modules:** GLOBAL, RESTART, BUDGET
- **Scores:** gain=2 match=3 scope=3 overhead=4 difficulty=4 maturity=4 novelty=2 cheap=3 → priority=7
- **Sources:**
  - <https://arxiv.org/abs/1508.05647> §II.B — one replica per temperature, exchange of neighbouring temperatures with probability min[1, exp[(β'−β)(E'−E)]], detailed balance, round trips surmount barriers; §V — PA and PT comparably efficient.
  - <https://arxiv.org/abs/2102.06611> — benchmark of PA against PT (abstract).
  - local `research/conjectures/C-MF-002-replica-overlap-concentration.md` — the programme's only ensemble measurement (read; N_eff ≈ 1 at 30 s).

## 1. Origin problem and history
*[LIT]* Parallel tempering runs K chains at K temperatures simultaneously and proposes swaps between neighbouring temperatures so that a chain that is stuck at low temperature can borrow a configuration found at high temperature; the swap acceptance is min(1, e^{(β'−β)(E'−E)}) which satisfies detailed balance with respect to the product measure `[LIT]` §II.B. It is the state-of-the-art reference for rough free-energy landscapes in physics, and PA is measured against it `[LIT]` 1508.05647 abstract.

## 2. Core mechanism and data structure
K replicas, each an LKH run; "temperature" must be replaced by a *policy* parameter, the natural candidate being the acceptance rule / kick scale / `MAX_TRIALS`-per-restart. At synchronisation points (every S trials per replica) propose swaps of the *tours* between neighbours; accept with min(1, e^{−Δβ(c' − c)}) with Δβ a free ladder. Data structure: K tours (O(Kn)), K RNG streams; the internal LKH tour-tree cannot be swapped, so a swap restarts the receiving replica from a foreign tour (cost: one local search). That cost is the whole objection: a swap is not free, unlike the physics setting.

## 3. Why it wins
*[LIT]* The mechanism's stated purpose is round trips across temperature; the gain is equilibration at the cold end. *[HYP]* On TSP the only conceivable transfer is *cross-seed structure borrowing at different kick intensities*, and since a swap costs a descent, the exchange rate must be lower than the physics practice by the ratio (descent cost)/(trial cost).

## 4. Complexity
Per synchronisation: K·S trials + K swaps (each a descent). Memory O(K·n) tours = 8·5000 ints = 160 KB — two orders below EAX's O(n²) (which the EAX note fits at ≈8.15·(n/1000)²+52 MB). The memory argument therefore *does not* save PT; the cost argument does not either.

## 5. Implementations
No TSP parallel-tempering implementation was found in this session's searches; none is cited. A prototype is a wrapper over K LKH runs with tour-file exchange.

## 6. Preconditions and known limitations
1. Detailed balance is guaranteed in physics only for the Metropolis acceptance; LKH's trial is not reversible, so a swap between "temperatures" has no correct acceptance ratio — the ladder must be tuned empirically, which is exactly the closed acceptance-rule surface.
2. Round trips need K ≥ 4–8 and long synchronisation windows; at 10–60 s budgets the number of round trips is small.
3. `C-MF-002` shows that at 30 s all LKH replicas are the same tour, so there is nothing to swap.

## 7. TSP sub-problem match
GLOBAL (outer loop), BUDGET (allocation across replicas), RESTART. It computes: an exchange schedule and the exchange rate; not an edge rule.

## 8. Transfer: whole algorithm or mechanism only
**analogy-only** at present. The mechanism (swap on a cost difference with an exponential acceptance) is an acceptance rule, and acceptance rules inside LKH are the weakest surface the programme has measured. Kept as a record so that a future tempering proposal must cite why it is not this.

## 9. Target instance families
2–5 s budget at n=5k (where C-MF-002 says diversity exists), clustered/mixed.

## 10. Integration with LKH or our stack
Wrapper: K processes, `RUNS=1`, tour exchange through `.tour` files at synchronisation points.

## 11. Expected gain and its source
*[HYP]* ≤ 0.2 % and most likely negative; source would be cross-seed structure at equal budget, but the descent cost of each swap consumes most of the exchange.

## 12. Expected cost
K× the per-replica budget, plus a descent per accepted swap. Not amortised.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | u5k-like dev instance, c5k |
| control | K independent runs, same total budget |
| treatment | K=8, swap every 10 trials, acceptance from the exp-ratio with a tuned ladder |
| budget | 5 s × 8 replicas |
| seeds | 8 |
| success threshold | median best lower by ≥ 0.1 % on both |
| cost | ≤ 40 CPU-min (block 2) |
| artifact | `tsp/routes/r6_b9/pt/` |

## 14. Prior TSP attempts
None found in this session (searched arXiv "replica exchange TSP": no results). `C-MF-002`'s replica-overlap experiment is the nearest in-programme object and it is an *ensemble measurement*, not an exchange mechanism. **Not the same line:** nothing in Rounds 1–5 exchanged state between concurrently running LKH instances.

## 15. Risks and kill criteria
1. Exchange rate ≈ 0 with any ladder → the replicas never interact; close.
2. Every swap costs a full descent → budget spent on reconstruction; close.
3. At 30 s all replicas identical (C-MF-002) → nothing to exchange; close.
