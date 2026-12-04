# K6-B10-014 — Mixture-of-experts gating / dynamic algorithm switching (screened out)

- **Domain:** ensemble learning / dynamic algorithm selection
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** research-frontier
- **Modules:** SELECT
- **Scores:** gain=2 match=3 scope=4 overhead=4 difficulty=4 maturity=3 novelty=2 cheap=2 → priority=4
  (gain 2 + match 3 + maturity 3 + cheap 2 + novelty 2 = 12; − overhead 4 − difficulty 4 = 4) → **4**
- **Sources:**
  - `[LIT-UNVERIFIED]` Jacobs et al. 1991 (adaptive mixtures of local experts); Eigen et al. /
    Shazeer et al. (sparsely-gated MoE); "per-instance algorithm configuration" (Kadioglu et al.).
    Not fetched, no numbers.
  - **In-repo negatives that gate this:** `K6-B10-001` (the oracle gap on the current library is
    ≤ 196 ppm on four dev instances) and `K6-B10-011` (per-cell winners flip with the seed) — a gate
    trained to predict the winner has nothing stable to predict.
  - `research/algorithm_eval_protocol.md` §A.2 (controls) — what a gated system would have to ablate.

## 1. Origin problem and history

Mixtures of experts combine a set of specialised models via a learned gate (soft in the original,
sparse in modern MoE). Transposed to solvers: a gate `g(x)` weights the library and the run is the
best-weighted entry, or the gates are trained end-to-end on run outcomes.

## 2. Core mechanism and data structure

- Gate: a small softmax over `k` entries, parameters `W ∈ R^{F×k}`.
- Training signal: per-cell cost ratios (bandit-style) — the same labels as `K6-B10-010`'s stump, so the
  capacity argument is decisive.

## 3. Why it wins (in ML)

Shared representation + specialised output heads means each head sees more data. For solvers the heads
(the solvers themselves) do not share parameters and cannot be co-trained, so the benefit reduces to
"a soft selector" — exactly `K6-B10-010` with a heavier model.

## 4. Complexity

Training `O(N·F·k)` per epoch; inference negligible; **data** `N` = labelled cells, which is 8 in the
only multi-seed slice we have.

## 5. Implementations

Not needed. The screening is on the data, not the code.

## 6. Preconditions and known limitations

1. `N ≥ 100` labelled cells with ≥ 3 seeds — we have 8.
2. The gate's target must be stable across seeds — measured not stable (`K6-B10-011`: 2 of 4 instances
   flip winners between seeds at 10 s).
3. End-to-end training would require differentiable solvers — it does not exist.

## 7. TSP sub-problem match

`SELECT`, but no mechanism-level gain over a stump.

## 8. Transfer: whole algorithm or mechanism only

`analogy-only`.

## 9. Target instance families

None until a library with a ≥ 1 000 ppm LOIO gap exists at ≥ 3 seeds.

## 10. Integration with LKH or our stack

No integration proposed.

## 11. Expected gain and its source

`[HYP]` 0 ppm gain over a single stump at `N = 8`; falsified only by a dataset with `N ≥ 100`.

## 12. Expected cost

Zero-to-small compute, large labelling cost.

## 13. Minimal falsifiable experiment

None proposed; the screening condition (`N ≥ 100` labelled cells with ≥ 3 seeds) is the experiment
precondition. Cheapest decisive test if ever revisited: compare a softmax gate vs a stump on
leave-one-instance-out with the same features and labels.

## 14. Prior TSP attempts

Searched `research/` for "mixture", "MoE", "gating": none. The programme's Round-4/5 result that learned
candidate scores do not beat trivial scores (`E4-RK-001`) is the same lesson one level up.

## 15. Risks and kill criteria

1. `N` too small → always overfit.
2. Gate learns the family label, not solver quality.
3. No stability of the target → nothing to gate.
