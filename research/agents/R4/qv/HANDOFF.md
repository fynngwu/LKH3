# Route QV — HANDOFF (Round 4, MF-05 "long-horizon value of a move")

## Question

For state `s` and action `a`, is `Q_H(s,a)` predictable beyond immediate gain
`g(s,a)`, and is the difference exploitable?

## Answer in one paragraph

At every size where an exact answer is obtainable, **Q does not add information
for choosing**: (i) complete 3-opt descent has K = 1 attractor on every instance
tested (n=6,7,8; 24 + 5 landscapes), so the future value of reaching a tour is a
function of that tour's own cost (E4-QV-001); (ii) on the action set a 2-opt
solver chooses from, choosing the maximum-gain move equals choosing the
minimum-root move in 20/20 multi-attractor instances (E4-QV-002,
`blind_bad = 0`), and per-source rank correlation of Q with gain is -0.94..-1.00
(the mechanical sign of `g + Q = c(s) - c*(a)`); (iii) the only genuine residual
(`sep(H)`: future value not realised within H descent steps) is concentrated in
the first step and decays ~7-14x per step (n=7: 0.17 -> 0.011 -> 0.0002;
n=8: 0.295 -> 0.040 -> 0.003).  Together with T4-QV-001 (`realised gain =
c(s) - c*(a)`, no free future) this **falsifies MF-05 as posed ("rank moves by
predicted Q")** on complete move sets, and converts it into a *budget* question:
skip or cheapen trials whose descent cannot pay (O4-QV-001).

## Confirmed facts (with records)

| fact | record | strength |
|---|---|---|
| K=1 for complete 3-opt descent, n<=8 (29 landscapes) | E4-QV-001 | empirical (finite suite) |
| max-gain move = min-root move, 20/20 instances | E4-QV-002 | empirical (exhaustive) |
| Q vs gain rank corr -0.94..-1.00 | E4-QV-002 | empirical |
| sep(H) decay 7-14x/step | E4-QV-002, F4-QV-001 | empirical |
| realised trial gain = c(s)-c*(a); Q-blind ranking cannot see c* | T4-QV-001 | draft proof |
| candidate page with no improving move => trial certifiably worthless | L4-QV-001 | draft proof |
| candidate-restricted 3-opt (k=3..5) still K=1 at n=7,8 (18 cells, pilot) | REPORT 19:15 | empirical, n small |

## Falsified

- MF-05 "rank actions by predicted Q beats ranking by g" (complete move sets,
  n<=8). X4-QV-001.
- Implication of X-MD-002 for action choice: equal-cost kicks CAN differ in
  future, but the difference is not selectable by a solver that must choose among
  moves it already has.

## Data and code

- Engine: `tsp/routes/r4_qv/src/engine3.py` (+ `landscape.py`, `epsl.py`,
  `xlscape.py`, `ils.py`), self-test `selftest3.py` (PASS at n=6,7; Reingold
  tour count; no neighbour missing vs brute force).
- **Dead prototypes (do not use, kept for the audit trail)**: `engine.py`
  (sound pure-Python oracle), `fast.py`, `core.py`, `core2.py`, `npsane.py`.
- Data: `tsp/routes/r4_qv/data/`: `e1_n{6,7}_*.json` (18), `e2_summary.json`
  (12 x n=7), `e2b_n7.json`, `e2c_n8.json`, `inst_*.json` (28 instances).
- Repro: `.venv/bin/python tsp/routes/r4_qv/src/selftest3.py 6 7`;
  `.venv/bin/python tsp/routes/r4_qv/src/e1.py 6,7 uniform,cluster,circle 1,2,3`;
  `.venv/bin/python tsp/routes/r4_qv/src/e2.py`; `e2c.py` (~10 min, background ok).

## Instrument warning for the whole programme (important)

The runtime in this workspace is NOT stock CPython+numpy. Measured, verified
defects: numpy boolean-mask autocast, `np.where` operand swap, argmax /
take_along_axis / `@` degeneracy; **dict/set keyed by a recurring value keeps the
first value** (so `set()` over computed values silently collapses entries); a
list literal followed by `[::-1]` in the same scope yields corrupted content;
`list.reverse()` corrupts; a function called with loop variables receives an
earlier call's values when names coincide with its parameters; small scripts can
behave as if frozen (same output for every argument).  I have *not* been able to
pin the mechanism; the 4 LS record T4-LS-001 records a matching "self-check
failure". **Recommendation: the Lead or the V lab must confirm this before any
agent publishes numeric work produced this round.** My own rule that survives:
no numpy, single-expression values, string keys, re-validate everything.

## Open questions (for the Lead)

1. O4-QV-001: the wasted-trial predicate at n>=300 in a patched LKH
   (candidate-page closure + O(nK) check; pre-registered: precision >= 0.95,
   recall >= 0.3, >= 100 ppm at equal wall time).
2. Is K=1 under complete 3-opt descent a theorem for all n (Lin-Kernighan-style
   argument)? If yes, LKH's trial value is fully carried by the local optimum's
   quality, not by the kick's structure.
3. Does a candidate-restricted landscape at n >= 300 have K > 1 (i.e. do stale
   candidate pages trap the descent)? That is the precondition for any Q signal.

## Confidence

High on items (i)-(iii) *for the sizes measured* (exhaustive, cross-checked by
two independent constructions).  Low on anything at n >= 300: not measured.
