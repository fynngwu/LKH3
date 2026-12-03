# HANDOFF — Route A3 → successor (Round 5, third launch)

Written by `a3b` at 2026-12-03 ~14:40 (Asia/Shanghai). The predecessor was killed
mid-run; this launch was also cut short by host load and by a detour into three
wrong S2 DPs of my own. Read `REPORT.md` §1 (the S1/S2 correction) first — it
changes what every other number means.

## State of the code (all green)

```
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a3.a3selftest     # 11 checks, all pass
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a3.a3lemma        # L1/L2/L3 sweep
PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all A B C D E F S
```

| file | what it is |
|---|---|
| `a3core.py` | independent engines: tour enumeration, `enum_locked`, `split_forced`, `dp_locked` (ports DP, exact to 16 objects), `opt_dp`, instance generators |
| `a3lemma.py` | L1/L2/L3 verification (set identity, not value identity) |
| `a3loss.py` | S1/S2 optima: `s1_min_fixed_orient`, `minplus_block_cycle`, `s2_min`, `iface`, per-block losses |
| `a3exp.py` | cells A (S1/S2 gap), B (per-block loss), C (n = 12..16), D (predictability), E (monotonicity), F (split landscape) |
| `a3strat.py` | T1/T2/T3 strategies, constructed failure cases F1/F2/F3, adaptive cycling |
| `a3selftest.py` | the selftest named above |

Known weak spots in the code (do not trust without a re-check):
- `a3exp.cellA` and `cellC` are **too slow to finish on a loaded host** (300
  instances × 3 solvers, and 24 exact DPs at n = 12..16). Reduce loop bounds;
  `cellA` with 40 instances and `s2_by_dp` instead of `s2_min` runs fine.
- `a3exp.cellD` prints its table but the numbers quoted in E5-A3-002 rely on the
  negative result; re-run and paste the exact R²/Spearman into the record.

## Results that are safe to build on

1. **S1 ≠ S2** (L5-A3-001). S1 = fixed internal linearization → union of locked
   classes, `locked_min_ports` exact, no decompression error. S2 = free internal
   order → interface-matrix composition. Strict whenever a block has size ≥ 3;
   equal for all-size-≤2 partitions. 6-point witness: opt = S2 = 38, S1 = 46.
2. **Gap frequency**: S1 > S2 on 9/12 random instances (median gap 10, max 32).
   E5-A3-001.
3. **Fixed-lock monotonicity** with the exact equality test
   (`L(G) = L(F)` iff some `F`-optimal tour contains `G`). L5-A3-002.
4. **No block-count monotonicity**: merging two lines moves the S2 optimum in
   60/60 instances (median 43). X5-A3-001.
5. **Local loss estimators are blind** (A1 fixture, `R({e,f}) = 2(b−a)` with
   `R(e) = R(f) = 0`). X5-A3-002, E5-A3-002.
6. **Forced arbitrary cuts**: only 44/60 instances are solvable to optimality by
   *any* two-line partition at n = 6. `cellF`.

## The exact next computation (do this first)

**Node-matched comparison of adaptive cycling vs full re-optimisation at
n = 12..16.** This is the BRIEF's mandatory item 5 done honestly and it is the
only place where the exact instruments I built pay off at scale.

Procedure:
1. For each of 100 random n = 14 instances (L1 and exact Euclidean), compute
   `opt = a3core.opt_dp(C)` — the exact unrestricted optimum, ~0.4 s at n = 14.
2. Budget B *nodes* (not solves): count DP states (or wall time with a fixed
   state budget) inside `s2_by_dp`.
3. Arm 1 (full re-opt): spend the budget on S2 solves of partitions drawn
   uniformly at random from the incumbent.
4. Arm 2 (cycling): spend the same budget on the longest-run partition of the
   incumbent, then unfreeze the worst block by the L5-A3-002 §3 exact test, etc.
5. Report the loss distribution of both arms and a paired sign test. The claim to
   test: *cycling is not worse than full re-opt at matched nodes*. My n ≤ 8 data
   cannot answer this (both arms were dominated by the exact DP), so treat the
   ALG5-A3-001 §"adaptive cycling" figures as indicative only.

## Second computation

**Is the loss monotone along the optimal tour's own refinement chain?** Cut the
optimal tour into runs of length L = n, n−1, …, 2 (each cut chain is a chain of
partitions), compute `loss_S1` and `loss_S2` for every member of the chain on
n = 8..10, and test monotonicity along the chain. This is the only monotonicity a
real scheme would traverse, and it is not settled.

## Third computation (cheap, closes a gap in E5-A3-001)

Finish `cellA` at 300 instances with all three S2 solvers and paste the exact
counts into E5-A3-001 §Evidence. Currently 12 instances are recorded.

## Do not repeat

- Do not re-derive the contiguity ⇔ path-lock identity (proved, L5-A3-001).
- Do not use `coarse_optimum_bruteforce` as a validator for S2: it enumerates
  block order × direction of the *given* linearization, i.e. it lives in S1. This
  was the exact hole through which the "single compressed space" error survived
  the first verification pass.
- Do not test with only size-2 blocks: every such test is blind to S1/S2 and to
  the interesting failure modes.
- Do not trust a DP that has not been cross-checked against a second exact solver
  (NOTES.md §3: three of my own DPs were wrong while self-consistent).
