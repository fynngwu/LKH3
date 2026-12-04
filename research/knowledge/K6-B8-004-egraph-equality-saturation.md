# K6-B8-004 — E-graphs / equality saturation as a compact plateau representation for tours

- **Domain:** compilers / term rewriting
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (production in compilers, absent in TSP)
- **Modules:** COMPRESS, GLOBAL
- **Scores:** gain=2 match=2 scope=3 overhead=4 difficulty=5 maturity=3 novelty=5 cheap=2 → priority=5
  (gain2+match2+maturity3+cheap2+novelty5 = 14; overhead 4 + difficulty 5 = 9; 14 − 9 = **5**)
- **Sources (fetched 2026-12-04):**
  - https://arxiv.org/abs/2004.03082 — *egg: Fast and Extensible Equality Saturation* (Willsey, Nandi, Wang, Flatt, Tatlock, Panchekha), POPL 2021; abstract fetched: e-graphs represent a congruence relation over expressions; the paper introduces **rebuilding** (amortised invariant restoration) and **e-class analyses**.
  - https://raw.githubusercontent.com/egraphs-good/egg/main/CITATION.bib — bibliographic record: Proc. ACM Program. Lang. 5(POPL), article 23, DOI 10.1145/3434304.
  - https://raw.githubusercontent.com/egraphs-good/egg/main/README.md — "egg is a library for e-graphs and equality saturation", Rust, version 0.11.0 shown in `Cargo.toml` snippet.
  - https://api.github.com/repos/egraphs-good/egg — licence **MIT**, language Rust, default branch `main`.
  - https://egraphs-good.github.io/ — project page: "An e-graph compactly represents many equivalent programs", egg vs egglog (Datalog-based) distinction.

## 1. Origin problem and history
[LIT] E-graphs store **sets of equivalent terms**: the fetched egg abstract says an
e-graph "efficiently represents a congruence relation over many expressions" and that
they "were originally developed in the late 1970s for use in automated theorem provers";
the fetched project page says an e-graph "compactly represents many equivalent programs".
[LIT] The `egg` paper's own contributions, per the fetched abstract, are **rebuilding**
("a new amortized invariant restoration technique", restoring congruence invariants after
rewrites break them) and **e-class analyses** (domain analyses attached to e-classes) —
both implemented in the egg library (Rust, MIT per registry).
[LIT-UNVERIFIED] The Nelson–Oppen congruence-closure origin and the =TLA ILP
specialisation (Reid & Demaine) were **not** fetched this session; no IDs or numbers are
cited for them. Equality saturation explores all
rewrites in parallel and is then extracted by a cost function (a minimal-cost DAG over
e-nodes). It displaced naive "rewrite until fixpoint, then extract" because the latter
commits to a rewrite order and loses the combinatorial frontier.

## 2. Core mechanism and data structure
TSP-specific analogue developed here (nothing in the literature applies dots; this is
the route's construction):

- **E-class = the plateau component.** For a move family `F`, define the graph `G_F`
  on `L_θ = {T : c(T) ≤ θ}` with an edge for each move of `F` with **exactly zero**
  gain. An e-class is a connected component of `G_F`. This is *exactly* the object the
  programme already measures (`E5-A7-001`), so the e-graph adds no representation
  unless it repairs the measured defect: `G_{2-opt}` is **not** the whole plateau
  (two optima 3 edges apart, not 2-opt-zero-gain-connected; `G_{Or-opt}` merges them).
  So the e-graph's first honest content is the *union* of unions: take
  `G_{2-opt} ∪ G_{Or-opt}` with the union-find of the e-graph (O(α) per merge) — and
  that union is exactly what `E5-A7-001` already tabulates per family. **The e-graph is
  the right data structure for a family*choice* (it makes the family monotonicity of
  `E5-A7-001` clause 3 a lattice statement), and the wrong data structure for the cost
  plateau itself, which does not need congruence — only union-find.**
- **Rewrite rules** are the zero-gain moves; **extraction** is "pick a representative
  with the best secondary objective" (e.g. maximal common edges with the incumbent, or
  min distance to the next kick target). That extraction is the only novel part.
- **Congruence** (the e-graph's real power) requires subterms shared between
  expressions. A tour has a *single* expression (the cycle), so congruence never
  fires: a 2-opt on positions `(i, j)` is a different subterm pair for every `(i, j)`.
  This is the structural kill argument, made precise below.

## 3. Why it wins
In compilers, the win is that a rewrite `f(x) → g(x)` need not be applied at a
particular place: all places are tried at once in the e-graph, so the search does not
pay the branching factor on order. In TSP the branching factor is over **which move**,
which is not a congruence but a lexicographic choice; trying "all positions at once"
is what an exhaustive 2-opt scan already does (O(n²) with a cheap gain formula). So the
mechanism has no unused structure to exploit.

## 4. Complexity
Union-find over components: O(α(|L_θ|)); enumerating zero-gain moves: O(n²) per tour,
O(|L_θ|·n²) for the whole level — the census at n ≤ 9 in `E5-A7-001` is already this.
E-graph representation of all tours in one class would need submaps per port pair,
which is the union-find with extra constants; no asymptotic gain.

## 5. Implementations
[LIT] **egg** (github.com/egraphs-good/egg): "flexible, high-performance e-graph library",
Rust, **MIT** licence (fetched registry record `license.key = mit`), default branch
`main`. Fetched README: added as a crate (`egg = "0.11.0"` in `Cargo.toml`), timing via
the `Quanta` clock by default (optional `std`-only build), `cargo test` for tests, and a
documented benchmarking hook (`EGG_BENCH_CSV`). Its tests (`lambda.rs`, `math.rs`,
`prop.rs`) are lambda-calculus partial evaluation, real arithmetic and propositional
theorem proving — i.e. term-rewriting domains, not geometric ones.
[LIT] **egglog** (github.com/egraphs-good/egglog): the Datalog-based successor named on
the fetched project page; not fetched in detail.
[LIT-UNVERIFIED] `tensat` and =TLA (Reid & Demaine, Steiner-tree ILP specialisation of
the e-graph): neither page was fetched (`github.com/eqsat-benchmark-data/...` returned
HTTP 404 this session); no licence or capability claim is made for them here.
[Verdict unchanged] Not the right tool via its API: only the union-find skeleton applies,
and `mathtools` already has the census in `tsp/routes/r5_a7/zero_gain.py`.

## 6. Preconditions and known limitations
(1) Rewrites must be *sound equalities* — in TSP only exact-zero-gain moves are
equalities, and at near-zero-gain levels (the measured plateau, `E4-RE-002`) there are
no exact equalities, only "cost ≤ θ ± ε" (not an equivalence relation under transitivity
unless step costs are augmented — see the band-automaton note K6-B8-010). (2) The term
language must be shared: fails (§2). (3) Extraction needs a total cost; the cost
function is *constant* on the e-class, so extraction degenerates to a secondary
objective.

## 7. TSP sub-problem match
`COMPRESS` (represent a region of tour space compactly) and `GLOBAL` (iterate to
fixpoint). Computes: components of `G_F` and a canonical representative per component.
Useful only as the bookkeeping layer for a plateau-walking operator.

## 8. Transfer: whole algorithm or mechanism only
`analogy-only`. Survives: the union-find-over-moves bookkeeping and the *extraction*
idea (a secondary objective over a plateau class). Does not survive: congruence
closure, subterm sharing, and "rewrite order is the bottleneck".

## 9. Target instance families
Clustered / symmetric instances, where the optimum level is not a single tour
(`E5-A7-001`: multiplicity in the symmetric family, `n=8` four optima, `n=9` two to
four). Generic instances have a **unique** optimum on all 30 sampled cases, so their
plateau class has size 1 and is trivially extracted.

## 10. Integration with LKH or our stack
None direct. A *degenerate* version can be integrated: after a trial, run a bounded
zero-gain Or-opt sweep (not 2-opt alone, because `E5-A7-001` says Or-opt is the
connective family) and store the component representative in the tour file for the next
trial. That is `E5-A7-002`'s zero-gain exit, already measured as a *worse* escape than a
random kick (`P(same)` 0.55 vs 0.12 at γ=1).

## 11. Expected gain and its source
[HYP] Direction: replaces the random kick by a canonical plateau representative — the
measured prior says it is *worse* as an escape; the only possible gain is cost-free
*diversification* when several trials must be distinguished cheaply. Bracket:
≤ 0.1 %; falsified if plateau-representative restarts do not reduce duplicate trials by ≥ 5 %.
Reference: `E5-A7-002` already gives P(same outcome) = 0.553 for the zero-gain operator,
so the burden is high.

## 12. Expected cost
Zero-gain sweep O(n²) per trial, memory O(n) for the orbit. Constant modest, but the
expected benefit is zero-to-negative given E5-A7-002.

## 13. Minimal falsifiable experiment
Use existing data: `E5-A7-002` already contains the decisive table (zero_gain vs
double_bridge, 200 seeds × γ). No new CPU needed. If run: 3 dev instances, one
control = double bridge at equal move count, threshold = P(return) ≤ 0.30 at γ = 3.

## 14. Prior TSP attempts
`E5-A7-001` (plateau not zero-gain connected; Or-opt is the connective family),
`E5-A7-002` (zero-gain exit is worse than a kick), `E5-A7-003` (single cost level at
n ≤ 9). The programme's own census already implements the union-find of the e-graph.
No e-graph implementation was found in `research/` or `tsp/`.

## 15. Risks and kill criteria
1. Congruence never fires (§2) → the e-graph is an inefficient union-find. Kill.
2. Zero-gain classes are singletons at realistic `n` → nothing to extract (`E5-A7-003`).
   Kill.
3. The secondary objective (max common edges with the incumbent) reproduces the
   incumbent → the "diversification" is anti-functional (`E5-A7-002` P(same) 0.553).
   Kill.
