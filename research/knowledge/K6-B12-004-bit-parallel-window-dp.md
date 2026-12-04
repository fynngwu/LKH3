# K6-B12-004 — Bit-parallel exact DP over a 20-city window (CP "n ≤ 24" technique) as an exact-window optimiser

- **Domain:** competitive programming / combinatorial optimisation — bitmask DP
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** deep-dive (arithmetic analysis) — **screened-out as a quality lever**, open as a *cost* lever for the `k ≤ 16` horizon
- **Maturity:** textbook (bitmask DP with pruning is the standard CP technique for TSP up to n≈20 in practice)
- **Modules:** SUBSOLVE, BUDGET
- **Scores:** gain=2 match=4 scope=3 overhead=3 difficulty=3 maturity=5 novelty=2 cheap=2 → priority=2+4+5+2+2−3−3=**9**
- **Sources:**
  - https://arxiv.org/abs/1809.09330 — Abstract: cache-oblivious DP recursion mapped to a "k-d grids" abstraction, giving improved sequential and parallel cache-oblivious DP algorithms "even without considering the read-write asymmetry". Supported: `[LIT]` the *recurrence shape* — a 2^n DP over subsets can be expressed as a k-d grid traversal whose I/O cost is analysable; used in §4 and §2.
  - Local `[MEASURED]` instrument baseline: `research/notes/r2-block-lns.md` (m=10..18 exact window DP: ms/window, dp transitions, memory ~24 MB at m=18, 0 improvable of 9 571 windows on mature tours). This is *not* a fetched literature source; it is our own instrument.
  - No fetched source supports competitive-programming benchmark claims; any statement about what CP solutions achieve is `[LIT-UNVERIFIED]`.

## 0. Why this record exists

Q4 of the brief: *does bit-parallel exact DP over a 20-city window at 10⁶ windows/s change
the economics of exact window optimisation (0 ppm in Round 2)?* The answer has a hard
floor: **0 ppm is a property of the instance, not of the solver** — the DP result on
those windows was already exact, and faster exactness cannot find improvements that do
not exist. So the only surviving question is *cost*, and cost has an arithmetic answer
(§4) that says 10⁶ windows/s is unreachable at w=20 on this host, but ~4× is reachable
against the current instrument (which used a full 2^m×m int32 table per window).

## 1. Origin problem and history

`[LIT-UNVERIFIED]` In contest programming the Held–Karp DP `dp[S][v]` over subsets with
`dp[∅][start]=0`, `dp[S∪{v}][v] = min_u dp[S][u] + c(u,v)` is the standard exact TSP
up to n≈20–24. The engineering tricks (not theory) are: iterate `S` upward so `S∖{u}`
is already computed; store 32-bit ints; place `S` outermost so one layer of `2^w` fits
in cache and the inner loop over `u` is a gather of `w` ints; prune with a running
best + lower bound. None of this changes the asymptotic `2^w w²` work, only the
constant and the memory traffic.

## 2. Core mechanism and data structure

Window DP as used by the programme (`coarsen.py` `locked_min_ports`, `r2-block-lns`
`blocklns`): window = `m` cities with fixed outside endpoints `a,b`; state
`(S, v)` = visited set `S ⊆ {1..m}`, current endpoint `v ∈ S` (or `v` = one of the two
`a,b` ports). Two storage orders matter:

1. **state-major**: `T[S][v]` for `S = 0..2^m-1`, `v = 0..m-1` — size `2^m·m`.
   At m=18, int32 ⇒ 4.2 M cells = 17 MB; parents uint8 another 4.2 MB (r2 used
   ~24 MB, consistent).
2. **layer-swept** (the only one that can approach 10⁶ windows/s): process `S` in
   increasing popcount; at step `j` only layers with `|S| = j` and `j+1` are live ⇒
   `2 · C(m, j)` cells. Peak at `j = m/2`: `2·C(20,10) = 369 512` int32 = 1.5 MB — L2-resident.
   Parents for reconstruction are the price: to rebuild the optimal order you need the
   `argmin` path, i.e. `m·C(m,j)` bytes per layer, or a re-run (`m` DP passes) to
   recover each step.

The "bit-parallel" element in CP practice is not packing DP values into words (they are
min-plus, which does not vectorise into AND/OR) — it is that the *set* is a machine word,
so "for each `u ∈ S`" is a bit-scan over a 32/64-bit register, and `S ∖ {u}` is one
AND. Real vectorisation of the inner min requires `w`-wide min-of-adds (AVX2 has
`_mm256_min_epi32`; a gather of `T[S∖{u}][·]` is the bottleneck, not the add).

## 3. Why it wins

For the *window* problem the win is purely constant-factor: the DP was already exact.
The win is over the **code**, not over the tour: r2's ms/window (0.13 at m=10 → 88 at
m=18) is dominated by int32 gathers and by writing the whole `2^m·m` table. A
layer-swept int32 DP with a running lower bound cuts peak memory 20× and improves
cache locality. `[LIT]` (1809.09330) DP recurrences are cache-oblivious-analysable;
the subset DP is a k-d-grid traversal. This does not change the 0-ppm fact.

Where it *could* matter: the programme's exact-DP horizon `k ≤ 16`
(`coarsen.py:668`). At the cost level, `k` = 20 becomes memory-viable (1.5 MB/layer),
so a *16 → 20* horizon extension at the same wall cost becomes possible. That is a
`DECOMP`/`SUBSOLVE` capability question, and it is *bounded by the same 0 ppm* (K6-B12-001
§11): no improvable 20-window found on mature tours at m ≤ 18 implies we would be
spending the same CPU for a wider but equally empty search.

## 4. Complexity — the arithmetic that decides Q4

Work per window: `w(w−1)2^{w−2}` transitions — at w = 20 that is
`20·19·2¹⁸ = 99.6 M` transitions. [This matches r2's count for m=18: `18·17·2^16 = 20.0 M`,
and its measured 88 ms ⇒ ~5 ns/transition.]

| quantity | w = 20 value |
|---|---|
| transitions / window | 9.96 × 10⁷ |
| at 1 ns/transition (best case, pure int32, L1/L2 resident) | 0.100 s per window |
| windows per second (sequential, one core) | ≈ **10** |
| windows needed to reach 10⁶/s | need 1000× more cores than 24, or 10⁷ fewer transitions |
| memory, state-major int32 | `2²⁰·20·4 B = 83.9 MB` (a whole host's free RAM per worker) |
| memory, layer-swept int32 + uint8 parents at j=10 | `369 512·5 B ≈ 1.8 MB` |
| memory traffic if 10⁶ windows/s at state-major | 10⁶ × 84 MB = **84 TB/s** (host DRAM ≈ 10¹–10² GB/s) |

So: **10⁶ exact 20-city windows/s is not attainable on this host by any layout** —
it would require ~10¹⁴ transitions/s. The brief's premise (10⁶ windows/s) is off by
5–6 orders of magnitude for w = 20; at w = 14 the transition count is
`14·13·2¹² = 0.75 M` ⇒ ~1.3 ms at 1 ns, ~100–770 windows/s single-core (r2 measured
0.90 ms at m=12 and 5.23 ms at m=14 — same order). The parallel cache-oblivious results
of `[LIT]` 1809.09330 help the constant, not the exponent. 24 cores at w = 20 give ~240
windows/s — **not** 10⁶.

## 5. Implementations

| artefact | language | licence | could we vendor |
|---|---|---|---|
| `tsp/solvers/blocklns/` (our own, in repo) | C | programme code | yes — extend it |
| BitMagic rank/select compressed vectors (`tlk00/BitMagic`) | C++17 header-only | **Apache-2.0** (`.../BitMagic/master/LICENSE`, read) | not needed; README (fetched) describes compressed bit-vectors and rank-select vectors — useful for *membership tests*, not for min-plus DP |
| no CP library is worth vendoring for 100 lines of loop | — | — | — |

## 6. Preconditions and known limitations

Precondition for a *quality* gain: windows must contain improvable permutations. On
mature tours they do not (r2, 0/9 571). Precondition for a *cost* win: windows must be
evaluated in batches with shared endpoints so the layer sweep is reused — but each
window has different outside endpoints, so only the *distance matrix slice* is shared
(`O(w·n)` reads, negligible). Limitations on TSP: (i) min-plus is not bit-parallel;
(ii) reconstruction parents double memory unless a multi-pass re-run is paid;
(iii) the "port" formulation drops from `w` to `w − 2` interior points, halving the
transition count — the programme already does this, so the w = 20 figure above is
already generous.

## 7. TSP sub-problem match

`SUBSOLVE` — the exact window solver — and `BUDGET` — the decision of when to spend
window CPU. Not `LOCAL`: this computes an exact reordering, not local moves.

## 8. Transfer: whole algorithm or mechanism only

**mechanism** (the layer-swept, parent-free, running-bound variant of the DP). The
"whole algorithm" (exact TSP by subset DP) is already the programme's horizon and
cannot scale past ~20.

## 9. Target instance families

Clustered/holey instances where a window's *internal* geometry is messy (earlier r2
control: improvable windows have max edge 12–18× the non-improved mean) — but only
after a kick, when improvability exists at all.

## 10. Integration with LKH or our stack

`tsp/solvers/blocklns/` (existing instrument) — replace the per-window full table with a
layer sweep; keep the `--verify` and `--selftest` paths. `coarsen.py:668` — raise `k`
cap to 20 only behind a memory guard (`k ≤ 20` requires the layer sweep; the current
`2^k·k` int32 at k = 20 is 84 MB). Interface: unchanged CLI; new `--layer-sweep` flag
and a `peak_mem` field in the JSON stats line.

## 11. Expected gain and its source

`[HYP]` **Tour quality: 0 ppm** (the Round-2 data are exact and empty). **Cost: 2–4×
fewer ms/window at m = 14–18 and 4× less peak memory**, enabling w = 20 within 2 MB
instead of 84 MB. The cost gain only converts to tours if the freed CPU is spent on
windows that *can* improve — i.e. it is worth doing only inside a kick-driven pipeline,
and E5-A7-002 already shows cheaper trials do not automatically buy quality.

## 12. Expected cost

Implementation 1–2 days in C on an existing instrument. Memory: 1.8 MB/layer at w = 20,
vs. 84 MB state-major — decisive on this host (1–3 GB free). No preprocessing.

## 13. Minimal falsifiable experiment

Re-run `blocklns` on the **kick control** of `r2-block-lns.md` (2 kicked tours of u5k,
seed 7), m = 14, old vs layer-swept implementation. Pre-registered: (a) identical
window outcomes and identical gains (exactness unchanged) — a divergence is a bug, not a
result; (b) ms/window improved ≥ 1.5×; (c) peak RSS at m = 18 ≤ 25 % of the old
binary. Cost ≈ 2 CPU-min, memory ≤ 100 MB. **Not run this block** (no LKH timing runs;
the probe budget is spent on K6-B12-005).

## 14. Prior TSP attempts

Searched `research/notes/r2-block-lns.md`, `research/knowledge/INDEX.md` for "bit-parallel",
"bitmask", "Held-Karp": the Held-Karp DP is used as a *bound* (K6-B3-007) and as exact
window solver (r2), never as a bit-parallel/vectorised window solver. `[LIT-UNVERIFIED]`
CP practice for TSP ≤ 24 is standard but no fetched source is quoted here.

## 15. Risks and kill criteria

1. **Premise risk (already hit):** the "10⁶ windows/s" target is 5–6 orders of magnitude
   off; anyone planning a design around it must read §4 first.
2. **Empty-search risk:** speeding up a search that finds nothing gives nothing —
   kill the quality claim permanently; keep only the cost claim.
3. **Memory risk:** the state-major table is the natural implementation and is 84 MB at
   w = 20 — kill any variant that does not fit in ≤ 8 MB per worker.
