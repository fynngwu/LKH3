# K6-B12-011 — Online-algorithm *synthesis* (MTS "master algorithm"): choose the move family by minimising worst-case regret over incumbent trajectories

- **Domain:** online algorithms / metrical task systems — algorithm synthesis
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled — **unassigned field** (see §0)
- **Maturity:** research-frontier
- **Modules:** BUDGET, SELECT, MEMORY
- **Scores:** gain=2 match=3 scope=3 overhead=2 difficulty=4 maturity=1 novelty=5 cheap=2 → priority=2+3+1+5+2−2−4=**7**
- **Sources:**
  - https://arxiv.org/abs/1203.4920 — `[LIT]` WFA history cost, moving-window WFA *loses* competitiveness, forgetting condition restores O(1) — the only fetched fact on windowed online state; supported: §6 limitation 2 (the windowed state is the object that must be priced).
  - https://en.wikipedia.org/wiki/K-server_problem — `[LIT]` competitive analysis framework: algorithms compared to an optimal (offline) adversary; k-server conjecture; WFA (2k−1).
  - No fetched source defines "metrical task system synthesis / algorithm synthesis" (e.g. the Fiat–Karlin MTS framework, master algorithms over experts) — `[LIT-UNVERIFIED]`. This record is therefore an *idea record*, not a literature claim.

## 0. Unassigned field — why no route owns this

**Field: online algorithm synthesis — constructing a single deterministic algorithm from a
family of "expert" algorithms so that its worst-case cost is a bounded combination of
the experts' costs** (the "master" / learning-algorithms-for-competitive-analysis
programme). B12's k-server question (K6-B12-002) takes the *analysis* side; this record
takes the *synthesis* side, which no brief mentions. The TSP-relevant content: LKH's
move families are experts; the programme keeps choosing between them by hand
(E5-A7-002: "cost-preserving exits worse than kicks") instead of by a master rule.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` Metrical task systems (Borodin–Linial–Saks 1992) unify paging,
k-server and other online problems: the state is a configuration, tasks change the cost
of every state, and the algorithm must move. The synthesis question — "is there one
algorithm whose competitive ratio matches the best of a family" — was answered
affirmatively in the MTS literature (the work-function algorithm is itself such a
master). `[LIT]` (Wikipedia) the work-function algorithm's competitiveness is the
flagship result.

## 2. Core mechanism and data structure

Take LKH's move families {2-opt, 3-opt, or-opt, kicks} as *experts*. Each expert `e`
has, at trial `t`, a cumulative cost `C_e(t)` (gained improvement measured in tour
length). The work-function idea translated:

```
Φ_t(s) = min over experts e of [ C_e(t) + d(s, s_e) ]      # best "trajectory" to reach tour s
act according to the expert attaining min on the current incumbent
```
where `d` is a *tour distance* (e.g. symmetric difference of edges) between the current
incumbent and the expert's trajectory endpoint. The master then never trails the best
expert by more than `Φ` — a *worst-case* guarantee, unlike K6-B12-003's log-regret
bandit.

Difference from K6-B12-003 (PUCT): PUCT assumes each family's reward is a *stationary
arm*; the master assumes experts accumulate *path costs* and punishes switching cost
`d`; the master is deterministic and worst-case, the bandit is stochastic and
average-case. The two are complementary, not the same line.

## 3. Why it wins

A worst-case bound on "lag behind the best expert" is precisely what a *schedule over
move families* needs when the instance type is unknown and trials are few: no burn-in is
needed. The quantity bounded is `max_t (C*_t − C_master_t)`, which is the programme's own
metric (cost at budget vs best single-family run).

## 4. Complexity

`Φ` over `|E|` experts is O(|E|) per trial; switching distance requires an O(edges in
sym-diff) tour distance per candidate expert — with interval trees this is O(log n) per
expert per trial. Memory O(|E| · trajectory length); trajectory length grows with trials
⇒ the windowed version (the `[LIT]` moving-window result of 1203.4920: a window loses
competitiveness — so a windowed master is *not* guaranteed to work, which is the main
risk).

## 5. Implementations

None found. Would be in-tree C (≈100 lines) hooked into `LinKernighan.c`.

## 6. Preconditions and known limitations

1. **The "expert" must have a well-defined path cost.** Move-family improvements are not
   measured in one unit across families (a kick *increases* cost temporarily); the metric
   must be defined on the *incumbent trajectory*, which makes the "expert" an entire run,
   not a family — this weakens the analogy to a selection over *runs* (which is a
   portfolio question, K6-B12-006).
2. **Windowed history loses competitiveness** (`[LIT]` 1203.4920, for WFA): the only
   tractable version of this master may have no guarantee at all.
3. The MTS cost structure (per-state task cost known at each step) does not match TSP
   (costs are realised only after moves).

## 7. TSP sub-problem match

`BUDGET` (allocation over families across trials), `SELECT` (which expert's trajectory
to follow), `MEMORY` (trajectory store). Fits, but §6 makes the fit loose.

## 8. Transfer: whole algorithm or mechanism only

**analogy-only** until the switch-distance and expert-path-cost are defined; then
**mechanism** (a deterministic regret-minimising scheduler).

## 9. Target instance families

Any family where the optimal move family is unknown a priori (grid, clustered); low trial
counts (n ≥ 2.4k at 10–60 s).

## 10. Integration with LKH or our stack

Trial loop in `SRC/LinKernighan.c`, logging to `R4_TRIAL_FILE`. Interface: parameter
`R6_MASTER=1` + per-family announcement of start/end cost.

## 11. Expected gain and its source

`[HYP]` −50…+150 ppm; falsified if < +50 ppm at fixed budget on ≥6/10 dev instances, or
if the windowed master trails the best fixed family by more than the PUCT scheduler
(K6-B12-003).

## 12. Expected cost

O(1) per trial, memory O(trials · |E|) trajectory endpoints — 10⁴ trials × 4 × 8 B =
320 KB. Memory is not the constraint; the risk is the theory not applying.

## 13. Minimal falsifiable experiment

Same harness as K6-B12-003 (which is the cheaper version of the same question). Decision
rule: run K6-B12-003 **first**; run this only if PUCT fails *and* the per-family
trajectory logs show path-like structure (families alternating). Cost shared with
K6-B12-003.

## 14. Prior TSP attempts

Searched for "metrical task system", "master algorithm", "competitive": none in the
programme. `[LIT-UNVERIFIED]` The connection "adaptive move selection ≈ online
algorithm" is not stated in any fetched source.

## 15. Risks and kill criteria

1. Unit mismatch (§6.1) — kill if the expert path cost cannot be defined without
   qualifying a whole run.
2. Windowed transparency loss (`[LIT]` moving-window WFA) — kill if the history needs
   truncation for memory.
3. Duplication of K6-B12-003 — kill if the PUCT experiment already answers the question.
