# A8 NOTES — working derivations, hand computations, dead ends

Route A8, Round 5, 2026-12-03. This is the lab notebook: the derivations
behind the records, including the ones that failed. Numbers are exact unless a
command is named.

## 1. QEM algebra, derived from scratch

A plane `ax+by+cz+d = 0` with unit normal gives `f(x) = (p·x)²`, `p=(a,b,c,d)`,
`x=(x,y,z,1)`. Summing the squared distances over the incident planes gives
`Q_v = Σ p p^T`, `x^T Q_v x = Σ_f dist²(x, f)`. Collapse `(v1,v2) → v̄` costs
`E(v̄) = v̄^T (Q1+Q2) v̄`.

- Rank of a plane quadric = 1; a corner (two planes) = 2; a boundary vertex of a
  half-space mesh (3 planes) = 3.
- **Why accumulation is exact**: consider the final quadric `Q* = Σ_f p_f p_f^T`
  over surviving faces. Each step collapses two endpoints; the surviving face
  terms of that step see the new vertex `v̄`, and the step's added error is
  `v̄^T (Σ_{f crossed} p_f p_f^T) v̄`. Summing over steps counts each surviving
  term exactly once **provided every step re-addresses the merged vertex at one
  point**. This is the counting identity (D5-A8-001 Lemma).
- **Dead end:** I tried to make QEM "non-compositional" (claiming that deleting
  a face breaks the count). It does not: a deleted face's term is removed from
  the *future* quadric as well, so the count remains exact. The real
  prerequisite is the shared position, which is what a lock lacks. (Earlier
  drafts of `a8_qem.py` carried that wrong framing; corrected before writing.)

## 2. Why the squared-norm model is refuted by the bottleneck regime

Model: `R(F) = ||Σ_{e∈F} q_e||²` in a Hilbert space. With `a = q_e + r`,
`b = q_e`, `c = r` three vectors:
`√R(ef) ≤ √R(e) + √R(f)` (triangle for the norms) and symmetrically
`√R(f) ≤ √R(ef) + √R(e)`; squaring the latter gives
`(√R(ef) − √R(e))² ≤ R(f)`.

Bottleneck case `R(e) = R(f) = r > 0`, `R(ef) = r`: the upper bound gives
`r ≤ 4r` (satisfied) and the lower bound gives `(√r − √r)² = 0 ≤ r`
(satisfied) — **so the metric bounds alone do NOT refute the bottleneck case**.
What refutes it is the *value*: `||q_e + q_f||²` with `||q_e|| = ||q_f|| = √r`
equals `r` only if `q_e ⊥ q_f`, and then it equals `2r`. Measured: 18 vs the
model's best 36. This correction matters: an earlier draft claimed the
triangle inequality alone refutes it, and that is false. The correct refutation
of the zero regime (`0, 0 → 8`) *is* algebraic and needs no inequality.

## 3. The min-plus side: deriving the elimination identity

For a block `S`, `A_S(x,u) = min_m c(x,m) + Mac_S({m,u})`. Claim: this is the
cheapest path `x, v_1, …, v_{|S|} = u` with `{v_1..v_{|S|}} = S`. Proof in
D5-A8-002. Hand check on the n=7 matrix (block `{1,2,3}`, `x = 0`):

`Mac_U`: `(1,2)=45` (via `1-3-2`), `(1,3)=65` (via `1-2-3`: `45+20`),
`(2,3)=70` (via `2-1-3`: `45+25`). Then:

| u | elimination | exhaustive |
|---|---|---|
| 1 | `min(c(0,2)+Mac(2,1), c(0,3)+Mac(3,1)) = min(21+45, 17+65) = 66` | 66 |
| 2 | `min(24+45, 17+70) = min(69, 87) = 69` | 69 |
| 3 | `min(24+65, 21+70) = min(89, 91) = 89` | 89 |

**Corrections found while writing this notebook** (both were wrong in the first
inline attempt, and both are worth recording as traps):
(i) I first used a two-vertex "`Mac(3,2) = 20`" — but `Mac_S({m,u})` spans *all*
of `S`, so `Mac(3,2)` for `S = {1,2,3}` is 70, not `c(3,2)`. A shortcut that
drops a vertex silently under-counts and would have produced 37 for `u=2`.
(ii) The macro port `u` stays **in** `S`: the elimination is
`min_{m ∈ S\{u}} c(x,m) + Mac_S({m,u})`, not a `Mac` over `S\{u}`.
`a8_schur.s1_elimination` does it correctly (48/48); the notebook's first
hand table did not.

## 4. Why the min-plus merge is not the interface matrix (S3)

`Φ(Mac_A, Mac_B)` minimises only "A contiguously then B contiguously"; the true
`Mac_{A∪B}` minimises over all interleavings. Example from the n=7 L1 instance:
`Mac_{A∪B}({0,4})` for `A={0,1,2}`, `B={3,4,5}` is **89** (measured), and
`Φ(Mac_A,Mac_B)({0,4})` is ≥ 89, not equal to it, because `Φ` only allows
"A contiguously then B contiguously". The canonical instance where the two
differ *and both are written down* is the AUD matrix, where `Φ` yields 38 for
the tour and `Mac_{A∪B}` for the same port pair is ≥ 38; the audit witness
exists precisely because there the optimal tour happened to be contiguous. In the AUD instance the numbers are different (both 38 because
the optimal tour *is* contiguous), which is exactly why the audit witness was
needed at all: contiguity is a real restriction that the optimal tour happened
to satisfy there.

## 5. The one-parameter status of the 4-node family (for the record)

`c01 = c23 = a`, others `b`. Tours: `2a+2b, 2a+2b, 4b`.
- `b > a`: `opt = 2a+2b`, all singles free (`R = 0`), and a pair of `b` edges
  inside the `4b` tour has `R = 2(b−a)`.
- `b < a`: `opt = 4b`, the `a`-edges have `R = 2(a−b)`.
- `b = a`: all tours equal, `R = 0` everywhere.
This is the same object as E5-AUX-001's `α`-undefined case; it is the minimal
witness for "zero singles, positive joint", which is what kills QEM.

## 6. Dead ends logged (do not retry)

1. **"QEM is not compositional because a collapse deletes a face."** Wrong —
   see §1. Deleted terms leave the future quadric too.
2. **Trying to make the interface matrix the Schur object under a rank-r
   min-plus compression.** Under compression the DP takes *lower* values
   (`min(A, A') ≤ A`), so a rank-r approximation of the interface matrix gives
   a lower bound, not a loss. The loss of a restriction only arises if the
   state is a *subset* of port pairs (L5-A8-001's propeller), not if entries
   are rounded down. Recorded here so the next agent does not re-derive the
   –101 "losses" I first printed.
3. **Rank-2 min-plus rank test by brute-force factorisation** over all
   `r×p` potential matrices — factorial in the value set, timed out immediately
   at `p = 6`. Replaced by the propeller-term family (`approx_mask`), which is
   exact for the tested structure and fast. If a future block needs the true
   min-plus rank, use the tropical-rank / valuated-matroid criterion, not
   search.
4. **A "transmission-only" Schur reduction.** It closes nothing: it drops each
   block's internal cost (S5: strictly below on 5/5). The FEM analogue must
   carry the reduced RHS (`Mac_S`), not just `K_ii^{-1}K_ib`.
5. **A Hoppe-style unfolding computation (circle patterns).** Tried to compute
   a "fold/unfold energy" to give the PM side a numerical core case; the
   formulation is delicate (cotangent Laplacian, constrained least squares) and
   the outcome does not strengthen the transfer argument, which is structural.
   The 2-D split identity suffices and is verified to 2.2e-15.

## 7. Numbers that appear in the records and where they come from

| number | command | line |
|---|---|---|
| 0 / 2 / 25 (plane / corner / boundary) | `a8_qem.py` | `qem_witness` |
| collapse 1 vs 2 | `a8_qem.py` | `qem_witness` |
| `R(e,f)=18` etc. | `a8_contrast.py` | `main` |
| 0.593 / 0.694 / 0.000 / 2.63 | `a8_experiment.py` | `run` summary |
| 0/16 tropical rank 1; 10/12 … 26/56 propeller | `a8_rank2.py` | `main` |
| 48/48, 24/24, 50/54, 0/4 | `a8_schur.py` | S1–S4 |
| 5/5 below, gaps 103–233 | `a8_transmission_only.py` | `main` |
| 25 / 37 / 34 / 29 (merge hand case) | `a8cases.py` Q4 | `q4_merge` |
| 40 / 40 / 44 (multilevel) | `a8cases.py` Q3 | `q3_clustered` |
| 2.2e-15 (split round trip) | `a8cases.py` Q2 | `q2_split_pair_identity` |
