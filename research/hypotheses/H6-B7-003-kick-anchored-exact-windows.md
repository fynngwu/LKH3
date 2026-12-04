# H6-B7-003 — Exact boundary windows anchored on a kick's cut points beat a 30-move 2-opt descent by ≥ 500 ppm at equal node examinations

- **Type:** transfer hypothesis
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** proposed (weakened by this block's probe; see Prediction)
- **Derived from:** K6-B7-004, K6-B7-013, K6-B7-003
- **Target module(s):** SUBSOLVE, LOCAL, RESTORE
- **Regime:** after a 4-edge kick on a near-optimal tour; n = 1k–5k; Euclidean and EXPLICIT
- **Priority:** gain=4 match=3 maturity=2 cheap=4 novelty=4 overhead=2 difficulty=2 → **13**

## Statement

Replacing the post-kick descent with an exact solve of the (few) boundary windows around the 4 cut
points, plus a short 2-opt/Or-opt closure, yields a lower cost after the repair than the 30-move 2-opt
descent in ≥ 60 % of 32 paired seeds, at ≤ 2× its node examinations.

## Mechanism

`[LIT]` Hybrid A*'s "shot": solve a relaxation exactly and then validate it against the world the
relaxation dropped (`dolgov_gpp_stair08.pdf`; the open implementation discards the whole shot on the
first collision, `algorithm.cpp` `dubinsShot`). Analogue: after a kick, the tour is 4 long intact
pieces; the *only* improvable nodes are at piece ends (`[MEASURED]` D6-B7-001: 9–14 improvable nodes
out of n on `pr1002`/`fnl4461`). Solving those windows exactly (≤ 12 nodes) is the shot; validating it
is just re-costing the tour.

## Prediction (pre-registered)

- Metric: `c_after − c_ref` for the shot campaign vs the recorded 2-opt descent, paired by seed.
- Direction and bracket: shot campaign lower on ≥ 60 % of 32 seeds; never worse by more than 300 ppm.
- **Weakened by the probe:** the recorded 2-opt descent already fails to beat the reference tour in
  16/16 runs, and the kick's filtered gain is < 0 in 16/16.  A repair can at best return to the
  reference; the predicted *quality* gain is therefore 0–100 ppm, and the real claim is the node-test
  saving, not the tour quality.
- Unit: seed-paired, 2 instances × 16 seeds in the standalone harness.

## Falsification condition

The shot campaign is worse than the 2-opt descent on ≥ 25 % of seeds, **or** uses > 2× the node tests,
**or** finds no improving window on ≥ 20 consecutive kicks (the E5-A5-003 null re-observed).

## Known blockers from Rounds 1–5

- `E5-A5-001` / `E5-A5-003`: exact-window and coarse residuals are null at a 2-opt optimum. A window
  anchored anywhere *except* a cut point has nothing to find — which is why the anchor is the substance.
- Exact-window LNS is closed (0 ppm, `PRIOR_COVERAGE`). The mechanism-level difference: the window is
  the *free part of a kicked tour*, not an arbitrary slice; the probe shows the free part is 4 pieces
  of total dirty mass 0.42 n–1.0 n, so the anchor must be enforced geometrically, not scanned.
- `E5-A7-002`: the repair must be cost-raising-then-lowering, not cost-preserving; the shot is allowed
  to raise cost before lowering it (unlike the zero-gain operator).

## Minimal experiment

| item | value |
|---|---|
| instances | `pr1002`, `fnl4461` (the two with consistent reference tours) |
| control | recorded 30-move 2-opt descent on the same kicks/seeds (already in `data/probe_kick_locality.tsv`) |
| budget | node examinations (not wall time); seed-paired |
| seeds | 16 per instance |
| success threshold | shot campaign's `c_after` ≤ control on ≥ 60 % of 32 seeds and mean ≤ control + 50 ppm |
| cost estimate | ≤ 20 CPU-min standalone; one process |
| artifact path | `tsp/routes/r6_b7/` |

## Expected payoff if true

A node-test saving of 2–6× per repair (probe already shows 2.5–6.2× is reachable with dirty-restricted
testing, at a 4/8 quality cost on `fnl4461`) *plus* a recovery of that quality cost via the exact
window — i.e. the first B7 mechanism that could plausibly feed H6-B7-001's persistence.

## Kill criteria

1. No improving window found on ≥ 20 consecutive kicks.
2. Got worse on ≥ 25 % of seeds.
3. The implementation needs the full descent anyway (window solving is not cheaper).

## Dependencies and links

Shares the harness with H6-B7-001 (superset). Needs `tsp/mathtools/exact.py` (exists). Populates the
`{SUBSOLVE, LOCAL} × exact-window` row of the S2 matrix.
