# D-MF-002 — Edge occupation, ensemble entropies, and replica overlap

- **Type:** Definition
- **Route:** M-F
- **Owner:** math-inf; Round 3 correction by MF
- **Date:** 2026-12-01; corrected 2026-12-02
- **Status:** definition (corrected)
- **Strength:** speculative (no empirical law in this definition)
- **Provenance:** [REDISCOVERED] Standard entropy and overlap objects; no priority claim.
- **Review:** unreviewed
- **Dependencies:** L-MF-001 (entropy, support and pair identities); D-MC-001 (four ensemble laws); E-MF-004 (corrected evidence).

## Statement

Identify a tour `T` with its `n` undirected edges on fixed vertices. Let `T∼P` with finite positive support of size `m≥1`, `p_e=P(e∈T)`, `Σ p_e=n`, using natural logs and `0 log 0=0`. Keep distinct:

* `H_J=H(P)` — joint tour entropy, `log m` only for uniform P.
* `H_B=Σ_e h_b(p_e)` (each Bernoulli entropy includes the `1−p_e` term) — M-C's convention for its marginal **sum**.
* `H_O=−Σ_e p_e log p_e` — occupation contribution used in `N_eff=N_O=exp(H_O/n)`, a **one-edge information proxy**, not joint perplexity, inverse Simpson or true support.
* `q(T,T')=|T∩T'|/n`; for two independent draws its expectation is `Σ p_e²/n`. The empirical mean over distinct run indices excludes `K` same-index terms but can include identical tours at different indices. The complete-graph uniform iid null of `q` is `2/(n−1)`.

Label the measure explicitly: true uniform optima (or uniform exact cost band), solver-induced population law at a specified budget, one fixed reference point mass, or empirical law of K runs. Do not substitute one for another. `N_O=1` means degeneracy only of the law used; if all sampled tours coincide it is an empirical point mass, not evidence that the true optimum set or solver support has size one. There is no distinct-tour overlap distribution for a singleton (independent-copy overlap is 1).

## Assumptions

Symmetric TSP, `n≥3`, tours as undirected edge sets; no Euclidean assumption for definitions. Statistical uncertainty from independent runs/tours under the same sampling law, or by instance for independent-instance designs; pairs are not automatically independent samples. The null uses all tours on the complete simple graph, not a cost-constrained null.

## Motivation

Avoid confounding edge coverage, joint entropy, sample consensus and total support when interpreting elite populations.

## Derivation

[L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) gives `H_O/n=I(T;U)` for one random tour edge `U`, hence `1≤N_O≤exp(H_J)≤m`; the occupation count is equal to joint perplexity iff the support tours are edge-disjoint. True subadditivity applies to `H_B`, not the occupation expression. Same-index correction and plug-in bias bounds are in that record.

## Evidence

[E-MF-004](<../empirical-findings/E-MF-004-marginal-vs-joint-entropy.md>) and L-MF-001 distinguish the conventions on 111 ε=0 small-n archive ensembles. E-MF-008 scopes observed LKH edge-set duplicates at the file/sample level.

## Counterexamples

L-MF-001's two edge-disjoint 5-cycles attain the support cap, contradicting unconditional strict inequality. Reusing the binary sum within `exp(·/n)` need not respect the cap. On `K₃` the uniform null is itself degenerate.

## Status

Definition corrected 2026-12-02; proof path in L-MF-001 pending V.

## Dependencies

L-MF-001, E-MF-004; D-MC-001 for labels, not an assumption that solver runs are uniform on the optimum set.

## Implications

No interpretation of marginal concentration as joint support or fixed-budget improvement potential without an explicit model and held-out comparison.

## Open Questions

Does the occupation proxy predict future strict records above a causal index/incumbent baseline when the sample has genuine variations? See E-MF-008 for a split rather than fitting on these selected cells.

## Correction history

- 2026-12-02: Replaced “`q_null = 2(n−1)/n²`” (single-edge probability was mis-normalized) and “`H ≥ log m` (subadditivity)” (would refer to the binary sum, not `H_O`; it would not give the upper bound for `N_eff`). [L-MF-001](<../lemmas/L-MF-001-occupation-entropy-and-overlap.md>) supplies the correct null and proof. The reported “**0.25–0.74 × m**” used the binary-sum artifact; corrected values in [E-MF-004](<../empirical-findings/E-MF-004-marginal-vs-joint-entropy.md>). “P(q) shape distinguishes a ‘single pure state’ … from a fragmented landscape” is not established by overlap alone.

## Review Notes

Pending V.
