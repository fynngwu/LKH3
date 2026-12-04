# K6-B12-005 — Data layout of tour/node records (struct-of-arrays, renumbering): measured, 8.4–15.3 % on the node-test kernel, nothing from locality orders

- **Domain:** high-performance computing — memory layout / cache behaviour
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** deep-dive (measured; **screened-out as a budget multiplier**)
- **Maturity:** textbook (SoA/AoS, structure-of-arrays vs array-of-structures)
- **Modules:** BUDGET (it changes cost per trial, hence the number of trials at fixed wall time)
- **Scores:** gain=1 match=4 scope=5 overhead=1 difficulty=2 maturity=5 novelty=1 cheap=5 → priority=1+4+5+1+5−1−2=**13**
- **Sources:**
  - `[MEASURED]` this probe: `tsp/routes/r6_b12/probe_layout.c`,
    `tsp/routes/r6_b12/results/probe_layout_2026-12-04.csv`,
    `tsp/routes/r6_b12/results/summarize.py`. Host load 2.7 at run time (24 cores),
    `taskset -c 1`, one process, `OMP_NUM_THREADS=1`. 8 config-runs × 3 seeds × 2
    interleaved passes; medians reported.
  - https://arxiv.org/abs/1809.09330 — `[LIT]` cache-oblivious DP recursion via a
    "k-d grids" abstraction (abstract fetched). Supports only the general claim that
    DP recurrences can be *analysed* as cache-oblivious grid traversals; it says
    nothing about tour arrays and is not needed for the measured result.
  - No fetched source establishes a speedup number for TSP local search layouts;
    `[LIT-UNVERIFIED]` that LKH's tuning literature ranks layout as secondary.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` The structure-of-arrays vs array-of-structures trade-off is
standard HPC folklore: AoS is convenient when a pointer-chasing field (`cand` here)
lives in the record; SoA lets the compiler stream one field at a time and lets the
prefetcher keep `pred[i]` and `suc[i]` in the same page. LKH stores node records as
AoS (`SRC/INCLUDE/LKH.h`) with `Pred`, `Suc`, `CandidateCount`, `Candidate[]` and
extra fields. The question for B12 was whether the layout is a lever on the *trial
cost* — the 8–13 ms per trial at n≈2.4k (`lead-round4-candidates.md`) — and therefore
on trial counts at fixed wall time.

## 2. Core mechanism and data structure

The probe replays exactly the access pattern of LKH's first-level 2-opt test:
for a start node `t1`, read `Pred`, `Suc`, walk `Candidate[]` (=10 in default LKH),
and for each partner `t2` read `Suc(t2)` — all coordinates then read from `x[]`, `y[]`.
Four variants of the *same* arithmetic (bit-identical result, see control):

| id | layout |
|---|---|
| `aos` | `struct Node { pred, suc, cnt, *cand; }` array, original ids (**LKH**) |
| `soa` | separate `int32` arrays `pred[]`, `suc[]`, `cand[n*deg]`, original ids |
| `soa_tourorder` | `soa` after renumbering so `new_id = position in the tour` |
| `soa_morton` | `soa` after renumbering by a 10-bit-per-axis Morton cell sort |

## 3. Why it wins

Nothing "wins" — this is measurement. The only mechanism with a measured effect is
SoA's removal of the `Node` struct's 4 B `cnt` + 8 B `cand` pointer between the
`pred/suc` words: one cache line holds 16 `pred`+`suc` pairs instead of 4 `Node`s.
The total record working set at n=5000, deg=10 is only 0.2 MB, so **everything is in
L2** and the layout effect is small; on a TLB-dominant n≥50k regime the effect would be
larger but that was not measured (see §6).

## 4. Complexity

Time per node test measured (`[MEASURED]`, medians over 6 rows each):

| n | deg | aos ns | soa ns | soa tour-order | soa morton | soa/aos |
|---:|---:|---:|---:|---:|---:|---:|
| 1 000 | 10 | 2.242 | 2.070 | 2.090 | 2.040 | 0.916 |
| 5 000 | 4 | 3.478 | 2.937 | 2.929 | 2.955 | 0.847 |
| 5 000 | 10 | 2.901 | 2.510 | 2.607 | 2.551 | 0.862 |
| 5 000 | 16 | 2.670 | 2.385 | 2.397 | 2.392 | 0.889 |

Space: SoA uses the same `4(n + n·deg)` B as AoS minus the per-node pointer
overhead; at n=5000, deg=10 → 0.22 MB. No memory issue on this host — but also no
memory *relief* to claim: the arrays are already tiny compared with any dense distance matrix (n² doubles = 200 MB at n=5000), which is the scale at which this host's 1–3 GB free RAM starts to bind.

## 5. Implementations

- Our instrument: `tsp/routes/r6_b12/probe_layout.c` (programme code, no licence).
- LKH AoS layout read in `vendor/lkh3-official/SRC/INCLUDE/LKH.h` by other routes;
  we did not modify LKH this block.

## 6. Preconditions and known limitations

1. The measured effect is ~10 % on a kernel *without* the write side: real 2-opt
   updates write `Pred`/`Suc` (SoA: two scattered 4 B stores; AoS: same). Writes were
   not measured — the symbol for that is `[LIT-UNVERIFIED]` that write locality
   matters less at this n.
2. At n≥50k the working set (≥2 MB) leaves L2; the measured amortised comparison
   would have to be redone there. **Memory is the binding constraint at large n** on
   this host, and SoA does not reduce memory.
3. Renumbering by tour order or Morton order does **not** help (0.916→1.00, i.e. no
   gain over SoA on any config, 2.090 vs 2.070 at n=1k, 2.607 vs 2.510 at n=5k): the
   candidate lists already point to spatial neighbours, so the access pattern is
   already local. This kills the "space-filling-curve layout of arrays" hypothesis
   for this kernel in one measurement.

## 7. TSP sub-problem match

`BUDGET` only — a cheaper trial, i.e. more trials per wall second. Not `LOCAL`
(the search rule is unchanged) and not `MEMORY` (no history changes).

## 8. Transfer: whole algorithm or mechanism only

**mechanism** (SoA conversion of the hot node fields). A whole-algorithm transfer does
not exist.

## 9. Target instance families

All; effect measured at n=1k–5k on random tours, so it applies wherever the kernel is
the same. Not specific to clustered/grid.

## 10. Integration with LKH or our stack

Patch `SRC/INCLUDE/` to add SoA mirrors of `Pred`/`Suc`/`Candidate`, then change
`SRC/2_Opt.c`, `SRC/TwoOpt...`, `LinKernighan.c` accessors to the arrays. This is a
mechanical patch over ~30 files; a safer variant is a wrapper for the *first-level*
test only. Interface: no parameter change; behaviour identical by construction
(same moves). Constraint: LKH's `Swap`/`Reverse` also touch `Fixed`, `Active`,
`BestSuc`, `Mark` per node — converting only `Pred/Suc/Candidate` keeps AoS
elsewhere, so the gain is bounded by the fraction of time spent in first-level tests.

## 11. Expected gain and its source

`[HYP]` **+5–10 % trials at equal wall time** if 30–50 % of trial time is in first-level
node tests; 0 ppm tour quality by construction. The predicted end-to-end effect on
equal-budget tour cost is 0–? ppm: per the r1 finding (P3, cheaper trials did not buy
quality), the trial-count channel is the same channel that produced nothing before.
**Falsified** if the patched LKH gives < 2 % more trials at 10 s on 3 dev instances, or
if any per-trial-tolerance setting masks the gain.

## 12. Expected cost

Kernel measured at 2.0–3.5 ns/test; at deg=10 and n=2400, 10⁶ tests/trial would be
≈ 2.5 ms, consistent with the inherited 8–13 ms/trial (the remainder is 5-opt breadth,
gains, array updates). Implementation ~1–2 days of careful patching; regression risk is
the real cost (LKH's correctness depends on many invariants across `Pred/Suc`).

## 13. Minimal falsifiable experiment

`tsp/routes/r6_b12/`: apply the SoA patch to the first-level test; run
`pr2392`, `pcb3038`, `u1k` at 10 s, 3 seeds, control = unpatched; pre-registered
threshold ≥ +2 % trials AND cost-at-10s not worse than control by more than noise.
Cost ≈ 6 × 3 × 10 s ≈ 3 CPU-min. **Not run this block** — but the *kernel* part was
measured (§4), and it caps the whole-patch gain well below 2×.

## 14. Prior TSP attempts

Searched our knowledge base for "SoA", "struct of arrays", "layout", "cache":
none holds a layout measurement. `[LIT-UNVERIFIED]` LKH's own documentation does not
claim a layout choice; Concorde's code uses arrays and its speed advantage is usually
attributed to branching/cutting rather than layout. No fetched source found on the
topic — recorded as a gap.

## 15. Risks and kill criteria

1. **Effect-size risk (dominant):** 8.4–15.3 % on a kernel that is part of a trial, not
   8.4–15.3 % on trials. Kill if the patched trial gain is < 2 %.
2. **Correctness risk:** SoA duplication of state can desynchronise from `Node.pred`
   under `Swap`/`Reverse` — a silent wrong-tour bug. Kill on any verification failure.
3. **Transfer-to-nothing risk:** trial count is not the bottleneck (r1 P3); kill
   unless a companion budget rule converts trials into ppm.
