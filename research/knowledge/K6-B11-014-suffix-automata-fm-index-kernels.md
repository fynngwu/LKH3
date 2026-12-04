# K6-B11-014 — Suffix automata / FM-index / sequence kernels over tour strings

- **Domain:** bioinformatics (string indexing, sequence kernels)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** production indexing data structures; kernel methods in ML
- **Modules:** MEMORY (blocked), CAND (blocked)
- **Scores:** gain=1 match=1 scope=4 overhead=3 difficulty=2 maturity=5 novelty=2 cheap=3 → priority = 1+1+5+3+2 −3 −2 = **+7**
- **Sources fetched this session:** none. `## 9` holds the background as `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED].* Suffix automata, suffix arrays and the FM-index (Burrows–Wheeler transform) give linear-size text indexes with fast pattern matching — the backbone of read aligners. Sequence kernels (e.g. string/spectrum kernels) let a classifier compare strings. Unverified this session.

## 2. Core mechanism and data structure

*Evidence in this section: the TSP mapping is ours.*
A tour is a cyclic string over an alphabet of size `n`. A **suffix automaton** of the tour gives, in `O(n)` time/space, the structure of *all substrings* of the tour — i.e. all contiguous vertex sequences. An FM-index would allow counting how many times a given vertex sequence occurs in a tour in `O(length)`.

The tempting TSP use is **MEMORY**: store the "patterns" (short city sequences) that improved a tour, and reject moves that recreate a pattern that failed before. Two obstructions, both structural:

1. A **tour has each symbol exactly once.** Every substring of length ≥ 2 occurs *exactly once*. A suffix automaton on a tour is a complete index of a text with no repeats — its only content beyond the tour itself is the set of contiguous vertex sequences, which is `O(n²)` of them, none repeated. The FM-index's counting power (multiplicity) is exactly the thing that is degenerate.
2. **Blocking is unsafe.** A pattern that failed inside one tour says nothing about a different tour: the cost of a substring is not context-free (the gap from the end of the block back to the start of the tour is what 2-opt changes). This is the same locality defect proved in X5-A3-002 (local loss estimators are blind to joint lock cost), with a concrete witness: two edges that are individually free can be jointly expensive.

## 3. Why it wins

*Evidence in this section: [HYP].* It cannot win on the index side (obstruction 1 is a theorem about the object: all substrings of a permutation are distinct, so an index is a tautology). It could in principle win as a **recombination** primitive if "short substrings of good tours" were a useful currency — but that is a *sequence kernel*, and the block-alignment operator (K6-B11-004) is the cheaper way to consume the same information.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].* Suffix automaton `O(n)`; FM-index `O(n)` build, `O(m)` count for pattern length `m`. All cheap — the obstruction is structural, not cost.

## 5. Implementations

*Evidence in this section: —* Not fetched. (String kernels are available in `sklearn`'s text utilities; not evaluated.)

## 6. Preconditions and known limitations

*Evidence in this section: derived above.*
- **Distinct-substring tautology**: on a permutation, the suffix structure adds nothing beyond the permutation.
- **Non-context-free cost**: a block's cost depends on where it is inserted.
- **Alphabet size**: `n` > 256 breaks byte-based indexes (same issue as Edlib, K6-B11-004).

## 7. TSP sub-problem match

`MEMORY` (blocked by X5-A3-002) and `CAND` (blocked; candidates come from geometry, not string patterns).

## 8. Transfer: whole algorithm or mechanism only

`analogy-only`.

## 9. Unverified background

*Not fetched; no numbers.*
- `[LIT-UNVERIFIED]` A suffix automaton of a string has linear size and recognises all substrings.
- `[LIT-UNVERIFIED]` The FM-index combines the BWT with rank/select bitvectors for compressed pattern matching.
- `[LIT-UNVERIFIED]` The spectrum (k-mer) kernel counts shared k-mers between strings.

## 10. Integration with LKH or our stack

None proposed.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Predicted **0 %**; screened out.

## 12. Expected cost

*Evidence in this section: [HYP].* `O(n)` — irrelevant given the screen.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP].* Not run. The decisive observation is symbolic, not computational: a suffix automaton of a permutation has exactly one occurrence of every substring, so a "pattern library" of length ≥ 2 cannot be used. A one-line check (build the automaton on a 20-element tour and count occurrences) confirms it in seconds; no probe needed.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Searched records for "suffix", "FM-index", "k-mer": none. The MEMORY line for move rejection is closed-family: X5-A3-002 (loss not local), and the Round-5 table entry for "learning candidate admission/ranking" CLOSED (`E4-RK-001`, `E4-AUX-001`).

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Distinct-substring tautology ⇒ index adds nothing.
2. Unsafe blocking (X5-A3-002).
3. Its useful content (short shared sequences) is subsumed by K6-B11-004.
