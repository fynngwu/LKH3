# K6-B8-008 — Preprocessing / inprocessing: negative edges, backbone by elimination, vivification of nogoods

- **Domain:** SAT solving (preprocessing and inprocessing)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** CAND, COMPRESS, MEMORY
- **Scores:** gain=2 match=3 scope=4 overhead=2 difficulty=3 maturity=4 novelty=3 cheap=4 → priority=11
  (gain2+match3+maturity4+cheap4+novelty3 = 16; overhead 2 + difficulty 3 = 5; 16 − 5 = **11**)
- **Sources (fetched 2026-12-04):** https://www.cs.utexas.edu/~marijn/drat-trim/ (DRAT "permits all known techniques including … blocked clause addition, bounded variable addition"; `-c CORE` emits a trimmed formula for MUS extraction) and https://raw.githubusercontent.com/marijnheule/drat-trim/master/README.md (RAT/AT redundancy definitions). No source for vivification itself was retrieved — §1 stays [LIT-UNVERIFIED].

## 1. Origin problem and history
[LIT-UNVERIFIED] Modern CDCL preprocessors (SatELite, Lingeling, CaDiCaL) do:
**bounded variable elimination** (with a bound on the resolvent growth), **subsumption**
(remove supersets of kept clauses), **self-subsuming resolution**, **blocked clause
elimination**, and **vivification**: take a clause that is satisfied by the current
assignment, propagate its negation, and try to shrink it by proving some literal is
implied by the others. The common thread is *prove a smaller equivalent object*, not
*do more search*.

## 2. Core mechanism and data structure
**TSP translation, three items, each with its exact verification.**

1. **Negative-edge preprocessing.** LKH already does the geometric analogue: the
   candidate set is the `k`-nearest edges (α-based). SAT's version adds the *negative*
   side: edges that are **certainly not in any improving tour**. That is exactly the
   Round-5 ban certificate (`L5-A4-001` (2)), which is sound but measured vacuous at
   maturity (`E5-A4-001`). → Do not redo; cite and move on.
2. **Backbone by elimination.** CDCL's "backbone" (literals true in every model) is
   computed by `unit propagation after assuming ¬l`. TSP analogue: vertex-insertion
   elimination at a degree-2 port set, i.e. `coarsen.locked_min_ports`-style exact
   elimination. This is *contracting a degree-2 path* into a supernode with four ports
   — the programme proved the containment form (`E5-A8-003`, `X5-A6-001`: contraction
   as a complete exchange is impossible) and that exact compressed-tour solving is
   closed (`r2-block-lns.md`, 0 ppm on mature tours). → screened out as a solver; the
   *elimination order* could still be of use to COMPRESS, which is B12's memoisation
   territory, and to B4's restriction.
3. **Vivification of a nogood — the one genuinely new item.** Take a soft pair
   exclusion `{a, b}` from K6-B8-003. Vivify: try to replace it by a *smaller* set,
   e.g. drop a further edge `x ∈ E(T*)` and ask whether `E(T*) \ {a, b, x}` still has
   no extension below `θ` (S4 with |A| = n − 3). If it does, the pair clause
   `{a, b}` is implied by a **triple** clause whose existence is *stronger* evidence
   (it says: even dropping three edges is not enough).
   Cost: `n` extra S4 scans of size `O(nk)`; verification identical to S4.
   The danger, and the interesting content, is that in a **metric** instance dropping
   three tour edges almost always admits an improving extension (the incumbent is a
   good tour; breaking it in three places is worth more than the reconnection gain), so
   vivification should rarely succeed. That is a measurable prediction at small n.

**Subsumption** over our clause language: a clause `A` (edge set) subsumes `A' ⊃ A`
(any tour satisfying `A'` satisfies `A`), so only *minimal* nogoods are worth keeping.
At the template size `n − 2` this is vacuous (all templates same size); it becomes
relevant if multi-leaf templates are learned.

## 3. Why it wins
In SAT, preprocessing removes variables and clauses whose only effect is to slow
propagation — a pure speed win. In TSP, the propagation analogue is the move generator,
so the only direct win is a *shorter move list*: if the S4 probe marks `(a, b)` as
exclusive-with-witness, then a 2-opt move at ports `(a, b)` cannot be the improving
move **from the witness tour**, and that is not the same as from `T*` (K6-B8-002 §2).
So the honest statement is that (3) is a *statistic*, not a preprocessing step, unless
θ is a certified bound.

## 4. Complexity
Vivification: ×`n` the S4 cost (K6-B8-002 §4) per clause. Negative edges: LKH's
existing ban machinery (O(1) per edge once certified). Elimination: exponential in the
frontier width; the programme's instances have treewidth ≤ 1 in the dependency graph
(`E5-A6-002`), so elimination is cheap *in the dependency structure* — but that graph is
the NN-vs-OPT difference, not the local neighbourhood.

## 5. Implementations
LKH: `Ascent.c` (negative edges via reduced costs, already done), `GenerateCandidates`
(the positive side). No vivification code anywhere in the programme. `coarsen.py`
provides the exact-elimination oracle.

## 6. Preconditions and known limitations
(P1) vivification needs an oracle that is sound on the **full** graph (`L5-A4-001`
clause 5) — a candidate-restricted oracle breaks (B1) and is unsound; (P2) it needs
`θ > OPT`, i.e. an immature incumbent; (P3) subsumption needs clauses of different
sizes, which only exist for multi-leaf templates.

## 7. TSP sub-problem match
`CAND` (negative edges), `COMPRESS` (elimination order), `MEMORY` (vivified nogoods).
Computes: smaller, certified exclusions.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` for vivification; item (1) `analogy-only` (already done in LKH);
item (2) screened out.

## 9. Target instance families
Clustered and multi-scale, where `θ − OPT` is large early (a trial-1 incumbent on
pr2392 is far from OPT) and where the plateau has structure (`E4-RE-002`).

## 10. Integration with LKH or our stack
Same post-trial hook as K6-B8-002/003; vivification is an extra pass over the hot list,
cost proportional to `n` × hot.

## 11. Expected gain and its source
[HYP] Direction: better-quality soft exclusions (fewer, stronger) → cheaper trials.
Bracket 0–1 %. Falsified if ≥ 20 % of vivification attempts succeed at n ≤ 12
(if triples almost always admit extensions, then dropping to pairs is *not*
"stronger", which would be a surprise that inverts the expected sign) or if 0 succeed
and the prediction "triples are easier to escape" holds trivially → then vivification
is a no-op and the item is archived.

## 12. Expected cost
×`n` the S4 scan; at n = 1 000, ≈ 2–6 ms per vivified clause; 10–60 clauses per trial
→ 50–300 ms/trial, i.e. too expensive at n ≥ 3 000 without truncation.

## 13. Minimal falsifiable experiment
Offline, exhaustive, ≤ 10 min on 3 cells at n = 12 (`r5_a7.instances`, all tours
enumerable up to n = 12 at 19.9 M tours — use n = 10 at 181 440 tours): for each
incumbent (optimal and near-optimal), count how many S4-sound pairs *cannot* be vivified.
Threshold: the pair→triple drop must succeed in ≥ 50 % of cases for the item to be kept.
Control: the same count with θ = OPT (where everything is vacuous by S4′).

## 14. Prior TSP attempts
Ban certificates `L5-A4-001`/`E5-A4-001`/`X5-A4-001`; elimination `E5-A8-003`,
`X5-A6-001`; exact window re-opt closed (`r2-block-lns.md`). Vivification: searched
`research/`, `tsp/` for "vivif", "subsum": none.

## 15. Risks and kill criteria
1. Metric structure kills vivification (predicted, §2.3) → no-op. Kill.
2. Unsound oracle (candidate-restricted) leaks into a hard exclusion. Kill the
   implementation; the certificate language requires the full graph.
3. Cost dominates: kill at §12 thresholds.
