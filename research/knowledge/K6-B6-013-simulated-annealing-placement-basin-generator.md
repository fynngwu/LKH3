# K6-B6-013 — Simulated-annealing placement with an adaptive cooling schedule (TimberWolf era)

- **Domain:** EDA / VLSI placement
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook / legacy production (dominated by analytic placement at scale, see [placement wiki])
- **Modules:** GLOBAL, PERTURB, LOCAL
- **Scores:** gain=1 match=2 scope=3 overhead=3 difficulty=2 maturity=5 novelty=1 cheap=3 → **priority=4**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(1+2+5+3+1) − (3+2)` = 12 − 5 = **7**
- **Sources:**
  - https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) — fetched. "For IC designs with thousands or tens of thousands of components, simulated annealing methodologies such as TimberWolf exhibits the best results"; "Combinatorial methods … are typically stochastic and can produce very different results for the same input when launched multiple times"; analytic methods displaced them at millions of cells.
  - https://en.wikipedia.org/wiki/Simulated_annealing — fetched. Metropolis acceptance `exp(−(e'−e)/T)`; schedule must end at T = 0; adaptive variants tie cooling to search progress; "blocks of adjacent elements" note: "A and B lie in different deep basins if the generator performs only random pair-swaps; but they will be in the same basin if the generator performs random segment-flips" (segment flips = Or-opt style).
- **Not fetched:** Sechen & Sangiovanni-Vincentelli (TimberWolf 1986), Kirkpatrick et al. 1983 — `[LIT-UNVERIFIED]`. No numbers quoted.

## 1. Origin problem and history

[DOMAIN] Standard-cell placement was solved by SA over row-constrained module swaps/moves with a penalty cost (wire length + overlap + row length, lec4 of the NU slides fetched: "Cost function: C = C1 + C2 + C3" with C2 a module-overlap penalty and C3 a row-length penalty, and an annealing schedule with `T_i = r^i T_0` and a per-temperature move count). Once designs reached millions of cells, SA's per-solution cost could not compete with analytic placement ([placement wiki], fetched).

## 2. Core mechanism and data structure

- State: module positions (continuous or row-slot). Moves: swap two modules, move a module to a new slot, sometimes segment flips.
- Cost: wire length surrogate + weighted penalties; weights raised as T falls.
- Acceptance: Metropolis; `T_{i+1} = r·T_i` per the fetched lec4 schedule (r a fixed ratio); stop when the accept rate is below a percentage or T is small.
- Crucial detail from the fetched [SA wiki]: the *generator* determines basin structure — pair swaps cannot cross a basin that segment flips cross.

## 3. Why it wins

[DOMAIN] Stochastic acceptance escapes local minima without a memory mechanism, and adaptive schedules let long runs spend their time where acceptance is still productive. But the same page notes determinism/stability is lost and results vary run-to-run ([placement wiki], fetched).

## 4. Complexity

O(moves × cost delta); the delta is what makes it cheap (incremental HPWL). No global recomputation.

## 5. Implementations

- Legacy TimberWolf; VPR has a classic SA placer in older versions (the VTR docs describe the *analytical* default and the sequential pack→place→route flow, [VPR basic flow] fetched).
- LKH itself is an ILS-like SA-free scheme; **no vendorable SA code needed**.

## 6. Preconditions and known limitations

Requires a *state space amenable to random moves*, i.e. overlapping is allowed and penalised (placement); tours are 2-regular so every random move needs a feasibility check. The TSP analogue is exactly SA-over-kicks, whose schedule is already ILS's acceptance (LKH accepts only improving tours).

## 7. TSP sub-problem match

**GLOBAL/PERTURB** — SA as the acceptance rule for kicks. This is a *known* variant (accept worsening kicks at a temperature). The programme's Round-5 result `E5-A7-002` speaks to it: at matched move count, a structural exit that keeps cost inside the level set is worse than a cost-raising kick (P(return) 0.553 vs 0.124) — a temperature schedule is the systematic way to let cost-raising kicks accumulate. **Not closed by E5-A7-002**, which compared exit *operators* at fixed γ, not acceptances.

## 8. Transfer: whole algorithm or mechanism only

**mechanism** (the acceptance schedule), not the algorithm.

## 9. Target instance families

All; the regime is the *budget* (long runs where temperature can be spent).

## 10. Integration with LKH or our stack

An outer ILS wrapper choosing accept/reject of LKH trials; or an `SRC/` patch to `FindTour.c`'s trial acceptance. Note that LKH's "accept only improvements" is a deliberate design; changing it interacts with the `MoveLevel` bookkeeping.

## 11. Expected gain and its source

[HYP] −0.5 to +0.5 %; the source is *budget* (routing the search through medium-cost tours). But the programme's anytime-scheduling and stall-restart lines are closed (`research/notes/r1-anytime-scheduling.md`), and this is adjacent.

## 12. Expected cost

One trial-loop modification, ~50 lines; per-trial O(1) overhead.

## 13. Minimal falsifiable experiment

- **Instances:** pr2392, pcb3038, eil101. **Control:** LKH default (accept improvements only) at identical budget, 5 paired seeds.
- **Threshold:** SA-acceptance arm beats the control by ≥ 0.3 % on ≥ 2 of 3 instances at 20 s and 60 s. Any win at 20 s but loss at 60 s is noise, not a mechanism.
- **Cost:** ~1 CPU-hour of LKH runs — out of this block's budget; belongs to a prototyping block (S3), not to this route.

## 14. Prior TSP attempts

- LKH's own acceptance is the baseline; `research/notes/r1-anytime-scheduling.md` closed *budget scheduling* around it.
- `E5-A7-002` (not an acceptance comparison).
- SA over TSP is classical (`[LIT-UNVERIFIED]` Kirkpatrick 1983 used TSP as its example; the SA wiki fetched states that SA was used for TSP in 1983), and is dominated by LKH-family codes in practice (`[LIT]` the LK page describes LK as "one of the best heuristics" for symmetric TSP — fetched).

## 15. Risks and kill criteria

1. LKH's improvement-only acceptance is tied to its `BestTour`/`Restart` design; an SA acceptance may degrade it.
2. The generator determines basins (fetched SA wiki): SA with the same double bridge as LKH has the same basin structure, so only the acceptance changes — a weak lever.
3. Any result is in the same budget regime as the closed anytime-scheduling negatives.
