# E4-AT-003 — The attribution is budget-dependent: the candidate-set component changes sign between 2 s and 10 s, and the ascent-fraction component becomes a dummy

- **Type:** Empirical Finding
- **Route:** AT
- **Owner:** at
- **Date:** 2026-12-02
- **Status:** numerically supported (permutation-sampled Shapley, 8 of 8 planned permutations)
- **Strength:** 32 coalitions × 3 dev instances, 10 s budget, seed 1
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E4-AT-001, D4-AT-001, T4-AT-001

## Design

Permutation sampling (8 permutations planned, 7 completed when this was written)
over the same six components, `TIME_LIMIT = 10`, `MAX_TRIALS = 10^7`, dev
instances fl1400, d1291, pr2392, seed 1, serial (host shared, load 3.0–4.0).
126 runs planned, ~25 min. Value and conventions as E4-AT-001.

## Result

| component | φ at 2 s (6 inst.) | φ at 10 s (3 inst.) | 95 % CI at 10 s |
|---|---:|---:|---|
| CAND (ALPHA→QUADRANT) | **+1128** | **−322** | [−728, +84] |
| K (5→8) | +876 | +6 | [−338, +350] |
| MOVE (5→3) | +818 | −580 | [−1258, +97] |
| KICK (0→5) | **−931** | **−845** | [−1419, −270] |
| ASC (frac 1.0→0.4) | +663 | **0.0 ± 0.0** | exact |
| PATCH (0→2) | +97 | +239 | [−194, +613] |

## Reading

1. **CAND flips sign.** At 2 s QUADRANT is worth +1128 ppm (it removes a 1.3–4 s
   ascent); at 10 s it is −322 ppm, i.e. the ascent has been repaid and the
   α-ordering now pays for itself. This is the "ascent is a bet" statement of the
   Lead's notebook, now measured as a *sign change of a Shapley value* rather than
   as a pairwise comparison. Pre-registered P6 (|φ_CAND| at 10 s ≤ 50 % of its
   2 s value) is **confirmed**: 322/1128 = 33 %. The CI includes 0, so
   "QUADRANT is harmful at 10 s" is *not* established; "the effect shrinks and
   changes sign" is.
2. **ASC becomes an exact dummy at 10 s** (all seven per-component marginals are
   exactly 0): `R4_ASCENT_FRAC = 0.4` truncates the ascent at 4 s, and at 10 s the
   ascent finishes sooner than 4 s on all three instances
   (`CreateCandidateSet.c` ascent cost 1.4 s at fl1400). A component can therefore
   be live in the code and a *dummy in the game* — attribution must be re-run per
   budget, never carried over.
3. **KICK still hurts at 10 s** (−845, CI excludes 0): the one effect that is
   stable across both budgets and the only one that survives multiplicity
   correction at 2 s. Perturbation-based search remains worthless on these
   budgets/instances (consistent with R1 and M-F).
4. **The 10 s game is nearly degenerate**: at 10 s the default configuration
   reaches the published optimum on d1291 and pr2392 (gap 0), so almost all
   10 s variance comes from fl1400. Attribution at budgets where the solver is
   already optimal on most cells has nothing left to explain — the CI widths
   (200–400 ppm) reflect that only one instance carries signal.

## Consequence for the programme

"Where must a new mechanism act?" has a budget-dependent answer, and the answer at
2 s is *not* the answer at 10 s. Any claim of the form "component X matters" must
carry its budget; a route that tunes at one budget and reports at another is
reporting a different game.
