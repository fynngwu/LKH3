# Consultation C1 — Is there an accumulable algebra for compression loss?

## Advisor role prompt (binding)

你是一名经验丰富的数学研究导师，正在指导一名勤奋、具有较强计算和实验能力，但数学直觉与抽象能力有限的研究者。请认真分析当前研究问题及已经完成的工作。优先从最简单的具体案例出发，寻找被忽略的数学结构、不变量、对称性、代数关系或几何性质。如果问题难以直接解决，请尝试改变数学表示、引入新的变量、构造辅助问题，或者利用已知定理将复杂问题转化为更简单的问题。请明确指出现有推导中可能存在的错误、隐藏假设和无效研究方向。不需要给出大量宽泛的研究建议。优先提供少量但具有较高价值的数学洞察。如果可能，请给出一个可以手算的启发性案例，并展示如何将其推广为一般数学问题。最后，为研究执行者安排接下来三至五个具体研究动作，明确应该计算什么、证明什么、寻找什么反例，以及使用什么数学工具。请区分已经能够证明的结论、合理的猜想以及纯粹的探索性假设。

## Research Question

For a symmetric TSP instance on `n` cities with cost matrix `C`, and a set `F`
of edges that is extendable to a tour, define the **compression error**
`R(F) = min{c(S) : S a tour, F ⊆ S} − opt(C)`.
`R` is exactly what a coarsening algorithm loses when it *locks* / *compresses*
the variables in `F`. The engineering question is whether `R` admits an
**accumulable** representation — a per-constraint object whose combination gives
(or bounds) the joint loss, in the spirit of the Quadric Error Metric of mesh
simplification, where the error of collapsing an edge is the sum of two
per-vertex 4×4 quadrics and the sum is exact and incrementally updatable.

We can *compute* `R` exactly (see Tools); we cannot *compose* it. Every
composition rule we tried is false, and the data show a structure we do not
recognise.

## Mathematical Definitions

- `C` symmetric, integer or exact-real, zero diagonal; tours are undirected
  edge sets of size `n`; `c(S)` additive over edges; `K_n` complete.
- `R(F)`, `R(∅) = 0`; `F` ranges over degree-≤2 edge sets that are extendable.
- `R` is monotone and non-negative: `F ⊆ G ⇒ R(F) ≤ R(G)`.
- Pair interaction `I(e,f) = R({e,f}) − R(e) − R(f)`; note `max(R(e),R(f)) ≤ R({e,f})` by monotonicity.
- Normalised interaction position, for `Σ = R(e)+R(f) > max = max(R(e),R(f))`:
  `α(e,f) = (R({e,f}) − max) / (Σ − max) ∈ [0,∞)`. `α=0` bottleneck, `α=1` additive, `α>1` super-additive.
- Moebius coefficients `m(U) = Σ_{V ⊆ U} (−1)^{|U\V|} R(V)`, so `R(F) = Σ_{U⊆F} m(U)`; for `|U|=2`, `m({e,f}) = I(e,f)`.
- Structural fact we **proved and verified**: a tour visits a block `B` contiguously
  iff it contains some spanning path of `B` as an edge set; hence a partition into
  path blocks turns the compressed problem into an exact "two ports per
  supernode" TSP (a subset DP over blocks), and compression loses exactly
  `R(spanned paths)`. So the *computation* of a coarsened optimum is solved; only
  the *accumulation* of loss is open.

## Concrete Examples

**1. Manhattan rectangle.** `A(0,0), B(a,0), C(a,b), D(0,b)`, `L1` distance.
Three tours cost `2a+2b, 4a+2b, 2a+4b`. So `opt = 2a+2b`, every side has `R = 0`,
and the two diagonals have `R = 2·min(a,b)` exactly (checked for all `a,b ∈ 1..5`).
Note `c(diag) = a+b`, so `R(diag)/c(diag) = 2min(a,b)/(a+b) ≤ 1`: the naive bound
`R ≤ 2c` is loose by a factor 2 here, and `R` is *not* a function of the edge's
own length.

**2. Symmetric 4-node family.** `c01 = c23 = a`, every other edge `= b`.
Tours cost `2a+2b, 2a+2b, 4b` (the last uses four `b`-edges).
Then **every single edge has `R = 0`**, while for `{e,f}` a pair of `b`-edges inside
the all-`b` tour, `R({e,f}) = 2(b−a)⁺`: individually free, jointly expensive,
exactly when `b > a`.

**3. An `n = 7` L1 instance** (all values recomputed by full tour enumeration, no
sampling), `opt = 64`:

```
     0  10   9  19  12  22  20
    10   0   1  29  22  32  12
     9   1   0  28  21  31  11
    19  29  28   0   7   3  17
    12  22  21   7   0  10  10
    22  32  31   3  10   0  20
    20  12  11  17  10  20   0
```

| `F` | best tour containing `F` | `R(F)` |
|---|---|---|
| `{e=06}` | 82 | 18 |
| `{f=13}` | 82 | 18 |
| `{g=24}` | 82 | 18 |
| `{e,f}` | 82 | **18** (`α = 0`) |
| `{e,g}` | 82 | **18** (`α = 0`) |
| `{f,g}` | 100 | **38** (`α = 1.11`, super-additive) |
| `{e,f,g}` | 104 | **40** (between max 18 and sum 54) |

Two pairwise bottlenecks and one pairwise super-additivity coexist, and the
triple value is determined by neither. **Pairs do not determine triples.**

**4. A product testbed** (artificial, exact at any `n`): `r` copies of a `4×4`
grid with seam edges forced, `6^r` optimal tours. A lock set internal to the
blocks satisfies `#{optima containing F} = Π_b c_b(F_b)` and `R(F) = 0` iff every
factor is positive. Additivity holds *exactly* on independent blocks, and fails
as soon as a lock couples two blocks.

## Observed Patterns

- `α` is strongly bimodal on clustered geometry: 351 pairs over 12 instances show
  `α = 0` in 36 %, `α ≥ 1` in 59 %, `0 < α < 1` in only 6 %; on generic Euclidean
  points the distribution is spread (27 / 40 / 32 over 777 pairs). The additive
  middle is nearly empty exactly where the instance is *structured*.
- The bottleneck regime looks like "one alternative tour avoids both edges at
  once"; the super-additive regime looks like "each edge is avoidable
  separately, but the two avoidances are incompatible" — i.e. a **conflict of
  alternatives**, not a sum of penalties.
- `R` is monotone but neither submodular nor supermodular (both signs occur in the
  same instance).

## Attempted Derivations (all failed)

1. **Additivity** `R(A∪B) = Σ R(e)`: refuted by example 1 (all sides free, diagonal costs 2min(a,b)) and example 2.
2. **Submodularity** (diminishing returns): refuted — `I > 0` occurs (example 2, and 38 % of pairs on random metrics).
3. **Supermodularity**: refuted — `I < 0` occurs, and `R(ef) = max(R(e),R(f))` occurs (`α = 0`, most common on clustered).
4. **Bottleneck/max-plus representation** `R(F) = max_{e∈F} R(e)` on a lattice: matches the `α = 0` mass but is refuted by the same instance's `{f,g}` pair and by `{e,f,g}`.
5. **Exact contraction**: gives an exact *algorithm* (ports DP) but no composition law; the loss must still be recomputed after each lock.
6. **Moebius / pseudo-Boolean expansion**: exact by definition but all orders are non-zero and no sparsity or sign pattern is observed; the coefficients do not factor over geometry.

## Counterexamples (already recorded)

- Manhattan rectangle: all singles `R = 0`, diagonal `R = 2min(a,b) > 0`.
- 4-node `a/b` family: same, with the exact sign condition `b > a`.
- The `n=7` instance: pairwise data inconsistent with any pairwise-composition rule.

## Current Obstacle

We do not know which set-function class `R` belongs to, nor which representation
composes. Concretely: (a) what object, attached to a *region* rather than to an
edge, carries the "conflict of alternatives" we observe; (b) whether the
bottleneck/super-additive regime is decidable from local data; (c) whether
exact additivity is possible on any structure other than independent blocks.

## Available Tools

- Exact `R(F)` for `n ≤ 16` objects by contracting forced paths into two-port
  objects and running a subset DP; validated against full enumeration at `n ≤ 8`
  (800/800, including infeasible and cycle cases).
- Full tour enumeration `n ≤ 10`; exact local-optimum and basin maps; exact
  Moebius coefficients; the grid-chain product testbed.

## Questions for the Advisor (at most three)

1. Is there a recognised class of set functions with the observed shape — mass at
   "max" and at "greater than additivity", nearly none in between — for instance
   functions of the form `min over structures of max over components`, or
   `M`-convex / valuated matroid / gross-substitute / submodular-with-conflicts
   families? Which class should `R` be tested against first, and what is the
   cheapest decisive test (n ≤ 10, exact)?
2. Since pairs do not determine triples, what is the right carrier of the
   interaction — a hypergraph of incompatible alternatives, a lattice of nested
   solution spaces, a category-theoretic colimit of "alternative tours"? What
   concrete computation would falsify your suggestion cheaply?
3. Which hypothesis makes QEM-style additivity *true* for combinatorial locking —
   is "independent blocks" (our product testbed) the only exact additivity regime,
   and if so what is the correct weaker notion (a bound that accumulates) that
   survives coupling?
