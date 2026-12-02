# M-F route report — Information theory & statistical physics of TSP search

> **Historical Round 2 report.** Use the [Round 3 handoff](<HANDOFF.md>) before citing this page. [E-MF-007](<../../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>) supersedes the parser diagnosis, [E-MF-008](<../../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>) reverses the NLL interpretation and withdraws the mechanism claims, and [E-MF-004](<../../empirical-findings/E-MF-004-marginal-vs-joint-entropy.md>) recomputes the entropy convention. The headline “age … is NOT supported” is not a nested state-information result.

STATUS: **round 2 (EXT1-06) answered in this block by `route-mf` (permanent M-F owner,
session 2026-12-01).** Six records written; two block-1 records corrected; one
instrument defect found that voids numbers in three other routes.
Owner: route-mf. Notebook: `research/notes/mf-inf.md`. Code/data: `tsp/routes/mf_info/`.

## 0. Headline

1. **Instrument defect (E-MF-002):** LKH's trial traces were parsed wrongly in blocks
   1–2 (only ordinal-carrying lines survived), so **E-MF-001 items 1–2 and C-MF-001 (a),(b)
   are void**. A certified decoder (`src/decode_lkh_trace.py`, accepted against
   `Trials.min`) replaces them. The same defect reaches R1 (publishes trial counts),
   the harness anytime parser and R6's event lists — see `research/routes/MF/PARSER-AUDIT.md`.
2. **EXT1-06(i)+(ii) (E-MF-003, C-MF-003):** causal wait-time hazard on fixed-T cells,
   three families (uniform 1k, clustered 1k, TSPLIB pr2392), with the mandatory plain
   time-decay controls. **"Age is a state variable" is NOT supported**: the age model
   loses 0.0038–0.0158 nats/trial against a plain power law (`w − plaw-P` CIs exclude 0
   in all three cells, 0/8 held-out runs favour age). The hazard is a smooth function of
   the **trial index** (p ∝ t^−1.46 on pr2392) and the exponential control is worse than
   constant (+0.0098).
3. **EXT1-06(iii) (E-MF-004):** on M-C's exact ensembles N_eff ≤ m always (proved by
   subadditivity) and measures **0.25–0.74 × m**; H_marg ≤ 0.57 n log m; the gap is
   linear in the number of *uncertain* edges (0.34–0.58 nats/edge). D-MF-002 and
   C-MF-002(c) corrected.
4. **EXT1-06(iv) (E-MF-005, E-MF-006):** record/extreme-value scaling **survives**
   (gain scale ∝ 1/t: slope −0.91 [−1.24, −0.61]); defect saturation is **refuted as a
   smooth mechanism** — every run's last improvement is in the first 3–17 % of the budget
   (16/16 pr2392, 16/16 c1k runs have nothing after T/2); perturbation-information
   constancy is refuted (α ≈ 1.5). The elite set is an *information* cluster that is
   **collapsed to one tour** at these budgets (d_inf = 0 for all 9 u1k and 24 c1k tours).

## 1. Records

| ID | type | statement (one line) | status |
|---|---|---|---|
| E-MF-002 | finding (instrument) | what LKH `TRACE_LEVEL` emits; decoder accepted against `Trials.min`; block-1 traces invalid | numerically-supported |
| E-MF-003 | finding | causal hazard with time-decay controls on 3 families, T = 1000–2392 | numerically-supported |
| C-MF-003 | conjecture | "age is a state variable" | **refuted** |
| D-MF-004 | definition | state variable / extensible limit model / defect distance | defined |
| E-MF-004 | finding | marginal vs joint entropy on exact ensembles (N_eff ≤ m, ratio 0.25–0.74) | numerically-supported + proved bound |
| E-MF-005 | finding | three pre-registered mechanisms; record scaling survives, defect saturation & perturbation info refuted | numerically-supported |
| E-MF-006 | finding | information distance vs cost distance; elites are information-singular | numerically-supported |

Corrections written into existing records: **D-MF-002** (N_eff is a bounded proxy),
**C-MF-002** (part (c) unsupported as a diversity statement; (a),(b) unaffected),
**E-MF-002** (trace-level dependence of the ordinal), **D-MF-001** (via D-MF-004(a): the
1-based gap is not the hazard clock).

## 2. What is NOT established (honest limits)

* Scope is **three cells, one LKH configuration, T = 1000–2392 trials**, seeds 1–16.
  Nothing is claimed for kicks/backbone/POPMUSIC/IPT-enabled LKH, n > 3000, T ≫ 2400,
  or non-Euclidean metrics.
* The hazard **selftest cannot calibrate** the ratio Δ(w)/Δ(plaw-W) on real traces (its
  aging generator is itself a power law in age) — the age refutation rests on the real
  cells, not on the simulation.
* The n ≥ 16 exact ensembles timed out (tie-rich generator); E-MF-004 stops at m = 9.
* Wall-clock is never used as a clock (LKH's printed per-trial time is an entry stamp
  with a preprocessing offset).

## 3. Next (see HANDOFF)

Mechanism follow-ups that need a new instrument (per-trial tour dump / patched LKH
printing the tour hash), the between-instance α law (n from 1k to 10k), and the
"cost-state" state variable (relative gap to best known) as the successor of age.
