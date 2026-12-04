# B11 handoff — state, next actions, open questions

- **From:** b11-topology
- **Date:** 2026-12-04
- **State:** block-1 deliverables written; **nothing committed**; probes run within the resource contract (2 single-process runs, ≤ 150 s each, n ≤ 1 002, no LKH).

## 1. State to restore from

Read in this order: `research/routes/B11/NOTES.md` → this file → `REPORT.md` → `research/domains/B11-signal-topology-bio.md` → K6-B11-001 and K6-B11-003 → K6-B11-018 → H6-B11-001/002/003.

Two measured facts carry the whole route:

1. On eil101, the local kNN-loss estimator chose `k = 20` for k-means, which had teeth 2 of a 19-point sweep whose oracle was 19, while a random Voronoi partition had 16. **Partition quality does not order teeth** (H6-B11-003, half-supported).
2. Alignment-block crossover never beat the best of 8 random block assignments on 6 pairs at n = 101 (worst +8 on 634), and 4/6 were erased by the descent (H6-B11-002, easy regime saturated).

## 2. Next actions (in priority order)

| # | action | cost | prerequisite | artefact |
|---|---|---|---|---|
| 1 | Extend probe 1 to `c1k` only (pr1002 was the timeout), with reps = 3 and k-sweep = {4, 8, 16, 20, 32}; add runs `r` and kernel-trap flag to every row | 40 CPU-min | none | `probe_persistence_drivable.json` |
| 2 | Build the three holey instances (`h1_200`, `h3_1000`, `h5_1000`) and run the instrument check on `w` (100 perturbations of `p_h`, integrality, stability), before any cost experiment | 20 CPU-min | instance generator (S1 or B11 itself, ~60 lines) | `tsp/routes/r6_b11/instances/holey/` |
| 3 | Probe 2 at n ≈ 1 002 with **matched accepted-move counts** rather than descent-to-optimum; parents from independent ILS chains with 100+ iterations so block count is high | 40 CPU-min | none | `probe_alignment_merge.json` (extend) |
| 4 | Zero-cost check for K6-B11-010: per-cluster entry multiplicity of a good tour on `c1k`; if `max ≤ 2`, archive the record | minutes | an LKH tour file | none |
| 5 | Only if 2 passes: the winding-vs-cost regression of H6-B11-001 | 20 CPU-min | 2 | `winding_probe.json` |

## 3. Open questions

- **Kernel trap quantification.** What fraction of an LKH tour's time is spent on incumbents where every group is contiguous? If small, H6-B11-003's live regime is operationally empty and the partition sibling hypotheses are all misframed.
- **Why does `r` not explain teeth on eil101?** k-means at `k̂` has `r = 40` (more runs) and teeth 2, while random Voronoi at κ = 6 has `r = 20` and teeth 16. Either the teeth measure is noisy at 6 reorders, or the relevant variable is the *distribution* of run lengths, not their count. This is the single most important unresolved modelling question of the route.
- **Is the persistence cut formable at all on a kNN graph?** eil101 says no for κ ∈ {2,3,4,6,8}. A complete-graph Prim order would fix it but costs `O(n²)` per κ.
- **Which partition would a *cost-aware* criterion choose?** Every criterion tested here is geometry-only. A criterion that scores partitions by `teeth` itself (an oracle over a small set) is what the probe's oracle column did; it is not a solver, but it bounds what any selector could achieve (19 vs 2 on eil101).
- **Winding vs X5-A5-003.** Untested: is the winding profile of an LKH tour ever different from a reference-quality tour on a holey instance? Nothing in the existing suite can answer it.

## 4. Things not to repeat (from this route's own failures)

1. Selecting `k` (or any partition) with a local loss estimator — measured to pick the worst option of a 19-point sweep.
2. Merge experiments that descend to a local optimum — the descent erases the merge (4/6 pairs).
3. Persistence cuts on kNN graphs expecting exactly κ components — the merge can skip κ.
4. Claims about holes on the existing harness suite — it has no holey family.
5. Citing the rearrangement/breakpoint literature — it was **not** fetched; K6-B11-008 §9 says so.
6. Building a scalar out of a multi-scale object (granulometry, diagram) without an `|E|` baseline — X5-A5-003's failure mode.

## 5. Resource notes

- Probe 1: 34 s for eil101; pr1002 killed at 150 s (exit 124). The cost is the block-reorder descents (7 descents × 21 values of k), not the persistence.
- Probe 2: 21 s for 6 pairs at n = 101; no run reached `c1k`.
- No LKH run, no n × n matrix above 1 002² (8 MB), `OMP_NUM_THREADS=1` used on both.
- Raw artefacts live in `tsp/routes/r6_b11/data/raw/` (gitignored); the summary tables are in `REPORT.md` §3–§4 and in the records.

## 6. Files

See `REPORT.md` §8 for the complete list. New code this route: `tsp/routes/r6_b11/probe_persistence_drivable.py`, `tsp/routes/r6_b11/probe_alignment_merge.py`.
