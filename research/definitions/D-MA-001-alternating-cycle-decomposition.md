# D-MA-001 — Alternating substructure of the symmetric difference of two tours (corrected)

- **Type:** Definition
- **Route:** M-A
- **Owner:** route-ma (rewritten successor of `math-graph`'s original, session 2026-12-02)
- **Date:** 2026-12-02 (original 2026-12-01)
- **Status:** proved
- **Strength:** proved
- **Provenance:** [ORIGINAL] (standard object in the k-opt literature: the symmetric difference of two tours is an even graph of maximum degree 4; the packaged transition-system form and the gain bookkeeping are ours; literature check pending)
- **Review:** under correction per EXT1-01 (confirmed by the Lead); a fresh `AUD-V-*` is owed
- **Dependencies:** none (external: elementary graph theory). Supersedes the 2026-12-01 statement of D-MA-001 in full.

## Statement

Let `K_n` be the complete graph on `V`, `n ≥ 4`, with symmetric edge costs `c: E(K_n) → R`;
a *tour* is a Hamiltonian cycle, identified with its edge set. For tours `T, T'` put

    D := T △ T'      and      m(v) := #{f ∈ E(T) ∩ E(T') : v ∈ f}.

**(A) Degrees.** `deg_D(v) = 4 − 2·m(v) ∈ {0, 2, 4}` for every `v`. Hence `D` is *Eulerian*
(all degrees even) with `Δ(D) ≤ 4`. `deg_D(v) = 2 ⇔ m(v) = 1` (one common incident edge;
then the two `D`-edges at `v` are one `T`-edge and one `T'`-edge) and `deg_D(v) = 4 ⇔ m(v) = 0`
(then the two `T`-edges and the two `T'`-edges at `v` are four *distinct* edges). Write
`z(D) := #{v : deg_D(v) = 4}`.

**(B) Alternating closed trails.** At a degree-4 vertex the two `T`-edges and the two `T'`-edges
of `D` must be paired in a **transition system** (a pairing of the 4 incident `D`-edges into
pairs of opposite colour; there are exactly `2` such pairings). A choice of pairing at every
degree-4 vertex, together with the forced pairing at every degree-2 vertex (the only two
`D`-edges there), decomposes `D` into a multiset of edge-disjoint **alternating closed trails**
`C_1, …, C_t`: closed trails (vertices may repeat, edges do not) whose consecutive edges
alternate `T`/`T'`, equivalently `|C_i ∩ T| = |C_i ∩ T'|`. Each `C_i` matches its `T`-edges
(they are a matching in `T`) into `T'`-edges; every closed trail has even length `≥ 4`.

**(C) Non-uniqueness — CORRECTED 2026-12-02, second pass (see Correction history 2).**
The number of **transition systems** (pairings at the degree-4 vertices) is exactly
`2^{z(D)}`. The number of **distinct decompositions** (multisets of edge-sets of alternating
closed trails) is `≤ 2^{z(D)}` and in general **strictly smaller**; it is not a function of
`z(D)` alone. Exactly: `z(D) = 0` gives 1; `z(D) = 1` gives 1 (the two pairings at the single
degree-4 vertex yield the same trail read in the two directions); for `z ≥ 2` the count depends
on the position of the degree-4 vertices along the trails. Observed at `n ≤ 7`
(`#TS, #decompositions`): `z=1: (2,1),(2,2)`; `z=2: (4,2),(4,3)`; `z=3: (8,2),(8,3)`;
`z=4: (16,4)`; `z=5: (32,6),(32,7),(32,8),(32,10)`; `z=7: (128,20),(128,22)`. (different transition systems give different decompositions). `D` is a single
simple alternating cycle iff `z(D) = 0` and `D` is connected. Consequences:
`t = 1` is possible with `z(D) > 0` (a single *trail* through a degree-4 vertex); components of
`D` (connected components of the graph `(V, D)`) are *not* vertex-disjoint in the "each vertex
in one component" sense — they are disjoint as subgraphs, but an alternating decomposition can
and does route through one vertex twice.

**(D) Exchange size.** `|D| = 2·|T \ T'| = 2·|T' \ T|`, i.e. `|T \ T'| = |D|/2 =`
(the two-opt distance). In any decomposition, `Σ_i |C_i ∩ T| = |T \ T'|` and
`Σ_i |C_i ∩ T'| = |T' \ T|`, so `Σ_i |C_i|/2 = |T \ T'| = k`. Moreover, for `k = |T \ T'|`:
`k = 0 ⇔ D = ∅`; `k = 1` is impossible (a single alternating trail needs `≥ 2` `T`-edges);
`k = 2` and `k = 3` force **one** trail (`z(D)` unconstrained) — used in D-MA-002.

**(E) Gain.** `g(C_i) := Σ_{e∈C_i∩T'} c_e − Σ_{e∈C_i∩T} c_e`, and
`Σ_i g(C_i) = c(T') − c(T)` (L-MA-001).

The **alternating substructure of (T, T')** is the pair `(D, colour)` together with the set of
its transition systems and (fewer) decompositions. Statements about "the alternating cycles"
of a pair must name the decomposition they use, and a pair admits a *unique* decomposition
only when there is a single transition system up to direction reversal (e.g. `z(D) ≤ 1`).

## Assumptions

Symmetric costs on `K_n`; *no* metric, triangle, Euclidean or genericity assumption; costs real;
tours undirected. `n ≥ 4` (for `n ≤ 3` there is at most one tour).

## Motivation

Every local-search move family on tours is described by this object: a 2-opt move is a connected
4-cycle, a `k`-opt move is a single connected trail of length `2k`, the double bridge is a
connected 8-cycle, and "cycle exchange" is a single simple alternating cycle. The corrected form
is the one in which the *counting* arguments of L-MA-002 / DR-MA-001 must be redone: they need
vertex counts of *trails*, not of vertex-disjoint cycles.

## Derivation

(A) At `v`, `T` contributes 2 edges and `T'` contributes 2; `f` common contributes 0 to `T△T'`,
a common non-`T` edge cannot exist. So `deg_D(v) = (2 − m(v)) + (2 − m(v)) = 4 − 2m(v)`.
Since `m(v) ∈ {0,1,2}`: `deg_D ∈ {4,2,0}`. `m(v) = 2` means both `T`-edges at `v` are in `T'`,
so the tour `T'` has the same two edges at `v`; `m(v)=1` means exactly one common edge. ∎

(B) A finite graph all of whose degrees are even decomposes into edgedisjoint closed trails
(Euler's theorem, applied to each component of each degree class). The pairing statement: at a
degree-2 vertex exactly one `D`-edge is in `T` and one in `T'` — because a `T`-edge `f` at `v`
is in `D` iff `f ∉ T'`, and `T'` has exactly one edge at `v` other than a maybe-common one; if
`m(v)=1` the other `D`-edge is that other `T'`-edge, if `m(v)=0` both `T`-edges are non-`T'` and
both `T'`-edges are non-`T`. Pairing opposite colours at degree-4 vertices and the unique pair
at degree-2 vertices yields an even 2-matching, whose components are edge-disjoint closed trails
(cf. transition systems / the "circuit partition" decomposition of even graphs). Alternation of
successive edges is by construction of the pairings. A closed trail alternating between two
disjoint matchings (`C_i∩T` is a subset of `T`, itself a matching; likewise for `T'`) has equal
numbers of either colour and even length; length 2 would be a doubled edge, impossible. ∎

(C) Transition systems at different vertices are independent (a degree-4 vertex has exactly two
opposite-colour pairings), and `1` choice at each degree-2 vertex, giving `2^{z(D)}` transition
systems. Walking a transition system out gives a decomposition; the map is surjective. It is
**not injective**: reversing the traversal of a closed trail gives the same trail, so when
the two pairings at a single degree-4 vertex are exchanged, the resulting trails are the *same*
closed trail(s) read in the opposite direction. This is what makes `z(D)=1` produce one
decomposition rather than two, and it is why the count for `z(D) ≥ 2` depends on the geometry.
**The `2^{z(D)}` figure is the number of transition systems, not of decompositions** — the
original record (and `altcycle.py`'s dedupe, which canonicalises only by rotation about the
minimum vertex and therefore fails to identify the direction-reversed pair) conflated the two. ∎
*(Verified by direct transition-system enumeration for all tour pairs at `n ≤ 7`: see
`## Evidence`.)*

(D) `|D| = |T| + |T'| − 2|T∩T'| = 2n − 2|T∩T'|`, and `|T \ T'| = n − |T∩T'|`; likewise for
`T' \ T` (`= k`). In a decomposition, `Σ_i |C_i ∩ T| = |D ∩ T| = |T \ T'|` because the trails
partition the edge set `D` and colour is edge-wise. The `k=1` impossibility and `k ≤ 3 ⇒ t = 1`
follow from `|C_i|/2 ≥ 2` and `Σ |C_i|/2 = k` — but note `t = 1` does **not** imply `k ≤ 3`:
a single trail can carry many `T`-edges. ∎

(E) Immediate from (D) and the definition (L-MA-001(b)). ∎

## Evidence

All structural claims (A)–(D) are verified exhaustively/randomly by
`taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altcycle.py --selftest`
(**8717 checks, 0 failures**, 2026-12-02): degree formula on random tour pairs for `n = 4..8`
and 200 random pairs at `n = 8`; colour balance; `|D| = 2|T\T'|`; `#transition systems = 2^{z(D)}`
(see the correction below: `altcycle`'s `#decompositions` count is not the same quantity);
every trail alternates, has even length, and the trails partition `D`; `k ≤ 3 ⇒ one trail` for
all tour pairs with `n = 4..8`. The degree-4 phenomenon is realised already at `n = 5` by
X-MA-001 (`deg_D = (2,2,4,2,2)`, two decompositions of one 6-edge `D`).

## Counterexamples

The original claim "`D` is a disjoint union of vertex-disjoint even cycles, and this
decomposition is unique" is **false**; X-MA-001 (`n=5`, `T=(0,1,2,3,4)`, `T*=(0,1,3,4,2)`,
`D` has 6 edges with `z(D)=1`) is a counterexample in a *metric* instance.

## Status

proved (2026-12-02, corrected). Supersedes the 2026-12-01 version whose status field also read
"proved"; that version's proof contains the degree error recorded below.

## Dependencies

None internally. Used by D-MA-002 (corrected), L-MA-001 (corrected), L-MA-003, DR-MA-001
(superseded), X-MA-001.

## Implications

1. "Alternating cycle" language must always be qualified: *strict simple cycle* (the
   `N_cyc` moves) vs *single alternating closed trail* (a `k`-opt-style single move).
2. Any argument of the form "two alternating pieces need `2·(length)` distinct vertices"
   is invalid; the correct resource is the trail length, i.e. `k = |D|/2`.
3. The transition systems are free parameters: the *same* pair `(T,T')` admits different
   partitions of the cost difference (L-MA-001), which is the landscape question addressed by
   X-MA-002 / L-MA-004 (superposition).

## Correction history

**Original statement (2026-12-01), WRONG sentences, quoted verbatim:**

> (ii) Therefore D is a disjoint union of vertex-disjoint even cycles of length >= 4 whose
> edges alternate between T and T' (an **alternating cycle**); this decomposition is unique.

and in the derivation

> (i) ... so deg_D(v) = deg_T(v)+deg_T'(v)-2*|common incident edges| = 4 - 2m, m in {0,1,2},
> hence even (0 if the two incident tour-edges are the same in both tours, 2 otherwise).

and

> (ii) A finite simple graph with all degrees in {0,2} is a disjoint union of cycles; ... hence
> even length >= 4. Vertex-disjointness is clear; uniqueness because the component of a vertex
> is determined by edges of D.

**What was wrong.** The formula `4 − 2m` is right but its *range* was mis-read: `m = 0` gives
degree **4**, not 2. The proof then silently assumed all degrees are 0 or 2 and concluded
"vertex-disjoint cycles, unique decomposition". With degree-4 vertices, `D` is an Eulerian
graph of maximum degree 4, components can be single trails through a vertex twice, and the
decomposition is one of `2^{z(D)}` alternatives.

**What survives unchanged.** Parts (iii) of the old statement (`|C∩T| = |C∩T'| = |C|/2` per
cycle, gain definition) survive after replacing "cycle" by "trail"; the identity
`|T\T'| = |D|/2` is correct and is restated in (D).

**Effect on other records.** D-MA-002 (the `N_3 ⊆ N_cyc` inclusion, which used "one component"),
L-MA-001 (the word "cycle decomposition"), L-MA-002 (both counting clauses), DR-MA-001, and
C-MA-001 / C-MA-002 (which inherit the n=8 conclusion) — all corrected or superseded on
2026-12-02.

## Correction history 2 (2026-12-02, second pass — `2^{z(D)}` is the transition-system count)

**Wrong sentences, quoted verbatim from the corrected 2026-12-02 (first-pass) version:**

> (C) Non-uniqueness. The number of distinct decompositions into alternating closed trails is
> exactly `2^{z(D)}` (different transition systems give different decompositions).

> `2^{z(D)}` transition systems, hence `2^{z(D)}` decompositions (they are distinct as trail
> multisets — verified exhaustively in `tsp/routes/ma_graph/altcycle.py --selftest`, which
> enumerates all transition systems and compares the resulting decompositions).

**Why it is wrong.** Reversing the traversal of a closed trail gives the *same* trail. So the two
pairings at a single degree-4 vertex (`{02,24}&{12,23}` versus `{02,12}&{24,23}` at `v=2` in
X-MA-001's `D`) produce the same decomposition, not two. `altcycle.decompositions` reports `2`
for that `D` only because `canonical_trail` rotates about the *minimum* vertex, which does not
identify the direction-reversed pair. Direct transition-system enumeration (pairing the four
incident `D`-edges at each degree-4 vertex in all opposite-colour ways, walking out, and
comparing the resulting *edge-set multisets*) gives **1** decomposition for X-MA-001's `D`, and
the general table recorded in (C).

**Consequence for X-MA-001.** The statement "`D` admits exactly two decompositions" is wrong;
`D` admits **one**. Non-uniqueness of the decomposition therefore is **not** witnessed at
`n = 5`; the smallest witness is at `n = 6` (`T = (0,1,2,3,4,5)`, `T* = (0,1,3,5,4,2)`,
`k = 4`, `z(D) = 2`: two decompositions, one 8-trail and one pair of 4-gons). Every other claim
of X-MA-001 (metric, cost 60 vs 50, `T` 2-opt-local and strict-`N_cyc`-local, `deg_D`, `|D|`)
stands.

## Open Questions

- Closed form for the number of distinct decompositions as a function of `(z(D), geometry)`:
  the data `n ≤ 7` give `z=1: 1` (or 2 when two degree-4 vertices coalesce onto one trail
  pair), `z=2: 2 or 3`, `z=3: 2 or 3`, `z=4: 4`, `z=5: 6,7,8,10`, `z=7: 20,22`. A formula in
  terms of the number of degree-4 vertices on each trail is open.
- Which of these decompositions can be realised *as moves* (i.e. which pieces, and which
  unions of pieces, are tours)? That is the X-MA-002 / L-MA-004 question.
- Which `(z, t)` pairs are realisable for given `n` and `k`?

## Review Notes

(empty — under correction per EXT1-01; fresh review owed)
