# K6-B11-004 — Banded / bit-parallel edit-distance alignment of two tours (Myers + Edlib)

- **Domain:** bioinformatics (pairwise sequence alignment)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (Edlib, published in Bioinformatics per its own README)
- **Modules:** MERGE, LOCAL, PERTURB
- **Scores:** gain=3 match=4 scope=4 overhead=2 difficulty=2 maturity=4 novelty=3 cheap=4 → priority = 3+4+4+4+3 −2 −2 = **+14**
- **Sources:**
  - https://raw.githubusercontent.com/Martinsos/edlib/master/README.md — Edlib "Calculates edit distance (Levenshtein distance)"; "can find **optimal alignment path** (instructions how to transform first sequence into the second sequence)"; modes **global (NW)**, **prefix (SHW)**, **infix (HW)**; "editable characters", upper bounds; "**Uk**konen's banded algorithm to reduce the space of search … time complexity is still quadratic", "Hirschberg's algorithm … **space complexity is linear**", time `O(T*Q)`, space `O(T+Q)`; "works best for large, similar sequences, since such sequences get the highest speedup from banded approach and bit-vector parallelization"; alphabet must be ≤ 256; based on **Myers's bit-vector algorithm**; publication "Edlib: a C/C++ library for fast, exact sequence alignment using edit distance. Bioinformatics 2017" (DOI as printed in its README).
  - https://raw.githubusercontent.com/Martinsos/edlib/master/LICENSE — MIT ("Copyright (c) 2014 Martin Šošić").
  - https://api.github.com/repos/Martinsos/edlib/license — GitHub reports SPDX **MIT**.
  - https://raw.githubusercontent.com/jeffdaily/parasail/master/README.md — parasail: SIMD C implementation of Smith-Waterman (local), Needleman-Wunsch (global) and semi-global variants; vectorisation strategies striped/scan/diag/blocked; **one banded function** `parasail_nw_banded(..., k, ...)`; traceback via SAM CIGAR; "when any of the algorithms open a gap, **only the gap open penalty alone is applied**" (no affine extension on the first gap).
  - https://raw.githubusercontent.com/jeffdaily/parasail/master/LICENSE.md — Battelle BSD-style: redistribution and use allowed, but publications based on it "should include the following citation" (parasail paper). GitHub API reports licence `NOASSERTION` for this file.

## 1. Origin problem and history

*Evidence in this section: [LIT].*

Sequence alignment was built to answer "how do I transform one string into another with the fewest edits, and where are the edits?" — for DNA, the strings are long, the alphabet is tiny (4), and the differences are few. Myers's bit-vector algorithm exploited exactly that: for strings of length `Q` and `T` it packs the whole DP column into machine words. Edlib is the engineering culmination, and it is the reference implementation the field uses for edit distance on long, similar sequences. [LIT]

The TSP object is the same shape: **two tours of the same instance are two cyclic strings over an alphabet of size `n`, of equal length `n`, differing in few positions.** E4-RE-002 already measured that the difference is "3–6 small cycles" — i.e. a small number of *blocks* moved. That is precisely the regime in which banded alignment is strong: large, similar sequences.

## 2. Core mechanism and data structure

*Evidence in this section: [LIT] for Edlib/Myers; the TSP encoding is ours.*

1. **Encode.** Relabel tour `A` so that `A = 0,1,…,n-1` in order. Tour `B` becomes a permutation of `0..n-1`. To handle the cyclic ambiguity and both orientations, test the 2n rotational × 2 orientation alignments — but in practice: fix `A` as the identity, and choose the rotation of `B` that puts `B[0] = 0` (or all k with a good `B` rotation, see §13).
2. **Align** `B` against `A` with *global* alignment and a tight band. The P-positions of the alignment are exactly the descending/re-versed blocks; the identity positions are edges common to `A` and `B`.
3. **Edits → moves.** A run of `M` consecutive positions where `B` is out of order (a "gap block") is a segment that has been relocated (a transposition, i.e. an Or-opt-like move of arbitrary length) or reversed (a 2-opt move). A *run* of reversals is one block swap with the direction reversed. This gives a decomposition of `A → B` into `#blocks` segment moves.
4. **Use as merge.** Given two parents `A`, `B`, align them, take the "identity" edges (common to both, the units of the merge), and on each block choose parent A's or B's version — this is the EAX/GPX idea with a *contiguous, alignment-defined* block boundary instead of a random one.

The data structure is just a DP table with a band of width `2k+1`, `O(n·k)` cells; Myers packs each column into `n/64` words.

## 3. Why it wins

*Evidence in this section: [HYP]; the regrowth argument is ours.*

Two mechanisms, both about the **edge set**, not about a scalar:

- **A. It is the cheapest way to name the moves that differ.** E4-RE-002 says two good tours differ in 3–6 cycles, and E5-A6-002 says a single alternating cycle in the tiny-n regime. An alignment of two tours costs `O(n × band)` and yields a *small list of segments*. If the band is small (which E4-RE-002 predicts it is), this list is much shorter than the edge-set symmetric difference (`|A Δ B|` edges = all boundary edges of all moved blocks). **The symmetric difference is a set of edges; the alignment is a set of segment moves that preserves internal structure.** Internal structure is exactly what 2-opt and Or-opt destroy and rebuild, and it is what makes a merge return a tour the local search has already partly explored.
- **B. The EAX literature's insight re-derived.** EAX merges by alternating cycles and then greedily removes intermediate vertices. The alignment decomposition gives a *principled* block partition: blocks are the P-positions' extents, not random. Whether this is better than EAX's own random block selection is the experiment, and the EAX literature is the baseline to beat, not the theory to adopt.

**Why over |E|?** Because the *count* of aligned blocks is not |ΔE| and not a function of it: two tours with the same symmetric difference can have very different block decompositions (e.g. one move of a long block versus many small transpositions). The relevant claim is not "blocks predict cost" but "blocks generate better children at equal cost". The comparison unit is therefore *merge quality at matched move count*, and the baseline is the symmetric-difference block decomposition used by EAX, not a correlation.

## 4. Complexity

*Evidence in this section: [LIT] for Edlib, [LIT-UNVERIFIED] for extrapolation.*

- Edlib global with band k: `O(n·k)` bit-operations, `O(n)` space (Hirschberg). For `n = 10^4` and band 200 that is 2 million cells, milliseconds in C. [LIT]
- Without a good band, `O(n²)` — at n = 10 000 the dense table is 10^8 cells, still feasible in time but wasteful; the band is the whole point.
- Alphabet: Edlib requires one symbol per byte, i.e. alphabet ≤ 256. **Tours with n > 256 violate this.** The encoder must map the *aligned positions* to symbols after relabelling — which is fine, because after relabelling A as the identity, B's symbols are integers `0..n-1` — but the raw Edlib C API cannot take them. Two escapes: (i) re-encode B as the *offset from its position* (`B[i] − i`), a small-alphabet sequence whose values are the displacement; (ii) use the DP directly with a band (our own 60-line implementation). Both are available; the second is licence-free.
- parasail has no Myers path; it is SIMD-vectorised DP and a banded NW, with the documented "only gap open is applied when a gap opens" behaviour — fine for us if we use match/mismatch only with no gap penalties over long blocks (i.e. a *Hamming-style block* model, which suits tours: a block is either kept or replaced wholesale).

## 5. Implementations

*Evidence in this section: [LIT] for the licences read.*

| package | language | licence (read) | notes |
|---|---|---|---|
| Edlib | C/C++ | **MIT** | `edlibAlign(...)`, `edlibNewAlignConfig(upper_bound, mode, task, extra_equalities, n)`, `edlibAlignmentToCigar`; Python bindings on PyPI |
| parasail | C (SIMD) | **Battelle BSD-style**, GitHub `NOASSERTION`; citation requested for publications | `parasail_nw_banded(s1, len, s2, len, open, gap, k, matrix)`; profile reuse speeds a query against many targets |
| our own banded DP | Python | repo | what the minimal experiment should use (no external dependency, no licence question) |

Vendoring: Edlib is MIT and tiny (a header + one cpp). It is the natural first choice *if* the re-encoding in §4 is used. parasail is overkill for `n ≤ 10^4` and carries a citation obligation.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP], [DOMAIN].*

- **Cyclic strings.** Edlib's NW mode aligns linear strings; a tour is a cycle. A naive NW of `(A, B)` fixes the rotation of A only. The alignment quality then depends on the rotation of B relative to A. Two fixes: try all n rotations of B against identity A (cost × n, unacceptable at n = 10^4), or use the standard trick of aligning `B·B` against `A` in **infix (HW)** mode, which finds the best placement of A inside two copies of B at the cost of a doubled target. The latter is the right primitive and Edlib supports HW. [LIT for HW mode]
- **Both orientations.** A second pass on `reverse(B)`.
- **Re-labelling is a relabelling of the *tour*, not of the instance.** Every alignment result must be mapped back before any cost is computed; a bug here is silent (the costs look plausible).
- **Edits ≠ moves in a metric.** A DP that minimises *edit count* does not minimise tour cost. The alignment is used to *name* blocks; their quality is measured by the resulting tour cost, never by the alignment score.

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
- `MERGE`: the primary use — two parents → one child, block-wise, with blocks from the alignment.
- `LOCAL`: a "block re-insertion" move family, where 2-opt is the special case of a block of length 1 reversed.
- `PERTURB`: a *structured double bridge* that applies a 4-block permutation from the alignment's CIGAR. (Compete with E4-RE-002's repair-path decomposition, which says 3 simultaneous exchanges suffice.)

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [DOMAIN], [HYP].*
`whole` for the computation (Edlib runs directly on the encoded tours), `mechanism` for the usage. What does not transfer: alignment *scores*, scoring matrices, affine gaps, BLOSUM-style substitution — tours have no similarity between cities, only between *positions*.

## 9. Target instance families

*Evidence in this section: [HYP].*
- Best: any family where two independent runs of LKH reach different basins with a few large cycles — E4-RE-002 measured exactly that on d1291 (circle) and fl1400 (clustered). So: `d1291`-like, `c1k`, `c5k`, `pr1002`, `pr2392`.
- Worst: the plateau case (fl1400: 37–47 trails, hundreds of edges) — there the band must be nearly full width, and the "few blocks" premise fails.
- n: any; the band is the parameter.

## 10. Integration with LKH or our stack

*Evidence in this section: [LIT-UNVERIFIED] for LKH file names.*
Standalone MERGE stage: an EAX-style recombination loop that calls `align(A, B)` and constructs the child, then a tour-file rewrite (`LKH` can be started from any tour). No `SRC/` patch needed, which makes this the cheapest hypothesis of the route to test end-to-end. Interface: `align_tours(D, A, B) -> [(block_start, block_end, source, reversed)]`.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
Predicted: a *recombination* that preserves more of both parents than edge-set symmetric difference. Magnitude bracket **1–4 %** vs an equal-update 2-opt descent control across independent-restart LKH pairs; falsified if < 0.5 % on 10 pairs. The gain, if any, comes from *better tours per merge*, not from cheaper merges: alignment costs `O(n·k)` per pair which is noise.

## 12. Expected cost

*Evidence in this section: [LIT] for complexity.*
Per merge: `O(n·k)` for two passes (orientation) and possibly a `2n` target for the infix trick. At n = 10^4, band 100: ~4 M cells, well under a second in C, a few seconds in Python. Memory `O(n)`. The cost is *per merge*, amortised over the trials spent descending the child.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.*

| item | value |
|---|---|
| instances | `pr1002`, `c1k`, `eil101` (dev) |
| parents | two tours from *independent* LKH restarts at 3 s (or our 2-opt descents from two random permutations if LKH must not be used) — E4-RE-002 shows those are in different basins |
| operator | alignment-block merge (infix HW of `A` in `B·B`, both orientations, band `k = 4·|A Δ B|` and `k = 2·|A Δ B|`) |
| control | (i) EAX-style random-block merge with the same number of blocks as the alignment found; (ii) plain 2-opt descent from the better parent with the same number of *tour evaluations* |
| metric | child cost after an equal *descent* budget (2-opt + Or-opt to a local optimum) |
| success | alignment merge beats control (i) on ≥ 6/10 pairs by > 0.5 % median improvement, and beats control (ii) at matched evaluations |
| cost | ≤ 1 CPU-hour, no memory beyond O(n) |

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].*
The programme has EAX and GA baselines (`tsp/solvers/`, `research/notes/eax-baseline.md`) and E4-RE-002 characterises the OPT Δ LKH difference. No alignment operator on tours exists in the records. External: EAX (Nagata–Kobayashi) is the TSP-evolutionary state of the art; its recombination is cycle-based, not alignment-based. Not fetched this session.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. The aligned block structure is essentially the edge-set symmetric difference re-encoded (i.e. blocks = connected components of `A Δ B`), in which case the operator adds nothing over EAX ⇒ kill at the first measurement of "number of alignment blocks vs number of `A Δ B` components".
2. On plateau instances (fl1400-like) the band is uninformative and the operator degenerates to random.
3. Edlib's ≤ 256 alphabet forces a re-encoding whose noise pollutes the blocks ⇒ use our own banded DP.
