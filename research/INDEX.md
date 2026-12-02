# Research Index — Phase-1 snapshot

> Historical snapshot. Start with the [Round 3 index](INDEX-ROUND3.md) for current
> results, corrections and formal review status. The counts and statements below
> describe only the Phase-1 archive.

**Snapshot time:** 2026-12-01 17:45 Asia/Shanghai (session closed at 17:30;
handoffs written through 17:45).
**Scope:** the complete TSP mathematics knowledge base, route state, proofs,
conjectures, counterexamples, negative results, registry, fusion plan,
evaluation protocol, and instrument code that existed at the close of the
session. This index was created at archival time; it **does not change any
record's mathematical or review status**.

**Read this first:** every knowledge record currently has `Review: unreviewed`.
No `Review: reviewed-by-AUD-V-*` link exists for any mathematical record. The
independent verifier (route V) reports a PASS on `X-MC-001` and on the n=8–12
non-Delaunay rate statistics, and a FAIL on the R6 §1.4 budget model; those
verdicts live in `routes/V/REPORT.md`, not in formal audit records. Treat all
claims as unreviewed research material.

---

## 1. Verified knowledge-base counts (2026-12-01)

| type | directory | files | IDs |
|---|---|---:|---|
| Definition | `definitions/` | 6 | D-MA-001, D-MA-002, D-MC-001, D-ME-001, D-MF-001, D-MF-002 |
| Lemma | `lemmas/` | 3 | L-MA-001, L-MA-002, L-ME-001 |
| Theorem | `theorems/` | 2 | T-ME-001, T-ME-002 |
| Empirical finding | `empirical-findings/` | 4 | E-MC-001, E-MC-002, E-ME-001, E-MF-001 |
| Counterexample | `counterexamples/` | 2 | X-MC-001, X-ME-001 |
| Conjecture | `conjectures/` | 5 | C-MA-001, C-MA-002, C-MC-001, C-MF-001, C-MF-002 |
| Open problem | `open-problems/` | 1 | O-MA-001 |
| Derivation (content) | `derivations/` | 1 | DR-MA-001 |
| **Records subtotal** | | **24** | |
| Fusion plan (not a record) | `derivations/` | 1 | DR-FUSION-000 |
| **Knowledge files total** | | **25** | |

Other archived research material:

| material | count | location |
|---|---:|---|
| Route `HANDOFF.md` files | 10 | `routes/{DATA,MA,MB,MC,MD,ME,MF,MG,TOOL,V}/HANDOFF.md` |
| Route `REPORT.md` files | 8 | `routes/{DATA,MA,MC,MD,ME,MF,TOOL,V}/REPORT.md` (M-B, M-G, FUSION have no report) |
| Lab notebooks | 12 | `notes/*.md` (including `lead-log.md` and `tsplib-case-library.md`) |
| Infrastructure audit | 1 | `audits/audit-20261201-1715.md` (called `AUD-V-000` in the V handoff) |
| Verifier toolkits/artifacts | 2 dirs | `audits/tools-v1/`, `audits/artifacts-v1/` |
| Templates | 2 | `templates/KNOWLEDGE_RECORD.md`, `templates/HANDOFF.md` |
| Registry files | 3 | `registry.md`, `registry/methods.md`, `registry/graph.md` |
| `research/` tree total | 80 files | including this index |

**Cross-check** (the counts above are generated from the files, not from the
earlier prose summary):

```bash
for d in definitions lemmas theorems empirical-findings counterexamples \
         conjectures open-problems derivations algorithms; do
  printf '%-20s %s\n' "$d" "$(find research/$d -maxdepth 1 -name '*.md' | wc -l)"
done
find research/routes -name 'HANDOFF.md' | wc -l    # 10
find research/routes -name 'REPORT.md'  | wc -l    # 8
find research/notes -name '*.md' | wc -l           # 12
```

Correction made at archival: `reports/session-2026-12-01-summary.md` had an
older breakdown (`19 knowledge files + 2 plans`, `7 definitions`, `1
derivation`, `M-A's 9 records`). The file counts are **6 definitions, 2
derivations, 8 M-A records, 24 records + 1 fusion plan**. Only the counts were
corrected; no mathematical statement or review status was changed.
A metadata typo was also corrected in four prose locations: `X-MC-001` is an
**8-point** instance (eight coordinates; 7! cyclic orderings), not “7-point”.
The record's coordinate list, statement, proof, and review status are unchanged.

---

## 2. Research routes (state at close)

| route | mathematical question | state at close | principal outputs | report / handoff |
|---|---|---|---|---|
| **M-A** graph theory / combinatorics | structure of optimal and local-optimal tours; alternating-cycle decomposition; cycle-exchange (CE) locality; small-n exactness thresholds | first block, hand-proved; no computation run | 8 records: D-MA-001/002, L-MA-001/002, DR-MA-001, C-MA-001/002, O-MA-001; n≤5/n≤7 exactness; n=8 obstruction | `routes/MA/REPORT.md`, `routes/MA/HANDOFF.md` |
| **M-B** computational geometry | uncrossing/angle/lune conditions; Delaunay, Gabriel, RNG, β-skeleton containment; convex position and cluster cuts | **not launched** (agent-slot rotation); handoff skeleton only | none (planned route) | `routes/MB/HANDOFF.md` |
| **M-C** probability / statistics | optimal-tour ensemble, edge-occurrence laws, near-optimal ensemble disagreement, record process | first block, partial; records published; some raw data under `/tmp/r3` (not in repo) | 5 records: D-MC-001, E-MC-001/002, X-MC-001, C-MC-001 | `routes/MC/REPORT.md`, `routes/MC/HANDOFF.md` |
| **M-D** dynamics / topology | 2-opt descent maps, basins/attractors, exhaustive small-n solution-space graphs, double-bridge transition graphs, spectral gaps | code-ready, unmeasured; **no KB records published**; engine self-tested at n=6,7 | `../tsp/routes/md_dyn/descent.py`; draft definitions in report/handoff; no family sweep | `routes/MD/REPORT.md`, `routes/MD/HANDOFF.md` |
| **M-E** mathematical programming / duality | 1-tree/Held–Karp duals, α-nearness, forced-edge bounds, certified edge exclusion | first block published; strongest formal block; all records unreviewed | 6 records: D-ME-001, L-ME-001, T-ME-001/002, X-ME-001, E-ME-001; O(1) forcing-gain test; 40–73% exclusions at 1% UB gap on n=9–12 | `routes/ME/REPORT.md`, `routes/ME/HANDOFF.md` |
| **M-F** information theory / statistical physics | improvement hazard/survival, ensemble entropy, replica overlap, predictability of search | first block; numerical; one estimator self-refuted; u5k cells missing | 5 records: D-MF-001/002, C-MF-001/002, E-MF-001 | `routes/MF/REPORT.md`, `routes/MF/HANDOFF.md` |
| **M-G** open-ended mathematics | spectral/Fiedler methods, matrix analysis, optimal transport, BHH asymptotics, other representations | **not launched** (agent-slot rotation); handoff skeleton only | none (planned route) | `routes/MG/HANDOFF.md` |
| **TOOL** mathematical toolkit | exact solvers, enumeration, local-optimum/basin tools (`tsp/mathtools/`) | `tsp/mathtools/` **not built**; R2 exact segment-DP instrument works and is measured | `../tsp/solvers/blocklns/`; 4-step build plan in handoff | `routes/TOOL/REPORT.md`, `routes/TOOL/HANDOFF.md` |
| **V** independent review | proof checking, counterexample reproduction, statistics/leakage audit, novelty check, math↔algorithm link audit | infrastructure audit done; X-MC-001 and rate statistics PASS; R6 §1.4 FAIL; no formal math AUD record yet | `audits/audit-20261201-1715.md`; `audits/tools-v1/`; `audits/artifacts-v1/` | `routes/V/REPORT.md`, `routes/V/HANDOFF.md` |
| **DATA** data curation | TSPLIB case library, published optima, verified reference tours | partial checkpoint: 111/111 instances, 111/111 optima, 19/111 tours verified (18 optimal) | `../data/raw/tsplib/`; index/generator code in `../tsp/analysis/tsplib/` | `routes/DATA/REPORT.md`, `routes/DATA/HANDOFF.md` |
| **FUSION** cross-route synthesis | combine ≥3 routes into joint objects/theorems/scores/algorithms | planning only; no fusion executed | DR-FUSION-000 plan and question bank (F1–F5) | `derivations/DR-FUSION-000-plan.md` |
| **AUX R0/R1/R2/R4/R6** | baselines, anytime scheduling, exact block LNS, large-n decomposition, candidate-file injection | demoted by the programme pivot; closed with negative results kept | notebooks `notes/r1-*`, `notes/r2-*`, `notes/r4-*`, `notes/r6-*`, `notes/eax-baseline.md`; instruments in `../tsp/` | see §4 |

---

## 3. Mathematical findings

Status below is the record's **own** `Status`/`Strength` field, followed by its
review state. “Unreviewed” means the record's `Review` field is `unreviewed`;
it is not a judgment on correctness.

### 3.1 Definitions

| ID | name | core proposition | status / review | original file |
|---|---|---|---|---|
| **D-MA-001** | Alternating-cycle decomposition | For tours T,T′, D=T△T′ is a unique disjoint union of vertex-disjoint even alternating cycles C_i with \|C_i∩T\|= \|C_i∩T′\| = \|C_i\|/2; define gain g(C_i) and exchange size. | Definition; record status `proved` (well-defined); **unreviewed** | `research/definitions/D-MA-001-alternating-cycle-decomposition.md` |
| **D-MA-002** | Cycle-exchange neighbourhood | N_cyc(T) = tours whose symmetric difference with T is one alternating cycle; CE-local tour; connected- vs disconnected-type cycle; N_2(T)⊆N_3(T)⊆N_cyc(T). | Definition; record status `proved` (well-defined); **unreviewed** | `research/definitions/D-MA-002-cycle-exchange-neighborhood.md` |
| **D-MC-001** | Optimal-tour ensemble | Uniform ensemble on OPT(I); edge probability p_e=f_e/m; overlap identity E\|T1∩T2\| = Σp_e²; edge entropy; near-optimal plug-in estimator. | Definition; record status `numerically-supported` (estimator bias open); **unreviewed** | `research/definitions/D-MC-001-optimal-tour-ensemble.md` |
| **D-ME-001** | 1-tree dual, forced-edge bound, α-nearness | Defines v-rooted 1-trees, transformed costs r^π, L_v(π), forced bound L_{v,e}(π), forcing gain Δ, exclusion certificate L_{v,e}>UB, LKH α, and MST forcing sensitivity γ. | Definition; record status `proved` (well-defined); **unreviewed** | `research/definitions/D-ME-001.md` |
| **D-MF-001** | Improvement process and hazard | Trial-indexed improvement indicators, best-so-far process, causal gap, trial-index/gap hazards, at-risk censoring, run-resampling bootstrap. | Definition; record status `n/a`; **unreviewed** | `research/definitions/D-MF-001-improvement-hazard.md` |
| **D-MF-002** | Ensemble entropy and overlap | Edge-occupation entropy H(A), effective number N_eff=exp(H/n), replica overlap q(T_a,T_b), random-tour null q_null≈2/n. | Definition; record status `n/a`; **unreviewed** | `research/definitions/D-MF-002-ensemble-entropy-overlap.md` |

### 3.2 Lemmas and theorems

| ID | name | core proposition | status / review | original file |
|---|---|---|---|---|
| **L-MA-001** | Alternating-cycle gain identity | Σ_i g(C_i)=c(T′)−c(T); each cycle has \|C_i∩T\| = \|C_i∩T′\| = \|C_i\|/2; \|T\T′\| = Σ_i \|C_i\|/2. | `proved`; **unreviewed** | `research/lemmas/L-MA-001-alternating-cycle-gain-identity.md` |
| **L-MA-002** | Small-n exactness thresholds | For any symmetric cost matrix: 2-opt-local ⇒ optimal for n≤5; 3-opt-local and CE-local ⇒ optimal for n≤7 (two alternating cycles need ≥8 vertices). | `proved`; **unreviewed** | `research/lemmas/L-MA-002-small-n-exactness-thresholds.md` |
| **L-ME-001** | MST forcing sensitivity equals α-nearness | For an MST G under r, γ(e)=r_e−max_{f∈P_G}r_f=α_π(e)≥0 for e∉G, and 0 for e∈G; hence LKH's α is exactly the MST forcing sensitivity. | `proved`; **unreviewed**; provenance [REDISCOVERED] + [ORIGINAL identification] | `research/lemmas/L-ME-001.md` |
| **T-ME-001** | Certified edge exclusion | If L_{v,e}(π)>UB for any valid tour bound UB, then e lies in no optimal tour; the test never excludes an edge of an optimal tour. | `proved`; **unreviewed** | `research/theorems/T-ME-001.md` |
| **T-ME-002** | O(1) forcing-gain formulas | Tree edge: gain 0; non-tree edge: max(0, r_e−max path r); root-incident edge: explicit two-minima case split. One MST plus O(1) per edge. | `proved`; **unreviewed** | `research/theorems/T-ME-002.md` |

### 3.3 Empirical findings

| ID | name | core proposition | status / review | original file |
|---|---|---|---|---|
| **E-MC-001** | Edge-rank law of near-optimal tours | 10 dev instances, n=101–5000: minrank≤0 covers 0.564–0.591; minrank≤1 0.819–0.877; minrank≤2 0.913–1.000; maxrank≤10 0.956–1.000; rare bridge edges reach maxrank 268, so 5-NN misses 4–14% of edges on clustered/real instances. | `numerically-supported`; **unreviewed** | `research/empirical-findings/E-MC-001-edge-rank-law.md` |
| **E-MC-002** | Near-optimal ensemble disagreement | u1k/c1k: 10/10 identical tours; u5k: mean symmetric difference 5.5% (273/5000), cost spread 0.04%; eil101: all runs optimal but different optimal tours; partial (6/10 fully analysed). | `numerically-supported` (partial); **unreviewed** | `research/empirical-findings/E-MC-002-near-optimal-ensemble-disagreement.md` |
| **E-ME-001** | Certified 1-tree exclusion power and dual-score ranking | 32 exact n=9–12 instances: 0 false exclusions; with UB=1.01·OPT, 40–73% of edges certifiably excluded; AUC Δ=0.980 > α=0.964 > length=0.871 > reduced cost=0.823; LB=OPT on 18/32. | `numerically-supported`; **unreviewed** | `research/empirical-findings/E-ME-001.md` |
| **E-MF-001** | Improvement hazard and replica overlap | u1k hazard 0.90→0.0005 over log bins; held-out log-loss 0.0167 vs 0.0342 constant hazard (−51%); pcb3038 q̄=0.9698 vs null 6.6e-4 (≈1470×), N_eff=1.034; first-pass gap-hazard estimator self-refuted. | `numerically-supported`; **unreviewed** | `research/empirical-findings/E-MF-001-improvement-hazard-and-overlap.md` |

### 3.4 Counterexamples

| ID | name | core proposition | status / review | original file |
|---|---|---|---|---|
| **X-MC-001** | Non-Delaunay optimal-tour edge | Explicit integer 8-point instance; unique optimal tour (cost 2448) is 0-7-2-1-4-3-5-6; edge (3,5) lies outside weak Delaunay, Gabriel, RNG and β=1.5; empirical non-Delaunay rate grows 1.7% (n=8) → 11.3% (n=12). Existence is classical; rates are the original empirical part. | `proved` (explicit instance, exhaustive verification); **V PASS reported 2026-12-01**; record `Review: unreviewed` (no AUD-V link) | `research/counterexamples/X-MC-001-non-delaunay-optimal-tour-edge.md` |
| **X-ME-001** | Naive dual exclusion criteria fail | (N1) α_π(e)>0 does **not** imply e is absent from every optimal tour (50 optimal edges with α>0 across 32 instances); (N2) r^π_e>UB−L_v(π) is unsound (flags 334 optimal-edge occurrences). The forcing gain Δ, not α or reduced cost alone, is the certificate quantity. | Refuted the two naive criteria; constructive proof; **unreviewed** | `research/counterexamples/X-ME-001.md` |

### 3.5 Conjectures, open problem, derivations

| ID | name | core proposition | status / review | original file |
|---|---|---|---|---|
| **C-MA-001** | CE-local non-optimal tour at n=8 | There exists a symmetric 8-vertex cost matrix and a CE-local tour T that is not optimal; by DR-MA-001 the only possible obstruction is T△T*=two disconnected-type 4-cycles. Falsifiable by exhaustive 20160-tour search over random matrices. | `conjecture`; unattacked; **unreviewed** | `research/conjectures/C-MA-001-ce-local-nonoptimal-n8.md` |
| **C-MA-002** | CE-local non-optimal tours for all n≥8 | Extension/padding construction from an n=8 witness gives CE-local non-optimal tours for every n≥8. | `conjecture`; **unreviewed** | `research/conjectures/C-MA-002-ce-local-nonoptimal-all-n.md` |
| **C-MC-001** | LKH record-law violation | The LKH multistart record process is far from i.i.d.: record rate decays faster than harmonic 1/k and E[R(m)]=O(1) (front-loaded), unlike H_m for i.i.d. trials. | `conjecture` (single-trace preliminary hint); **unreviewed** | `research/conjectures/C-MC-001-record-law-violation.md` |
| **C-MF-001** | Non-stationary improvement hazard | Hazard decreases by at least one order of magnitude over the first ~500 trials; a trial-index hazard predicts held-out seeds better than a constant-hazard model by ≥25% log-loss; conditional gap adds little. | `numerically-supported` (split-verified, not proved); **unreviewed** | `research/conjectures/C-MF-001-improvement-hazard-nonstationary.md` |
| **C-MF-002** | Replica-overlap concentration | Final LKH ensembles satisfy q̄≥100·q_null, unimodal P(q) with CV<0.5, and N_eff≪K. | `numerically-supported` (one non-degenerate instance; degenerate on two others); **unreviewed** | `research/conjectures/C-MF-002-replica-overlap-concentration.md` |
| **O-MA-001** | Minimal counterexample thresholds | Determine the smallest n at which a non-optimal 2-opt/3-opt/CE-local tour exists; equivalently, is every CE-local tour globally optimal for all n? | `open`; review n/a | `research/open-problems/O-MA-001-minimal-counterexample-thresholds.md` |
| **DR-MA-001** | Obstruction analysis for CE-local optima | A CE-local non-optimal tour requires ≥2 alternating cycles; every negative-gain cycle is disconnected-type; at n=8 T△T* must be exactly two 4-cycles. Realizability/joint feasibility is the explicit gap. | `proof-attempt` / strength `proof-sketch` (P1–P3 proved, gap stated); **unreviewed** | `research/derivations/DR-MA-001-obstruction-negative-cycles.md` |
| **DR-FUSION-000** | Fusion plan and question bank | Pre-registers candidate fusion objects F1–F5 (certified edge filter; membership score; landscape control; invariant recombination; embedding orderings) and eight cross-route questions. Not a claim. | `planning`; review n/a | `research/derivations/DR-FUSION-000-plan.md` |

---

## 4. Auxiliary findings and kept negative results

These are **not** knowledge-base records and must not be promoted to `proved`
or `numerically-supported` mathematical claims.

| item | what is kept | status | original file |
|---|---|---|---|
| **F1** — preprocessing wall-clock / DNF boundary | LKH-3 preprocessing is paid before trial 1; `TIME_LIMIT` includes it; if B < preprocessing time no tour is written; DELAUNAY candidates remove the O(n²) candidate floor with equal dual bound; cutting preprocessing did **not** improve anytime cost at u5k B=60 s (10 configs within 0.15%). | AUXILIARY; empirical, load-sensitive | `research/findings/F1-preprocessing-wall-clock.md` |
| **F4** — large-n decomposition | On u20k (one seed), the improved tour has a larger cross-cell cost share than the construction (12.9%→24.5%) while total cost falls 12.7%; the “boundary-repair excess” hypothesis is rejected as stated. | AUXILIARY / preliminary; one instance | `research/findings/F4-large-n-decomposition.md` |
| **R1** — anytime scheduling | DNF boundary and preprocessing facts; fitted `n^2.16` law is load-confounded; extra trials do not buy cost at B=60 s/n=5k. | AUXILIARY; closed | `research/notes/r1-anytime-scheduling.md` |
| **R2** — exact block LNS | 7,403 uniform-cut windows exactly segment-optimal at m=10…18 on five converged LKH tours (+2,168 weak-cut windows, 9,571 evaluations in the same cell set); 0 ppm improvement; double-bridge control repairs only 1.7–3.4% of kick damage. Segment-optimality ≠ global optimality. | AUXILIARY tool; measured | `research/notes/r2-block-lns.md`, `../tsp/solvers/blocklns/` |
| **R4** — hierarchical decomposition | Negative result above; the construction itself (44 ms verified u20k tour) works as a budget-cheap initial tour. | AUXILIARY; closed | `research/notes/r4-large-n.md` |
| **R6** — candidate-file injection | Injection semantics verified by round-trip control; §1.4 “TIME_LIMIT excludes preprocessing” is **FAIL/wrong**; the equal-CPU driver was removed/disabled after the verifier audit. | AUXILIARY instrument; §1.4 refuted | `research/notes/r6-dual-candidates.md`, `../tsp/routes/r6_dual/exp_budget.py` |
| **EAX baseline** | Vendored GA-EAX, reproducible build, independently validated (eil101 629, pr1002 259045, pr2392 378032); O(n²) memory, CPU-clock cutoff, practical n≲10k; no fair equal-quality win measured. | AUXILIARY baseline | `research/notes/eax-baseline.md`, `../tsp/baselines/eax/` |
| **DATA** | 111/111 TSPLIB instances and published optima; 19 verified tours (18 optimal by length equality, including the official pla85900 tour); 92 tours missing. | Partial checkpoint | `routes/DATA/REPORT.md`, `../data/raw/tsplib/` |

### Kept refutations / failed attempts (do not repeat as open)

* **R6 §1.4** — “LKH `TIME_LIMIT` excludes preprocessing” is false; preprocessing
  is charged and cannot be interrupted. A run whose preprocessing exceeds the
  limit stops with no tour. See `routes/V/REPORT.md` and `notes/r6-dual-candidates.md`.
* **R1** — “cut preprocessing to buy anytime quality” is not supported at
  non-DNF budgets (u5k B=60: 0.15% spread across ten configs).
* **R2** — exact segment re-optimisation finds 0 ppm on 9,571 evaluated (7,403 uniform + 2,168 weak) converged
  windows; the operator only repairs 1.7–3.4% of double-bridge damage.
* **R4** — boundary-repair excess is refuted on the one measured u20k instance;
  the excess is intra-cell.
* **M-F** — the first-pass gap-hazard estimator was a-causal (all events forced
  into gap 0); its apparent −4.4 log-loss is an artifact and no memorylessness
  claim is kept.
* **M-A** — C-MA-001/C-MA-002 are untested conjectures; no computation was run
  before the session closed.
* **X-ME-001** — α>0 is not an exclusion certificate; the reduced-cost margin
  rule is unsound. The forcing gain Δ is the quantity with certificate semantics.

---

## 5. Review-status ledger (as recorded, not inferred)

| recorded status | records | review |
|---|---|---|
| `Status: proved` | D-MA-001, D-MA-002, D-ME-001, L-MA-001, L-MA-002, L-ME-001, T-ME-001, T-ME-002, X-MC-001 | all `Review: unreviewed`; X-MC-001 has a reported V PASS but no AUD-V record |
| `Status: refuted` (of naive criteria) | X-ME-001 | `unreviewed` |
| `Status: numerically-supported` | D-MC-001, E-MC-001, E-MC-002, E-ME-001, E-MF-001, C-MF-001, C-MF-002 | all `unreviewed` |
| `Status: conjecture` | C-MA-001, C-MA-002, C-MC-001 | all `unreviewed` |
| `Status: open` | O-MA-001 | review n/a (no claim) |
| `Status: proof-attempt` | DR-MA-001 | `unreviewed` |
| `Status: n/a` (definitions) | D-MF-001, D-MF-002 | `unreviewed` |
| `Status: planning` (not a claim) | DR-FUSION-000 | review n/a |

**No record is promoted to “reviewed”.** The V report's PASS on X-MC-001 and
the n=8–12 rate statistics is an independent reproduction, but the record still
carries `Review: unreviewed`; the V handoff explicitly says no formal math audit
record was written. A successor must create `AUD-V-*` records (next suggested ID
`AUD-V-001`) and link them before any promotion.

---

## 6. Where things are

```
research/
├── INDEX.md                     ← this file
├── MATHEMATICS_PROGRAM.md       charter + evidence standards
├── algorithm_eval_protocol.md   frozen evaluation rules for future ALG-* work
├── registry.md                  route registry (statuses corrected for M-B/M-G)
├── registry/
│   ├── methods.md               mathematical method-family registry
│   └── graph.md                 dependency-graph placeholder (not populated)
├── definitions/                6 records
├── lemmas/                     3 records
├── theorems/                   2 records
├── empirical-findings/         4 records
├── counterexamples/            2 records
├── conjectures/                5 records
├── open-problems/              1 record
├── derivations/                DR-MA-001 + DR-FUSION-000 plan
├── findings/                   F1, F4 (auxiliary, not KB records)
├── notes/                      12 lab notebooks (append-only)
├── audits/
│   ├── audit-20261201-1715.md  infrastructure/protocol audit
│   ├── artifacts-v1/           harness snapshot + remeasurement/verification data
│   └── tools-v1/               independent verifier toolkit (brute force, HK, Delaunay)
├── routes/                     per-route REPORT/HANDOFF (18 files)
└── templates/                  KNOWLEDGE_RECORD.md, HANDOFF.md
```

Instrument code preserved under `tsp/`: `harness.py` (TSPLIB/benchmark IO,
verification, streaming anytime logs), `analysis/struct/` and
`analysis/tsplib/`, `baselines/eax/`, `routes/md_dyn/descent.py`,
`routes/mf_info/`, `routes/r1_sched/`, `routes/r6_dual/`,
`solvers/blocklns/`, `solvers/large_n/`. See `../tsp/PROGRAM.md`.

---

## 7. Snapshot scope and excluded artefacts

Archived: all research records and route state, the registry, fusion plan,
evaluation protocol, notes, audits, verifier tools, TSPLIB metadata and
reference tours, and the Python/C++ instrument sources.

Excluded as heavy or regenerable (see `.gitignore` at the repo root):

* `.venv/`, `.pytest_cache/`, `__pycache__/`, `*.pyc`;
* `tsp/runs/**` (raw run cells, ~21 MB) and `data/runs/**` (~41 MB);
* `vendor/builds/**` and compiled `tsp/**/bin`, `tsp/**/build`;
* `tsp/instances/generated/**` (regenerated from fixed seeds in
  `tsp/harness.py::SUITE_SPEC` via `build-suite`);
* raw LKH trace logs under `tsp/routes/mf_info/data/logs/**`;
* local `/tmp/r3`, `/tmp/v`, `/tmp/r6` artefacts referenced by some notebooks.

No credentials, tokens, or private keys are included. Vendored LKH-3/GA-EAX
sources retain their upstream licences.

---

## 8. Known archive limitations

* **One preserved auxiliary script does not parse.** `../tsp/analysis/struct/edge_laws.py`
  has a pre-existing syntax error at line 108
  (`u, v = int(x) for x in rng.choice(n, 2, replace=False)`). It is archived
  exactly as found; this snapshot did not repair or re-run it. No knowledge
  record's published number is asserted to depend on this file.
* `registry/graph.md` is still the unpopulated dependency-graph placeholder
  described in `registry.md`; the record `Dependencies` fields are authoritative.
* Several notebooks and reports reference local `/tmp/r3`, `/tmp/v`, `/tmp/r6`
  artefacts. Those are not part of the repository; the route reports carry the
  reproducible commands and aggregate numbers.
* `tsp/mathtools/` was never built; only the R2 segment-DP instrument exists.
* Every record remains `Review: unreviewed`; see §5.

---

## 9. Minimal verification commands

```bash
# count the knowledge files (expect 24 records + 1 fusion plan = 25)
find research/{definitions,lemmas,theorems,empirical-findings,counterexamples,conjectures,open-problems,derivations} \
  -maxdepth 1 -name '*.md' | wc -l

# check that every record is still unreviewed
# (DR-FUSION-000 is a plan and has no Review field)
grep -L 'Review:\*\* unreviewed' research/{definitions,lemmas,theorems,empirical-findings,counterexamples,conjectures,open-problems,derivations}/*.md \
  | grep -v DR-FUSION-000

# check route state files
find research/routes -name 'HANDOFF.md' | wc -l   # 10
find research/routes -name 'REPORT.md'  | wc -l   # 8

# TSPLIB metadata counts
python - <<'PY'
import json
idx = json.load(open('data/raw/tsplib/INDEX.json'))
print(len(idx['instances']), 'instances')
print(sum(1 for x in idx['instances'] if x.get('verified')), 'verified tours')
PY
```
