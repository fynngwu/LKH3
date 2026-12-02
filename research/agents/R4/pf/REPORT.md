# Route PF — path-level geometric filters inside the k-opt traversal

Route: PF (R4). Parent: Lead. Opened 2026-12-02 18:55 Asia/Shanghai.
Notebook, not a paper: the paper-shaped records are
[L4-PF-001](../../../lemmas/L4-PF-001-turn-price-collapse-and-angle-convention.md),
[T4-PF-002](../../../theorems/T4-PF-002-sound-turn-filters-are-inert.md),
[E4-PF-001](../../../empirical-findings/E4-PF-001-turn-filter-instrumentation-and-rates.md),
[ALG4-PF-001](../../../algorithms/ALG4-PF-001-path-turn-filter.md).

## 1. The check I was told to run first — and what it actually found

The dispatch said: reproduce PR's identity and chord law on 2 instances; if they
do not reproduce, stop and report.

* **T4-PR-002 §1 reproduces.** `Σ_i δ_i = 2L − Σ_i g_i`, i.e. `L = ½Σg + ½Σδ`,
  holds to floating point (`2L − Σg − Σδ = 2.5e-9` on pr1002, `0` on a280,
  ch150, eil51, att532, d1291).
  **[PROVEN + REPLICATED numerically]** — but note the *form as dispatched to
  me* (`2L = Σ|v_{i−1}v_{i+1}| + 2Σδ`) is a factor-2 slip: its residual is
  exactly `Σδ` (86 544 on pr1002). The record, not the dispatch, is right.
* **The chord law + deficit formula reproduce only in one convention.**
  With the *bend* `R = π − θ` (`θ` = interior angle of the triangle at `j`;
  `R = 0` iff the path runs straight through):
  `g² = a² + c² + 2ac cos R` (residual `9.3e-10` over 2·10⁵ random triangles and
  3,306 tour vertices) **and** `δ = 4ac·sin²(R/2)/(a+c+g)` (residual `0.0`).
  L4-PR-001 §1 prints `4ac·cos²(R/2)/(a+c+g)`, whose residual in that convention
  is up to `2 507.5`. The two formulas printed in §1 cannot both hold for one
  symbol `R`; the `sin²` form is the one consistent with §1's chord law, §2's
  `δ ~ κR²` and §3. **Route PR should append a Correction history** (harmless
  for their published δ, which were computed as `a + c − g`).
  Scripts: `tsp/routes/r4_pf/turn.py`, `convention.py`.
* **Consequence that decided the block: `g + δ ≡ a + c`.** The assigned filter
  "skip when `|v_i v_k| + δ > Λ`" is *identically* "skip when `a + c > Λ`": the
  chord — and with it every trace of the angle — cancels. The mechanism as
  written is not turn-aware. To be turn-aware the test must use `δ` alone
  (or `δ/(a+c)`, `δ/κ`). **[PROVEN]** → L4-PF-001 §1.

So the identity reproduces; the *literal filter* drifts from "path-geometric" to
"leg-length" the moment one simplifies it. That is the block's headline.

## 2. The sound threshold is provably and measurably empty

The only threshold at which the filter preserves optimality is `L_cur` itself
(`a+c+g ≤ L'` for any tour containing the triple, since the rest of the tour is
a path from `k` back to `i`, L4-PF-001 §3). But `a+c+g ≤ 3·max_e|e| ≤ 3C·L/n`,
so the predicate can fire only when `n < 3C`. Measured margin `n/(3C) = 8.7`
(eil51) … `40.1` (a280); largest observed `(a+c+g)/L = 0.027 … 0.124`.
**[PROVEN]** T4-PF-002. In the engine, mode 3 recorded **0 rejections in
109 687 + 3 006 012** extension tests on pr1002/d1291 and reproduced the control
tour and wall time exactly. **[EMPIRICAL]** E4-PF-001 §2.

Anything with teeth must therefore be *heuristic* (`θ·2L/n`, `θ·δ̄`), with an
unbounded worst-case loss; the only surviving guarantee is the counting bound
`#{i : δ_i > θδ̄} ≤ n/θ`.

## 3. Implementation (patch 0003, build `vendor/builds/r4-pf`)

`R4_TURN_LAMBDA` (θ, 0 = off), `R4_TURN_MODE` (1 = `g+δ`, 2 = `δ`, 3 = sound),
`R4_TURN_SHADOW`, `R4_TURN_STATS`. Sites: `Best5OptMove.c` levels 1–2 (the
default engine) and `BestKOptMoveRec` (all k). Scale from a per-trial `O(n)`
scan of the incumbent in `C()` units. Identity gate: λ=0 reproduces the
reference tour *node order* on pr1002/a280 × seeds 1–2; ATSP smoke test exits 0.

**Trap worth passing on.** LKH's `Cost` is not in `C()` units for
`Precision = 100` instances (sum of scaled values first, unscaled after the
first improvement), so deriving `Λ` from `Cost` gave a 100×-small threshold and
99.96 % rejections. Scanning the tour fixed it. Any future `L`-based mechanism
in this tree must do the same.

## 4. Measurements (all single-seed; exploratory only)

Rejections are always a subset of LKH's own gain-positive extensions
(`n_rej_pos = n_rej` in every arm), i.e. the filter never gets to remove a
*dead* continuation for free.

| question | answer | grade |
|---|---|---|
| firing rate at θ=1, mode 2 (shadow, control trajectory) | 59.7 % (pr1002), 85.6 % (d1291) | EMPIRICAL |
| fixed-100-trial cost across all arms | pr1002 259045±181 ppm; d1291 ±0.85 % — noise | EMPIRICAL |
| per-trial work, d1291, θ=1 mode 2 | 3.01·10⁶ → 0.34·10⁶ extension tests, 3.66 s → 1.43 s (2.6×) | EMPIRICAL |
| per-trial work, pr1002 | *worse*: 0.96 s → 1.11 s | EMPIRICAL |
| share of an optimal tour's vertices refused, θ=1 | mode 1: 27–45 %; mode 2: 0.3–2.1 % | EMPIRICAL |
| 10 s, 4 dev cells, seed 1 | mean **+730 ppm worse**; d1291 tie (both optimal) with 1 292 vs 731 trials and last improvement at 1.93 s vs 3.92 s; pr2392 +2 841 ppm with 418 vs 856 trials | EMPIRICAL (not a claim) |

## 5. Verdict

The filter is **sound-but-inert in its exact form** and **quality-neutral but
compute-relevant in its heuristic form**. The premise in the dispatch ("sharp
turn on a long leg necessarily pays twice, so the filter is exact and O(1)") is
half right: it is O(1) and exact in the algebra, but the exactness is the
problem — the exact statement is `g+δ = a+c`, which carries no angle, and the
exact *sound* threshold can never fire at `n ≥ 30`.

The one live channel is compute: on instances with many surviving gain-positive
extensions (d1291: 3·10⁶ per 100 trials) the filter prunes 60–86 % of them and
buys 2.6× wall time at unchanged tour quality — measured at 10 s as 1 292 vs 731
trials. But the sign is instance-dependent (pr2392: 418 vs 856 trials), so even
the compute claim is not safe without a rule for *when* to arm the filter. That is a *time-to-quality*
claim, and it is exactly what PREREG P2/P3 pre-register. It is not what the
charter's bar (P1: +100 ppm at equal budget) measures, and my filed prior is
that P1 fails.

## 6. Files

```
tsp/routes/r4_pf/turn.py        identity + chord-law reproduction, C/D/margins
tsp/routes/r4_pf/convention.py  all four angle/convention combinations
tsp/routes/r4_pf/grid.py        rejection grid on optimal tours (filter_grid.json)
tsp/routes/r4_pf/run_pf.py      one-cell driver (par, logs, meta, verified cost)
tsp/routes/r4_pf/data/          identity_check.json, filter_grid.json, p4_lam*,
                                shadow_lam1_m2, x10s_{ctl,flt}, gate*
research/solver-discovery/experiments/patches/0003-r4-pf-turn-filter.diff
vendor/builds/r4-pf/            build (LKH sha256 431b51c8…)
```
