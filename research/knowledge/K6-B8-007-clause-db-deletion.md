# K6-B8-007 — Clause database management: LBD tiers, activity-based deletion, keep-unit/rescue sets

- **Domain:** SAT solving (learnt-clause DB)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** MEMORY, COMPRESS
- **Scores:** gain=2 match=3 scope=3 overhead=2 difficulty=3 maturity=4 novelty=3 cheap=3 → priority=10
  (gain2+match3+maturity4+cheap3+novelty3 = 15; overhead 2 + difficulty 3 = 5; 15 − 5 = **10**)
- **Sources (fetched 2026-12-04):** https://raw.githubusercontent.com/marijnheule/drat-trim/master/README.md (clause-deletion steps in clausal proofs: unchecked, included only to cut checking cost) and https://www.cs.utexas.edu/~marijn/drat-trim/ (backward checking, core-first propagation, trimmed formulas). No source for LBD tiers/deletion policy was retrieved — §1 stays [LIT-UNVERIFIED].

## 1. Origin problem and history
[LIT-UNVERIFIED] A CDCL solver generates thousands of clauses per second; keeping all of
them slows propagation and blows memory. Glucose introduced tiers by LBD (LBD ≤ 2 "core",
protected; LBD ≤ 6 "tier 2", protected for a while; the rest "local", deleted on a decayed
activity threshold); MiniSat uses clause activity with a "rescue" policy that keeps
low-LBD clauses alive when the threshold saturates; units, binary clauses and clauses
that are the reason of a current assignment are never deleted.

## 2. Core mechanism and data structure
Per clause: LBD (computed once, recomputed on promotion), activity (float, decayed
globally), tier. Every `m` conflicts: sort non-core clauses by activity; delete the
worst half unless `LBD ≤ 2`; promote/demote by LBD on use. Memory reclaimed by
rewriting the propagator lists.

**TSP translation (the object here is the exclusion set, not a clause list).** In our
setting the "clauses" are the port pairs produced by the S4 probe (K6-B8-002) or the
activity of K6-B8-003. Three policies are the only meaningful ones:
(P-a) *trial-local*: the exclusion set lives for one trial (dies with the incumbent);
(P-b) *decayed cross-trial*: a pair stays hot with probability `γ^age`;
(P-c) *permanent*: never deleted — unsound unless each retention carries a certificate
(the Round-5 lesson). Policy (P-a) needs no DB at all; (P-b) is K6-B8-003 with a
finer granularity; (P-c) is ruled out by design.

## 3. Why it wins
In SAT the payoff is that cheap propagation survives. In TSP there is no propagation, so
deletion is only about **which soft memories stay hot**. Its only claim to a mechanism
of its own is that a *fading* exclusion set can decouple from the incumbent (which
otherwise flushes everything per trial) and thereby gives cross-trial memory — this is
the feature LKH lacks entirely (candidate ordering is static, `E4-RK-001`).

## 4. Complexity
Hash map of hot pairs: O(1) insert/lookup, O(hot) memory, O(1) decay via a global time
stamp per entry (`(stamp, value)` pair, lazy). At n = 5 000 with hot ≈ 10⁴ pairs, ~0.3 MB.

## 5. Implementations
[LIT-UNVERIFIED] Glucose/MiniSat deletion code — not the right layer to reuse; the TSP
version is a dict with lazy expiry.

## 6. Preconditions and known limitations
Deletion matters only if the retained set has value; at mature incumbents the
exclusion signal is ~empty (K6-B8-002 §3 measured 0/1536 S4 exclusions). It becomes
plausible only between restarts/ trials with *different* incumbents, where a pair
proved exclusive for `T*` is likely still exclusive for `T*'` if `T* ≈ T*'` — the
plateau regime of `E4-RE-002`. No measurement exists for that transfer rule.

## 7. TSP sub-problem match
`MEMORY` (+ `COMPRESS` if viewed as a compact representation of the exclusion set).
Computes: which pair exclusions survive an incumbent change.

## 8. Transfer: whole algorithm or mechanism only
`mechanism`, and a minor one — it is a bookkeeping policy on top of K6-B8-003.

## 9. Target instance families
Clustered (plateau), where consecutive incumbents share most edges (`E4-RE-002`).

## 10. Integration with LKH or our stack
Same hook as K6-B8-003; the only change is the lifetime rule.

## 11. Expected gain and its source
[HYP] Direction: none independently; 0–0.3 % on top of K6-B8-003. Falsified if the
cross-trial policy is not better than trial-local on pr1002 at 3 seeds.

## 12. Expected cost
Negligible.

## 13. Minimal falsifiable experiment
Runs as a factor in the K6-B8-003 experiment (two arms: trial-local vs decayed).
Threshold: decayed arm must beat trial-local by ≥ 0.3 % evaluations-per-improvement.

## 14. Prior TSP attempts
None. The "permanent" variant is the one Round 5 closed (`L5-A4-001` clause 4).
`E4-RK-001`/`E4-AUX-001` closed static ordering, not memory lifetime.

## 15. Risks and kill criteria
1. Signal too thin (0 exclusions) — the whole DB has nothing to hold. Kill.
2. Cross-trial transfer rule wrong (an exclusion for the plateau neighbour is not an
   exclusion for the actual tour) — then it is a *soft* fact and must never be hard.
3. Redundant with K6-B8-003. Kill if the two arms coincide within 0.1 %.
