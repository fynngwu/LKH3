# K6-B8-011 — WalkSAT / probSAT / breakout: clause weighting as a soft score, and what it is NOT (a certificate)

- **Domain:** SAT local search (SLS)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** screened-out (mechanism kept as a *soft score* for K6-B8-003; as a solver it is closed by B9's remit)
- **Maturity:** production
- **Modules:** PERTURB, MEMORY
- **Scores:** gain=2 match=3 scope=4 overhead=1 difficulty=2 maturity=5 novelty=1 cheap=4 → priority=12
  (gain2+match3+maturity5+cheap4+novelty1 = 15; overhead 1 + difficulty 2 = 3; 15 − 3 = **12**;
  screened out anyway, see §14)
- **Sources (fetched 2026-12-04):** **searched** "WalkSAT", "probSAT", "UBCSAT" as direct project pages; **no authoritative source retrieved**. No citation is offered for any walk/noise/weighting claim; §1 stays [LIT-UNVERIFIED] with no numbers.

## 1. Origin problem and history
[LIT-UNVERIFIED] WalkSAT picks an unsatisfied clause and flips a variable in it with a
noise probability; probSAT uses a break-count-based probability `∝ (ε + break)^{-cb}`;
breakout/PAWS adds a weight per violated clause, increased when the search stalls, so
that persistently violated constraints become expensive. These are SLS methods: no
proof, only a score.

## 2. Core mechanism and data structure
Per clause: weight `w_c` (start 1); a move's cost is `Σ w_c` over clauses it breaks minus
over clauses it satisfies. On stall, `w_c += 1` for currently violated clauses. This is a
*Lagrangian/integer weighting* of the constraints — a penalty without any guarantee.

**TSP translation.** Our "clauses" are the soft pair exclusions `{a, b}`
(K6-B8-002 S4′ / K6-B8-003 activity). Weight them by the number of recent near-miss
witnesses; a 2-opt evaluation is penalised by the weight of the pairs it would break.
**This is exactly the GLOB-style memory term of B6/B9** (breakout ≈ tabu/penalty in a
different notation) and must be owned jointly: B8 contributes the *clause semantics*
(a pair with a witness) and B9 owns the penalty schedule.

## 3. Why it wins
In SLS the win is that the search is allowed to go uphill in a controlled way. In TSP
LKH already performs uphill moves through kicks and through non-sequential moves, and
Round 5 measured that the zero-gain resticted walk is *worse* than a random kick
(`E5-A7-002`), while the breakout-style penalties are B9's tabu line. B8 adds no
mechanism here.

## 4. Complexity
O(1) per move given incremental weights; O(#hot pairs) memory.

## 5. Implementations
[LIT-UNVERIFIED] probSAT/UBCSAT (C). Not recommended for vendoring.

## 6. Preconditions and known limitations
Soft scores may be wrong (that is allowed by the charter), but they must not be *used*
as exclusions; the failure mode is precisely the "wrong soft score silently promoted to
a hard exclusion" that `L5-A4-001` forbids.

## 7. TSP sub-problem match
`PERTURB`, `MEMORY`.

## 8. Transfer: whole algorithm or mechanism only
`analogy-only`, except the *pruning* of near-miss witnesses, which K6-B8-003 already
carries.

## 9. Target instance families
All; nothing distinguishes it.

## 10. Integration with LKH or our stack
Only via K6-B8-003.

## 11. Expected gain and its source
[HYP] 0–0.5 %, and it is indistinguishable from B9's tabu. Falsified if a penalised
2-opt gains anything beyond the tabu control.

## 12. Expected cost
Negligible.

## 13. Minimal falsifiable experiment
None run by B8; deferred to B9's tabu experiment with the clause-weighted penalty as one
arm.

## 14. Prior TSP attempts
Screened out on anti-duplication grounds (charter §7): B9 owns local-search
metaheuristics (tabu, breakout). `E5-A7-002` also bounds the "walk with restrictions"
family at a negative. No TSP-specific WalkSAT literature was searched beyond the
programme tree; found none there.

## 15. Risks and kill criteria
1. Duplicates B9 → do not run.
2. Soft scores leak to hard exclusions → an unsound filter. Kill on review.
3. Penalty schedule tuning dominates the measurement → kill.
