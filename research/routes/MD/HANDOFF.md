# HANDOFF — M-D (dynamics & topology of TSP solution space)

**Current:** jump to the [Round 3 handoff](#round-3-handoff--m-d-2026-12-02-asiashanghai). The intervening Round 2 text is preserved for provenance, not current instructions or results.

- **Route:** M-D (`math-dyn` in registry; this block's owner `route-md`)
- **Shared task:** `task-10`
- **Status:** **measured and published.** Sweep done (n = 6..10, exhaustive), records
  D-MD-001..005, E-MD-001/002, C-MD-001/002, X-MD-001 written. Engine green.
- **Date:** 2026-12-02 (end of block 3)

## Current math problem (next block)

Everything below `n <= 10` is now exact and recorded. The live questions are the *growth*
questions: does `K` leave `{1..6}` for uniform instances, and does the barrier
`beta_max` grow, at `n = 11`? Exhaustive `n = 11` (`|X_11| = 1,814,400`) is the smallest
decisive experiment and is feasible (n = 10 took 20 min with 24 uniform seeds, so ~30–40
min at n = 11 for the full family set, or ~5 min for uniform alone).

## Established (published, unreviewed)

- **D-MD-001** `X_n`, 2-opt move graph `G_n`, fixed move order, `M = C(n,2) - n`.
- **D-MD-002** best/first-improvement maps with `TIE_EPS = 1e-12`, attractors, basins,
  entropy, optimal-basin mass, depth, basin connectedness.
- **D-MD-003** double bridge = single alternating 8-cycle; kick set exact; `H_n`,
  `self_loop_frac`, spectral gap. **`|Kick(t)|` = 15/91/292/702/1425 for n = 6..10, the
  same for every tour, and NOT `2*C(n,4)` nor `C(n,4)`.**
- **D-MD-004** WITHDRAWN (was "kick-graph distance", which is not a barrier).
- **D-MD-005** barrier height `beta(a,b)`; verified vs brute force.
- **E-MD-001** exact landscape statistics, n = 6..10, 5 families.
- **E-MD-002** barriers vs kick distance (distance carries no information).
- **C-MD-001** basins are connected in `G_n` (exact n ≤ 10, no counterexample).
- **C-MD-002** convex position ⇒ `K = 1` at the optimum; `K` is operator-invariant.
- **X-MD-001** C-draft-1 (exponential K on uniform) and C-draft-2's decay half refuted.

## The two engine bugs (both found and fixed this block — read before trusting old numbers)

1. **Kick enumerator/selftest** — directed-edge counting (the predecessor's report),
   *plus* an order-only generator that could never produce an interleaving, *plus* a
   wrong `2*C(n,4)` premise. Replaced by the exact single-8-cycle test and exact
   enumeration. `--selftest --selftest-n 6,7,8` green.
2. **`descent_map` floating-point ties** — `gain > 0` with no tolerance while asserting
   at `1e-12`; on tie-heavy families two distinct tours differ by 1.8e-15, so
   first-improvement took non-improving steps and the assertion fired. One `TIE_EPS`
   constant now governs both. **Any sweep predating this fix is void.**

## Exact position / how to reproduce

```
cd /home/wufy/projects/LKH3
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 6   # engine+kick+barrier
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 7
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9            # 39 s
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9,10         # 19 min 37 s
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py                      # tables
```

Outputs: `data/{descent,transition,barrier}_stats.csv`, `data/agg_*.csv`,
`data/SUMMARY.md`, `data/instances.json`, `data/raw/*.npz`, `data/raw/*_barrier.npy`.

## Key numbers (use these; do not re-derive)

| quantity | value |
|---|---|
| `\|X_n\|` (n=6..10) | 60 / 360 / 2520 / 20160 / 181440 |
| `M = C(n,2)-n` (n=6..10) | 9 / 14 / 20 / 27 / 35 |
| `\|Kick(t)\|` (n=6..10) | 15 / 91 / 292 / 702 / 1425 |
| uniform mean `K` (24 seeds, n=6..10) | 1.13 / 1.29 / 1.75 / 1.58 / 2.04 |
| uniform optimal-basin mass | 0.967 / 0.947 / 0.835 / 0.886 / 0.838 |
| collinear `K` | exactly `2^(n-3)`, all attractors optimal |
| circle & circle_jitter | `K = 1` at the optimum, every n |
| basins disconnected | **0 of 300** instance cells |
| `K_best != K_first` | **0 of 150** instances |
| kick-graph mean distance | 1.00–1.31 (max 2) |
| `beta_max` (n=6..10) | 0.015 / 0.021 / 0.038 / 0.034 / 0.033 |

## Failed methods / dead ends (do not retry)

- Geometric cut-and-splice kick construction: ten variants tried, all failed silently
  (only re-orderings produced; shared-endpoint splicing; duplicate-label collapse
  destroying closure; wrap-around arc tuples used out of cyclic order; "pairwise
  non-adjacent 4-cuts", which do not exist for n ≤ 9). The exact 8-cycle test over `X_n`
  is simpler *and* correct; it is what the code uses.
- Barrier as "excess above `max(c(a),c(b))` with zero floor": returns negative barriers on
  collinear/clustered instances. Use raw cost heights (D-MD-005).
- Transition-graph diameter as a landscape descriptor: 0–2 everywhere, uninformative.

## Obstacles

None scientific. Only wall-clock: the full n = 6..10 sweep is ~20 min and must stay a
single pinned process.

## Must-read files

`research/MATHEMATICS_PROGRAM.md`, `research/registry.md`, this file,
`research/routes/MD/REPORT.md` (**note: §1 first paragraphs of D-MD-004 are stale — the
record is withdrawn**), `research/notes/md-dyn.md` (full block log),
`tsp/routes/md_dyn/descent.py`, `tsp/routes/md_dyn/aggregate.py`.

## Next concrete steps

1. Exhaustive `n = 11` for uniform only (fast), then all families: does `K` exceed 6?
2. Promote C-MD-002 Part B to a lemma (`L-MD-*)` — the one-line proof is in the record.
3. Get V review of D-MD-001..005 and E-MD-001/002; the `selftest` commands above are the
   audit script.
4. A barrier statistic at `n = 11..12` on a sampled neighbourhood for the funnel →
   multi-funnel question.

---

# Round 3 HANDOFF — M-D (2026-12-02, Asia/Shanghai)

**Status:** audit / continue. **Generation:** independent Round 3 `route-md` (`agent-9`) → successor. **Last updated:** 2026-12-02 (Round 3 recovery block, Asia/Shanghai). **Context trigger:** requested bounded block / stale orchestration recovery. The predecessor's block above is history, **not** the current interpretation; in particular do not rerun its sweep, trust its kick name/depths, or use its count-floor or correlation claims.

## Current mathematical problem

For a declared perturbation law from a fixed source tour and a fixed deterministic local-search terminal map, what information predicts the destination? Keep the proposal `Q(T,a)` separate from acceptance and from thresholds in the original 2-opt graph. Compare standard disjoint-cut segment kicks separately from the legacy connected-support exchanges.

## Established definitions and results (written proofs/certificates, pending V)

- [L-MD-001](../../lemmas/L-MD-001-deterministic-descent-basins.md): deterministic orbits stay in their own basin even restricted to a sublevel; first/best fixed sets are the same for identical eligibility. Full `G_n` connected by length-two segment reversals. No metric assumption for these results.
- [L-MD-002](../../lemmas/L-MD-002-minimax-and-activation-barriers.md): minimax height `h(a,b)` from roots equals the basin-to-root height (prepend reverse descent); `β=h−max(c(a),c(b))` symmetric nonnegative. Directional activation `h−c(a)` differs by endpoint cost gap; signed `h−q` instead concerns a supplied budget. `max_b β(o,b)=max_{a,b}β(a,b)` for cheapest root `o`, an identity, not an exit-time observation; cheapest exit is the minimum of directional heights to a foreign root.
- [L-MD-003](../../lemmas/L-MD-003-geometric-controls-for-attractor-count.md): with exact Euclidean strict-hull vertices and zero tolerance, crossing uncrossing gives `K=1`. Thin parabola refutes the fixed positive-tolerance generalization at scale one. On a line, for `ε<2` times the minimum spacing, gap crossings give `2^(n−3)` roots; suffix flips join the optimal plateau and imply zero `β`.
- [D-MD-006](../../definitions/D-MD-006-kick-conventions.md): exactly four deleted/added undirected edges + connected changed support is the archive, **not** a simple 8-cycle or ILS segment swap. At `n=6…10` respectively: archive 15/91/292/702/1425, simple 0/0/40/180/500, disjoint-cut `ABCD→ADCB` 0/0/2/9/25. Standard disjoint cuts give two disconnected alternating squares, and are excluded from the archive. Relabelling gives cardinality invariance; contracted path masks give counting formulas.
- [D-MD-007](../../definitions/D-MD-007-perturbation-destination-law.md): `Q(T,a)` is the pushforward of the kick law through terminal descent; uniform kicks give `|Kick(T)∩B(a)|/|Kick(T)|`, not global basin mass. Includes direct and one-step cost bounds and the acceptance transformation.
- [X-MD-002](../../counterexamples/X-MD-002-equal-kick-cost-different-destination.md): 9-city strict integer metric. Source cost 271, two standard kicks both 299, uniquely optimal descent steps down to 271 (return) and 268 (strict improvement). Given cost 299 under uniform cuts, each outcome is exactly 1/2; no raw-gain-only identification. Not claimed Euclidean or minimal.
- [E-MD-003](../../empirical-findings/E-MD-003-round3-cached-reconciliation.md) (numerical/archive): 150 instances, 300 cells, 1,420 basins counted with operators; 0 disconnected, `K` matches in 150/150, optimal-basin mass differs in 49/150. Uniform means are not minima (`31/72` best, `59/2520` first). Of the **upper triangle of directed** distances, 17,004/21,688 are 1; 10/60 instances vary in distance. Only 1/60 `ρ` defined does not imply no signal. Independent `uniform_n7_s18` check: `β≈.110923071622`, `β/range≈4.753394%`.

## Unproven conjectures and proof position

Proofs for L-MD-001/002/003 are written in full, not independently approved; D-MD-006 uses the explicit finite 96-encoding-per-mask enumeration for its counting step. X-MD-002 is an explicit exact checked finite certificate. No first/second-order information model, asymptotic law, directed strong-connectivity claim or nontrivial Euclidean cost-matched case established. C-MD-001 is superseded, C-MD-002 A's positive-tolerance formulation is refuted and B is covered by L-MD-001.

## Failed methods and limitations

Round 2 kick selftest shared the same erroneous interpretation; do not infer operator identity from it. Old depth DP visits decreasing cost and makes all positive depths 1; archived depth columns void, implementation left unchanged. Old barrier clamping cannot establish negativity or asymmetry. Read-only counts do not reconstruct the reverse triangle or certify every raw file. Bounded n=8 witness searches failed to find a strict example, not a nonexistence result. One primary TSP LON article's PDF did not extract; use only its abstract and the verified full text of the related study for definitions.

## Main mathematical obstacle and smallest next questions

An excursion cost is many-to-one even at fixed source. (1) V independently checks descent, bottleneck, the `ABCD→ADCB` two-square argument and mask enumeration, and exact witness traces. (2) Test one cheap structural feature (e.g. kicked edges undone by one specified descent step) against a cost-only stratum and uniform-restart control on a few frozen tiny cases, using a declared kick and acceptance law; never feed solver references. (3) Find an analytically equal-cost Euclidean pair and/or smallest n; optionally fix/test depth in isolation via direct orbits. No automatic n=11 extension.

## Must-read files and relevant routes

This Round 3 section, [notebook](../../notes/md-dyn.md), [literature](LITERATURE-ROUND3.md), L-MD-001/002 and D-MD-006/007 above, [certificate/checker](../../../tsp/routes/md_dyn/round3_checks.py), [legacy engine](../../../tsp/routes/md_dyn/descent.py). V (independent proof and artifact review); M-A (alternating Eulerian support vs simple cycle), M-B (exact Euclidean uncrossing vs rounded/tolerance), M-F (perturbation information and state; distinguish proposal entropy, acceptance, and implementation-specific support), TOOL if the directed graph/depth instrument is revised.

## Experiments / resource / recommendation

No jobs running. One CPU 11, both thread caps set, exact tiny checks and cached aggregation only. No heavy outputs changed; no solver/reference input, comparative quality bench, or git staging/commit/push. Rerun from repository root:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 11 .venv/bin/python -B tsp/routes/md_dyn/round3_checks.py all --compare-engine
```

Use `cached`, `barrier`, `kicks`, or `witness` to isolate a check. Continue the cost-stratified proposal direction after V, not the old growth sweep.
