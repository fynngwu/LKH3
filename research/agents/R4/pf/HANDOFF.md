# HANDOFF — route PF (path-level geometric filters in the k-opt traversal), Round 4

- **Status:** block complete. Mechanism implemented, identity-gated, measured,
  and **not promoted**; the exact form is proved inert (T4-PF-002), the
  heuristic form is quality-neutral at fixed trials and compute-relevant.
  Equal-budget test **pre-registered, not run** (`PREREG.md`) — blocked on the
  Lead's queue, not on anything scientific.
- **Date:** 2026-12-02 19:40 Asia/Shanghai
- **Notebook:** `research/agents/R4/pf/REPORT.md`; manifest
  `research/agents/R4/pf/PREREG.md`
- **Code:** `tsp/routes/r4_pf/{turn,convention,grid,run_pf}.py`
- **Build:** `vendor/builds/r4-pf` (copy of `vendor/builds/r4-src`; binary
  sha256 `431b51c81e2b11a8fd6080a7fd8e09665d46fcef8e5a3a62490d1a8303311867`)
- **Patch:** `research/solver-discovery/experiments/patches/0003-r4-pf-turn-filter.diff`
- **Records minted:** L4-PF-001, T4-PF-002, E4-PF-001, ALG4-PF-001
  (prefix `*-PF-`; `ls research/{lemmas,theorems,counterexamples,empirical-findings,algorithms}`
  showed no earlier PF ids).

## The question I was given and the answer I can defend

**Q (Lead):** does a *path* filter derived from `δ = a + c − g` inside the k-opt
traversal beat the two closed doors (single-edge filters unsound, X4-GE-001;
candidate admission saturated, E4-AUX-001)?

**A:** in its exact form it is provably empty, and in its usable form it is a
compute lever, not a quality lever.

1. **`g + δ ≡ a + c`.** The assigned test `|v_i v_k| + δ > Λ` is *identically*
   `a + c > Λ`; the angle cancels exactly. The mechanism as written cannot be
   turn-aware; only `δ` alone is. [PROVEN, L4-PF-001 §1]
2. **The sound threshold never fires.** Any tour containing the path pays at
   least `a+c+g`, so the only optimality-preserving test is `a+c+g ≤ L_cur`;
   but `a+c+g ≤ 3C·L/n`, so it can fire only if `n < 3C`. Measured margin
   `n/(3C) = 8.7 … 40`; the engine took **0 rejections in 3.1·10⁶** extension
   tests. [PROVEN + EMPIRICAL, T4-PF-002, E4-PF-001]
3. **Heuristic forms fire but say nothing about quality.** At θ=1 the filter
   refuses 60–86 % of *gain-positive* extensions (shadow mode) while fixed-trial
   cost moves by ≤ ±200 ppm (pr1002) and ±0.85 % (d1291) — the k-opt extension
   tree is redundant. [EMPIRICAL, single seed]
4. **The one real effect is compute, and its sign is instance-dependent.**
   d1291: 3.01·10⁶ → 0.34·10⁶ extension tests per 100 trials, wall
   **3.66 s → 1.43 s (2.6×)**; at 10 s that is **1 292 vs 731 trials** and a last
   improving trial at 1.93 s vs 3.92 s (both arms optimal). pr1002 moves the
   other way (0.96 → 1.11 s) and pr2392 at 10 s gets **418 vs 856 trials** and
   loses 2 841 ppm. [EMPIRICAL]

## Confirmed facts (with grades)

| # | fact | grade | record |
|---|---|---|---|
| F1 | `g + δ ≡ a + c`; every "chord + deficiency" test is a two-leg test | PROVEN | L4-PF-001 §1 |
| F2 | With bend `R = π−θ`: `g² = a²+c²+2ac cos R`, `δ = 4ac sin²(R/2)/(a+c+g)`; L4-PR-001 §1's `cos²` is inconsistent with its own chord law (residual 2 507) | PROVEN + REPLICATED | L4-PF-001 §2 |
| F3 | T4-PR-002 §1 verified to 2.5e-9; the *dispatched* form `2L = Σg + 2Σδ` is off by exactly `Σδ` | REPLICATED | L4-PF-001 Evidence |
| F4 | Sound turn filters fire only if `n < 3C`; never on the frozen instances | PROVEN + EMPIRICAL | T4-PF-002 |
| F5 | Rejections are always a subset of gain-positive extensions (`n_rej_pos = n_rej`) | EMPIRICAL | E4-PF-001 §4 |
| F6 | Per-trial extension count (not cost) is what the filter changes; 2.6× on d1291, 0.86× on pr1002, and at 10 s 1.77× (d1291) vs 0.49× (pr2392) trials | EMPIRICAL | E4-PF-001 §6 |
| F7 | LKH's `Cost` is not in `C()` units on `Precision = 100` instances → any `L`-based mechanism must measure `L` by scanning, not from `Cost` | EMPIRICAL | ALG4-PF-001 §Trap |

## Falsified / retracted

- "The `g+δ` filter is geometry-exact and turn-aware": **FALSIFIED** by algebra
  (F1). It is exact and angle-free.
- "A sound turn filter can prune" : **FALSIFIED** by proof (F4) — not by
  experiment; the engine agrees (0 rejections).
- My own first implementation derived `Λ` from `Cost` → 100× too small →
  99.96 % rejections and a 2 841 ppm loss on pr2392. Root-caused (F7) and
  rebuilt; the identity gate was re-passed after the fix. Do not reuse the old
  `data/probe_*` directories as evidence (they are kept only as the audit trail
  of the bug).
- "Exploratory 10 s A/B shows a gain": **not claimed** — single seed, mean
  +730 ppm *worse*; recorded as direction only (E4-PF-001).

## Open difficulties / what a successor should do

1. **Run PREREG P1.** The lead-queued 9-cell × 3-seed × 3-arm test is the
   decider. My filed prior is that P1 fails (< +50 ppm) while P2/P3 hold on
   high-extension-count cells. If P2/P3 hold, the *attribution* question is the
   interesting one: is the trial-count win obtainable without the geometric
   filter (cheaper preprocessing, route DU's direction)? That would make PF a
   scheduling result, not a geometry result.
2. **Mode 2 at θ ∈ {2,4} on d1291** fires at 56.5 % / 19.2 % — this instance
   behaves very differently from pr1002 (0.38 % / 0.04 %). A mechanism whose
   threshold must be re-set per instance family is not a solver improvement;
   the θ-dependence needs a rule (e.g. θ from `D` and `C`) before any promotion.
3. **Unexplored and cheap:** apply the same extension-site pruning with a
   *gain-based* residual bound instead of a geometric one (the filter's compute
   win may be reproducible without any geometry — a control arm that would make
   the geometric content falsifiable).
4. V review of F1–F4; PR should fix the L4-PR-001 `cos²`/`sin²` slip.

## Repro commands

```bash
# math (no solver)
.venv/bin/python tsp/routes/r4_pf/turn.py pr1002 a280 ch150 eil51
.venv/bin/python tsp/routes/r4_pf/convention.py
.venv/bin/python tsp/routes/r4_pf/grid.py
# build (2 s; do not `make clean`, -flto links hang under load)
cd vendor/builds/r4-pf/SRC && make && sha256sum ../LKH
# identity gate (must print 62ed05eeec2e for pr1002, both seeds)
.venv/bin/python tsp/routes/r4_pf/run_pf.py --binary vendor/builds/r4-pf/LKH \
  --out /tmp/gate --instances pr1002 a280 --cells trials:100 --seeds 1 2 \
  --extra R4_TURN_LAMBDA=0
# firing rates / shadow
.venv/bin/python tsp/routes/r4_pf/run_pf.py --binary vendor/builds/r4-pf/LKH \
  --out /tmp/sh --instances pr1002 d1291 --cells trials:100 --seeds 1 \
  --extra R4_TURN_LAMBDA=1 R4_TURN_MODE=2 R4_TURN_SHADOW=1 \
          R4_TURN_STATS="{dir}/turn.csv"
```

## Confidence

- F1, F2 (algebra), F3 (replication), F4 (proof): **high**.
- F5–F7 (engine numbers): **high** as instrument readings; the per-trial work
  ratios are single-seed and load-dependent (load 2.5–3.8 recorded per cell).
- Any statement about *quality at equal budget*: **none made** — that is PREREG.
