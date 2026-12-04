# K6-B5-008 — QEM / Garland–Heckbert quadric simplification: why the loss algebra is closed and what its *swap machinery* still offers

- **Domain:** 3-D modelling / geometric processing
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** screened-out (loss algebra); the swap machinery is profiled for completeness
- **Maturity:** production
- **Modules:** `COMPRESS`
- **Scores:** gain=1 match=1 scope=2 overhead=2 difficulty=2 maturity=5 novelty=1 cheap=5 → priority=+9
  (1+1+2+5+1−2−2)
- **Sources:**
  - https://www.cs.cmu.edu/~./garland/quadrics/quadrics.html — Garland & Heckbert,
    "Surface Simplification Using Quadric Error Metrics", SIGGRAPH 97; the page states the
    algorithm and that the *extended* 98 version is **not** supported by QSlim; QSlim distributed
    as public-domain code "without support" (the sentence on the page, fetched 2026-12-04).

## 1. Origin problem and history

QEM replaces a vertex by a quadric `Q = Σ p pᵀ` over its incident face planes and prices a
collapse `(v,w) → v̄` by `v̄ᵀ(Q_v + Q_w)v̄`, choosing `v̄` by a 3×3 solve. It is the default
simplifier of the last 25 years [LIT via the author page, which also points to the 1998 extension
and a thesis]. The programme closed this line in Round 5.

## 2. Core mechanism and data structure

Not restated (recomputed in `D5-A8-001`, `E5-A8-001`). What the fetched author page adds is a *software*
fact: the second-paper extension is not in QSlim, and QSlim is public domain, so the algebra the
programme re-derived in Round 5 is not even the full published algorithm — its 98 extension
(with material attributes and an improved discussion) is the version a fresh re-derivation should
compare against if the line were ever reopened.

## 3. Why it wins (in its own field)

Because the error is a *norm of a sum of vectors attached to shared points* and the mesh's
surviving faces are re-addressed at the same new position (`D5-A8-001` Lemma: that is the
"counting identity"). In a TSP no such shared position exists, so the win does not carry.

## 4. Complexity

`n × 16 B` per vertex for `Q`, an O(log n) heap; re-pricing the 2-ring `O(1)` amortised per
collapse.

## 5. Implementations

QSlim (public domain per the fetched author page, "without support"); `vcglib` and `libigl`
contain quadric simplifiers (licences fetched: GPL-3.0 / MPL-2.0 respectively). None vendored.

## 6. Preconditions and known limitations

Requires continuous 3-D positions and face plane data. Fails on TSP (Rounds 5, cited). The
*only* precondition of the swap machinery — a per-element quadric plus a sorted priority
queue with lazy invalidation — is metric-free, but it is a data-structure technique, not the
algebra.

## 7. TSP sub-problem match

`COMPRESS` (closed). `RESTORE`: the priority-queue discipline (stale nodes are re-inserted with a
version stamp; pop-until-valid) is the only reusable *implementation* pattern, and it is what a
"keep the top-k by estimated loss" LNS would need.

## 8. Transfer: `analogy-only`

The loss algebra: refuted by `E5-A8-001` (0.0–0.3 % exact over 5 400 exact pairs; the squared-norm
model cannot express the bottleneck or the zero/super-additive pairs). Do not re-propose.

## 9. Target instance families

None for the algebra.

## 10. Integration with LKH or our stack

None.

## 11. Expected gain and its source

[HYP] Zero for TSP. A "quadratic in length" reconstitution is the most likely failure mode of a
future agent; the 4-node test (`R = 0, R = 0, R_joint > 0`, `X5-A8-001`) is the one-line kill test
and must be run before any new loss model is proposed.

## 12. Expected cost

n/a.

## 13. Minimal falsifiable experiment

Already run and closed (Rounds 5). To *re-open* the line, the cheapest decisive test is the 4-node
enumeration (one exact `n=4` tour enumeration), not a timing run.

## 14. Prior TSP attempts

`D5-A8-001` (definitions + counting lemma + refutation of norm reading), `E5-A8-001` (measured
model fits), `X5-A8-001` (zero-singles counterexample). All in the programme, all cited.

## 15. Risks and kill criteria

1. Reusing "QEM" as a name for a *different* priority structure is a false positive for prior
   knowledge; kill the naming, keep the structure under its own name.
2. Float quadrics at TSPLIB-coordinate scale (up to 10^7) lose integer exactness; any reopen must
   be integer-exact or it is untestable.
3. If a new loss model cannot express `R(ef) = max(R(e), R(f))` on the n=7 fixture, kill it
   (same witness as `E5-A8-001`).

## Cross-links

- `D5-A8-001`, `E5-A8-001`, `X5-A8-001`; `E5-AUX-001` (the joint-loss structure that a correct
  model *would* have to express).
