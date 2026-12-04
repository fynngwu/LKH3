# K6-B9-014 — Marginal–joint entropy reconciliation for any ensemble the solver keeps

- **Domain:** probability / information theory of ensembles
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** research-frontier (in-programme machinery exists)
- **Modules:** MEMORY, CLASSIFY
- **Scores:** gain=2 match=4 scope=4 overhead=2 difficulty=2 maturity=4 novelty=2 cheap=5 → priority=9
- **Sources:**
  - local `research/lemmas/L-MF-001-occupation-entropy-and-overlap.md`, `research/empirical-findings/E-MF-004`, `research/conjectures/C-MF-002-replica-overlap-concentration.md` (read: disposition headers + statement) — H_O/n = I(T; one random edge), 1 ≤ N_O ≤ e^{H_J} ≤ m, off-diagonal Σp² estimator, random-tour null q_0 = 2/(n−1).
  - <https://arxiv.org/abs/1508.05647> §IV.A — the analogous "effective number of independent measurements" notion for PA (R/ρ_f, R/ρ_s) used as the physics counterpart.

## 1. Origin problem and history
The programme produced three entropy/overlap records and then corrected all three (E-MF-004 for H_marg vs H_joint, L-MF-001 for the occupation-entropy identity and the plug-in bias, C-MF-002's Round-3 disposition). The history's lesson: **the estimator must be named** (occupation vs binary-substitution vs marginal proxy) because the same ensemble yields different numbers under each.

## 2. Core mechanism and data structure
For an ensemble of m tours: build edge counts (dict or n×k array); H_O = −Σ_e p̂_e log p̂_e (occupation) is *not* H_B = −Σ p log p... − (1−p) log(1−p) (binary). Report N_O = e^{H_O/n} with the bound 1 ≤ N_O ≤ e^{H_J} ≤ m, q̄ via the off-diagonal estimator (K·Σp̂² − n)/(K−1), the null q_0 = 2/(n−1), and R_eff = R/ρ_f for a resampled (PA) population. Data: O(m·n).

## 3. Why it wins
*[HYP]* It does not win; it *classifies*. Its value is that a diversity-aware mechanism (PA's resampling, CE's seeding, PT's exchange) needs to know whether the ensemble it controls has any diversity at that budget. `C-MF-002` measured N_eff ≈ 1 at 30 s; a mechanism must therefore be aimed at the short-budget regime.

## 4. Complexity
O(m·n) to count, O(m²·n) for pairwise q̄ if done naively (use the Σp² statistic instead: O(m·n)). Memory O(n·k).

## 5. Implementations
M-F's `src/entropy_gap_mc.py` and `src/info_distance.py` (cited from `mf-inf`; not opened). A re-implementation for the solver's own ensemble is ~40 lines.

## 6. Preconditions and known limitations
The support must be identified (unseen edges have unknown probability; plug-in bias ≤ (s−n)/K for the occupation sum, L-MF-001). Marginal and joint are not interchangeable.

## 7. TSP sub-problem match
MEMORY (what the solver remembers about its population), CLASSIFY (which regime the run is in).

## 8. Transfer: whole algorithm or mechanism only
**mechanism only** (a reporting/classifying convention).

## 9. Target instance families
All; the 2–5 s regime is where diversity is expected.

## 10. Integration with LKH or our stack
Post-processing of tour dumps; a one-line addition to the harness's RunResult extras.

## 11. Expected gain and its source
No performance claim; it prevents a mechanism from being aimed at a regime with zero room.

## 12. Expected cost
Seconds.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | u1k, u5k (dev), B ∈ {2, 5, 30} s |
| control | iid random-tour null (q_0 = 2/(n−1)) and shuffled-tour null |
| treatment | report N_O, q̄, N_eff with all three estimator names |
| budget | as above |
| seeds | 8 |
| success threshold | N_eff > 1.5 at B = 2 s on ≥ 1 of 2 instances (else PT/PA diversity mechanisms have no room) |
| cost | ≤ 15 CPU-min (requires LKH runs — block 2) |
| artifact | `tsp/routes/r6_b9/entropy/` |

## 14. Prior TSP attempts
C-MF-002 / E-MF-004 (cited); this record is a *reporting convention*, not a new claim. **Not the same line:** it does not propose diversity as a state variable (C-MF-003 refuted age; a diversity proxy is likewise a state variable and is only used as a regime label).

## 15. Risks and kill criteria
1. The convention is misused as a predictor (C-MF-002's mistake) → the record must be cited, not re-derived; kill any use as a ranker.
2. Estimators disagree → report all three, never one.
3. m too small (m=2) → N_eff is vacuous; kill.
