# L4-SD-002 — The only admissible assembly bound is vacuous; candidate-restricted bounds are inadmissible

- **Type:** Lemma + corollary
- **Route:** SD (Round 4)
- **Owner:** route-sd
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved (both parts); part (b)'s counterexample is verified numerically
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D4-SD-001, L4-SD-001

## Setting

Notation of D4-SD-001. `Φ(S)` is an assembly with `κ = κ(S)` cycles, `c(Φ(S)) =
c(P1) + Σ_S g`. A repair merges cycles pairwise; each merge of cycles `C, C'` at
edges `(a,a') ∈ C`, `(b,b') ∈ C'` changes the cost by
`δ = c(a,b') + c(b,a') − c(a,a') − c(b,b')`.

## (a) Admissible bound (proved)

**Statement.** For every repair `R` that merges the `κ` cycles into one tour,

    c(R(Φ(S)))  ≥  c(Φ(S)) − 2(κ−1)·L_max(Φ(S)),
    where L_max(Φ(S)) = max{ c(e) : e ∈ Φ(S) } .

**Proof.** A repair performs exactly `κ−1` merges (each strictly reduces the number
of cycles, and it stops at 1). For any merge,
`δ = c(a,b') + c(b,a') − c(a,a') − c(b,b') ≥ −(c(a,a') + c(b,b'))` since the two
added terms are `≥ 0`, and `c(a,a') + c(b,b') ≤ 2·L_max` because both removed edges
belong to the assembly. Summing over the `κ−1` merges gives
`c(R(Φ(S))) − c(Φ(S)) = Σδ ≥ −2(κ−1)L_max`. ∎

*Admissibility* means: it never prunes a completion that is better than the
incumbent — the inequality is a valid lower bound on the offspring cost, so a
branch-and-bound over E-sets may discard `S` when
`c(P1) + Σ_S g − 2(κ−1)L_max ≥ U` (incumbent `U`).

**Why it is vacuous (measured).** On pr2392, `L_max ≈ 2 700` (diameter of the point
set) and `κ = 3…13`, so the bound is `−2·12·2700 ≈ −65 000` below the assembly
cost, while the interesting differences are `|Σ g| ≈ 100…400`. It prunes **nothing**;
`sd_x --eset bnb` therefore falls back to the closed-form optimum of L4-SD-001(4).
The assembly is not where the money is — the descent after it is.

## (b) Candidate-restricted bounds are inadmissible (proved)

**Statement.** Let `CR(v)` be a candidate set (`|CR(v)| = k ≪ n`) and let

    δ̂_min := min over merges whose added edges lie in CR of δ,
    δ_min  := min over **all** merges of δ .

Then `δ̂_min ≥ δ_min`, with strict inequality possible; consequently **no bound of
the form `c(Φ) + (κ−1)·δ̂_min` is admissible** unless `CR` is guaranteed to contain
a minimiser of `δ`.

**Proof.** The candidate-restricted minimum ranges over a subset of the pairs ranged
over by `δ_min`, so it is `≥`. A lower bound `L` on a quantity `X` must satisfy
`L ≤ X`; since `δ̂_min` can exceed the true minimum, `c(Φ) + (κ−1)δ̂_min` can exceed
the cost of an actual completion, and the branch-and-bound would prune a completion
that is better than the incumbent. ∎

**Verified witness (k = 2).** Eight points: the unit square
`1(0,0) 2(1,0) 3(1,1) 4(0,1)` and its translate `5(10,0) 6(11,0) 7(11,1) 8(10,1)`;
assembly = two 4-cycles `C1 = 1-2-3-4`, `C2 = 5-6-7-8`. The globally cheapest merge
is `δ_min = 16` via the added edges `(2,5)` and `(3,8)` (both length 9 in the
`nint(√)` metric — Euclidean 9.055 → 9). Both vertices are *not* 2-nearest
neighbours of their partners (2-NN of 2 is {1,3}; of 5 is {6,8}), and with `k = 2`
**no** candidate-restricted merge exists at all. Hence a candidate-restricted bound
is not merely loose, it can be undefined where the true optimum is well defined.
Script: `/tmp` program of the route notebook, reproduced in
`tsp/routes/r4_sd/data/cand_bound_witness.txt`.

## Consequence for the programme

The dispatch asked for "an admissible lower bound on the assembled tour so the
assembly DP can be pruned". The answer is: **such a bound exists, is elementary, and
is useless for pruning**, because (i) the only distance-free lower bound on a merge
is `−(removed edge costs)`, and (ii) any bound built from candidate-graph data is
unsound. Pruning an EAX assembly therefore cannot be the source of a win; this
matches the measurement that the assembly gain is ~380 ppm while the post-assembly
descent costs 3–6× an LKH trial (E4-SD-001). Candidate-restricted *search* (as in
LKH) is a heuristic; it must never be confused with a bound — the same warning
applies to any candidate-based pruning proposed by the RK/GE/DU routes.
