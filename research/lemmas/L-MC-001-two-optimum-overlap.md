# L-MC-001 — Historical overlap identity and two-optimum covariance claim

- **Type:** Lemma
- **Route:** M-C
- **Owner:** struct-stats (historical); agent-7 (Round 3 correction)
- **Date:** 2026-12-02
- **Status:** refuted as stated (signed covariance clause); mean retained in L-MC-002
- **Strength:** numerical (independent disproof of the signed clause; replacement proof pending V)
- **Provenance:** [REDISCOVERED] elementary overlap identity; no novelty claim
- **Review:** unreviewed
- **Dependencies:** D-MC-001; replacement [L-MC-002](L-MC-002-signed-replica-overlap.md)

## Statement

The original compound claim is withdrawn. Its iid first moment survives:
$E|T\cap U|=\sum_e p_e^2$. The two-tour signs, vanishing same-tour row sums,
replica variance and distinct-pair conventions are replaced by [L-MC-002](L-MC-002-signed-replica-overlap.md).

## Assumptions

Uniform support on undirected optimum edge sets in the original formulation;
independent draws with replacement for the retained first moment.

## Motivation

A two-atom support has one random bit, but some edges use the bit and others
its complement. They do not all fluctuate in the same direction.

## Derivation

For each edge the event of joint inclusion in the two independent draws has
probability $p_e^2$. Summing yields the retained identity. In a uniform two-tour
law, an edge unique to one tour and an edge unique to the other never co-occur,
though both are marginally $1/2$, so their same-tour covariance is $-1/4$.

## Evidence

[E-MC-008](../empirical-findings/E-MC-008-round3-overlap-recheck.md) independently
checks exact ordered tour pairs and the sign classes. The original $n=7,c=5,d=4$
algebra gives iid overlap 6 but distinct-pair overlap 5.

## Counterexamples

Any two distinct same-size tours have nonempty opposite exclusive classes. One
edge from each disproves the all-positive sign claim. A single fixed reference
tour compared to itself has iid overlap $n$, not zero.

## Status

Refuted as originally stated, 2026-12-02 Round 3. Use L-MC-002 for the surviving
formula and new derivation; no proved label before V.

## Dependencies

[D-MC-001](../definitions/D-MC-001-optimal-tour-ensemble.md) for the original
notation; [L-MC-002](L-MC-002-signed-replica-overlap.md) replaces this record.

## Implications

No claimed iid deviation may be quoted from the old verification table. Its
comparison to $c$ used the wrong pair law; the matrix transpose anecdote did
not establish a cause (transposing a symmetric overlap matrix does not change it).

## Open Questions

See L-MC-002; no third-order moment is needed for a pair of same-tour indicators.

## Correction history

- **2026-12-02, Round 3:** withdraw “$1_e - p_e = X - 1/2$ if $e\in D$”
  and “same sign for every pair — a two-point space has only one ±1 direction”.
  The second exclusive class has the negative direction. The assertion
  “the covariances of the D×D block are exactly cancelled by the diagonal variance”
  is replaced by zero row sums from the fixed edge count. It was not legitimate
  to collapse an ordered edge-pair sum into $E|T\cap T|$.
- **2026-12-02, Round 3:** “and overlap = c” was a distinct-pair statement; the iid
  mean is $n-d/4$, not $c=n-d/2$. Retract “the gap n is the largest possible” for
  a point mass self-comparison and “depends on the three-way co-occurrence” for
  the joint law of two edge indicators. Replacement: [L-MC-002](L-MC-002-signed-replica-overlap.md).
- **Earlier drafts, retained for traceability:** the Lead’s “Σp_e² = n − d/2 and
  E|overlap| = n − d” and E-MC-003's “overlap = Σp² − d/4” are both false for iid
  draws; the latter difference equals the distinct-pair versus iid gap at $m=2$.
  See the proof in [L-MC-002](L-MC-002-signed-replica-overlap.md).

## Review Notes

Pending V on the replacement.
