# K6-B11-005 — parasail: SIMD vectorisation *and profile reuse* for many tour-to-tour alignments

- **Domain:** bioinformatics (SIMD pairwise alignment library)
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** MERGE
- **Scores:** gain=2 match=4 scope=4 overhead=1 difficulty=3 maturity=4 novelty=2 cheap=3 → priority = 2+4+4+3+2 −1 −3 = **+11**
- **Sources:**
  - https://raw.githubusercontent.com/jeffdaily/parasail/master/README.md — Smith-Waterman (local), Needleman-Wunsch (global), semi-global (`sg_qb`, `sg_qe`, `sg_qx`, `sg_db`, `sg_de`, `sg_dx`, and combinations); vectorisation "**diagonal, blocked, striped, prefix scan**"; "by default … no automated test suite at this time"; **profile reuse**: "There is a special subset of functions that enables this behavior … a query profile can be created and reused for subsequent alignments. This can noticeably speed up applications such as database search"; **one** banded function `parasail_nw_banded(s1, s1Len, s2, s2Len, open, gap, k, matrix)`; SAM CIGAR output; "when any of the algorithms open a gap, only the gap open penalty alone is applied".
  - https://raw.githubusercontent.com/jeffdaily/parasail/master/LICENSE.md — Battelle BSD-style; citation of the parasail paper requested in publications.
  - https://api.github.com/repos/jeffdaily/parasail — repository metadata: C, licence field `NOASSERTION`, last push 2025-08-27.

## 1. Origin problem and history

*Evidence in this section: [LIT].*
parasail exists because sequencing throughput outran scalar DP. It implements the whole family of SIMD alignment strategies in one C library with runtime CPU dispatch, so an application can pick a strategy without porting code. The *profile reuse* feature was added for database search, where one query is aligned against many targets. [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT].*
- Striped vectors (Farrar): the DP column's neighbours are spread across lanes, so a dependency-free update is possible.
- Prefix-scan vectors: an alternative lane assignment that computes the whole column with a prefix scan, "often faster for global alignment" (README).
- Profiles: the query's substitution scores pre-computed per lane and reusable across targets.
- Band: a single banded NW entry point with band width `k`.

## 3. Why it wins

*Evidence in this section: [HYP].*
Not a new idea — the same alignment idea as K6-B11-004 — but the right *cost profile* for the MERGE stage: if a fixed parent `A` is aligned against `m` candidate partners `B_1..B_m` (e.g. a population of tours from restarts), profile reuse turns `m` independent DPs into `m` DPs with a shared query profile, and the vector code is C-speed. The TSP benefit is therefore in the **constant**, not the idea: it makes "align against the whole population" affordable inside a 60 s budget.

**Why over |E|?** Same as K6-B11-004: the comparison unit is merge quality at matched cost. parasail changes the cost axis only, and therefore cannot rescue a merge that does not work.

## 4. Complexity

*Evidence in this section: [LIT-UNVERIFIED].*
Same DP asymptotics as any alignment: `O(|A|·|B|)` dense, `O(|A|·k)` banded. SIMD gives an ISA-dependent constant, typically the number of lanes; we do not have a fetched number for the speed-up and will not write one. [LIT for the strategies; LIT-UNVERIFIED for any constant]

## 5. Implementations

*Evidence in this section: [LIT].*
C99 library with autotools/CMake/Meson builds, app in `apps/parasail_aligner`, Python bindings in a separate `parasail-python` project (referenced, not fetched). Licence: Battelle BSD-style; GitHub does not classify it (`NOASSERTION`), so legal review is required before vendoring, and the citation clause applies to any publication based on it. The README states there is **no automated test suite** at this time — a maintenance signal.

## 6. Preconditions and known limitations

*Evidence in this section: [LIT].*
- No Myers bit-vector path: for large, similar sequences Edlib is documented to be the better fit (Edlib README states it "works best for large, similar sequences").
- The "only the gap open penalty is applied" rule means an affine (open + extend) model is not what is implemented on the first gap — for tour blocks this is actually convenient (we want wholesale block replacement, not per-city gaps).
- No automated test suite (README) — a risk for a research instrument.
- Semi-global modes (`sg_*`) are exactly what a cyclic tour needs (free end gaps), a genuine advantage over a plain NW encode of a cycle.

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`MERGE` only. It is an implementation dependency of the K6-B11-004 idea, not an independent mechanism.

## 8. Transfer: whole algorithm or mechanism only

`whole` (as a library call). Nothing about scoring or matrices transfers; we supply a 0/1 "same position" scoring.

## 9. Target instance families

*Evidence in this section: [HYP].*
Any family where MERGE is used; no family-specific behaviour.

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Replacement for the innermost loop of an alignment-based EAX variant; linked into a C/C++ merge stage. Not an LKH patch.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
Speed only: predicted **2–10×** wall-clock reduction for "one parent vs a population" alignment vs a scalar Python DP; falsified if < 2× at n = 1 000. Zero tour-quality gain by itself.

## 12. Expected cost

*Evidence in this section: [LIT-UNVERIFIED].*
Build cost once; `O(n)` memory per alignment. Trivial.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP].*
Deferred until K6-B11-004 shows a merge advantage. Then: time `parasail_nw_banded` vs `edlibAlign` vs our Python banded DP on the 10 real tour pairs from K6-B11-004 §13 at n = 1 002 and n = 2 392; a 2× speed-up on parasail vs Edlib would justify the licence review; otherwise stay on Edlib. No probe run.

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].*
Searched the records for "parasail", "SIMD alignment": none. B12 owns HPC/vectorisation; the overlap is that B12 may independently propose SIMD DP, but its object is the *cost matrix*, not tour strings.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. Licence review rejects `NOASSERTION` ⇒ stay with Edlib (MIT).
2. Edlib is already fast enough at n ≤ 10^4 ⇒ parasail is dead weight; kill.
3. No automated test suite plus research-instrument use ⇒ results need an independent DP check (we have one in K6-B11-004).
