# K6-B11-013 — HMM / Viterbi decoding of a visit order (hidden trajectory in the lattice)

- **Domain:** signal and image processing (Bayesian sequence estimation), bioinformatics (profile HMMs)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** textbook
- **Modules:** INIT
- **Scores:** gain=1 match=1 scope=3 overhead=4 difficulty=3 maturity=5 novelty=1 cheap=2 → priority = 1+1+5+2+1 −4 −3 = **+2**
- **Sources fetched this session:** none for HMM/Viterbi. `## 9` holds the background as `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].* Hidden Markov models estimate a hidden state sequence from noisy observations; Viterbi finds the single most likely state path by dynamic programming over a lattice. Used everywhere in speech and in bioinformatics (profile HMMs for protein families), where the observation is a sequence and the state space is small. Unverified this session.

## 2. Core mechanism and data structure

*Evidence in this section: definitions [LIT-UNVERIFIED]; the TSP mapping is ours.*
The natural mapping: states = a coarse grid cell (a "region being visited"), observations = the cities, transition = leaving a region. Viterbi then decodes the most likely region path. But a TSP tour is a *Hamiltonian* path: it visits every city **once**, and the choice is not which state each city is in (that is fixed by the region) but **the order**, a permutation, not a state sequence. A HMM assigns a state to each *position*; for a tour, assigning a region to each *position* is assigning a block order — which is again the coarse reordering of E5-A5-001, with a probabilistic cost instead of a cost function.

The one mapping that is not degenerate: **profile HMM** where the "family" is a template visit order (e.g. the Hilbert order of the grid) and the tour is a noisy emission of that family. Viterbi would then find the best "conforming" tour around the template. That is a guided initial construction.

## 3. Why it wins

*Evidence in this section: [HYP].* It almost certainly does not. The tour is not a noisy observation of a hidden process — it has an exact objective and exact constraint (visit each city once). A probabilistic model would have to encode the distance matrix in the transition probabilities, at which point the likelihood maximisation *is* the TSP and Viterbi cannot be exact for a cyclic constraint. The mathematical obstruction is worth recording: **Viterbi is exact for a first-order Markov objective on acyclic lattices and with no all-different constraint; TSP has both a global constraint and a cyclic objective.** Any HMM formulation either drops a constraint (produces a non-tour; repair needed) or becomes an exponential-state exact method.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* Viterbi `O(T·|S|²)` for T steps and |S| states.

## 5. Implementations

*Evidence in this section: —* Not fetched (hmmlearn / Biopython's HMM modules exist; not evaluated).

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].* The all-different constraint is violated by independent state transitions; a tour requires the "each city exactly once" condition, which a Markov model over regions cannot express except by exponential tracking of the visited set. Reassigning a duplicate city is a repair step with its own cost. On EXPLICIT matrices there is no natural "region" at all.

## 7. TSP sub-problem match

`INIT` at best (template-guided construction); nothing else.

## 8. Transfer: whole algorithm or mechanism only

`analogy-only`.

## 9. Unverified background

*Not fetched; no numbers.*
- `[LIT-UNVERIFIED]` Viterbi recursion is a max-plus product over the transition graph; equals belief propagation on a chain.
- `[LIT-UNVERIFIED]` Profile HMMs align a family of sequences to a position-specific model of match/insert/delete states.
- `[LIT-UNVERIFIED]` Beam search is a truncated Viterbi.

## 10. Integration with LKH or our stack

None proposed.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted **0 %**; screened out.

## 12. Expected cost

*Evidence in this section: [HYP].* `O(T·|S|²)` per construction plus repair; not competitive with a Hilbert order.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP].* Not run, not proposed. If revived: compare a profile-HMM-ordered tour around the Hilbert template against the plain Hilbert tour after the same descent on `g1k`; the plain Hilbert order already has the property the HMM would enforce (spatial coherence), so the comparison is expected to be null.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Searched records for "HMM", "Viterbi": none. The constraint obstruction in §3 is the reason it should remain none.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. All-different + cyclic objective is not expressible ⇒ any HMM tour needs a repair whose cost is unbanked.
2. The template it would use (Hilbert/sweep) is already available and cheaper.
3. Screened out pending a *mechanism* that is not "probability replaces cost".
