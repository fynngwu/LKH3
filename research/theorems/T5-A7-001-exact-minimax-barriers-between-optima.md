# T5-A7-001 — Exact minimax barriers between equal-cost optima are finite and positive, and Or-opt collapses them to zero where 2-opt cannot

- **Type:** Empirical Finding (reported as T for the barrier table; no proof claimed)
- **Route:** A7 (Round 5)
- **Owner:** a7
- **Date:** 2026-12-03
- **Status:** numerically-supported (exact integer computation, exhaustive graph)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MD-005 (barrier convention), L-MD-002 (minimax),
  E5-A7-001, `tsp/routes/r5_a7/barrier.py`

## Statement

Over the undirected move graph `G_F` with
`β_F(a,b) = min_{walks a→b} max_{v on walk} c(v) − max(c(a),c(b))`, computed
exactly for **all** tours (n ≤ 9) by increasing-threshold union-find with a
reconstructed minimax path:

1. **Equal-cost optima can be separated by a positive barrier.**  `symmetric,
   n=9, seed 0`: the two optimal tours `[0,1,3,8,6,5,2,7,4]` and
   `[0,1,6,3,8,5,2,7,4]`, both of cost 40238 and 3 edges apart, have

       β_{2-opt} = 8,   β_{2-opt,Or-opt} = 0,   β_{Or-opt} = 0.

   The minimax path under 2-opt is `40238 → 40246 → 40238`; under Or-opt it is
   the single move `40238 → 40238`.
2. **Or-opt collapses every observed barrier to 0.**  In all 5 instances of the
   suite with ≥2 optima, `β_{2-opt,Or-opt} = β_{Or-opt} = 0` while
   `β_{2-opt} ∈ {0, 8}`.  So migrating between equal-cost optima costs *nothing*
   once Or-opt is admitted, and up to 8 units of integer cost if only 2-opt is
   admitted.
3. **Timid descent cannot cross that gap.**  A cost-non-increasing descent
   accepts only moves with `gain ≤ 0`; to move from one optimum to the other at
   β = 8 it must accept a `+8` move, which "non-increasing" forbids.  This is the
   exact mechanism behind the null migration result (E5-A7-002): with
   `families = (2-opt, Or-opt)` and a zero-gain-only exit, β = 0 is reachable, but
   at `families = (2-opt,)` it is not.
4. **Instances with a unique optimum have no barrier to report.**  All 30
   `generic` and `clustered` instances have exactly 1 local optimum, so no pair
   exists and the table entry is `n/a` — the honest entry, not a 0.

## Assumptions

Exact integer costs; complete 2-opt and Or-opt-3 neighbourhoods; `a`, `b` are the
two cheapest distinct local optima (seeds documented in the command).  Barrier
convention follows D-MD-005's endpoint normalisation with `max(c(a),c(b))` as
the baseline.  Canonical edge sets for tour identity.  Undirected move graph.

## Motivation

BRIEF step 2.  D-MD-005/L-MD-002 established the barrier object for the *2-opt*
graph at n ≤ 10 in Round 3; this record computes it for the A7 families and
additionally for the Or-opt and {2-opt, Or-opt} families, which is where the
migration question lives.

## Derivation

Threshold sweep: for each distinct cost level `L` in increasing order, activate
every tour of cost `L`, union all active moves, then test whether `a` and `b`
share a component.  Two defects were found and fixed in this implementation
(both recorded this block, both were caught by the DFS cross-check in
`selftest.py` check [4], not by internal consistency):

- activating and unioning tour-by-tour misses edges between two tours that are
  **both** new at the same level;
- the endpoint sitting on the *lower* cost level is never activated unless it is
  explicitly included, because the sweep starts at `max(c(a), c(b))`.

After both fixes the tool agrees with a brute-force DFS over simple paths in
`G_{2-opt}` on every n ≤ 6 case tested, including one where `β = 8`.

## Evidence

| family | n | s | #LO | #opt | β{2-opt} | β{2-opt,Or-opt} | β{Or-opt} |
|---|---|---|---|---|---|---|---|
| symmetric | 6 | 0 | 8 | 8 | 0 | 0 | 0 |
| symmetric | 6 | 1 | 1 | 1 | n/a | n/a | n/a |
| symmetric | 7 | 0 | 1 | 1 | n/a | n/a | n/a |
| symmetric | 7 | 1 | 4 | 4 | 0 | 0 | 0 |
| symmetric | 8 | 0 | 4 | 4 | 0 | 0 | 0 |
| symmetric | 8 | 1 | 1 | 1 | n/a | n/a | n/a |
| **symmetric** | **9** | **0** | **2** | **2** | **8** | **0** | **0** |
| symmetric | 9 | 1 | 4 | 4 | 0 | 0 | 0 |
| clustered | 6–9 | 0,1 | 1 | 1 | n/a | n/a | n/a |
| generic | 6–9 | 0,1 | 1 | 1 | n/a | n/a | n/a |

Command:

```
PYTHONPATH=. .venv/bin/python -c "
from tsp.mathtools import enumerate as E
from tsp.routes.r5_a7 import instances as I, barrier as B
D=I.make('symmetric',9,0); lo=E.all_local_optima(D)
for f in (('2opt',),('2opt','oropt'),('oropt',)):
    print(f, B.minimax_barrier(D,lo[0][1],lo[1][1],f,space=B._Space(D,f)))"
```

Cross-check (independent of the threshold sweep): DFS over all simple paths in
`G_{2-opt}` at n=6 — `selftest.py` check [4] prints `DFS=<b> tool=<b>` for a
connected case, a disconnected case, and instances 0 and 3.

## Counterexamples

No counterexample to clauses 1–4 in the enumerated suite.  Clause 2 is a finite
statement over 5 instances and should not be generalised: at larger n the
Or-opt barrier could be positive.

## Status

Numerically supported, exact integers, exhaustive graph at n ≤ 9.

## Implications

- The zero-gain operator of E5-A7-002 walks *inside* a level set; the barrier
  table says the only level-set it can reach without paying cost is the one
  Or-opt already connects.  To reach an optimum that is 2-opt-isolated, an
  operator must pay +8 (measured) — which a non-increasing descent will not.
- This makes the "zero-gain is a better exit" hypothesis false for a reason that
  is visible in the barrier table before any experiment is run.

## Open Questions

Is `sup β_{2-opt}` over the coincident-cluster family unbounded in n?  If so, the
2-opt zero-gain graph fragments into increasingly many components at the optimum
level, which is a strong falsifiable prediction for n = 12..16.

## Review Notes

Awaiting `AUD-V-5-*`.  The header type is deliberately "Empirical Finding"
although the filename prefix is `T5` per the BRIEF's naming request; no theorem
is claimed.
