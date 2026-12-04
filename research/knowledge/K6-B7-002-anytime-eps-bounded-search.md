# K6-B7-002 — Anytime search with a provable suboptimality bound (ARA*, AD*, AW*)

- **Domain:** robotics, path planning (anytime heuristic search)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (in research planners; AD* deployed in DARPA-Urban-Challenge-era stacks per its own paper)
- **Modules:** BUDGET, GLOBAL, RESTART, MEMORY
- **Scores:** gain=3 match=2 scope=3 overhead=3 difficulty=3 maturity=4 novelty=4 cheap=4 → priority=3+2+4+4+4−3−3=11
- **Sources:**
  - http://www.cs.cmu.edu/~ggordon/likhachev-etal.anytime-dstar.pdf — Likhachev, Ferguson, Gordon, Stentz, Thrun, *Anytime Dynamic A\*: An Anytime, Replanning Algorithm* (AAAI 2005; "Copyright c 2005, American Association for Artificial Intelligence"). Supported: ARA* pseudocode (OPEN/CLOSED/INCONS; key(s) = [rhs+ε·h; rhs] when overconsistent else [g+h; g]; on ε decrease "Move states from INCONS into OPEN; Update the priorities for all s ∈ OPEN; CLOSED = ∅; ImprovePath()"), the A* ε-bound sentence "if the heuristic used is consistent, and the heuristic values are multiplied by an inflation factor ε > 1, then the cost of the generated solution is guaranteed to be within ε times the cost of an optimal solution (Pearl 1984)", the ARA* history ("performs a succession of A* searches, each with a decreasing inflation factor, where each search reuses efforts from previous searches"), the AD* `UpdateState`/`ComputeOrImprovePath` bodies and the `if significant edge cost changes were observed: increase ε or replan from scratch` hook.
  - https://raw.githubusercontent.com/whoenig/libMultiRobotPlanning/master/LICENSE — MIT License, fetched verbatim; repository ships ARA*/wA*/D* Lite implementations.
  - `research/notes/r1-anytime-scheduling.md` (P3 — the measured anytime result on our host).
  - `research/empirical-findings/E5-A7-002-matched-move-count-migration.md` (the exit-operator control we must beat).

## 1. Origin problem and history

A robot must act before it can plan optimally.  Weighted A* (`[LIT]` AD* §Anytime Planning: "inflating
the heuristic values used by A* (resulting in the weighted A* search) often provides substantial
speed-ups") buys speed by giving up optimality but keeps a bound: cost ≤ ε · optimal.  ARA*
(Likhachev, Gordon, Thrun) turned one weighted search into a *schedule* of weighted searches with
decreasing ε, re-using each search's CLOSED set; AD* merged that with D* Lite so the bound survives
replanning.  Anytime A* (Hansen & Zhou) later subsumed ARA*/ANA*; it was not fetched here.

## 2. Core mechanism and data structure

```
state s: g(s), rhs(s), three sets OPEN, CLOSED, INCONS
key(s) = [rhs(s) + eps*h(s_start,s); rhs(s)]      if g(s) > rhs(s)   (overconsistent)
       = [g(s)   +       h(s_start,s);            g(s)]    otherwise
ImprovePath(): while min_{OPEN} key < key(s_start) or rhs != g:
    pop s (min key)
    if g(s) > rhs(s):  g(s)=rhs(s); CLOSED += {s}; for s' in Pred(s): UpdateState(s')
    else:              g(s)=INF;      for s' in Pred(s) ∪ {s}: UpdateState(s')
eps-decrease step (the anytime loop):
    decrease eps;  move every state in INCONS back into OPEN; recompute all OPEN keys;
    CLOSED = ∅;  ImprovePath();  publish the current eps-suboptimal solution
```

`UpdateState(s)`: recompute `rhs`; an inconsistent `s` is pushed to OPEN if `s ∉ CLOSED`, else to
INCONS.  **INCONS is the entire mechanism**: it records `[h; ε]`-optimal-looking states that may no
longer be optimal under the *smaller* ε of the next round, so the next round never re-expands a state
twice without a reason.

## 3. Why it wins

Two nested bounds.  (i) *Quality bound*: with a consistent heuristic and inflation ε, the returned
solution costs at most ε·opt (`[LIT]`, quoted).  (ii) *Work bound*: each ε-decrease re-expands only
states from INCONS plus newly inconsistent ones, so the total work over a sequence ε₀ > ε₁ > … > 1 is
bounded by the work of one unweighted A* run *plus one pass over INCONS per ε step*.  The reason it
exists in robotics is that ε is a negotiable exchange rate between latency and quality.

## 4. Complexity

Per ε step: `O(|INCONS| log n + new expansions)`, worst case one full `O(E log V)` pass.  Memory: the
three sets, `g/rhs`, one heap — `O(n)`.  `[LIT]` no borrowed timings.

## 5. Implementations

- `whoenig/libMultiRobotPlanning` — C++, **MIT** (fetched).  Header-only ARA*/wA* usable as a
  correctness oracle.
- No OMPL-level exposure of ARA* was verified this session (OMPl licence fetched (3-clause BSD), contents not).
- For us the relevant "implementation" is LKH's own schedule: `INITIAL_PERIOD`, `MAX_TRIALS`,
  `TIME_LIMIT` already form a crude ε schedule.

## 6. Preconditions and known limitations

The ε-bound needs (a) a **consistent** heuristic to the goal and (b) a **goal node** whose `g` is the
solution cost.  On tour space, (b) does not exist: there is no goal node, and `h` to a goal is
meaningless.  What survives is the *scheduling* idea (INCONS + decreasing ε), not the bound: any TSP
anytime schedule can be written as "decreasing ε" only if we can *name* the quantity that ε
upper-bounds.  For TSP the only quantities we have are (i) the LP/1-tree lower bound (a *global*
bound, `[HYP]` computable in O(n²α) per tightening) and (ii) the incumbent.  An "ε" there is
`incumbent / LB` — a **measured** gap, not a bound on what a *budgeted run* still can reach.

## 7. TSP sub-problem match

`BUDGET` + `GLOBAL`.  The computable analogue:

- `INCONS` ≡ the set of nodes that were "don't-look" when the *previous* incumbent was current and
  whose neighbourhood changed with the kick — this is the same object as K6-B7-001's dirty set.
- ε-decrease ≡ the moment LKH switches from its cheap phase (QUADRANT, no ascent, R1 F3) to the
  refined phase (ALPHA) with a warm start (`INITIAL_TOUR_FILE`).  That schedule is already measured
  (round-4 Finding 3: "two-phase escalation dominates both pure strategies") — so the *schedule*
  half of ARA* has already been done, by another name, and is not new.
- The *bound* half is the novelty: **`[HYP]` at any budget the gap `(incumbent − LB)/LB` is an
  upper bound on the quality still reachable by *no* method; using it to stop a schedule early is a
  free test of ARA*'s premise.**

## 8. Transfer: mechanism only (the schedule), not the theorem

The schedule transfers; the theorem does not, because the theorem's ε multiplies a heuristic whose
error it bounds, and we have no such heuristic.  The failure is structural and worth stating: in
path planning ε *is* the bound; on tour space the quantity that plays ε's role is a measured gap,
so any "within ε of optimal" claim becomes a *conditional* claim ("within ε of LP optimum" with a
hypothesis test), not a guarantee.

## 9. Target instance families

All; most relevant where an LP/1-tree lower bound is already computed and reasonably tight (LKH's
ascent gives `LB` for free at preprocessing, R1 P2 table).  Pareto/plateau families (`fl1400`,
`d1291`, symmetric) are the danger zone: E5-A7-002 measured that at n ≤ 9 the local optima share a
single cost level, so (incumbent − LB)/LB is *not* an indicator of reachable improvement there.

## 10. Integration with LKH or our stack

`BUDGET` layer in a wrapper, not a patch.  `[MEASURED]` source reading: `CreateCandidateSet.c`
prints "Computing lower bound ... " and the value is reported through `StatusReport.c`, but
`tsp/harness.py` currently parses only `Cost.min`, `Trials.avg`, `Time.total` (line 525) — the
driver must add a `LowerBound` / `problem of` parser (≈ 10 lines) to `tsp/harness.py` or to its own
wrapper.  `FindTour` emits `* T: Cost = C, Time = t` events (`[MEASURED]` R1 F5).  A driver computes
`gap(t) = (cost_at_t − LB)/LB`, and kills the run when `gap < τ` **or** switches phases when
`gap < τ_switch`.  Interface: no LKH change; one par-file-level state machine.

## 11. Expected gain and its source

`[HYP]` Source of gain: **less wasted budget** — earlier exit when the LB says no further work is
worthwhile, and a phase switch at a *principled* rather than time-fraction threshold.  Bracket:
0–50 ppm at fixed budget, 95th-percentile time-to-threshold reduced by 0–30 %.  This is deliberately
a weak prediction, because `[MEASURED]` R1 P3 (u5k, B=60) found all dual-informed configs within
0.012 % of each other and 2–3× more trials bought nothing — the search had hit a tail where the
measurement cannot resolve differences below ~0.1 %.  E4-LS-001 caps the whole idea further: a run
has at most `n` trials and typically 2–30 improvements, so an adaptive schedule has a handful of
degrees of freedom.

## 12. Expected cost

Zero preprocessing; per-event cost `O(1)` (parse cost + LB); the schedule's risk is the pre-registered
false-exit cost: with `gap < τ` an exit decides in a space where E5-A7-002 shows exits that preserve
cost are *worse* than random kicks — a premature exit is exactly such an exit.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| design | rebuild the (ε,gap)-schedule offline from **existing** traces (`tsp/runs/`, `R4_TRIAL_FILE` traces); no new LKH runs |
| instances | `u1k`, `pr2392`, `fnl4461`, `fl1400`, `d1291`, `c1k` (6 dev) |
| control | LKH default at the same budget, same seeds; and the round-4 two-phase schedule s = 0.3 |
| prediction | the offline rule "exit when gap < τ" reproduces ≥ 90 % of the best cost reachable at 3× the budget, at ≤ 60 % of the budget, on ≥ 5 of 6 instances |
| failure | rule exits at a cost more than 200 ppm above the run's own best on ≥ 3 instances |
| cost | 0 CPU-hours of solver time (trace replay), ≤ 10 min |
| artifact | `tsp/routes/r6_b7/` |

## 14. Prior TSP attempts

- `research/notes/r1-anytime-scheduling.md`: budget-aware anytime scheduling was implemented and
  frozen; stall-triggered restarts were **negative**; the DNF horizon (B < T_first_trial) is the only
  defensible win found.  That notebook used *time fractions*, not a lower-bound-anchored rule — this
  is the mechanism-level difference that keeps the line open.
- `E4-LS-004` (wall budget buys zero trials at suite budgets) is the standing negative on budget
  inflation.
- Searched for "ARA* TSP", "anytime A* traveling salesman": no fetched source; `[LIT-UNVERIFIED]`
  entry in the domain report §9.
- ARA*'s ε schedule ≈ iterated weighted A* ≈ a restart schedule; stall-triggered restarts are closed
  negative (r1), which weakens the whole line: the ARA*-for-TSP hypothesis must therefore beat
  **E5-A7-002** (zero-gain exits), not merely r1.

## 15. Risks and kill criteria

1. **The tail**: if gap < τ never fires before the budget on ≥ 4 of 6 instances, the schedule is a
   no-op (likely on u5k-type cells per R1 P3).  Kill.
2. **Re-discovering round-4's two-phase schedule**: if the derived rule is "spend s·B cheap then
   refine", no novelty; reframe as a pure BUDGET bookkeeping rule and hand to S2, do not spend CPU.
3. **E5-A7-002**: any exit that preserves cost is worse than a kick; if the derived rule's exits are
   all cost-preserving, the hypothesis is dead on arrival — this is the primary falsifier.

## 16. Probe

No probe (the decisive experiment is offline trace replay; the block's single probe went to
K6-B7-001).  This record therefore makes **no** new TSP claim beyond what the cited records say.
