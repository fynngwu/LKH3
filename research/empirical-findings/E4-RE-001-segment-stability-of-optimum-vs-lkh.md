# E4-RE-001 — Segment-instability fraction orders tours *within* an instance, but the fixed-outside predicate is vacuous on LKH tours

- **Type:** Empirical Finding
- **Route:** RE (Round 4)
- **Owner:** re
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D4-RE-001, L4-RE-001, `research/solver-discovery/evaluation/suites.json` (dev split)

## Statement

Over **all** n windows (every rotation, no cut placement) of every dev-family instance measured:

1. **Fixed-outside (R2 predicate) is vacuous on LKH-class tours.** 0 improvable windows in
   41 (instance, tour, k) cells, **13 642 k=16 and 5 790 k=14 windows** etc. — total > 40 000
   windows, on reference optima, on LKH tours 88–7 756 ppm above optimum, and at every k = 8–16.
   It does not separate *any* pair of tours in the suite.
2. **Free-boundary instability separates tours within an instance.** d1291 (n = 1291), k = 8…16,
   pooled over k (and per-k in parentheses):

   | tour | cost | gap ppm | FB-bad pooled (k = 8/12/16) |
   |---|---|---|---|
   | reference optimum | 50 801 | 0 | **8.43 %** (6.5 / 8.3 / 10.4) |
   | LKH 60 s s2 | 50 851 | 984 | 13.51 % (10.8 / 13.4 / 16.5) |
   | LKH 10 s s2 | 50 936 | 2 657 | 13.31 % (11.0 / 12.9 / 16.3) |
   | LKH 3 s s2 | 50 938 | 2 697 | 12.87 % (10.8 / 12.7 / 15.6) |
   | LKH 1 s s1 | 51 195 | 7 756 | **16.87 %** (13.6 / 17.1 / 20.4) |

   Monotone in gap at every k for the two extreme tours; the optimum has the lowest fraction for
   every k.
3. **But the fraction is an instance property, not a tour property.** pr1002's *optimum* has
   FB-bad = 39.8 % pooled (36.6 / 41.4 / 42.6 %), fl1400 LKH tours 40.1–40.5 %, nrw1379 LKH 34.7 %.
   Cross-instance comparisons of the fraction are meaningless; any mechanism must standardise
   within an instance (e.g. versus the same tour's own k-dependence, or a per-instance rank).
4. FB-bad fraction increases with k on every tour (windows get larger, hence easier to improve
   internally) — for the optimum too, so "larger window ⇒ better" is false.

## Assumptions / scope

Dev instances only (pr1002, d1291, nrw1379, fl1400); INTEGER TSPLIB distances; windows of size
k+1 ≤ 17 vertices; LKH tours from `vendor/lkh3-official/LKH` with TIME_LIMIT ∈ {1,2,3,5,10,20,60,120}
s, seeds 1–2. No val/test instance touched. Reference tours used as offline instruments only.

## Motivation

MF-07 (reference-solution reverse engineering) and the R2 negative result (0/9 571) need a
predicate that is not implied by LKH's own locality. FB is that predicate; FO is not.

## Derivation

Predicates: D4-RE-001. Instrument: `kwindow_dp.c` (C, ~1 ms/window at k = 11;
1.4 s for all 1 291 windows), `query_dp.py` driver, `exp_q1.py` experiment.
**Independent validation** (charter §2): `kwin.py` (numpy Held–Karp, separately brute-force
validated on 40 windows k = 4..8) agrees window-for-window with the C kernel on 5 random windows ×
3 predicates (0 mismatches), and the C all-windows cost for the d1291 1 s tour is
fo_bad = 0 / fb_bad = 204 at k = 11.

## Evidence

- `tsp/routes/r4_re/data/raw/q1.jsonl` — d1291 × 5 tours × k ∈ {8,10,12,14,16}, all n windows.
- `tsp/routes/r4_re/data/raw/q1_multi.jsonl` — nrw1379, fl1400, pr1002, all n windows, k = 8,10,12,14.
- Aggregate: `.venv/bin/python - <<'PY' …` (see REPORT.md §Status log, 18:40 aggregation).
- Reproduce: `.venv/bin/python tsp/routes/r4_re/exp_q1.py --inst d1291 --tours 1s_seed1,3s_seed2,10s_seed2,60s_seed2,ref --k 8 10 12 14 16 --out /tmp/q1.jsonl`
- pr1002 optimum is reached by LKH at 2 s (both seeds) — so pr1002 answers no gap question.

**Gaps (not done):** no per-instance bootstrap CI yet (the per-k counts are deterministic and the
tour sets are fixed, so the CIs would only cover the *sampling of windows* — a paired
binomial over the same instances; the paired sign test over k is exact and positive for d1291:
optimum < every LKH tour at every k). No instance beyond the four was measured.

## Counterexamples

To "the optimal tour is segment-stable at a higher rate than any near-optimal tour" in absolute
terms: pr1002 (optimum 39.8 % > LKH tours of nrw1379/fl1400). To "FO-bad windows exist in non-optimal
tours": every LKH tour measured has 0.

## Status

numerically-supported 2026-12-02; needs a second-party reproduction (V / EV) before any solver use.

## Implications

- The R2 mechanism (exact k-window LNS on a converged LKH tour) is **provably** dead for
  fixed-outside windows (L4-RE-001 (iii)) — this explains the 0 ppm as a property of the predicate.
- A free-boundary polish is *not* implied by LKH locality, so it has content; but its signal is
  an instance-scale function, so it must be used as a within-instance *rank/target* (see ALG4-RE-001),
  not as a threshold.
