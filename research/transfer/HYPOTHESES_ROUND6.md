# HYPOTHESES_ROUND6 — the consolidated, ranked hypothesis set

- **Route:** S2, Round 6 block 1. **Date:** 2026-12-04.
- **Input:** 37 `H6-*` records (`research/hypotheses/INDEX.md` is complete: 37 rows,
  37 files, no dangling ID in any `Derived from:` line — checked mechanically) plus 2
  hypotheses S2 mints from measured records that no route turned into a hypothesis
  (`H6-S2-001`, `H6-S2-002`, both marked as S2's, not a route's).
- **Consolidation rule:** a hypothesis survives as written only if it is (a) falsifiable
  with a named control, (b) not a duplicate of another H6 (merged or marked), and (c) not
  a restatement of a closed line without a mechanism-level difference. Closed lines are
  cited from `PRIOR_COVERAGE.md`.
- **Not fixed here:** every inconsistency found while consolidating is reported in
  `AUDIT_ROUND6.md`; no H6 file was edited.

**Headline: 24 hypotheses stand, 13 are merged or abandoned (closing record in §2),
+ 2 minted by S2.** Of the 24, **4 have a measured result** (2 supporting-a-negative, 2
negative), 20 are `[HYP]` with a pre-registered threshold. The top five by decision value
are the five in `TOP50_ROUND6.md` §B.1; they are marked ★.

## 1. Ranking table

`tag` = evidence for the hypothesis today. `gain` = the record's own bracket; `ppm` /
`%` / `trials` are as the record states. `cost` = cheapest decisive experiment.
`canon` = the Lead's canonical charter-§8 score (`PRIORITY_CANONICAL.md`; scope excluded),
the ordering key; `prio` = the record's own stated value, kept only for traceability (A-03 /
AUD-V-6-001: 51 of 182 headers disagree with the formula). S2's overrides of `canon` (OV-1..3)
are in `TOP50_ROUND6.md` §A.4 and apply here identically.

| rank | hypothesis | canon | module | regime | tag | expected gain (record's bracket) | cost | falsification | closed line it is not (record) | stated prio |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **H6-B4-001** ★ a-posteriori Dörfler allocator | 20 | BUDGET | clustered dev, equal wall | HYP(+LIT) | 1–4 % fewer trials-to-equal | 40 CPU-min | < 0.5 % / not concentrated | r1 anytime scheduling; `E5-A7-002` | 20 |
| 2 | **H6-B6-003** ★ history-table kick targeting | 19 | MEMORY, PERTURB | n 1k–4.5k, 20/60 s | HYP(+DOMAIN) | 0.3–1.5 % clustered | 60 CPU-min | π-only arm ties | R2 LNS; `E4-RK-001` | 19 |
| 3 | **H6-B6-002** ★ bottleneck-radius rip-up kick | 18 | PERTURB | clustered, matched moves | HYP(+DOMAIN) | P(return) −0.05…−0.10 | 20–40 CPU-min | P(return) ≥ 0.124 on all 3 | `r2-block-lns.md`; double bridge | 20 |
| 4 | **H6-B9-003** ★ null gate for predictors | 17 | MEMORY, BUDGET | existing logs | HYP(+LIT) | 0 (gate) | 5 CPU-min | predictor passes null but fails held-out AUC | none (it is the gate) | 17 |
| 5 | **H6-B10-002** ★ configure, don't select | 14 | BUDGET, SELECT | 4 dev, 10 s | HYP(+DOMAIN) | ≥ 300 ppm on ≥ 3/4 | 1.5 CPU-h | < default on ≥ 2/4 | `E4-RK-001`; K6-B10-001 | 16 |
| 6 | H6-B10-001 selection gap below seed floor | 17 | SELECT, CLASSIFY | dev 10 s, ≥ 2 seeds | **MEASURED (supports the negative)** | 0 ppm claimable | 25 CPU-min | LOIO − floor ≥ 100 ppm | `E4-RK-001` | 18 |
| 7 | H6-B7-001 persist don't-look state | 13 | RESTORE, MEMORY | 6 dev, 10/60 s | HYP(+DOMAIN) | 20–60 % fewer node exams | 45–60 CPU-min + patch | ratio ≥ 0.9, or > 100 ppm loss | r1 stall-restart | 13 |
| 8 | H6-B8-001 LBD activity as soft pair score | 14 | MEMORY, LOCAL | near-mature, 1k–5k | HYP(+LIT) | 0.3–2 % fewer evals | 20 CPU-min | |cnt(A)| uncorrelated / wrong sign | `E4-RK-001`/`E4-AUX-001` (static) | 15 |
| 9 | H6-B8-002 band-automaton subsolver | 12 | SUBSOLVE, BUDGET | near-mature, 60 s | HYP(+LIT) | 0–50 ppm + certificate | 20 CPU-min | no tour the complete 3-opt misses | R2 exact windows | 12 |
| 10 | H6-B5-003 ICP registration merge | 18 | MERGE, RESTORE | same-budget pairs | HYP | better-than-both on ≥ 6/10 | 1 CPU-h | ≤ 5/10 | `E4-RE-002`; `H6-B11-002` | 16 |
| 11 | H6-B9-001 population annealing | 15 | GLOBAL, RESTART | 240-trial budget | HYP(+MEAS on the |EC| argument) | var −5…−20 % | 40 CPU-min | var reduction < 5 % | EAX (no crossover, O(Rn)) | 14 |
| 12 | H6-B12-002 PUCT over move families | 14 | BUDGET, GLOBAL | 10 s, dev | HYP | ≥ 50 ppm on ≥ 6/10 | 10 CPU-min screen | bandit silent (zero-reward) | trial time-slicing (closed) | 14 |
| 13 | H6-B12-001 RMQ-extreme kick sites | 15 | PERTURB, BUDGET | post-kick u5k/c5k | HYP | recovery 3.41 → ≥ 5 % | 10 CPU-min | no change in recovery | `H6-B6-002` (site ≠ neighbourhood) | 14 |
| 14 | H6-B4-002 port-table coarse move | 11 | COARSE | n 8–10 + c1k/c5k/m5k | HYP | property answer + 0.05 % | 10 + 60 CPU-min | empty at 3-opt/or-opt too | `E5-A5-001` (ports ≠ cluster order) | 11 |
| 15 | H6-B4-003 trust-region perturbation strength | 15 | PERTURB, BUDGET | c5k/m5k | HYP | ≥ 0.5 % if corr ≥ 0.2 | 20 CPU-min | corr < 0.2 | stall restart (closed) | 15 |
| 16 | H6-B2-001 community-hierarchy partition | 14 | DECOMP, COARSE | 1k–5k, blocks 50–100 | HYP(+DOMAIN) | lower CONTIG DP loss on ≥ 2/3 | 30 CPU-min | ≥ 2 of 3 not lower | `E5-A6-001` (no contraction) | 14 |
| 17 | H6-B11-003 partition is not the lever (teeth) | 7 | DECOMP, PERTURB | clustered/grid, non-converged | HYP(+MEAS at n = 101) | dispersal | 30 CPU-min | teeth ordered by partition quality | `E5-A5-001` (explains it) | 16 |
| 18 | H6-B10-003 active cell design | 15 | CLASSIFY, BUDGET | 3 dev, 10 s | HYP | ≤ 60 % of a grid | 60 CPU-min | estimate off by > 50 ppm | `E5-AUX-001` (different object) | 16 |
| 19 | H6-B1-002 exact ball enumeration | 11 | LOCAL, BUDGET | n ≥ 10k | HYP(+LIT) | 8–20 % more trials | 3 CPU-min | ball ⊂ admission set | random augmentation (closed) | 11 |
| 20 | H6-B11-001 winding profile vs edge count | 17 | CLASSIFY, DECOMP | holey n 200–5k | HYP(+LIT) | ρ > ρ(|E|) | 20 CPU-min | w not stable / no gain | `X5-A5-003` (exact, not spectral) | 14 |
| 21 | H6-B1-001 WSPD merge schedule | 16 | DECOMP, MERGE | clustered 5k–20k | HYP(+LIT) | ≥ 0.3 % | 90 CPU-min | ≤ 0.1 % vs k-means control | round-4 hierarchical decomposition | 13 |
| 22 | H6-B5-001 gate partition + feature lock | 9 | DECOMP | dev 1k–1.7k, k=3 | HYP | −5…15 % CONTIG loss | 5 CPU-min | < 2 % vs cells | `D5-A8-001` | 11 |
| 23 | H6-B1-003 between-cluster mass feature | 15 | CLASSIFY, SELECT | 1k–20k | HYP(+MEAS recall) | a provider rule or a null axis | 24 CPU-min | ρ < 0.7 | `F4-GE-*` scores (per-edge) | 15 |
| 24 | H6-B12-003 cheap-planner disagreement gate | 15 | BUDGET, SELECT | post-kick | HYP | cost only | 10 CPU-min | AUC < 0.6 | R2 window solve | 13 |
| — | **H6-S2-001** (minted) the "organisation modules are empty" claim | DECOMP | programme level | MEASURED (count) | — | 0 | a grounded MERGE/COARSE/COMPRESS mechanism is found | — | — |
| — | **H6-S2-002** (minted) probe budget should go to mechanism-level, not precondition-level | BUDGET (programme) | next block | MEASURED (count) | — | 0 | a precondition probe changes a ranking again | — | — |

## 2. Abandoned and merged (13)

`abandoned` = the hypothesis duplicates a closed line (with the closing record) or has
been refuted by a measurement inside the block. `merged` = it restates another H6 and is
absorbed into it.

| hypothesis | status | closed/absorbing record | why |
|---|---|---|---|
| **H6-B3-001** toehold locates improvement | **abandoned** | `E6-B3-PROBE` (measured this block) | the toehold is exactly 2 edges at *every* maturity and 0 of n tour edges are locked; the remaining question (root vs tour) is a 10-minute measurement, not a direction. Re-open only with a lower bound within 2 % of `c(T)`. |
| **H6-B3-002** certificate-pool persistence | merged into rank 32 of `TOP50` (K6-B3-003) | — | it is a measurement of one record, not a transfer claim |
| **H6-B3-003** evidence-gated kicks | **abandoned** (demoted) | `E5-A7-002`, r1 anytime scheduling | it is a budget rule wearing an architecture's clothes; no bracket stated; no gate-firing statistic exists yet |
| **H6-B2-002** cut-structure hardness predictor | **abandoned** | `X5-A5-003` (spectral structure predicts repair *worse* than edge count) | the record itself admits the risk of "repeating X5-A5-003"; without a statistic that passes H6-B9-003 it is a new name for the closed line |
| **H6-B2-003** Kirchhoff ball certificate | merged into K6-B2-004 / rank 38 | — | the probe shows tour leverage ≤ 0.38 %: the certificate is about structural bridges, not the tour |
| **H6-B2-004** dynamic connectivity is inert | **supported (negative)** — closed by prediction | `B2 probe P1` (0 bridges at k = 2) | pre-registered negative; measure once for the record (5 CPU-min) and close |
| **H6-B6-001** loop-count negotiation | **downgraded to HYP with no bracket** | `K6-B6-006` (σa dead) | kept only as a construction experiment; no quality claim |
| **H6-B7-002** LB-anchored budget rule | **abandoned** | r1 anytime scheduling + `E5-A7-002` | a clock/budget rule; its own record says the falsifier is E5-A7-002-shaped, i.e. already measured |
| **H6-B7-003** kick-anchored exact windows | **weakened → merged** into H6-B8-002 / H6-B12-003 | 12 | `r2-block-lns.md` (0 ppm) + D6-B7-001 (dirty region) | exact windows are a closed line at maturity; post-kick anchoring is H6-B8-002's band automaton |
| **H6-B8-003** two-scale restart trigger | **abandoned** | r1 stall-triggered restart (closed) | a restart statistic; only survivable as one instance of H6-B9-003's gate, not as a direction |
| **H6-B11-002** alignment-block crossover (string) | **abandoned as stated** | B11 probe 2 (0/6 vs best-of-8 random blocks) + `E4-RE-002` | refuted in the only regime measured; the coordinate version survives as H6-B5-003 — one alignment arm, not two |
| **H6-B9-002** measured exit kernel at scale | **supported at n = 1000; its pre-registered n >= 2000 branch not run** (stays `proposed`) | B9 probe (0/20 return at n = 1000, 4/4 at n = 8); falsifier "P0(db) > 0.5 at n >= 2000" untested | E5-A7-002 ordering does not survive to n = 1000; at scale the operating quantity is damage size (H6-B6-002 measures it). Keep as the live control-repair record for block 2, not as a direction. |
| **H6-B12-002** (rank 12) | *survives but gated* | r1 P3, `E5-A7-002` | the zero-reward gate may silence it; that is the hypothesis's first clause, not an abandonment |

One H6 is **internally split** (audit F-07): `H6-B11-003`'s index note says "monotone-r
mechanism NOT confirmed" while its statement claims the kernel-trap explanation. The
positive half is refuted (teeth 2 = worst of 19 on eil101); the *dispersal* use survives as
rank 17. One status label is optimistic: `H6-B9-002` is marked `proposed` while its
n = 1000 reading is measured; it should read `supported (n = 1000), untested (n >= 2000)`.

## 3. The 4 hypotheses with a measured result

| hypothesis | measurement | reading |
|---|---|---|
| H6-B10-001 | `tsp/routes/r6_b10/libsel_bound.py` → 132 runs, 8 cells | LOIO gap = single-best gap = **195.9 ppm**; per-seed winners flip on 2/4 instances; within-cell spread of the realistic library **371–4350 ppm** (S2 recomputation, `PORTFOLIO_ROUND6.md` §3.1; `K6-B10-011`'s 445–1468 ppm includes the dominated `kick`) ⇒ the gap is inside the noise by at least 1.9×. **Supports** the hypothesis (i.e. no selector gain is claimable). |
| H6-B9-002 | `tsp/routes/r6_b9/probe_d_w_times.py` | P(return) 0/20 at n = 1000 (u1k, c1k) vs 4/4 cells at n = 8 -> **supports** its statement in that range and **refutes** E5-A7-002 ordering as a control at solver scale; the n >= 2000 branch was not run. |
| H6-B11-002 | `tsp/routes/r6_b11/probe_alignment_merge.py` | align never beat best-of-8 random blocks on eil101 (6/6; worst +8 units) ⇒ **refutes** the string version at n = 101. |
| H6-B11-003 | `tsp/routes/r6_b11/probe_persistence_drivable.py` | local-loss estimator picked teeth 2, best of 19 ⇒ **supports** the negative half (estimator blind), **refutes** the "teeth ordered by partition quality" positive half. |

Everything else is `[HYP]`. This is stated as the round's principal limit: **of 37
hypotheses, 4 were measured, 3 of those measurements are negatives, and none of the 24
standing hypotheses has a positive measurement behind it.**

## 4. Coverage of the hypothesis set over the 16 modules

| module | standing hypotheses | module | standing hypotheses |
|---|---|---|---|
| `BUDGET` | 9 (ranks 1, 4, 5, 9, 12, 15, 18, 24, …) | `RESTORE` | 2 (7, 10) |
| `MEMORY` | 6 (2, 3, 4, 7, 8, …) | `SUBSOLVE` | 2 (9, 24) |
| `DECOMP` | 6 (14, 16, 17, 20, 21, 22) | `GLOBAL` | 2 (11, 12) |
| `PERTURB` | 5 (2, 3, 15, 17, 13) | `INIT` | **0** |
| `CLASSIFY` | 4 (6, 18, 20, 23) | `MERGE` | 1 (10) |
| `SELECT` | 4 (5, 6, 18, 23, 24) | `LOCAL` | 1 (8) |
| `COARSE` | 2 (14, 16) | `COMPRESS` | **0** |
| `RESTART` | 1 (11) | | |

`INIT` and `COMPRESS` have **no standing hypothesis** at all. Both were screened out on
grounds the block recorded (`K6-B5-008`, `D5-A8-001` for COMPRESS; WSPC/Hilbert/CE all
screened or unbracketed for INIT), so the zero is a decision, not an omission. But it is
the second half of the `MATRIX_ROUND6.md` §4 finding: the block has no hypothesis about how
a tour is *built* or *compressed*, only about how it is *searched* and *budgeted*.

## 5. What block 2 should not re-open (the hypothesis-level closure list)

1. Reduced-cost fixing at any maturity — `E6-B3-PROBE` (this block).
2. Dynamic connectivity under 2-opt — B2 probe P1 (this block).
3. String-alignment crossover at small n — `probe_alignment_merge.py` (this block).
4. Exit-operator ordering from E5-A7-002 — B9 probe (this block).
5. Any restart/budget rule keyed on the clock — r1 (Round 1).
6. Any static candidate ranking — `E4-RK-001`, `E4-AUX-001` (Round 4).
7. Any spectral/energy ranking of repair cost — `X5-A5-003` (Round 5).
8. Any coarse-reordering move with fixed block order — `E5-A5-001` (Round 5).
9. Any learned instance embedding — `K6-B10-009` (this block, below the floor).
10. Any predictor that has not passed `H6-B9-003`.

The five funded directions in `TOP50_ROUND6.md` §B.1 are exactly the ones that survive
this list *and* have a < 1 CPU-hour decisive experiment.
