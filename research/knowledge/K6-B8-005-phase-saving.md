# K6-B8-005 — Phase saving (last successful move direction per region)

- **Domain:** SAT solving (branching state)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** MEMORY, LOCAL, PERTURB
- **Scores:** gain=3 match=4 scope=4 overhead=1 difficulty=2 maturity=4 novelty=3 cheap=5 → priority=16
  (gain3+match4+maturity4+cheap5+novelty3 = 19; overhead 1 + difficulty 2 = 3; 19 − 3 = **16**)
- **Sources (fetched 2026-12-04):** https://raw.githubusercontent.com/arminbiere/cadical/master/README.md and https://raw.githubusercontent.com/msoos/cryptominisat/master/README.md (CDCL solver context); **no source describing phase saving was retrieved** (Glucose/CaDiCaL phase-saving details not in the fetched READMEs; Glucose page HTTP 404). §1 stays [LIT-UNVERIFIED].

## 1. Origin problem and history
[LIT-UNVERIFIED] Phase saving (Kissat/CaDiCaL lineage; often attributed to Pipatsrisawat &
Darwiche) stores, per variable, the last assigned polarity and re-uses it when the
variable is branched on again. On industrial SAT it is one of the single largest
effects in restart-heavy CDCL: after a restart the solver resumes near the previous
assignment instead of re-deriving it.

## 2. Core mechanism and data structure
One byte per variable (`saved_polarity[v] ∈ {0,1}`), updated on every assignment (not
only successful ones); a branch on `v` returns the saved polarity; nothing else.
Memory O(V), time O(1). The "reluctant doubling" variant (stable/focused modes) is out
of scope.

**TSP translation for this route.** Store, per vertex `v`, the *last successful*
replacement partner `partner[v]` (the vertex that replaced one of `v`'s tour
neighbours in the last accepted improving move touching `v`), together with the
direction `dir[v] ∈ {insert_before, insert_after}` for Or-opt segments and the
`rev[v]` flag. When the local search (or a kick) reintroduces `v` into a neighbourhood,
try the pair `(v, partner[v])` first. Update rule: on acceptance, overwrite
`partner` of the moved vertices; on restart, **keep** the array (this is the point).

## 3. Why it wins
In SAT, the saved polarity is a *good-enough shortcut* to the region that was just
explored but not finished. In TSP the analogue is weaker but not empty: the last
successful partner of `v` is a geometry statement (a short edge was preferred); on a
*static* instance the same partner is likely good again **if the tour around `v` has not
changed**. That is the precise precondition LKH typically violates (every trial
changes the tour), and it is exactly the regime where the mechanism can be tested:
one long trial with many moves (converged but continuing), or restarts that begin from
the same incumbent.

## 4. Complexity
O(n) memory (3 bytes/node: partner id + 2 flags), O(1) per move. Cheapest mechanism
of the twelve.

## 5. Implementations
[LIT-UNVERIFIED] CaDiCaL/Kissat phase-saving code; no TSP counterpart. In our stack:
a new `int *last_partner` in `SRC/LinKernighan.c` (or `SRC/BestTour.c`) and an ordering
hook in `SRC/2-opt.c`.

## 6. Preconditions and known limitations
(P1) branching must revisit the same variable — in LKH, `DONT_LOOK_BIT` prevents the
revisit unless the node is reactivated, so phase saving can conflict with the
don't-look discipline; (P2) the "value" must be stable — geometry is static, but the
*tour context* is not; (P3) the array must survive restarts, which means the call site
must be `main()` level, not trial-local.

## 7. TSP sub-problem match
`LOCAL` (which neighbour to try first) + `PERTURB` (which vertex to kick) + `MEMORY`
(across trials). Computes an ordering hint; it is not a search by itself.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` (the array and its update rule).

## 9. Target instance families
Clustered and grid instances where a vertex has one stable geometric "favourite"
neighbour; uniform instances where the favourite drifts with the tour. Most interesting
on instances with `n` large enough that a fresh 2-opt scan is expensive (pcb3038,
fnl4461) and trials many.

## 10. Integration with LKH or our stack
`SRC/` patch: keep `last_partner[]` across `FindTour` invocations; in `Best2OptMove`
try `(T[i], last_partner[T[i]])` before the candidate list. The candidate list is
sorted by α, and this hack writes one pair *before* it — the bookkeeping is the same
place where `E4-RK-001`'s static ordering was applied, but the value is dynamic.

## 11. Expected gain and its source
[HYP] Direction: cheaper trials (fewer evaluations to reach the first improvement).
Bracket 0–1 % at equal trial count; falsified if < 0.1 % on 2 of 3 dev instances. Note
`E4-RK-001`/`E4-AUX-001` bound the *ordering* channel heavily: any gain must come from
venues those records did not measure (long trials, kick selection).

## 12. Expected cost
O(n) memory, O(1) per move; no preprocessing; fully amortised.

## 13. Minimal falsifiable experiment
≤1 CPU-hour, dev pr1002, u1k, c1k, 3 seeds. Control: identical binary with
`partner[v]` always the nearest neighbour. Threshold: mean trials-to-first-improvement
−0.5 %. Command shape on the instrumented binary with a `PHASE_SAVE=1` env switch.

## 14. Prior TSP attempts
`E4-RK-001`, `E4-AUX-001` — static ordering closed; phase saving is *stateful* and is
not a re-ranking. `F4-LS-002` repeat detection uses a tour hash, not a per-vertex
partner. Searched `research/features`, `notes/` for phase saving: none.

## 15. Risks and kill criteria
1. Partner pairs are just nearest-neighbour edges, which the α-candidate list already
   orders first → no change. Kill: overlap between `partner[v]` and `v`'s two nearest
   candidates > 80 %.
2. It is defeated by `DONT_LOOK_BIT` activity. Kill: > 90 % of saved partners belong to
   inactive nodes when they would be tried.
3. Effect at seed noise — likely, given `E4-RK-001`. Kill: < 0.1 % on 2 of 3.
