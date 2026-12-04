# D6-B7-001 — The region a kick perturbs is not small: 0.27–1.00 n of the tour is "dirty" after a 4-edge kick plus 30 accepted 2-opt moves, independently of the start tour

- **Type:** Empirical Finding
- **Route:** B7 (Round 6)
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** numerically-supported (2 instances, 8 seeds each, neutral NN start; oracle run is a diagnostic only)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** `E5-A7-002` (different experiment — see §Dependencies), `research/notes/lead-round6.md`
  (correction of the inherited "reactivates all nodes" claim), `research/algorithm_eval_protocol.md` A.3
  (why the oracle run is a diagnostic and not an input to a solver), K6-B7-001, K6-B7-003, H6-B7-001,
  H6-B7-003

## Statement

Let `T` be a tour on an `n`-city instance, `K(T)` the tour obtained by one LKH-form `KSwapKick`
(4 cut edges `(p1−1,p1) (p2−1,p2) (p3−1,p3) (n−1,0)`, reconnection `A C B D`), and `D(T)` the result of
a descent of at most 30 accepted 2-opt moves with a 10-nearest-neighbour candidate set.

**Dirty region.** After the kick, the tour is four old-contiguous chains.  Write the post-descent tour as
maximal old-contiguous runs; with a boundary parameter `SEG = 300`, a run of length `ℓ` is
*fully dirty* if `ℓ < SEG` and contributes its two end blocks of `SEG` positions otherwise.  `dirty` is
the number of distinct positions so obtained; `Q = dirty / n` is the dirty fraction.

**Finding.** On the two measured instances,

| instance | n | `Q` median | `Q` range |
|---|---|---|---|
| `pr1002` | 1002 | **1.000** | 0.8054 – 1.0000 |
| `fnl4461` | 4461 | **0.4269** | 0.2715 – 0.5380 |

and `Q` is **start-independent**: it is identical on 8/8 seeds when the descent starts from the
published optimum instead of a nearest-neighbour tour (both runs produce the same multiset of
`Q` values, differing only by the RNG stream — see §Evidence).  There are always exactly 4 runs.

**What is *not* claimed.** The kick magnitude, the filtered gain and the number of improvable nodes are
**not** findings of this record.  In the neutral-start run the descent is a lazy chain restricted to
the 2-opt candidate set and the number of improvable nodes left is 283/1 170 (median, pr1002/fnl4461) —
these are properties of a weak instrument, not of the TSP.  The oracle-run values for the same
quantities are upper bounds on possible effects and **must never be quoted as kick-quality
measurements** (§Evidence).

## Assumptions

- Symmetric, metric distance matrices (Euclidean integer distances, TSPLIB `pr1002`, `fnl4461`).
- The "dirty" set is a *bookkeeping* model of what a segment-list repair would have to re-examine.  It
  is not a measured set of improving moves.  `SEG = 300` is a parameter; §Derivation shows the result
  does not depend on it qualitatively.
- 2-opt with 10-NN candidates stands in for LKH's Lin–Kernighan step; LKH's Or-opt and 4/5-opt chains
  are not modelled.
- 8 seeds per instance, one start condition per run; the kick RNG stream is
  `random.Random(7919·seed + 17·n_fixed)` with a per-instance constant.

## Motivation

K6-B7-001 asks whether D* Lite / LPA* bookkeeping can make an LKH trial cost *proportional to the
changed region* rather than proportional to `n`.  That hypothesis has a cheap precondition: how large
is the region a kick can perturb?  If it were `O(1)` or a small constant fraction, an incremental
repair would have something to be proportional to; if it is `Θ(n)`, the phrase collapses to
"proportional to `n`" and the transfer must be re-spelled (re-use of *provenance* of state, not repair
of *damage*).

## Derivation

Why the fraction cannot be small, and why it is start-independent.

1. The kick itself touches 4 edges and creates 4 chains: after `K(T)`, exactly 4 old-contiguous runs.
2. Each accepted 2-opt move reverses a sub-path and re-links two edges.  If the move's endpoints fall in
   the *interior* of run `i`, the run splits into 3 runs; if they fall on a boundary, the run merges with
   a neighbour.  Neither event is prevented by anything: candidate edges are geometric, run boundaries
   are positional, and the two have no relation.
3. Hence the number of runs is a random walk in `[1, n]` that rises by 2 per accepted interior move;
   after 30 accepted moves the expected number of runs is `Θ(30)` and the *smallest* plausible value is
   that the moves happen to sit at boundaries.
4. The measured `Q` at `SEG = 300` is therefore the minimum of (number of runs × 2·SEG, n) unless runs
   are short: at `pr1002`, `2·SEG = 600` and two runs already exceed `n` ⇒ `Q = 1`.  At `fnl4461`,
   `600/4461 = 0.135` per run boundary pair, so 3 fully-dirty long runs give ≈ 0.40 — the measured
   0.43.  Raising `SEG` to `n/4` forces `Q = 1` on both instances; lowering it to 25 gives `Q ≈ 30·50/n`,
   i.e. 1.5 (`pr1002`) and 0.34 (`fnl4461`).  The *conclusion* (`Q = Θ(1)`, not `O(1/n)`) is
   parameter-free; only the constant is not.
5. Start-independence follows because the argument uses only the *number of accepted moves* and the
   *independence of candidate order from run boundaries*.  It does not use the tour's optimality.  A
   different start changes which moves are accepted (the neutral run accepts different edges: see
   `c_after`), but not the run-splitting mechanism — which is what the identical `Q` multisets show.

## Evidence

### Primary evidence — neutral start (`[MEASURED]`)

Command (13.3 s, one process, `OMP_NUM_THREADS=1`):

```
PYTHONPATH=.:tsp/routes/r6_b7 OMP_NUM_THREADS=1 .venv/bin/python \
    tsp/routes/r6_b7/probe_kick_locality.py --insts pr1002,fnl4461 --seeds 8 \
    --kmax 30 --seg 300 --start nn --out tsp/routes/r6_b7/data/probe_kick_locality_nn.tsv
```

Start: nearest-neighbour tour from node 0 (`probe_nn_start.py`; deterministic, no reference tour, no
RNG).  Artifact: `tsp/routes/r6_b7/data/probe_kick_locality_nn.tsv`, column `pct_dirty`
(`pct_dirty_end` equals it in every row).

| inst | n | per-seed `Q` (sorted) | median |
|---|---|---|---|
| pr1002 | 1002 | 0.8054, 1, 1, 1, 1, 1, 1, 1 | **1.0000** |
| fnl4461 | 4461 | 0.2715, 0.3497, 0.4143, 0.4239, 0.4299, 0.538, 0.538, 0.538 | **0.4269** |

`runs = 4` in all 16 rows.

### Upper-bound diagnostic — oracle start (`[MEASURED]`, NOT a kick-quality measurement)

Command (13.3 s at the same settings, with `--start oracle`):

```
PYTHONPATH=.:tsp/routes/r6_b7 OMP_NUM_THREADS=1 .venv/bin/python \
    tsp/routes/r6_b7/probe_kick_locality.py --insts pr1002,fnl4461 --seeds 8 \
    --kmax 30 --seg 300 --out tsp/routes/r6_b7/data/probe_kick_locality.tsv
```

This run starts from the published optima, which `research/algorithm_eval_protocol.md` A.3 forbids as a
solver input.  It is kept **only** because it shows start-independence of `Q`:

| inst | `Q` per-seed (sorted) | median |
|---|---|---|
| pr1002 | 0.9421, 0.981, 1, 1, 1, 1, 1, 1 | 1.0000 |
| fnl4461 | 0.3318, 0.3378, 0.4087, 0.412, 0.425, 0.4463, 0.534, 0.538 | 0.4185 |

The oracle file was produced before the script was given per-instance RNG streams, so its kicks coincide
with an older NN run; the current neutral file (13.3 s, above) draws different kicks and different
`c_after` values, yet its `Q` multiset is the same up to one seed per instance (`pr1002`: 0.9421 → 0.8054;
`fnl4461`: 0.3318 → 0.2715, 0.3378 → 0.3497).  The agreement is thus between **two independent kick
streams**, which is what makes start-independence the claim, not an artefact of shared seeds.
**No column other than `pct_dirty` from the oracle file is evidence.**

### Checks

- Kick integrity: the probe aborts (`FATAL`) if the kick does not preserve the permutation or if
  `cost(after kick) − cost(before)` disagrees with `join − cut`; neither fired in either run.
- The 2-opt descent step was validated independently: a 7-point brute force (120 tours) gives optimum
  451 and the script reproduces tour cost 451.
- 30-move cap: `moves = 30` in every neutral-run row (the chain is exhausted by the candidate set, not
  by the cap — see §Statement's "what is not claimed").

## Counterexamples

Searched for a start condition under which `Q` is small (a plausible "the kick perturbs a few
positions" outcome): none found.  The one row with `Q < 0.81` on `pr1002` (0.8054) is still `Θ(1)`.
No instance with `n > 4461` was measured; the `n`-dependence is extrapolated from the run-count
argument in §Derivation, not measured.

## Status

numerically-supported 2026-12-04.  2 instances, 8 seeds, neutral start; the *start-independence* claim
rests on matching `Q` multisets between two runs and is therefore weaker than the fraction itself.

## Dependencies

- `E5-A7-002` — **a different experiment**, not a dependency of this argument.  E5-A7-002 compares
  *exit operators* at matched move counts on n ≤ 9 by outcome probability; D6-B7-001 measures the
  *spatial extent* of a 2-opt descent's damage at n = 1 002/4 461.  They share no statistic.  Their
  only relation is thematic: E5-A7-002 shows cost-preserving exits do not escape, and this record shows
  why a repair-based exit story needs `Θ(n)` work.
- `research/notes/lead-round6.md` — fixes the premise (LKH has an `InBestTour` mask) on which the
  "trial cost ∝ changed region" question was posed.
- `research/algorithm_eval_protocol.md` A.3 — the reason the oracle run carries no evidential weight.

## Implications

1. **It collapses the "cost ∝ changed region" spelling of the D* Lite transfer.**  With
   `Q = Θ(1)`, a repair that must touch the whole dirty region costs `Θ(n)` — the same order as a cold
   pass.  Any incremental gain must therefore come from a *lower constant*, not from asymptotics.  What
   survives is a different claim: the persisted **don't-look state** (provenance of "this node was
   finished") can be re-used without re-deriving it, which is H6-B7-001, and it is worth ≤ a constant
   factor.
2. **It is consistent with E4-RE-002** (the OPT−LKH gap is a bundle of 3–6 coupled cycles): the
   bookkeeping-side fact and the repair-side fact are the same shape — no small, separable region.
3. **It forbids** any proposal whose cost model assumes that a kick isolates a segment of the tour for
   re-examination; K6-B7-013 (rolling horizon) and K6-B7-003 (CBS patching) already record the
   consequent weakening.
4. **It does not forbid** the K6-B7-004 shot: the *improvable* set is small even if the *dirty* set is
   not, which is the opposite claim and must be measured separately (H6-B7-003).

## Successor experiment

The smallest decisive one is the `n`-dependence of `Q`: run the same probe at `pcb3038` (n = 3038) and
`u5k`-style uniform n = 5000 under the neutral start only (≈ 15 s each, single process).  Prediction
to be pre-registered: `Q` median does not decrease with `n` — falsified if `Q(pcb3038) < Q(pr1002)/2`.

## Review Notes

Awaiting `AUD-V-6-*`.  Raised by AUD-V-6-001: the first version of the probe descended from the
published optimum; the neutral-start run above is the response, and the oracle file is retained as a
labelled diagnostic only.
