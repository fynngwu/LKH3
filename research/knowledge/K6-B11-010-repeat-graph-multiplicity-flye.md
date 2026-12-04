# K6-B11-010 — Repeat-graph view of a tour (Flye) vs the alternating-cycle view of E5-A6-002

- **Domain:** bioinformatics (long-read genome assembly; repeat graphs)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (Flye, version 2.9.7 per its README)
- **Modules:** DECOMP, CAND
- **Scores:** gain=2 match=3 scope=3 overhead=2 difficulty=3 maturity=4 novelty=3 cheap=3 → priority = 2+3+4+3+3 −2 −3 = **+10**
- **Sources:**
  - https://raw.githubusercontent.com/fenderglass/Flye/master/README.md — "Flye is using a **repeat graph** as the core data structure. Compared to de Bruijn graphs … repeat graphs are built using approximate sequence matches"; "The edges of a repeat graph represent the genomic sequence, and **nodes define the junctions**. Each edge is classified as unique or repetitive. **The genome traverses the graph (in an unknown way), so each unique edge appears exactly once in this traversal.**"; "Flye is distributed under a BSD license. See the LICENSE file for details" (license *body* not read this session). Supported §2, §3, §5.

## 1. Origin problem and history

*Evidence in this section: [LIT].*
Assembling a genome from long reads is the following problem: find a *single path* through a graph in which some edges are **unique** (must appear exactly once) and some are **repetitive** (may appear many times). Flye's repeat graph is built for exactly this, and its README states the traversal constraint in one sentence. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT] for the object; the tour analogy is [HYP].*

The object: a graph with an edge classification (unique / repetitive) and a traversal that must use every unique edge exactly once, repeating the repetitive edges as needed, minimising sequence loss. The TSP has a literal analogue:

| assembly | TSP |
|---|---|
| unique edge, must be traversed exactly once | **must-visit city** (every city) — degenerate in TSP |
| repetitive edge | (no analogue in the tour itself) |
| junction node | ... |

The mapping is *not* city → unique edge, because every city must be visited exactly once, which makes the constraint vacuous. The mapping that survives is **instance-level**: cluster the cities by a criterion and count how many times each cluster's "portal" edges are used. The TSP tour must use exactly two edges at each city, so a *cut* between two clusters is crossed an even number of times, and the number of crossings is the number of segments the tour makes inside each cluster. In the repeat-graph language, a cluster with `c` crossings is traversed as `c/2` sub-paths, and the question "which sub-paths must be linked" is the assembly's traversal question.

**This is a real, checkable correspondence**: the *contracted* tour on clusters, with multiplicity, is a cyclic sequence of cluster visits; its "repeat structure" is the multiplicity vector plus the portal pairing. E4-RE-002 and E5-A5-001 already studied the *reordering* of the contracted tour; this record studies its *multiplicity structure* (how many sub-paths each cluster is entered/exited), which is a different invariant.

## 3. Why it wins

*Evidence in this section: [HYP].*
The reason to look at it: the multiplicity structure is exactly the thing a coarse reordering move (E5-A5-001) holds fixed. A tour that enters a cluster in 3 separate sub-paths cannot be fixed by permuting the cluster blocks — it needs a *re-pairing of ports* (which portal is linked to which). The assembly literature's "unitig/scaffold" language is the mature vocabulary for "which ends get linked". **Why over |E|?** The multiplicity vector is a per-cluster vector, not a count of tour edges; and the portal pairing is a set of decisions, not a scalar. But note the prior: E5-A5-001's exact census at n ≤ 10 found that reordering never improved and that residual error was fine-scale; a *re-pairing* move is fine-scale by construction, so it is closer to the 3-opt family than to a coarse one, and the honest prediction is that it duplicates Or-opt/2-opt.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* Contracted tour: `O(n)`. Portal pairing per cluster with `2q` ports is `O(q)` greedy / `O(q²)` exact per cluster; in practice `q` is the number of crossings, small for good tours.

## 5. Implementations

*Evidence in this section: [LIT].* Flye is a full assembly pipeline (C++/Python, version 2.9.7) that **cannot be used as a library stage** for this idea; its README states "BSD license" with the licence body **not read**. The idea is implementable in ~80 lines from a partition plus a tour.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
- Requires a *good partition*, which K6-B11-001 showed is itself the hard part.
- The portal-pairing move space overlaps the standard Or-opt space; if the overlap is total, no novelty remains.
- Nothing about error correction (Flye's other half) transfers.

## 7. TSP sub-problem match

`DECOMP` (multiplicity vector as a description of how a partition is used), `CAND` (portal re-pairing restricted to within-cluster repairs).

## 8. Transfer: whole algorithm or mechanism only

`analogy-only` → possibly `mechanism` after the experiment in §13. As written, this record is a *vocabulary* transfer, and the programme should treat vocabulary transfers with suspicion.

## 9. Target instance families

*Evidence in this section: [HYP].* Clustered instances where the tour enters a cluster several times (checkable cheaply: count maximal runs per cluster in the reference tour — a measurement S1 could produce at zero cost).

## 10. Integration with LKH or our stack

Post-processing on a tour + partition; same JSON interface as K6-B11-001.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted **< 0.3 %**; falsified at < 0.1 %. The gain could only come from *better tours* on the small share of clusters where the tour enters more than twice — a rare configuration in good tours on clustered data.

## 12. Expected cost

*Evidence in this section: [HYP].* Negligible (`O(n)` per pass).

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.* On `c1k` and `fl1400`-like clustered instances: for the reference tour, compute the per-cluster entry multiplicity `m_c`; if `max_c m_c ≤ 2` the object is empty and the record is dead at zero cost. If some `m_c > 2`, try portal re-pairing within those clusters and measure whether it duplicates Or-opt (it will if the move improves at all). Threshold: any strict improvement must be **not** reproducible by Or-opt on the same tour.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Searched records: "repeat graph", "unitig", "assembly": none. The multiplicity question overlaps `E5-A5-001`'s "cluster split over several runs" description but was never measured.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. `max_c m_c ≤ 2` on all dev clustered instances ⇒ object empty; kill at zero cost.
2. Move duplicates Or-opt ⇒ no novelty.
3. Vocabulary transfer without a mechanism (the programme's most frequent waste) ⇒ treated as analogy-only unless §13 finds a non-duplicating improvement.
