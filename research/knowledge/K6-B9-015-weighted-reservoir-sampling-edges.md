# K6-B9-015 — Weighted reservoir sampling on edges (single-pass exact sample)

- **Domain:** probability / streaming algorithms
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** CAND, MEMORY
- **Scores:** gain=2 match=3 scope=3 overhead=1 difficulty=1 maturity=5 novelty=1 cheap=5 → priority=11
- **Sources:**
  - <https://arxiv.org/abs/2003.11902> (Skinderowicz, *Implementing a GPU-based parallel MAX-MIN Ant System*) — describes "a novel parallel implementation of the node selection procedure, based on the weighted reservoir sampling algorithm", i.e. weighted reservoir sampling as the selection primitive in ACO construction (abstract). Read in this session. No algorithm details are taken beyond that sentence and none are needed (A-Res/algorithm-A are standard, [LIT-UNVERIFIED]).

## 1. Origin problem and history
Weighted reservoir selection with exact inclusion probabilities in one pass is the standard way to draw a sample proportional to weights without materialising the stream (used as the ACO node-selection primitive per the fetched abstract). In TSP it is the natural primitive for the k-nearest sampling that every candidate-based method does.

## 2. Core mechanism and data structure
Algorithm A (exponential jumps): key_i = U_i^{1/w_i}; keep the R largest keys in a heap. Inclusion probability = min(1, R·w_i/W). Data: a heap of size R. O(m log R) for m items.

## 3. Why it wins
*[HYP]* Exactness of the inclusion probability is the property that makes a downstream estimator unbiased; the programme's candidate machinery already samples k-nearest exactly, so the gain is only for *weighted* streams (CE's p_e, PA's τ_j), where a naive "sample then reweight" is biased.

## 4. Complexity
O(m log R) time, O(R) memory, m = number of eligible edges.

## 5. Implementations
No library needed; ~15 lines in numpy. The ACO paper's GPU version is not usable here.

## 6. Preconditions and known limitations
Weights must be non-negative and computable per edge; on dense n² streams m = n² is too large for the candidate phase (the closed line) but fine for per-vertex streams (k candidates per vertex).

## 7. TSP sub-problem match
CAND (sampling, not admission), MEMORY (the reservoir).

## 8. Transfer: whole algorithm or mechanism only
**mechanism.**

## 9. Target instance families
Any; used inside CE (K6-B9-003) and PA (K6-B9-001).

## 10. Integration with LKH or our stack
Python-side utility for the wrappers; not inside LKH.

## 11. Expected gain and its source
No standalone gain; it is a correctness primitive for the weighted mechanisms.

## 12. Expected cost
Negligible.

## 13. Minimal falsifiable experiment
Selftest only: draw 10⁵ samples from a known weight vector and check empirical inclusion probabilities within 3σ of min(1, Rw/W). No CPU-heavy experiment.

## 14. Prior TSP attempts
ACO's node selection uses it (fetched abstract); the programme's candidate generation does not need it. **Not the same line as the closed candidate work:** it samples with weights *derived from the mechanism's own distribution*, not from a learnt ranker.

## 15. Risks and kill criteria
Numerical underflow for tiny weights (use log-keys); otherwise none.
