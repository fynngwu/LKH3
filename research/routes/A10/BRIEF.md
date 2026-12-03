# A10 BRIEF — Independent audit (you are not an author)

**Duties.** Derive first, read later. You have no stake in any Round-5 claim.

**Block 1 (blind derivation, before reading any other route's files)**
Derive, from scratch, with your own code:
1. `R(F)` for the Manhattan rectangle family and check `R(diag) = 2·min(a,b)`;
   find the correct general formula for `R` of a *side* and of a *diagonal* in a
   general (a,b) Manhattan rectangle, and state it as a lemma with proof.
2. The symmetric 4-node family (`c01=c23=a`, others `b`): all three tour costs,
   `R` of every single edge, `R` of every pair, and the sign condition on
   `(a,b)` for a positive interaction.
3. The min-plus block merge on `x = (0,2,3,6)`; verify all four port pairs by an
   *independent* method (e.g. direct enumeration of vertex sequences).
4. The claim "a tour visits a block contiguously iff it contains a spanning path
   of that block": acceptable proof, or a counterexample. Then check the
   consequence "coarse optimum = min over direction classes of locked minima"
   and the ports-DP claimed complexity.
Then read `research/RESEARCH_STATE_ROUND5.md` §4 and the Lead's
`tsp/mathtools/coarsen.py`; report agreements, disagreements, and any place where
the Lead's numbers are right for the wrong reason.

**Block 1b.** Audit every Round-5 record that exists by the time you finish
Block 1: for each `L5-*`/`T5-*` claim, re-derive independently and mark
PASS / FAIL / PARTIAL / NOT REPRODUCED with the decisive reason. Check the
standard defect list: distance rounding convention, tour-reversal equivalence,
multiple optima, degree-4 decomposition ambiguity, lock feasibility, an
approximate bound used as a strict pruning rule, mathematical neighbourhood vs
actual LKH behaviour, reference-answer leakage, timing validity, and whether a
numerical correlation was silently upgraded to a mechanism claim.

**Deliverable:** `research/audits/AUD-V-5-001-round5-opening-cases.md` (use the
audit template `research/templates/AUDIT_V.md`), plus `REPORT.md`/`HANDOFF.md`
in `research/routes/A10/`. Your code lives in `tsp/routes/r5_a10/`.
You may write only in `research/audits/`, `research/routes/A10/`,
`tsp/routes/r5_a10/`.
