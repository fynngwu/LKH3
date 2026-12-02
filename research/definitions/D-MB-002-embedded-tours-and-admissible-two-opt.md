# D-MB-002 — Labelled planar tours, segment contacts, and admissible 2-opt

- **Type:** Definition
- **Route:** M-B
- **Owner:** math-geom (Round 3)
- **Date:** 2026-12-02
- **Status:** proof-attempt (definitions fixed; convention checks pending V)
- **Strength:** proof-sketch
- **Provenance:** [LITERATURE: Brodowsky, Hougardy & Zhong, *The Approximation Ratio of the k-Opt Heuristic for the Euclidean Traveling Salesman Problem*, arXiv:2109.00069v2, §2, <https://arxiv.org/html/2109.00069v2#S2>; TSPLIB FAQ <https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSPFAQ.html>]. Label/coordinate conventions made explicit here.
- **Review:** unreviewed
- **Dependencies:** Supersedes the tour, geometry and 2-opt vocabulary of [D-MB-001](D-MB-001-euclidean-tour-crossing-lens-lune.md); no lune or tour-containment claim is used.

## Statement

Use the complete simple undirected graph on labels $V$, $|V|=n\ge3$, and a placement $p:V\to\mathbb R^2$, not necessarily injective. Write $ab=\{a,b\}$, $[a,b]=[p_a,p_b]$ for the **closed** segment (a singleton when $p_a=p_b$), and $|ab|=\|p_a-p_b\|_2$. Edges are *label-disjoint* if their endpoint labels are distinct, even if some endpoint coordinates coincide.

A tour $T$ is a Hamiltonian cycle, identified by its $n$ undirected edges (rotations and reversals are the same tour). Its cost for symmetric weights $w$ is $c_w(T)=\sum_{e\in T}w(e)$. $c$ uses exact lengths, and $c_h$ uses $q_h(r)=h\lfloor r/h+1/2\rfloor$ edge by edge, for $h>0$ (half up; `EUC_2D` at $h=1$, otherwise $h$ times `EUC_2D` evaluated on positions scaled by $1/h$). There is no triangle-inequality assumption on $q_h$. With repeated coordinates the exact length is a pseudometric on labels; it is Euclidean on positions.

For two nonzero, label-disjoint segments, a **proper crossing** is an intersection of different supporting lines with the intersection strictly interior to both segments. A **noncollinear T-junction** has one endpoint at an interior point of the other segment. A **common-coordinate endpoint contact** may occur on the same or on different supporting lines; the touching labels are different. A **collinear overlap** has positive length; collinear single-point contact is not overlap. A **zero-edge contact** occurs when the position of a zero-length edge belongs to the other closed segment. In this block *proper-crossing-free* asserts only absence of proper crossings. A *simple polygonal tour* has distinct positions, no contacts between nonadjacent edges, and no intersection between adjacent segments beyond their common endpoint.

A **2-opt neighbour** is a different Hamiltonian cycle obtained by replacing two edges of the tour by two others. The two removed edges must be label-disjoint; for an orientation with cyclic order $a,b,\ldots,c,d,\ldots$, the one admissible nontrivial matching is $ac,bd$. The **gain** is removed minus inserted weight, so positive is improvement. **2-opt-local** means every admissible gain is $\le0$ (ties allowed).

## Assumptions

Exact real lengths unless $q_h$ is explicitly used; no general-position assumption. The graph is complete, so no candidate-set, obstacle, prescribed orientation or other constraint restricts insertion.

## Motivation

Separate abstract tour feasibility from the planar drawing and from distance quantization. In particular, disjoint labels do not rule out a contact, and absence of proper crossings is weaker than simplicity.

## Derivation

Deleting adjacent tour edges would leave only the old way to reconnect their three labels: the common label, now isolated, needs both old neighbours to restore all three degrees. Deleting $ab,cd$ with the stated order leaves paths $b\ldots c$ and $d\ldots a$. Restoring $ab,cd$ is trivial, $ac,bd$ joins the two paths into one cycle, and $ad,bc$ joins each path to itself (or tries to add a duplicate edge to a one-edge path). There is no other degree-restoring matching on the four endpoints.

## Evidence

The convention for the single exchange is also given in the cited paper's §2, which assumes distinct point positions. The [official FAQ](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSPFAQ.html) specifies the half-away-from-zero rule for `nint`; the local [LKH implementation](../../vendor/lkh3-official/SRC/Distance.c#L56-L60) applies it to nonnegative scaled lengths (floating-point code, not an exact-arithmetic certificate).

## Counterexamples

Rounded triangle inequality need not hold even on the integer lattice: $(0,0),(1,1),(2,2)$ have successive rounded distances $1,1$, but rounded end-to-end distance $3$. [X-MB-001](../counterexamples/X-MB-001-noncrossing-not-two-opt.md) separates simplicity from absence of proper crossings; [X-MB-002](../counterexamples/X-MB-002-rounded-unique-crossing.md) separates exact from rounded optimal tours.

## Status

2026-12-02: definitions stated and the admissibility argument written in full; no unresolved proof step identified, formal V review pending.

## Dependencies

The cited sources support the classical convention and rounding rule. The graph proof above is self-contained; [D-MB-001](D-MB-001-euclidean-tour-crossing-lens-lune.md) is historical, not a premise.

## Implications

Geometry may compare both alternative endpoint matchings, but checking 2-opt-locality requires testing only the one permitted by the cyclic order. The contact vocabulary gives separate statements even for degenerate placements.

## Open Questions

As a convention regression, exhaust the two removal-edge orientations for noninjective placements in a $2\times2$ grid and check contact/gain signs with a second exact engine.

## Review Notes

Pending V; check the one-edge-path case and the half-up convention against the sources.
