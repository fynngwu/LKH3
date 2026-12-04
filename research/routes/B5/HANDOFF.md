# B5 handoff — Round 6, block 1 → block 2

**Read `REPORT.md` §3 before touching any of this.** The block's single probe is the only
`[MEASURED]` object in the route, and the first two runs of it were wrong in ways that look
plausible (0 RNG edges everywhere was a broken tool, not a theorem).

## State

- Domain report, 12 K6 profiles (6 deep), 3 H6 hypotheses written; index rows appended.
- One probe run and recorded (`tsp/routes/r6_b5/b5_probe.py`); its JSON is under
  `tsp/routes/r6_b5/data/` and is git-ignored — the report §3 table is the durable copy.
- No LKH runs, no timing comparisons, nothing committed (Lead commits at the boundary).
- The probe's numbers are final as of 2026-12-04 12:55; do not re-run it "to be safe" without
  reading REPORT §3 — the uint/wrong-counter trap is one edit away.

## Top actions for block 2 (in order)

1. **H6-B5-003** — write `tsp/routes/r6_b5/align_probe.py` (K6-B5-004 §2 has the loop). Needs
   same-budget tour pairs; take them from `tsp/routes/r4_ge/data/ref` (fl1400 20164, d1655 62128,
   nrw1379 56643, pr2392; note d1655's stored tour equals the published optimum — for a *pair* you
   need a second tour at the same budget, so generate both from the same configuration, seeds 1–2,
   and record the budget). Equal-update 2-opt control is mandatory (kill criterion c).
2. **H6-B5-002** — write `tsp/routes/r6_b5/atlas_probe.py`: `atlas_in_graph` already exists in
   `b5_probe.py` (copy, do not import — b5_probe's module import runs nothing, so importing is fine
   but copy for clarity); port the 5–12-block `CONTIG` DP from `tsp/routes/r5_a2/compute.py`'s
   S1 solver (`T5-A2-001`). Pre-registration is in the H6 record.
3. **H6-B5-001** — needs the tandem gate as a *partition* generator; the probe only implements the
   gate predicate. The cheapest first version: blocks = connected components of `F_t` at a scale
   where size ≥ 3, cut components of size > 12 by a farthest-point split; no tandem generator.
4. Only then K6-B5-009's lock rule as a `CONTIG` forced-edge set.

## Open questions (with the cheapest way to settle each)

1. **Does the good tour live in `G_10`?** Probe: 0.79 (fl1400) / 0.97 (d1655) / 0.92 (d1291) of
   `OPT`. This is a *confined-tour-cost* statement, not a containment statement; a successor
   should compute, for the *optimal* tour as an offline instrument (allowed, `algorithm_eval_
   protocol.md` §A.3, not as an input), the fraction of its edges in `G_10`. That single number
   decides whether H6-B5-002 has a level with content. Cost: seconds.
2. **Is RNG recall instance-family dependent?** 0.83 clustered vs 0.93–0.96 circle. A grid instance
   (`g_r4_dev1`) and a uniform one (`u_r4_dev1`) would settle it; needs a stored tour (none in
   `data/raw/tsplib/tours`), so it needs a short LKH run — only in block 2.
3. **Is the "sharp corner" lock stable across incumbents?** K6-B5-009 §15.2's Kendall τ test is
   unrun; the 46 % count on `d1291` suggests the lock is instance-degenerate there.
4. **Does the Crofton reduction (K6-B5-007) also catch the "Poincaré relative" statistic?** The
   reduction argument is two lines for the length formula; the Poincaré `∫|C∩T(D)|` version needs
   a half page. S1/B11 may want it; not worth more B5 CPU.

## Pitfalls a successor should not re-learn

- `argpartition` on a matrix with self-distance 0 (or a sparse RNG with `k+1` slots) silently puts
  the diagonal first; always compare sender ids.
- Numpy `uint` underflow in `count == 0` tests; cast to `int`.
- `m` (pool size) and the true neighbourhood size must agree; a test that passes with `m = 12`
  does not validate code compiled with `m = 8`.
- `Instance.coords` exist for `EXPLICIT` instances but are meaningless (`tsp/harness.py:113`).
- `tsp/routes/r4_ge/data/ref/d1655.tour` is the optimum — using it as an *input* violates the
  protocol; as an *instrument* it is fine.
- `tourio.find_reference_tour` returns the verified tour from `data/raw/tsplib/tours/`; the
  dev tours for fl1400/nrw1379/pr2392 live only under `tsp/routes/r4_ge/data/ref/`.

## Files

| path | role |
|---|---|
| `research/domains/B5-3d-graphics.md` | domain report (positions, probe table, sources) |
| `research/knowledge/K6-B5-001-tandem-gate-segmentation.md` | deep dive: gate family |
| `research/knowledge/K6-B5-002-selective-refinement-atlas.md` | deep dive: level LB over subgraph |
| `research/knowledge/K6-B5-003-rng-neighbourhood-index.md` | deep dive: RNG / safe-hook / candidate index (probe) |
| `research/knowledge/K6-B5-004-tour-alignment-registration.md` | deep dive: ICP for tours |
| `research/knowledge/K6-B5-005-mesh-repair-operators.md` | repair discipline |
| `research/knowledge/K6-B5-006-vertex-clustering-welding.md` | cell partition control |
| `research/knowledge/K6-B5-007-crofton-cut-invariant.md` | deep dive: closed with proof |
| `research/knowledge/K6-B5-008-qem-screened-out.md` | QEM, closed (`E5-A8-001`) |
| `research/knowledge/K6-B5-009-feature-locking.md` | deep dive: lock rules |
| `research/knowledge/K6-B5-010-selective-refinement-path.md` | closed (`E5-A8-002`) |
| `research/knowledge/K6-B5-011-spectral-shape-descriptors.md` | closed (no admissible kernel) |
| `research/knowledge/K6-B5-012-multilevel-block-family.md` | closed (`E5-A8-003`) |
| `research/hypotheses/H6-B5-001-gate-partition-feature-lock.md` | partition + lock |
| `research/hypotheses/H6-B5-002-atlas-restricted-bound.md` | restricted 1-tree prune |
| `research/hypotheses/H6-B5-003-tour-alignment-icp.md` | alignment loop |
| `tsp/routes/r6_b5/b5_probe.py` | the probe (`python -m tsp.routes.r6_b5.b5_probe`) |
| `tsp/routes/r6_b5/data/b5_probe.json` | probe output (git-ignored) |
| `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md` | appended rows |

## Licences a successor may rely on (all read this session)

vcglib GPL-3.0 (do not vendor) · libigl MPL-2.0 (vendorable, unmodified) · Open3D MIT · pbrt-v4
Apache-2.0 · kajiya MIT · hhoppe Mesh-processing-library MIT · OpenMesh 3-clause BSD. SciPy/numpy:
no licence read this session, used as installed.
