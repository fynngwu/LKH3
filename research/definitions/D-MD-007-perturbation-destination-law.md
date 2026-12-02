# D-MD-007 — Perturbation destination law Q(T,a), before acceptance

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md (Round 3)
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] pushforward of an ILS proposal under the terminal map; the composition and proposal/acceptance distinction are in [Lourenço, Martin & Stützle, §2](https://arxiv.org/html/math/0102188v1#S2), no novelty claim.
- **Review:** unreviewed
- **Dependencies:** [D-MD-002](D-MD-002-descent-maps-basins.md), [D-MD-006](D-MD-006-kick-conventions.md), [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md)

## Statement

Fix deterministic terminal map `R_f`, basin partition `B_f`, and a one-kick probability law `k(T,u)` on tours for each source `T`. The **proposal** kernel is

`Q_f(T,a) = Pr(R_f(U)=a | T) = Σ_{u∈B_f(a)} k(T,u)`.

For the uniform distinct-target law on a specified nonempty kick set `K(T)`, this is `|K(T)∩B_f(a)|/|K(T)|`. Sources need not be attractors; accepting every proposal defines an attractor chain once the source is an attractor. For a memoryless acceptance probability `A(a,b)` depending only on source and destination attractors, the actual off-diagonal transition is `P(a,b)=Q_f(a,b) A(a,b)`, and rejected proposals add to the diagonal. A history-dependent acceptance or sampler generally needs an augmented state.

## Assumptions

Finite tour set, a probability law with a declared support and weights (if no admissible kick, specify a stay/restart rule separately), deterministic memoryless 2-opt descent with specified gain threshold and tie-break, and no claim about LKH. Raw kick gain can mean `c(U)−c(T)` or its negative; equality is invariant under that choice. Strict improvement below is relative to cost, not a separate acceptance rule.

## Motivation

Make raw cost, basin intersection, proposal and acceptance individually testable. Separates the quantities that Round 2 called kick failure or funnel width from global basin mass and from 2-opt minimax height.

## Derivation

The basin identity is the preimage formula for the pushforward; partitioning sums proves row-stochasticity. The acceptance formula follows by conditioning on the proposed destination. A global uniform restart instead gives `Q_restart(T,a)=|B_f(a)|/|X_n|`, unconditionally in `T`. Under any kick law, monotonicity of descent gives the cost-only necessary bound `Q_f(T,a) ≤ Pr(c(U)≥c(a) | T)`.

With one additional descent step `f(U)`, let `p_<(T)=Pr(c(R_f(U))<c(T) | T)`. Then

`Pr(c(U)<c(T)) ≤ Pr(c(f(U))<c(T)) ≤ p_<(T) ≤ 1−Pr(f(U)=U and c(U)≥c(T))`,

all conditioned on `T`. The first two inclusions use nonincrease of cost; the excluded upper-bound event terminates at a non-improving point. These bounds neither assume nor recover a cost-only destination law. For an equal-ticket conditional comparison on `Z=c(U)`, the exact stratum is the same preimage count with the kick set restricted to `Z=z` (or using the conditional ticket weights).

## Evidence

[X-MD-002](../counterexamples/X-MD-002-equal-kick-cost-different-destination.md) gives a positive-probability exact stratum with both return and strict improvement from the same source and same base operator. [Round 3 literature note](../routes/MD/LITERATURE-ROUND3.md) distinguishes this kernel from basin-adjacency and monotone sampled LONs.

## Counterexamples

X-MD-002 rules out identifying the destination or improvement indicator from raw gain alone, even at one fixed source in one fixed exact metric. Even the entire scalar marginal law cannot identify an unlabelled proposal law: putting all mass on either of two equal-cost tickets gives the same scalar law and different destination laws. This does not rule out conditional predictive usefulness or a well-defined `Pr(a | Z,T)` under a specified sampler.

## Status

Proof-attempt / proof-sketch, 2026-12-02. Definitions and elementary bounds are fully derived; pending V. No effect estimate beyond the exact witness.

## Dependencies

D-MD-002 and L-MD-001 give the terminal partition and monotonicity; D-MD-006 is needed to say which kicks the archived counts and the witness use, not for the general pushforward.

## Implications

Use exact cost-matched strata and a uniform-restart basin-volume control; keep acceptance and kick support fixed when comparing predictors. `Q(a,a)` is return probability, not necessarily the actual stay probability and not global basin volume. A minimax threshold controls a kick only if the actual perturbation follows a constrained walk in that move graph ([L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md)).

## Open Questions

At fixed source and kick law, does a prespecified cheap structural feature (e.g. number of kicked edges undone in **one** 2-opt step) distinguish destinations within equal-cost strata beyond the cost-only baseline on held-out tiny instances? Require matched source and stratum, and report residual ambiguity even if a feature helps.

## Review Notes

Awaiting V.
