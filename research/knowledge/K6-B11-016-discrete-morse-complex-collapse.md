# K6-B11-016 — Discrete Morse theory: the Morse complex of the Rips/α filtration

- **Domain:** computational topology (discrete Morse theory)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier tooling
- **Modules:** COMPRESS
- **Scores:** gain=1 match=2 scope=2 overhead=4 difficulty=4 maturity=2 novelty=3 cheap=2 → priority = 1+2+2+2+3 −4 −4 = **+2**
- **Sources fetched this session:** none for discrete Morse theory. `## 9` holds the background as `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].* Discrete Morse theory organises a cell complex into a gradient vector field of matched cells, reducing its size to a Morse complex without changing its homology. Used for fast persistence computation. Unverified this session.

## 2. Core mechanism and data structure

*Evidence in this section: [LIT-UNVERIFIED] for DMT; the TSP use is ours.*
A discrete gradient vector field pairs cells; unpaired cells form the critical (Morse) complex; persistence is computed on that complex. GUDHI's Rips documentation describes `collapse_edges()` precisely as a *discrete-Morse-style collapse* that produces "the same persistence diagram" on a smaller complex — so the usable part of this theory is already packaged as a flag on a function we have fetched.

## 3. Why it wins

*Evidence in this section: [HYP].* For persistence computation it is a constant-factor speed-up; that is worth citing (and is the reason K6-B11-002's cost estimate says "collapse first") but it is not a TSP mechanism. As a `COMPRESS` idea — reduce the *instance* to its critical cells — there is no theorem that an optimal tour is preserved by a Morse collapse, and the programme has just produced exactly that kind of negative for the analogous containment claim (optimal tours are not contained in Delaunay/Gabriel/RNG graphs, X-1). Assuming that a collapse preserving homology preserves optimal tours would be assuming the very object we are looking for.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* Near-linear in complex size for the collapse; the gain is on the persistence side only.

## 5. Implementations

*Evidence in this section: [LIT].* GUDHI `collapse_edges()` (MIT) as documented in the Rips manual fetched for K6-B11-002. A standalone DMT package was not fetched.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].* Preserves homology, not Hamiltonian cycles; the collapsed complex has no tour. Needs the same complexes (and hence the same n ≤ 5 000 memory cap) as K6-B11-002.

## 7. TSP sub-problem match

`COMPRESS` — but a compression that is *homology-equivalent*, not *tour-equivalent*. That is the wrong equivalence relation for the TSP.

## 8. Transfer: whole algorithm or mechanism only

`analogy-only`; the only usable mechanism is `collapse_edges()` inside K6-B11-002.

## 9. Unverified background

*Not fetched; no numbers.*
- `[LIT-UNVERIFIED]` Discrete Morse matching reduces a complex to its critical cells preserving homology (Forman).
- `[LIT-UNVERIFIED]` The Morse complex is the chain complex of the critical cells with the reduced boundary.

## 10. Integration with LKH or our stack

Only as `collapse_edges()` in the K6-B11-002 pipeline.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Speed only, already accounted for in K6-B11-002. Tour-quality gain: predicted 0.

## 12. Expected cost

*Evidence in this section: [HYP].* Negligible on top of K6-B11-002.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP].* No separate experiment; the collapse is validated by the K6-B11-002 experiment (same diagram, lower cost).

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Searched records for "Morse": none. The programme's compression line is closed by different arguments (X5-A3-002, the coarse line) and is not what this record proposes.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Wrong equivalence relation (homology ≠ tour) — the default assumption.
2. Tooling is research-frontier.
3. Its only real use is a flag on an already-planned call.
