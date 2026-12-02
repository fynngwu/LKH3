# D-MC-002 — Band, Boltzmann, solver, and empirical tour laws

- **Type:** Definition
- **Route:** M-C
- **Owner:** agent-7 (MC Round 3)
- **Date:** 2026-12-02
- **Status:** open (terminology fixed here; relationships are claims in separate records)
- **Strength:** speculative (definition only; no empirical transfer asserted)
- **Provenance:** [REDISCOVERED] standard finite probability constructions; no novelty claim
- **Review:** unreviewed
- **Dependencies:** D-MC-001 (A/B/C/D); L-MC-002 (iid convention)

## Statement

On the fixed labeled universe $\Omega$ of undirected Hamiltonian cycles, write
$x(T)$ for edge incidence, $c(T)=w\cdot x(T)$ and $L^*=\min_\Omega c(T)$.

| Object | Law | Notes |
|---|---|---|
| Uniform full band $U_\epsilon$ | uniform on **all** $T$ with $c(T)\le L^*+\epsilon$ | absolute $\epsilon\ge0$; $U_0$ is (A) in D-MC-001 |
| Finite-temperature Boltzmann $G_\beta$ | $e^{-\beta c(T)}/\sum_{S\in\Omega}e^{-\beta c(S)}$ | $0\le\beta<\infty$; full support, not a cost-cutoff law |
| Band-supported law $P$ | any law giving the full band total mass 1 | can miss tours or have different weights, even with full band support |
| LKH (B) | distribution of one returned tour under a fixed binary/configuration/stopping rule and declared randomness | specify output conditioning if there are failures; not assumed Gibbs, uniform, or even within a particular band |
| Empirical multisample (D) | $k^{-1}\sum_{i=1}^k\delta_{T_i}$, repeated outputs counted repeatedly | one finite observed measure, not the complete solver law; a set of distinct tours with equal weights is generally a different law |
| Reference (C) | $\delta_{T_0}$ at one certified optimal tour | deterministic research object, never a solver input for evaluation |

For a law $P$ and an edge subset $S$, write $p_S(P)=P(S\subseteq T)$. For
$|S|\le k$ these inclusion probabilities determine all joint indicator marginals
on up to $k$ edges by inclusion–exclusion. Replica overlap $O$ is unnormalized
and draws are iid *from the stated law*, including coincident draws.

## Assumptions

Finite nonempty labeled tour universe, same edge coordinates for comparisons,
symmetric additive costs unless otherwise stated. No metric assumption here.

## Motivation

Same support or same edge frequencies need not mean the same law. A finite
list of seeds indicates what was observed, without proving reachability or independence.

## Derivation

Each formula normalizes explicitly on a finite set. For example, under iid
solver draws with unconditional probability $q_T$ of returning optimum atom $T$,
expected empirical optimum-tour coverage after $k$ draws is
$m^{-1}\sum_{T\in\mathrm{OPT}}[1-(1-q_T)^k]$, by summing hit indicators. It is
not $\min(k,|\operatorname{supp}B|)/m$ in general; repeat hits are possible even
if each seed maps deterministically to one tour. A finite list of fixed distinct
seeds need not be an iid sample from any declared seed law.

## Evidence

No new LKH runs. Population examples for the other laws: [T-MC-001](../theorems/T-MC-001-low-order-ensemble-identifiability.md).

## Counterexamples

The parity tilt in T-MC-001 is supported on the entire band and matches low-order
edge marginals of $U_\epsilon$ but differs as a law. It is not another genuine
$U_\epsilon$ or finite-temperature Boltzmann distribution.

## Status

Terminology extension dated 2026-12-02; inference/transfer remains open in general.

## Dependencies

[D-MC-001](D-MC-001-optimal-tour-ensemble.md) labels (A)–(D);
[L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md) gives the overlap algebra.

## Implications

Report weighting, conditioning and replacement convention. Exact $U_\epsilon$
statistics say nothing quantitative about LKH unless an additional sampling relation is validated.

## Open Questions

Can a cost-conditioned LKH law be experimentally distinguished from $U_\epsilon$
using registered low-order joint statistics on held-out near-optimal instances?
Use [the evaluation protocol](../algorithm_eval_protocol.md) if proposing an algorithm.

## Review Notes

Pending V; verify conditioning and the distinction between $p_S$ and empirical counts.
