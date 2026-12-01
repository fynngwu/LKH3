# HANDOFF — M-D (dynamics & topology of TSP solution space)

- **Route:** M-D (`math-dyn` in registry; this session owner `large-n`)
- **Shared task:** `task-10` (released for reassignment at session end)
- **Status:** **code-ready, unmeasured** — definitions drafted, exact engine written and
  self-tested; family sweep not executed; no KB records published.
- **Date:** 2026-12-01 (session ended by user; handoff written last)

## Current math problem

Exact discrete dynamics of the 2-opt descent map on the full tour space `X_n` for
`n <= 9`: attractor count `K`, basin partition and basin-size distribution, optimal-basin
mass, depth distribution, connectivity of basins inside the 2-opt move graph; and the
attractor transition graph under double-bridge kicks (connectivity, diameter, kick
failure rate, spectral gap). First question: how do `K(n)`, optimal-basin mass and the
transition-graph structure depend on `n` and on instance family (uniform vs convex/
circle vs collinear vs clustered)?

## Established definitions (drafts, unverified — copy into KB records after one read)

- **D-MD-001** canonical tour space `X_n` (rotations fixed at 0, orientation fixed by
  `p1 < p_{n-1}`, so `|X_n| = (n-1)!/2`) and the 2-opt move graph (fixed move order
  `(i,j)`, `j>=i+2`, exclude `(0,n-1)`; move reverses positions `i+1..j`).
- **D-MD-002** best-improvement / first-improvement strictly-descending maps; attractors
  = 2-opt local optima = fixed points; basin `Bas(a)`; basin-size distribution; basin
  entropy; optimal-basin mass; descent depth.
- **D-MD-003** double-bridge kick set (4 cut edges; 2 non-identity single-cycle
  reconnections per 4-subset) and the directed attractor transition graph with
  multiplicities, kick-failure (self-loop) rate, components/diameter, spectral gap
  `1-|lambda_2|`.
- **D-MD-004** barrier distance `beta(a,b)` between basins (kick-graph distance) — defined
  only, no computation.

## Unproven conjectures (draft only, NOT tested — do not publish as C-MD yet)

- **C-draft-1:** For uniform Euclidean instances, the number of 2-opt attractors `K(n)`
  grows (at least) exponentially in `n`, while optimal-basin mass decays to 0.
  Prediction to test: `K(9) > K(8) > K(7)` across seeds and `optimal_basin_mass(9) <
  optimal_basin_mass(7)`.
- **C-draft-2:** The double-bridge attractor transition graph is connected for generic
  Euclidean instances at every `n >= 6`, and the kick-failure rate `self_loop_frac`
  decreases with `n`. (Test with `transition_stats.csv`; note the regular-polygon family
  is deliberately tie-heavy and may be a counterexample source.)
- **C-draft-3:** Best-improvement and first-improvement maps have substantially
  different attractor counts and basin-size distributions even on the same instance
  (first-improvement expected to have more attractors / more spread-out basins).
  (Test by comparing the two `op` rows.)
- **Conjecture to attack, not assume:** basins are connected subgraphs of the 2-opt move
  graph. This is *not* obvious and may be false; `n_multi_component_basins` in
  `descent_stats.csv` is the exact test for n <= 9.

## Exact position

- Code complete and cross-checked: `tsp/routes/md_dyn/descent.py`.
  `--selftest --selftest-n 6` and `7` PASS (vectorised engine == naive pure-Python
  implementation on root assignment and basin sizes, for both descent operators).
- One-instance selftest observations (random `rng(12345)`, coords `[0,1)^2`): n=6 -> K=1
  attractor (all 60 canonical tours descend to it); n=7 -> K=1 (all 360). Selftest
  artifact only, no family sampling.
- No sweep output: `tsp/routes/md_dyn/data/` was created empty; `descent_stats.csv`,
  `transition_stats.csv`, `raw/*.npz` do not exist yet.
- No KB records in `research/{definitions,conjectures,empirical-findings,...}` for MD.
- No experiments running; nothing to resume mid-flight.

## Failed methods

None in M-D (block ended before obtaining data). Note for the next owner: the R4 solver
session before the pivot is not part of M-D; its artifacts are under
`tsp/solvers/large_n/` and `research/notes/r4-large-n.md` (marked AUXILIARY).

## Main obstacle

Only the session boundary: the first M-D work block was cut short before the family sweep.
No scientific obstacle has been encountered.

## Next concrete questions / steps (in order, all cheap: ~1-2 min CPU total)

1. Run the exact sweep pinned to core 11:
   `taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9`
   (single process; n=9 costs ~1-2 s/instance, 36 instances total; writes
   `data/descent_stats.csv`, `data/transition_stats.csv`, `data/transition_graphs.json`,
   `data/raw/*`). Optional: `--n 10` (9!/2 = 181440 states) is still feasible but was
   never tested; start with 6..9.
2. Aggregate: `K(n)` by family/seed, largest-basin fraction, basin entropy, optimal-basin
   mass vs n, `n_multi_component_basins` (tests basin-connectivity conjecture), and
   transition-graph connectivity/diameter/self-loop/spectral-gap vs n.
3. Publish: D-MD-001..004 (verified drafts), one E-MD-001 exact result (the sweep; state
   exhaustive n and families), then at most 2 C-MD conjectures that the data actually
   supports; record refutations as X-MD / keep IDs permanent.
4. Attack the basin-connectivity question first (cheap exact counterexample hunt in the
   sweep output); it is the most likely short lemma/counterexample pair.

## Must-read files / IDs

- `research/MATHEMATICS_PROGRAM.md`, `research/registry.md` (route M-D row, ID namespacing
  `<TYPE>-MD-nnn`), `research/routes/MD/REPORT.md` (definitions in full).
- `tsp/routes/md_dyn/descent.py` (engine; `--selftest` is the reproducibility check).
- `research/templates/KNOWLEDGE_RECORD.md` (mandatory record fields).
- After publishing: ids D-MD-001..004, E-MD-001, C-MD-00x.

## Running experiments + resume

None running. Resume = just execute step 1 above; no state to restore beyond the code
(and the empty `data/` directory).

---

# HANDOFF — 2026-12-02 block 2 (STOP order arrived during STEP 1)

## True state at STOP (supersedes "code-ready, unmeasured" above)

- **No KB records published** (D-MD-001..004, E-MD-001/002, C-MD, X-MD all still unwritten).
- **No family sweep run.** `data/` still holds only the predecessor's
  `uniform_n6_s0_best.npz` / `_first.npz`. K(n), basin mass, entropy, barrier: **all
  unmeasured.** Do not cite any K(n) number.
- **`tsp/routes/md_dyn/descent.py` changes were swept into commit `71012f8`** by the
  concurrent Lead consolidation (this file too); they are on disk, not lost. The
  descent/basin engine is green; the kick machinery is **RED**.

## The kick bug: confirmed, root-caused, half-fixed

Confirmed independent of the predecessor's claim: `--selftest --selftest-n 6` failed on
`selftest_kicks` trial 0 (`|got|=5 |want|=6`). Root cause was in **both** places — the
test *and* the enumerator compared **directed** edge sets, so a kick whose path comes
out reversed looks entirely different; the test's `want` set therefore contained every
genuine kick **together with its reversal** (6 vs 3 real kicks at n=6 — the reported
"counts reversed 2-opt-type cycles"), and the enumerator's `require_4edge` filter kept 3
undirected **3-edge** reconnections while dropping 1 genuine double bridge.

Applied (uncommitted): `_undirected_edges()`, undirected `require_4edge` filter, and a
rewritten `selftest_kicks` using two independent undirected characterisations (U:
shared-edge count n-4; R: |symdiff|=8 with vertex-disjoint alternating cycles), the
combinatorial count `2*C(n,4)`, and reversal-invariance. `selftest` (descent) still PASS.

**Still failing:** with the fix, n=6 trial 0 gives `|got|=1`, `|U|=15`, `|R|=0`.
U != R and got != U != R, so either the path-splicing enumerator still loses candidates
(code bug) or `_alternating_cycles`/R is mis-specified at n=6 (degenerate single-vertex
paths). **Do not run the sweep or publish transition statistics until U == R == got**
(the `--selftest` assertion enforces it).

## Next steps in order

1. Fix `double_bridge_kicks` so it returns exactly the U set (15 at n=6 for the failing
   t) and make R agree (allow degenerate cycles at small n). Then run
   `--selftest --selftest-n 6,7` (n=8/9 brute force is O(|X_n|^2), keep it at 6/7 only
   or sample). Commit.
2. Run `taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9`
   (descent/basin part is trustworthy already: it never calls the kick code).
3. Aggregate, then publish D-MD-001..004 (drafts in REPORT.md are consistent with the
   code except D-MD-004, which must be **barrier height**, not kick-graph distance —
   the external reviewer's EXT1-05 point), E-MD-001, at most C-MD-001..002, X-MD for the
   basin-connectivity question (test with `n_multi_component_basins`).
4. Barrier `beta(a,b)` (STEP 4) never implemented: not started.

## Obstacle

Wall-clock: the block was stopped after ~1 h, before any data or record was produced.
No scientific blocker beyond the open kick-enumerator defect.
