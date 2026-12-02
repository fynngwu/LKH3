# T-MG2-001 — First-order optimality of the segment LP at K_n itself (retracted as stated)

- **Type:** Theorem (historical)
- **Route:** M-G
- **Owner:** math-open; Round 3 correction by agent-12
- **Date:** 2026-12-02
- **Status:** refuted
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] the surviving pieces are elementary feasibility and weak duality; no novelty claim.
- **Review:** unreviewed
- **Dependencies:** superseded by [T-MG2-002](T-MG2-002-degree-two-models-and-duals.md); exact refutations in [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md).

## Statement

The original five-part claim mixed the uncapped LP `Ax=2, x≥0`, a box Lagrangian bound, and the simple binary 2-factor problem. **Do not cite the original theorem.** The applicable replacement is [T-MG2-002](T-MG2-002-degree-two-models-and-duals.md); the proof, assumptions, and separate model definitions are there. The date and ID of this record are retained.

## Assumptions

Undirected `K_n`, `n≥3`, with finite real symmetric costs. The replacement explicitly distinguishes degree two with and without `x≤1`; no metric or uniqueness is needed for the general identities.

## Motivation

All degree equations can hold at disconnected optima; capacity, integrality, and connectivity are separate restrictions. Writing `LP` without distinguishing the capacity convention hid which relaxation the bound optimized.

## Derivation

Surviving pieces: the stated **uncapped** LP is a lower bound for the simple 2-factor value, which is a lower bound for TSP. An LP value equals TSP iff at least one LP-optimal point is a tour. The tour bound `B(y)=2Σy+Σ min(c_e−y_i−y_j,0)` and the gap identity of old (4)–(5) survive, but `max_y B(y)` is the **capped** value. At an uncapped-optimal `y`, `r≥0`, so `B(y)` does equal the uncapped value for that choice of `y`; this equality does not extend to arbitrary `y`. Achieving the projected capped bound requires **including** every edge with `r_e<0` and excluding every edge with `r_e>0`, plus any positive-price cut equalities when cuts are present. Full dual constraints and the iff proof: [T-MG2-002](T-MG2-002-degree-two-models-and-duals.md).

## Evidence

The legacy [experiment](../../tsp/routes/mg_open/exp2_boundtax.py) uses `bounds=(0,None)` and floating tolerances and checks only returned points. A cheapest doubled matching can have two positive edges at `n=4` and is not a simple 2-factor. The historical [LP summaries](../../tsp/routes/mg_open/data/lp.json) are not evidence for the capped LP, all LP optima, or the refuted claims; rounded Euclidean costs also do not by themselves guarantee triangle inequalities. Exact evidence from Round 3: [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) and its [reproducible output](../../tsp/routes/mg_open/data/round3-exact-faces.json).

## Counterexamples

[X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md): `uniform4` has LP equality with nonbinary and fractional optima; `matching4` has `U=4` but `I=T=6` and a tight capped bound requiring both negative edges; `bridged_triangles6` has a binary unique capped optimum that is disconnected.

## Status

Refuted as stated (Round 3, 2026-12-02). Independent V review of the replacement is pending.

## Dependencies

No dependency on the M0 algebra or rooted 1-tree bounds is needed. See [T-MG2-002](T-MG2-002-degree-two-models-and-duals.md) for assumptions and standard LP duality.

## Implications

The unqualified integrality/exactness statements are withdrawn. [T-MG2-003](T-MG2-003-optimal-face-recovery.md) uses the corrected duality for optimal-face recovery, not an oracle for Hamiltonicity.

## Open Questions

Ask V to independently check [T-MG2-002](T-MG2-002-degree-two-models-and-duals.md) and the exact sign witness before reusing the bounds.

## Review Notes

No V sign-off yet.

## Correction history

- **2026-12-02 (Round 3).** Old (3): “If LP(n) = OPT(n) then *every* optimal solution of LP(n) is a cost-optimal perfect 2-matching, i.e. an integral point.” False: tied LP solutions can mix; `uniform4` works even after caps and SEC. The old display “LP(n) = OPT(n) ⟺ there is an optimal perfect 2-matching which is a Hamiltonian cycle” used *optimal perfect 2-matching* at the wrong level: it characterizes `I=T`, not `U=T`. In its attempted proof the step “c(T) = OPT(n) ≤ LP(n)” did not follow. `matching4` separates `U` from `I=T`.
- Old (3) also said “no subtour elimination to add” and “if any 2-matching attains the LP value then all optimal LP points are integral.” Both are withdrawn. Minimizing over partitions into simple cycles does compute the binary 2-factor optimum, but caps and SEC are distinct from that minimum and from degree equations alone. `bridged_triangles6` exhibits the subtour gap and `prism6` a fractional gap.
- Old (4): “a tour T achieves the bound iff r_e ≥ 0 for all e ∈ T and r_e < 0 ⇒ e ∉ T.” Wrong for a general audit field: the negative edges must be **in** the tour and the positive edges **out**. Old (5) called the term for missed negative edges a “credit”; it is a nonnegative penalty. This is not the uncapped dual for unrestricted `y`.
- Old evidence called the observed uncapped solutions “always a 2-matching” in the record's simple binary sense. Integer coordinates including `2` do not show this. The old empirical implication about the entire gap and “all LP optima” is withdrawn.
- **Replacement:** [T-MG2-002](T-MG2-002-degree-two-models-and-duals.md), with [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) for explicit counterexamples. Original text is at Round 3 base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`.
