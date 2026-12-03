# A8 HANDOFF — next block

Route A8, Round 5 → next. Owner `a8` (2026-12-03). State: **round delivered**;
the two results the round needed (QEM-vs-`R` contrast, Schur/min-plus
elimination test) are complete and recorded. What follows is in priority order;
each item names the exact computation, the tool, and the record it would create.

## H1 (highest value, ~1 h) — close the Schur statement for multi-port states

The Schur result (T5-A8-001) is proved for **two-port** blocks. A2's T-hull state
(4 ports → 10 states, 6 ports → 76, T5-A2-002) is the multi-port analogue, and
A2's REPORT §6 lists "does it compose exactly under merge?" as open.

**Computation.** `n = 6`, blocks `A = {0,1,2}`, `B = {3,4,5}`, 4 ports
`P = {0,1,3,4}`: (i) compute `Multiport_{A∪B}` by A2's brute force
(`core.path_cover_states`); (ii) compute it as the min over merge-compositions
of `Multiport_A` and `Multiport_B` for the two-block cut; (iii) report every
`(T, pairing)` where they differ. Expectation from the two-port result: the
values compose (each fragment is a path cover and the merge is a min over
disjoint concatenations), and the *state set* does not close — i.e. the
multi-port Schur object is the T-hull, which is A2's own finding.
**Record:** `T5-A8-002` (composition of the multi-port Schur object) or
`X5-A8-002` (a differing pairing).

## H2 (~1 h) — the regime decider for the bottleneck case (shared with A1)

E5-AUX-001's next step 2 ("is `α = 0` predictable from two witness tours") is
the only live route to a *usable* loss model once the quadratic model is dead.
`a8_experiment.pair_table` produces `(e, f, R(e), R(f), R(ef), c(e), c(f))` for
every feasible pair; the decider is
"`R(ef) = max(R(e),R(f))` ⟺ some tour attains both individual losses".
Run it on the 5400 measured pairs and report the confusion matrix; a clean
99 % would be A1's predictor (route `E5-A1-*`), a 50/50 would close the
question honestly.

## H3 (~2 h) — the interface defect as a *predictor* of the S1 loss

L5-A8-001 defines `δ(B)` (max entrywise defect of the rank-2 propeller) and
measures its coverage (`4p−4` of `p(p−1)`). The untested link is:
does `Σ_b δ(B_b)` predict the S1 compression loss `F* − opt` better than any
edge-length statistic? D5-AUX-001 already has the 12-cell loss table
(L1 / clustered / Euclidean, 4 instances each). Compute `δ` per block on exactly
those 12 instances and report Spearman ρ against the measured loss.
**Record:** `E5-A8-004` (if ρ ≥ 0.7, a usable predictor; if not, another
negative for Q1).

## H4 — the parent-union excess column for A6

Add to `tsp/routes/r5_a6/census.py` the exact parent-union value over each
`(NN, OPT)` pair (enumerate tours inside the union at `n ≤ 12`) and report
`parent_union − min(c(NN), c(OPT))`. If 0/90, then merging a tour pair cannot
help in the measured regime — a stronger negative than the cycle count, and the
direct answer to Cook–Seymour's relevance question here. Shared with A6
(they own the code; A8 owns the statement).

## H5 (lower priority) — min-plus rank of `Mac_B` on a line

L5-A8-001's open question: no closed form for `Mac_B` on a line; the natural
candidate `2·span − c(i,j)` fails. Exact route: for `B` = 5 collinear points,
enumerate `Mac_B` (done: `[[0,17,14,13,9],[17,0,15,14,10],[14,15,0,17,13],
[13,14,17,0,14],[9,10,13,14,0]]`) and test the min-plus rank against the
candidate "two-centre propeller" closed form. A positive answer would give the
only known exactly-compressible block family, i.e. the regime where a
multilevel scheme is exact.

## Standing hazards for whoever continues

1. **Do not quote a paper's mechanism without re-deriving it.** The Cook–Seymour
   statement in SOURCES §4 is reconstructed; if the paper's actual
   parameterisation differs (branch-width vs treewidth, `k` tours vs 2), only
   the *computed* consequences of §4 are safe.
2. **The `mac` (undirected) key is the one that removes A2's port-order
   defects** (25 vs 30, 42 vs 38). Any re-derivation on the directed key will
   reproduce them and they are not algebra errors.
3. **`S2b` (parenthesizations vs contiguous truth) is not a defect**: the merge
   omits the intra-block terms by design. Do not re-report the 102–154 gaps as
   errors.
4. Re-run `a8_schur.py` before any claim that "the merge is the Schur
   complement" — S3 is the check that refutes the naive form and S1–S4 are the
   ones that support the transmission form.
5. The QEM refutation is at the level of the **squared-norm and additive
   models**; it is not a proof that no accurate *bound* exists. A bound claim
   must be tested with the three ≤ 1 s checks in TRANSFER's closing paragraph.
