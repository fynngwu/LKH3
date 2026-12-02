# Independent mathematical review (AUD-V)

This directory keeps **claim-scoped** audits. [The programme charter](../MATHEMATICS_PROGRAM.md#2-evidence-standards)
controls evidence standards. External feedback and historical infrastructure
reports are important inputs, but are not substitutes for a mathematical
`AUD-V-*` review.

## Review loop

1. **Freeze the submission.** Lead gives V a base revision or immutable
   snapshot, exact record/version and clause being reviewed, and identifies the
   author and any original instrument. For a late repair, give both versions;
   a verdict on the old proof does not validate the new one.
2. **Review independently.** V is not the author. Reconstruct the argument
   before trusting its code; explicitly check assumptions, quantifiers,
   inequality directions, units/normalisation, degeneracies, and what counts
   as a legal tour. For finite claims, prefer a second enumeration,
   independently computed invariant or exact primal/dual certificate. A
   rerun of the author's selftest alone is insufficient. Reproduce statistical
   evidence with its true sampling unit, metric, censoring and held-out split;
   report missing logs and intentionally unrerun experiments.
3. **Try to break the claim.** Seek a minimal witness, including alternate
   optimum, ties, rounding, restricted candidates and off-by-one/search-state
   distinctions. Check primary literature and source where novelty/comparison
   is asserted. A source match or counterexample does not validate a different
   version or all of its clauses.
4. **Write a permanent audit before promotion.** Allocate the next unused
   `AUD-V-NNN-<slug>.md`, check the current inventory, and write the witness,
   reproduction commands, versions, compact data/code, verdict and explicit
   limits. Use the [audit template](../templates/AUDIT_V.md). Use one live V
   writer; when handing off, queue new requests rather than starting another
   V generation concurrently.
5. **Close the loop.** Authors retain old IDs, quote the affected wording in a
   correction history, and give the replacement ID. Lead records links in the
   replacement's `Review` field and scopes them under `Review Notes`.
   Promote to `proved` only if a complete proof (or independently verified
   exhaustive finite certificate) is accepted for the **whole promoted
   statement**, not because evidence was numerical or a related claim passed.
   Append a new audit for substantive changes; do not rewrite an old adverse
   verdict to imply that the original proof passed.

## Verdicts

- **PASS:** the specifically stated proof, certificate, or scoped empirical
  result passed. An empirical PASS still does not prove a mathematical law.
- **FAIL:** the statement, proof, instrument, or inference fails (say which).
  A correct theorem with a wrong proof is a proof FAIL; a corrected proof may
  get a later separate PASS.
- **PARTIAL:** a narrower proposition or part passes; the ledger states what
  did not receive a verdict. Do not promote a whole record on this basis.
- **NOT REPRODUCED:** artifacts, conditions or budgets were insufficient; not
  a claim that the result is false.

For reports spanning multiple records, give a verdict per clause. Compare
using named conventions: undirected vs directed tours; fixed-root vs LKH
price conventions; edge occupation, binary marginal and joint entropies;
strict vs non-strict gain; full vs restricted graph; and raw minimax height
versus excess height. All solver quality claims must additionally pass the
[algorithm evaluation protocol](../algorithm_eval_protocol.md), independently
of the soundness of the mathematical mechanism.

See the [current round index](../INDEX-ROUND3.md#independent-review) for the
first closed-loop audit ledger. The original [external intake](EXT-2026-12-02-external-review-1.md)
preserves historical claims and should be read with the subsequent formal audits.
