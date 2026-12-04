# K6-B11-008 — Tour rearrangement as unsigned sorting by reversals; the reversal/2-opt identity and its dependence graph

- **Domain:** bioinformatics (genome rearrangement, breakpoint graph theory)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** textbook theory, research-frontier algorithms
- **Modules:** LOCAL, PERTURB, DECOMP
- **Scores:** gain=2 match=5 scope=4 overhead=1 difficulty=2 maturity=3 novelty=4 cheap=5 → priority = 2+5+3+5+4 −1 −2 = **+16**
- **Sources fetched this session:** **none** for the rearrangement theory itself (see §9). The two facts this record leans on that we can verify without a source are (a) the identity *reversal = 2-opt* (argued in §2, and it is the programme's own observation from the BRIEF) and (b) the *dependency graph* of a set of reversals (built in §2). Everything about the breakpoint graph, sorting by reversals, signed/unsigned complexity, and the approximation ratio is in `## 9 Unverified background` as `[LIT-UNVERIFIED]`, with **no numbers**.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].*
Genome rearrangement asks: given two genomes as permutations of shared markers, what is the minimum number of large-scale operations (reversals, translocations, fissions, fusions) that transforms one into the other? It matters because it is a distance measure on genome evolution and because the algorithmic question — exact versus approximate sorting by reversals — became a standard testbed for combinatorial algorithms. See §9 for the standard references; none fetched, so no history claim is made here beyond that. `[LIT-UNVERIFIED]`

## 2. Core mechanism and data structure

*Evidence in this section: the identity is ours [DOMAIN]; the dependency graph is the programme's own construction (E5-A6-002).*

**(a) The identity: a reversal of a tour segment is a 2-opt move.** Let `A` be the identity permutation `0..n-1` and `B` a tour, so `B` is a permutation of `A`'s positions. "Reverse the segment `B[i..j]`" produces a new permutation whose *cyclically ordered adjacent pairs* differ from `B`'s exactly in the pairs `(B[i-1],B[i]) → (B[i-1],B[j])` and `(B[j],B[j+1]) → (B[i],B[j+1])`. That is exactly the edge exchange set of a 2-opt move on the tour with vertices `B`. Conversely every 2-opt move is a reversal of some rotation of `B`. So:

> **{reversals of B} = {2-opt moves on B} as *sets of tours*.**

This is an exact correspondence, not an analogy; it is also why every reversal of a tour costs `O(1)` to evaluate.

**(b) The dependency graph of a set of reversals.** For a set `S` of reversals to be *realisable together* (each exactly once, in some order), the reversals must be vertex-disjoint as intervals, or their nesting/crossing pattern must be reconciled. A standard, checkable model: build a graph `G_S` on `S` with an edge between two reversals whose intervals overlap in a non-nested way (crossing), and a parent relation for nested reversals. If `G_S` is a tree or forest (and nesting depth is bounded), a linear extension exists and the resulting permutation is computable by a stack. The programme already has the machinery to reason about exactly this: E5-A6-002 built the *alternating-cycle* dependency graph of an exchange set and measured that its treewidth is 0 or 1 in 90/90 instances. The reversal-dependency graph is the same kind of object (a union of pairwise-overlap constraints) and the same conclusion (tiny treewidth ⇒ decomposable) is testable with the same code.

**(c) What the rearrangement literature would add if it transfers.** An *exact distance* between two tours (minimum reversals) and a *shortest reversal sequence*. For TSP the second is useless (a sequence of reverse-then-reverse-back is free), but the first is a genuine metric on the space of tours, and a metric is exactly what a recombination or a population-diversity criterion needs.

## 3. Why it wins

*Evidence in this section: [HYP].*

The thought process that makes this record worth its priority:

- The tempting transfer — "sorting by reversals gives an exact 2-opt distance and a shortest reversal sequence; apply it to a local optimum" — **fails trivially**. A 2-opt optimum has, by definition, no improving 2-opt move, so *any* reversal, or any sequence of reversals where every intermediate tour is also 2-opt-optimal, cannot improve it. Unconstrained minimum-reversal "sorting" toward *anything* is a metric statement, not an improvement direction. The programme's E5-A5-001 (no coarse move improves any 2-opt optimum at tiny n) is the same wall from the other side. [HYP is the wall argument; it follows directly from the definition.]
- What survives is the **structure of the unlock**: to get an improvement, the reversal sequence must pass through tours that are *not* locally optimal, i.e. it must be a sequence with a dip. The rearrangement literature's other standard move — a *translocation* (move a block) — is *not* a 2-opt move and *is* an Or-opt move; the dependency graph then tells how many simultaneous translocations the current move set must gamble on. E4-RE-002 measured that the OPT Δ LKH gap needs **at most 3 simultaneous exchanges** and that single cycles carry most of it. So the right primitive is: **enumerate small sets of translocations whose dependency graph is a tree** (each a valid sequence), evaluate with the dip, and keep those whose *combined* gain is positive. That is a well-defined, cheap, and previously untried combination of "rearrangement distance" and "dip-accepting".

**Why over |E|?** The dependency-graph treewidth and the "number of independent translocations that can be applied simultaneously in one descent" are not functions of |ΔE|. Two tours with the same |ΔE| may need 1 or 6 simultaneous translocations to sort one into the other. This is the same argument the programme used for the alternating-cycle doorway ALG5-A6-001, applied to translocations — i.e. it is a *decomposition of the move*, not a scalar.

## 4. Complexity

*Evidence in this section: [HYP], [LIT-UNVERIFIED].*
- Enumerating reversal sets up to size `r` with a tree dependency graph: `O(n^r)` naive; with the interval structure, `O(n · log n · f(r))` where `f` counts nested/forest configurations — small for r ≤ 3.
- Sorting by reversals exactly: `[LIT-UNVERIFIED]` (known to be hard in general); approximation algorithms exist in the literature — not fetched, so **no ratio is quoted**.
- Dip evaluation of a sequence of `r` reversals: `O(r)` gains plus an `O(n)` tour rewrite per accepted *set*.

## 5. Implementations

*Evidence in this section: —*
**No implementation was fetched or validated in this session.** Rearrangement toolkits exist (e.g. GRIMM-style packages) but none was fetched, so none is recommended here. Our own implementation: the dependency-graph enumeration over 2-opt/Or-opt descriptors is ~150 lines on top of `tsp/mathtools/local.py`.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
- **Metric-ness.** The reversal distance is a distance on *permutations given the identity labelling*; for a cyclic tour it must be minimised over rotations, which changes it by at most a constant but must be defined.
- **Duplicate-cost ties.** TSPLIB integer matrices have many equal-distance edges; the reversal distance is cost-blind and will rank ties arbitrarily.
- **The dip is the whole game.** If no sequence of simultaneous translocations with a tree dependency graph has a positive *combined* gain, the line is dead — and that is measurable on 3 instances.

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
- `LOCAL`: a *compound* move family (r simultaneous translocations whose dependency graph is a forest).
- `PERTURB`: the compound set applied without the gain criterion is a structured kick — compare to the double bridge at matched move count.
- `DECOMP`: the dependency graph decides which translocations can be combined at all.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].* `mechanism`. The whole algorithm (exact sorting distance) is a metric, not an optimiser; the mechanism is the graph of *which moves commute*, which is what allows the compound move.

## 9. Unverified background

*The following is textbook knowledge that was **not** fetched this session. No numbers, no page references, no DOIs.*

- `[LIT-UNVERIFIED]` Sorting by reversals on **signed** permutations has a polynomial exact algorithm based on the breakpoint graph and cycle decomposition (Bafna–Pevzner; Hannenhalli–Pevzner).
- `[LIT-UNVERIFIED]` Sorting by reversals on **unsigned** permutations is NP-hard (Caprara); the breakpoint distance remains a lower bound and constant-factor approximations exist (Kececioglu–Sankoff; Christie).
- `[LIT-UNVERIFIED]` The breakpoint graph is the standard data structure: one vertex per gene-end, one black edge per adjacency in each genome, one gray edge per shared gene; the cycle/count structure bounds the number of reversals.
- `[LIT-UNVERIFIED]` Double-cut-and-join (DCJ) distance generalises reversals and translocations with a closed form (Yancopoulos–Attie–Friedberg).
- `[LIT-UNVERIFIED]` "2-opt is a reversal of a segment" is a known observation in the TSP heuristics literature.

None of these was used as evidence for a claim in §1–§8; they are listed so a successor knows what to verify first (in particular, the exact statement of breakpoint distance and whether a polynomial exact algorithm exists for *unsigned* sorting, which determines whether (c) is usable at all).

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].* Inside LKH: a compound move in the `LOCAL` loop, which means `SRC/` work — expensive, and the programme's record says local-rule work inside LKH is the closed line. Outside: a post-descent "dip search" stage that takes an LKH local optimum, enumerates dependent translocation sets, accepts one whose dip-then-recover is profitable, and restarts LKH from the result. The outside version is the one to propose.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted: a dip-accepting compound translocation search applied once to an LKH 60 s optimum improves the cost on **10–30 %** of runs by **> 0.1 %**, and < 0.5 % overall. Falsified if 0/6 dev instances show a positive dip on any enumerated set. The gain comes from *fewer trials* (less budget spent recovering from single-move traps) — standard LKH already accepts uphill kicks, so the advantage must be **structure** (a guaranteed-valid multi-move whose total is positive), not uphill motion per se.

## 12. Expected cost

*Evidence in this section: [HYP].* `O(n^{r})` for r ≤ 3 with pruning; at n = 1 000 and r = 3 with candidate lists, `O(n · c²)` per pass ≈ 10^5 evaluations, milliseconds. The dip evaluation (descend from the dip) is the real cost: `O(n²)` per accepted dip.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.*

| item | value |
|---|---|
| instances | `eil101`, `pr1002`, `c1k` |
| incumbent | 2-opt + Or-opt local optimum (deterministic descent, `tsp/mathtools/local.py`) |
| operator | enumerate sets of 2 and 3 vertex-disjoint translocations with a forest dependency graph; for each set, apply, descend, keep the best |
| control | same number of **random** 3-translocation sets (matched evaluation count) and plain double-bridge kicks |
| success | the structured sets beat the random sets by > 0.5 % of tour cost on ≥ 2/3 instances, and beat double-bridge at matched evaluations on at least one |
| cost | ≤ 30 CPU-minutes |

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* The programme's records: E4-RE-002 (3–6 cycles, ≤ 3 simultaneous exchanges needed), E5-A6-002 (dependency graph treewidth 0–1), E5-A5-001 (coarse reordering never improves a 2-opt optimum). All three are about the **single** exchange; none enumerated *sets* of distinct translocations with a validity graph. That is the novelty claim, and it is a claim about our records only. External literature on sorting by reversals for TSP was not fetched.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Every structured set's dip is never recovered ⇒ the wall argument in §3 is empirically absolute at n ≥ 100; kill.
2. Enumerated sets are dominated by single translocations that LKH's Or-opt already finds ⇒ no residual; kill.
3. Distances are Minkowski-metric, so any translocation set has a positive dip proportional to the number of moved blocks, making the total never positive at a 2-opt/Or-opt optimum. This is the *most likely* failure and is exactly what the experiment tests first.
