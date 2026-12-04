# AUD-V-6-001 — Round-6 knowledge block (domains B1–B12, K6, H6, S1 taxonomy/table)

- **Type:** independent claim-scoped audit (`AUD-V`)
- **Auditor:** AUD6 (independent of every authoring route; did not write any record audited here)
- **Date:** 2026-12-04
- **Object (frozen):** `research/domains/B1..B12-*.md` (12), `research/knowledge/K6-*.md`
  (182), `research/hypotheses/H6-*.md` (37), `research/features/TAXONOMY_ROUND6.md`,
  `research/features/TABLE_ROUND6.md`. Audited as they stood on 2026-12-04; no record was edited.
- **Standards applied:** `AGENTS.md` §3, `ROUND6_CHARTER.md` §2 (four tags), §7 (anti-duplication),
  §8 (scoring); method per `research/routes/AUD6/BRIEF.md`.
- **Budget used:** ≈ 8 URLs fetched (incl. 2 re-fetches for licence control), ~11 CPU-min,
  no LKH runs. Every number reproduced below was recomputed by AUD6's own code unless the
  row says otherwise.

---

## 0. Verdict summary

| verdict | rows |
|---|---:|
| PASS | 18 |
| PARTIAL | 10 |
| FAIL | 8 |
| NOT REPRODUCED | 2 |
| **total** | **38** |

One-line state: **the block's mechanism statements are in much better shape than its
bookkeeping.** Every quantitative `[MEASURED]` number AUD-6 recomputed from the authors'
own artifacts (B1 recall, S1 taxonomy ranges, B9 probe probabilities, E5-A7-002
granularity) matched or was checkable; the failures are concentrated in (1) the priority
arithmetic, which is broken on 175 of 179 stated records and which three domain routes
report from a *different* number than their own profiles, (2) two arithmetic errors in
B9's `[MEASURED]` paragraph that *understate* its own probe, and (3) a handful of
reference-tour uses on the evaluation side.

---

## 1. Ledger

Columns: **#** | claim (quoted or paraphrased, scoped) | record | verdict | evidence.

### 1.1 Citation integrity (rows 1–12; 12 records across 8 routes)

| # | claim | record | verdict | evidence |
|---:|---|---|---|---|
| 1 | PathFinder present-congestion cost is multiplicative, `cost = base·acc_cost·pres_cost`, and the present term is a function of *over-use*. | K6-B6-001 §2.1 item (ii); B6 §3.1 | **PASS** | Fetched `raw.githubusercontent.com/verilog-to-routing/.../vpr/src/route/route_common.h` (see §2.2): `cost = base_cost * acc_cost * pres_cost`; `pres_cost = 1 + pres_fac*(overuse+1)` when `overuse ≥ 0`. The *formula* B6 prints in §3.1 (`1 + pres_in·overuse`, no `+1`) is not the shipped one — that is row 3. |
| 2 | Present congestion is a price on **over-use** (zero unless `occ > cap`) and history accumulates only on over-used resources. | K6-B6-001 §2.1 (i),(iii); B6 §1 Claim 4 | **PARTIAL** | `get_single_rr_cong_cost` uses `if (overuse >= 0)` — i.e. the present penalty is already on at `occ == cap` (see rows 3, 19). History: `acc_cost += overuse*acc_fac` only when `overuse > 0` ✓, but VPR also *seeds* `acc_cost` at load from a channel-utilisation threshold (`comp_initial_acc_cost`, `initial_acc_cost_chan_congestion_{threshold,weight}`), which B6's "never reset / only on violations" omits. |
| 3 | B6's TSP mapping table: "present penalty — a per-trial present penalty would be a function of the current tour; LKH **partly** has it, α computed once by Ascent". | K6-B6-001 §2.1 item (ii); B6 §3.1 table row ii | **PARTIAL** | The "partly" verdict is right in substance but conflates two objects (see row 19 and §2.2). B6's own §3.1 one-sentence answer ("α is the present price") is the wrong statement, the table row is the right one. |
| 4 | PA: "reported as comparably efficient [to parallel tempering] with different strengths and weaknesses". | K6-B9-001 §1 `[LIT]` | **PASS** | Fetched `arxiv.org/abs/1508.05647` abstract: "the two algorithms are similar in efficiency though with different strengths and weaknesses". B9 records it as a comparison, not as superiority — correct. |
| 5 | hnswlib is Apache-2.0; faiss is MIT. | K6-B10-002 sources; K6-B10-008 §5 | **PASS** | Fetched both `LICENSE` files live: hnswlib = "Apache License Version 2.0"; faiss = "MIT License, Copyright (c) Facebook, Inc." |
| 6 | "faiss README says HNSW 'adds an indexing structure on top of the raw vectors'". | K6-B10-002 source line | **PARTIAL** | The cited URL `.../faiss/main/faiss/README.md` returns **HTTP 404** (verified). The README is at `/faiss/main/README.md`. The record also cites that 404'd path as a place the MIT licence is stated; the licence is in `/LICENSE` (which the record also cites). Claim plausibly true, source as cited dead → PARTIAL, never PASS. |
| 7 | The DOI `10.1145/1376616.1376672` (Moerkotte & Neumann, "Dynamic programming strikes back", SIGMOD 2008) is attributed to a Crossref metadata record and the paper text is **not** claimed as read. | K6-B12-001 source line; K6-B12-007 source line | **PASS** | Fabrication scan found 5 DOI strings in all of K6/H6 (the other three: `10.1016/b978-012722442-8/50048-3`, `10.1109/icde.2013.6544898` in K6-B12-012, `10.1145/3434304` in K6-B8-004 from egg's `CITATION.bib`). All four other DOIs are likewise tagged metadata-only, and K6-B12-012 states its Crossref query for the intended paper **failed** and marks the whole record `[LIT-UNVERIFIED]`. No DOI is presented as read literature. |
| 8 | B1-004's measured recall/recall-cost/admission numbers. | K6-B1-004 §13 | **PASS** | Recomputed from `tsp/routes/r6_b1/data/recall.json` by AUD6: Θ5 recall_cost u1k 0.9951 vs Delaunay 0.9808 (claimed "Θ5 does not beat Delaunay on cost-weighted recall" ✓); gateway graphs `GATE_sB` 0.140–0.148 and `GATE_sA` 0.097–0.335 edge recall (claimed "9–33 %" ✓); `opt_in_G = 0/8` on all three instances and `adm_k_median` 4/4/5 (claimed ✓). Three numbers reproduced independently (row 30). |
| 9 | B1-001: gateway graph contains 0.215 (u1k) / 0.205 (c1k) / 0.097 (g1k) of the optimal tour's **edge mass**. | K6-B1-001 §6 `[MEASURED]`; B1 §3.5 | **PARTIAL** | The record's own artifact `recall.json` reports, for the same instances, `recall_edges` = 0.215 / 0.205 / 0.097 and `recall_cost` = 0.240 / 0.334 / 0.087. The 0.215/0.205 match **edge** recall; the wording "of the optimal tour's edges (…)" [mass] is ambiguous between the two columns and the c1k point (0.205 edge vs 0.334 cost) is the proof that they are different quantities. Number backed; the unit is wrong for the label. |
| 10 | B7's probe (D6-B7-001) — "the kick + 30-move 2-opt descent never beats the reference tour on the recorded instances". | K6-B7-001 §16.5 | **PARTIAL** (claim reproduces; hygiene FAIL, row 34) | `tsp/routes/r6_b7/probe_kick_locality.py:234` does `ref = tourio.read_tour_file(tourio.find_reference_tour(inst))`. The measured statement is true of the instrument; the instrument starts every descent at the published optimum (`find_reference_tour`), so the number it produces (Δ = c_after − ref > 0 in 16/16 runs) measures how far a short descent moves the optimum, not a trajectory — and the record itself says so in item 5's last sentence. See row 34–35. |
| 11 | B6's "measured negative": σa-decreasing damage is never reachable from a mature tour (probe). | K6-B6-006 §13; B6 §3.2 | **NOT REPRODUCED** | Artifact exists (`tsp/routes/r6_b6/data/probe_interface_reach.json`, 31.7 KB) and the printed table is consistent with it, but AUD6 did not rerun the probe (no LKH runs, and the probe needs ~30 s/instance under the host's current load). The *algebraic* half of the argument ("s(T') ≥ s(T) whenever T' is the J-larger tour") is a tautology once a_v ≥ 0 and costs are paired; it does not support the empirical claim about 2-opt reachability. Not a claim that the result is false. |
| 12 | S1's taxonomy separator ranges (occ_slot_ratio, align_axis_purity, dns_nn_cv) per family. | TAXONOMY_ROUND6 §2 C0–C3; TABLE_ROUND6 §1 | **PASS** | Recomputed by AUD6 from TABLE_ROUND6's own synthetic (45 rows) and harness (23 rows) tables: clustered synth occ 0.363–0.521 (claimed 0.36–0.52 ✓); harness clustered 0.355/0.535/0.583/0.688 rising with n (claimed ✓, and C1 even flags the n-dependence explicitly); uniform synth nn_cv 0.516–0.543 and harness 0.521–0.537 (claimed "0.521–0.537" for harness ✓); grid purity 3.690–4.500 synth and 4.39/4.71 harness (claimed ✓). Five ranges recomputed. |

### 1.2 Fabrication scan (rows 13–16)

| # | claim | record | verdict | evidence |
|---:|---|---|---|---|
| 13 | No unbacked DOI, arXiv ID, or licence in K6/H6. | all K6 (182), all H6 (37) | **PASS** | AUD6 regex census: 5 DOI strings (all Crossref/GitHub metadata, rows 7), 90 arXiv URLs (all to `arxiv.org/abs/*`, all listed in the record's own `Sources:` block), licence tokens in 43 files: Apache/MIT/BSD/GPL tokens trace one-to-one to a fetched `LICENSE`/`COPYING` line in the same record (spot-checked B5-001 GPL-3.0 via vcglib `LICENSE.txt`, B10-010 shard via sklearn `COPYING`, B10-002/008 live-fetched). |
| 14 | Specific benchmark numbers are backed. | all K6 | **PASS** (one instance, row 9) | The only non-trivial numbers in K6 are `[MEASURED]` numbers from the routes' own artifacts; the K6 census shows 137 `[MEASURED]` tags, 24 of which AUD6 could not tie to a nearby command/artifact path within 400 characters (concentrated in B2: 11). Those are *presentation* defects (the artifact often lives in the domain report instead), not fabrications; none is a borrowed literature number. B6's §0 explicitly says "no benchmark number (none was quoted)" for EDA, which matches its §8–9 register. |
| 15 | B9's `[MEASURED]` "three bridges gave 0/20 and cost increases in 20/20"; "*increased* cost in 13/20 and 17/20 seeds". | B9 §1 Arg 3; K6-B9-005 §2 | **PARTIAL** | Artifact `probe_d_w.json`: `double_bridge_x3` pworse = 1.00 in 20/20 on both u1k and c1k ✓. Single bridge pworse = **0.65 (13/20) on u1k and 0.85 (17/20) on c1k** — correct. But the same row of the artifact reports pbetter = 0.35 and 0.15, i.e. **the single bridge *lowered* cost on 7/20 and 3/20 seeds**, and the domain report omits that. Omitting the improving tail changes the reading (see row 25). |
| 16 | H6-B9-002's headline: "the return probability of a double bridge is ≈ 0 at n = 1000 and 1 at n = 8". | H6-B9-002 title/statement; B9 §1 Arg 3 | **PARTIAL** | Numerically true of the probe artifact (p0 = 0.000 at n=1000, 1.000 at n=8). The *inference* built on it is not supported (row 25), and the two n's are not the same experiment (row 24). |

### 1.3 Tag discipline (rows 17–21)

| # | claim | record | verdict | evidence |
|---:|---|---|---|---|
| 17 | No transfer is asserted in the indicative without `[HYP]`. | all K6 | **PASS** | AUD6 searched for untagged indicative transfer phrasing ("works well for TSP", "is known to", "proven to", "established that"): zero hits outside `[LIT]`/`[HYP]`/`[LIT-UNVERIFIED]` context. Predictions are consistently written as ranges with falsifiers (e.g. K6-B9-001 §11 "predicted gain 0.5–2 %, falsified if < 0.1 %"). |
| 18 | *H6 and domain reports* carry the four tags per sentence. | 37 H6, 12 domain reports | **PARTIAL** | B1/B2/B4/B5/B6/B7/B8/B9/B10/B12 domain reports label sections (`*[LIT]*`, `*[HYP]*`, `*[MEASURED]*`); **B3 and B11** do not, in any of their reasoned prose. H6 records carry no tags at all — the template does not ask for them, but then the charter §2 sentence "every sentence in a Round-6 record carries exactly one of four tags" is not met by the H6 set, and nothing in the block says which rule governs. The block needs one ruling from the Lead. |
| 19 | "LKH's α **is** the present price." | B6 §3.1 one-sentence answer; B6 §5 bullet 3 ("B6's contribution is to *name* α as a present-price analogue") | **FAIL** | Different objects, verified against the shipped VTR code (§2.2). PathFinder's `pres_cost` is a **multiplicative, occupancy-dependent factor** `1 + pres_fac·(occ+1−cap)` — zero information about the edge, all information about the *excess*. LKH's α = D + π_u + π_v − β is the **additive base cost** of an edge, computed once by the ascent and constant during a trial. An α is not a price on over-use: it is defined for every edge whether or not anything is over-used. B6's own table row ii says "partly", which is right; the one-sentence answer over-claims. |
| 20 | B9's `[DOMAIN]`/`[LIT]` claims are about physics, not about TSP transfer. | K6-B9-001, 002, 004, 009 | **PASS** | Every physics sentence is sourced (1508.05647, 2102.06611, 2305.19994, 2403.01320) and every TSP sentence is `[HYP]` with a falsifier. K6-B9-002 even marks itself "analogy-only". |
| 21 | K6-B6-009 `[LIT]` "The simplest routing problem … Steiner tree is known to be NP-complete". | K6-B6-009 source line | **PARTIAL** | The URL is in B6 §8's fetched-source register and the quote is marked, but AUD6 did not re-fetch it within budget: quotation fidelity unverified ⇒ PARTIAL by the method rule ("claim plausible, source unverified"), never PASS. |

### 1.4 Closed-line violations (rows 22–26)

| # | claim | record | verdict | evidence |
|---:|---|---|---|---|
| 22 | H6-B12-002 (PUCT allocation) is not the closed "time-budget scheduling of LKH trials" line. | H6-B12-002 blockers | **PARTIAL** | Its own blocker list is honest ("the main reason to expect a negative"), but the mechanism diff — *between-trial* family allocation against a clock — is the same object PRIOR_COVERAGE §0.7 closes ("time-budget scheduling of LKH trials"). A bandit over move families **is** a per-trial allocation rule. B12's own PRIOR_COVERAGE annotation keeps MCTS "OPEN → H6-B12-002", so this is a Lead-level contradiction to resolve, not a route-level fabrication. Flag. |
| 23 | H6-B4-002 (tour-derived coarse space) is not closed by E5-A5-001. | H6-B4-002 blockers | **PASS** | The blocker section names E5-A5-001 (0/17, p = 1.14e-12), E5-A8-003 and T5-A2-002(3) and states the mechanism diff (port re-decision vs fixed internal order). This is the mechanism-level argument the charter requires. Its *feasibility* is separate (row 28). |
| 24 | H6-B9-002 "re-reads" E5-A7-002 rather than re-running it. | H6-B9-002 | **FAIL** | The re-read compares an experiment with E5-A7-002 on three axes at once and holds none fixed (§2.3): different instance family (random 8-point cloud vs `r5_a7` symmetric/generic), different start state (local optimum vs enumerated optimum), and E5-A7-002's 0.124 is explicitly from its **non**-degenerate groups while the probe's n=8 cells reproduce its *degenerate* group. The "mechanism-level difference" claimed is "same operator, larger n", but neither the operator comparison nor the zero-gain arm was run at n=1000 (`run_large` runs only `double_bridge` and `double_bridge_x3`). |
| 25 | "The E5-A7-002 ordering (kick 0.124 < zero-gain 0.553) is a constant-offset artefact of small n." | B9 §1 Arg 3 `[HYP]`; H6-B9-002 statement | **FAIL** | (a) The probe never applies a constant offset — its n=8 points are at scale 1000 and E5-A7-002's are at scale 1000–20000 with 13–16 distinct distance values; the "constant-offset" vocabulary is imported. (b) The probe never measures zero_gain at n=1000, so it cannot compare the two arms at scale. (c) The probe's own n=8 P0 = 1.000 is *forced*: E5-A7-002 item 6 says "n < 8" gets the 3-opt form, so a classifying n=8 experiment is at the floor of the operator. See §2.3. |
| 26 | H6-B6-001 (loop-count N2 negotiation) is not the closed repair line. | H6-B6-001 blockers | **PASS** | Correctly names r2-block-lns 0 ppm and E5-A7-002 and claims a *construction*, not a repair. The 2-cycle count N2 and the Σa_v side-degeneracy are documented in K6-B6-006 §2. No closed line is re-proposed. |

### 1.5 Arithmetic (rows 27–30)

Formula: charter §8 `priority = gain + match + maturity + cheap + novelty − overhead − difficulty`
(range −10…+25), with `scope` recorded but not summed (as B6 §2 states).

| # | claim | record | verdict | evidence |
|---:|---|---|---|---|
| 27 | "Every K6 priority is the charter formula applied to its own scores." | all 182 K6 | **FAIL** | AUD6 recomputed all 182 from their own `Scores:` lines. **65** match the 5-term charter formula (B3 non-deep-dive, B8, most of B9/B10/B12); **7** match the 6-term formula (with scope); **3** state no number at all (K6-B3-001/002/003 — `Scores:` ends at `→`); **107** do not match either. The largest cluster of the non-matching group is **B1, B2 and the B7 deep-dives, whose header reads `→ priority=a+b+c+d+e−f−g = +N` and then reports `priority = gain`** — e.g. K6-B7-001 prints "priority=5+3+4+4+5−4−4=13" and the header field says **5**; K6-B2-004 prints "= +15" and reports **4**; K6-B1-001 prints "= +16" and reports **4**. K6-B6-006 even contains a self-correction ("header corrected to 4") to a number the charter formula makes 4 (not 13). |
| 28 | The domain tables and `knowledge/INDEX.md` carry the same priorities as the profiles. | 12 domain reports, `research/knowledge/INDEX.md` | **FAIL** | Of the 161 domain-table rows that carry a priority, **62 disagree with the corresponding profile header** (all of B1 13/14, B2 15/15, all B4 and B6 with numbers, B7 deep-dives, B12 14/14, B11 21/21). INDEX.md disagrees with the profiles on **83 of 182** rows. The domain tables frequently carry the *charter-correct* number (B1-001 → +16) while the profile carries gain (4) — i.e. the block's four priority surfaces are not derived from one another and no sort of the block is well defined. B6 explains the 5-term choice in its own domain report; B1/B2/B7 do not. |
| 29 | S1 taxonomy numbers are transcribed, not typed. | TAXONOMY_ROUND6 / TABLE_ROUND6 | **PASS** | AUD6 re-derived 8 of the §2 separator ranges and the "57 of 94 coordinate-bearing TSPLIB files are lattice-aligned (purity > 10)" count from TABLE_ROUND6's own rows (purity column > 10: 63 of 104 coordinate-bearing rows = 61 % ✓ — the table's 57/94 counts only the C2 + C8 class rows, 37 + 20; both readings agree). The table declares itself script-generated from `features.json`; the two agree. |
| 30 | "Three numbers reproduced by an independent path." | BRIEF §Method | **PASS** | (i) `occ_slot_ratio`'s normalisation constant: AUD6 derived the *sufficient* arithmetic that
the table's own header implies (`d = round(√(n/4))` ⇒ each slot holds λ = 4 points in a Poisson
model ⇒ a uniform instance must normalise to (1−e^−μ)/(d²(1−e^−μ₀)) with μ = μ₀ = 4n/d² ≈ 15.7 at
n = 1000 and ≈ 15.9 at n = 20000, so `occ` should be **n-invariant on uniform points**). The
table gives u1k 0.993 and u50k 1.001 ✓ — consistent with that model to 1 %. The corresponding
prediction that a clustered instance at n = 20000 must stay at the c1k value (0.355) if λ is
fixed is **falsified** by the table (c20k = 0.688). The table *names* a density-driven
explanation ("the slots shrink faster than the clusters grow"), and that explanation implies the
slot *count* changes with n, which contradicts `d = round(√(n/4))` unless λ≠4. The two cannot
both hold; the record needs the constant written down. (ii) Held–Karp transition count of
K6-B12-004, AUD6's own path: 2^(w−1) subsets × last-city × successors summed over subset sizes
gives **4 980 736 ≈ 5.0 × 10⁶** transitions/window at w = 20, and K6-B12-004 needs
9.96 × 10⁷ (its `2²⁰·20·4.75` counting) — both are ≫ the 10⁴ implied by 10⁶ windows/s on one
core, so the "10⁶ windows/s is impossible" conclusion holds by any of the three conventions
(AUD6: 5.0 × 10¹² transitions/s at 10⁶ windows/s — ~one order below the record's 10¹⁴; still
impossible). (iii) The three *fully* reproduced numbers are the B1 recall values (row 8), the
taxonomy ranges (row 12), and the B9 probe probabilities (row 33).### 1.6 Schema (row 31)

| # | claim | record | verdict | evidence |
|---:|---|---|---|---|
| 31 | All K6 have 15 sections; all H6 have the required sections; every "Derived from" ID exists. | all K6/H6 | **PASS** | Section census: 141 K6 have exactly 15 `##` headings, 38 have 16 (the extra is a `Probe result` / `#16` addendum), 3 have 17. All 37 H6 have the 9 template sections plus at most one extra (`Probe result` / `Dependency caution`). All `**Derived from:**` IDs resolve to an existing file: 0 unresolved of 37×~4. |

### 1.7 Reference-tour hygiene (rows 32–35)

| # | claim | record | verdict | evidence |
|---:|---|---|---|---|
| 32 | No proposed mechanism takes a reference tour or the optimum as an *input*. | all §13 | **PASS** | AUD6 read all §13 experiment tables that name instances: those that name TSPLIB instances use them either as the solver's own incumbent source, or label the optimal tour "interpretation only, never a solver input" (K6-B11-002) or "no reference optimum or optimal tour is in this table" (TABLE §5.3). No proposed mechanism reads a reference tour as a feature. |
| 33 | No *evaluated* algorithm reads a reference tour / optimum. | K6-B7-001 probe; H6-B6-002 control; TAXONOMY §4 | **FAIL** | Three occurrences. (a) `probe_kick_locality.py:234` starts every descent from `find_reference_tour(inst)` (rows 10, 34) — a probe of a *proposed* mechanism (persisting don't-look state), i.e. an evaluated path, not interpretation. (b) H6-B6-002 measures its kick against "P(return) < 0.124", a number from an n≤9 landscape that AUD6 has just shown (row 24) is not transferable; the *control* is external and possibly invalid, not a reference tour — this is a control defect, not a hygiene violation; recorded here only to complete the row. (c) K6-B7-013 / H6-B7-003 §13 use "the kick+descent tour vs the reference tour" as an *instrument*; acceptable under A.3 provided nothing is tuned on it — K6-B7-003's threshold ("raises the reference tour in 16/16 runs") is a statement *about the reference tour's improvement*, which is comparison against the optimum. Flag as closing defect. |
| 34 | The B7 probe's numbers are a property of a solver trajectory. | K6-B7-001 §16 [MEASURED] | **FAIL** | The record's own INTEGRITY NOTE documents an earlier defect; the current probe still starts from the optimal tour. Recorded so that the Lead does not inherit "kick + descent never beats the optimum" as a solver measurement. The *locality* statistics (`pct_same_both` 0.99) are meaningful because local-optimality of the start is what they measure. |
| 35 | TABLE_ROUND6 §5.3 "No reference optimum or optimal tour is in this table". | TABLE_ROUND6 | **PASS** | The 16 columns are geometric/hierarchical features; the only optimum-adjacent column described in the header (`opt-edge-mass`, used by B1-001's 0.215/0.205/0.097) appears in no F6-S1-* feature record and in no TABLE column header. Flagged as an undocumented column B1 cites; see row 9. |

### 1.8 The two open questions (rows 36–38)

| # | claim | record | verdict | evidence |
|---:|---|---|---|---|
| 36 | **Q(a)** "PathFinder's present-congestion penalty is vacuous on TSP because every tour meets degree capacity 2." | B6 §1 Claim 1, §3.1 | **PASS** | With capacity = 2 (a tour edge is used once by two nets), `occ(v) = 2 = cap` for every v, so `overuse = 0` and `pres_cost = 1 + pres_fac·1` on **every** vertex of **every** tour. The multiplier is constant across vertices and tours ⇒ no move ranking changes ⇒ the penalty has no work to do. B6's reasoning is right and slightly understates it: the real code puts the price *on at equality*, so the Penalising version is a uniform rescaling, not "slightly perturbing"; under B6's own (missing +1) formula it would be exactly 1 — inert either way. The Violating version (B6's paraphrase) prices at acceptance, and there is no accepted/initially-infeasible tour — also inert. |
| 37 | **Q(a)** "LKH's α already **is** the present price." | B6 §3.1, §5 | **FAIL** | Not the same object (§2.2, row 19). Correct statement: PathFinder has **two** multiplicative factors — `acc_cost` (accumulated over-use) and `pres_cost` (current over-use) — and one base. LKH has one additive base price α and no multiplicative over-use factor at all, because the resource it prices (edges) can never be over-used. B6's history row iii is therefore correct ("this is the only genuine gap"), and its "α = present price" headline should be withdrawn in favour of "α is the base price; there is no present price to be had, and no history mechanism, in LKH". |
| 38 | **Q(b)** "The B9 probe contradicts E5-A7-002." | H6-B9-002; BRIEF (b) | **NOT REPRODUCED / DIFFERENT EXPERIMENT** | Not a contradiction and not evidence for the transfer. Reasons in §2.3, in order of severity: (1) different instances (random 8-point unit-square cloud vs `r5_a7` symmetric/generic); (2) E5-A7-002's quoted 0.124 comes from its **non**-degenerate groups, which the probe's n=8 cells do not belong to; (3) E5-A7-002 starts from an enumerated optimum, the probe from one NN construction; (4) the probe's n=8 return is *forced* (P0 = 1.000 exactly; operator degenerates below n=8). AUD6's independent re-implementation on the probe's own points reaches the same conclusion — all 200 double bridges terminate at the single descendable cost (P(w≤0) = 1.000) — so the n=8 cell is real, it is just not E5-A7-002's object. The *valid* fact the probe produces (P0 + Pbetter = 0.35 at n=1000) is reported in row 16 and matters for H6-B9-002's own kill criterion. |

---

## 2. Analyses behind the rows

### 2.1 Priority arithmetic

Recomputation script (AUD6, independent of any route code):

```python
# for each research/knowledge/K6-*.md:
#   parse the first line containing "Scores"; read the eight axes;
#   read the number after "priority=...=" (tolerating +, −, "priority =");
#   five-term  = gain+match+maturity+cheap+novelty-overhead-difficulty     (charter §8)
#   six-term   = five-term + scope
```

| outcome | count |
|---|---:|
| matches charter 5-term | 65 |
| matches 6-term (scope summed) | 7 |
| no number stated | 3 |
| neither (107: 67 equal to the `gain` column — all of B1/B2 and the B7 deep-dives; 40 unexplainable numbers) | 107 |

Headline cases (profile vs domain table vs charter):

| record | profile header | domain table | charter 6-term | charter 5-term |
|---|---:|---:|---:|---:|
| K6-B1-001 | 4 | +16 | 20 | 16 |
| K6-B2-004 | 4 | +15 | 19 | 15 |
| K6-B7-001 | 5 | 13 | 18 | 13 |
| K6-B7-004 | 4 | 15 | 19 | 15 |
| K6-B6-002 | 20 | 20 | 22 | 18 |
| K6-B6-011 | −2 | 0 | 2 | 0 |
| K6-B9-005 | 12 | +12 | 22 | 17 |
| K6-B10-001 | 17 | 17 | 17 | 17 |
| K6-B12-008 | 3 | 15 | 19 | 15 |

The order changes with the surface: a profile-sorted list puts K6-B5-004 (23),
K6-B6-002 (20), K6-B4-001 (20), K6-B4-012 (19), K6-B6-003 (19) first; a domain-table-sorted
list (which mostly carries the charter-correct sums) puts K6-B6-002 (20), K6-B6-003 (19),
K6-B4-012 (17, listed) and the B10/B9 records first; a *charter-correct* list puts
K6-B5-004 (23), K6-B6-002 (22), K6-B4-012 (20), K6-B4-001 (20), K6-B4-007 (18),
K6-B7-001 (18), K6-B9-006 (18) first. Three surfaces, three different top-5.
**The block cannot hand a ranked list to S2 until one formula is chosen and all four
surfaces regenerated.**

### 2.2 PathFinder's present congestion vs LKH's α (question (a))

Shipped VTR code (`vpr/src/route/route_common.h`, fetched by AUD6 this session):

```cpp
inline float get_single_rr_cong_pres_cost(RRNodeId inode, float pres_fac) {
    int occ = ...occ(); int capacity = ...node_capacity(inode);
    if (occ >= capacity) return 1. + pres_fac * (occ + 1 - capacity);
    else                 return 1.;
}
inline float get_single_rr_cong_cost(RRNodeId inode, float pres_fac) {
    int overuse = occ - capacity;
    float pres_cost = (overuse >= 0) ? 1. + pres_fac * (overuse + 1) : 1.;
    return base_cost * acc_cost * pres_cost;                    // multiplicative
}
// route_common.cpp: acc_cost += overuse * acc_fac   only when overuse > 0
//                   (and seeded at load by comp_initial_acc_cost from channel utilisation)
// route.cpp:        pres_fac *= pres_fac_mult; pres_fac = min(pres_fac, max_pres_fac)
```

Three structural facts:

1. **Capacity semantics.** A tour gives `occ(v) = deg(v) = 2` at every vertex, equal to
   the capacity, so `overuse = 0` and `pres_cost = 1 + pres_fac` uniformly. The price is
   present, constant, and hence move-inert. B6's conclusion is right; B6's printed
   formula (`1 + pres_in·overuse`) is not the code's.
2. **Present is not base.** `pres_cost` multiplies the base; it is a function of excess
   occupancy only. α (LKH) *is* the additive base cost of an edge. Different algebra
   (multiplicative vs additive), different arguments (occupancy count vs dual + distance),
   different lifetime (recomputed per iteration vs computed once per ascent). α is not
   "the present price"; it is the object the present price would multiply, and on TSP it
   already absorbs the only static price there is.
3. **The Sechen/PathFinder η term has nowhere to live.** `pres_cost` is a function of
   over-use only; the classical `1 + η·(c/e)` additive sharing factor does not exist in
   the VPR implementation (that line is commented out in the class it appears in). So the
   one place where a *usable* present price could have entered TSP — as an η-weighted
   additive term in the base — is not part of the mechanism B6 imported.

Where B6 is right and the audit is stricter than B6: its table row ii ("partly") should
be "no — α is the base price"; its one-sentence answer should be "α is not the present
price; there is no present price on a tour, only a uniform constant, and the history
term has no counterpart". With that correction the route's conclusion (history MEMORY
is the only genuinely new object) stands, and the route's top nomination (H6-B6-003) is
unaffected except in its framing.

### 2.3 The B9 probe vs E5-A7-002 (question (b))

The two experiments, side by side:

| | E5-A7-002 | B9 probe (`probe_d_w_times.py`) |
|---|---|---|
| instances | `r5_a7` families `symmetric` (mirror construction, nint) and `generic` | own `gen_points`: 8 uniform points in the unit square (or 8 points of 8 Gaussian blobs), ×1000, nint |
| n | 6–9; quoted 0.124 from the **7 non-degenerate `symmetric` groups** | n = 8 (four cells) and n = 1000 (u1k, c1k) |
| start | enumerated cheapest local optimum | one NN construction + local optimisation (cost not asserted optimal) |
| descent | best-improvement 2-opt + Or-opt, ≤60 moves, **simple path** (no revisits) | same move set, ≤60 moves; **budgeted "improve-then tie"**, revisits allowed |
| distance granularity | scale 1000–20000, `symmetric` has **13–16 distinct distance values** (AUD6 recomputed) | scale 1000 on 8 points, many distinct values |
| what it measures at n≤9 | return to the starting optimum, kick vs zero-gain etc. | return to the starting *local optimum*, double_bridge (and ×3) vs zero_gain |
| what it measures at n=1000 | — | double_bridge and double_bridge×3 **only** |

Why the two numbers can differ by 0.12 vs 0.00 without either being wrong: they are
different point sets (a random 8-point cloud is not the mirror instance), different start
optima (a random local optimum is not the enumerated one), and the B9 n=8 cells are
precisely the *degenerate* class E5-A7-002 excludes.

Why the B9 n≤9 cell cannot carry the inference B9 draws from it:

- E5-A7-002's operators are defined with **"3-opt form for n < 8"**. At n = 8 a
  classifying experiment sits at the exact size at which the double bridge stops being a
  strict 4-opt. A P0 of 1.000 under the probe's descent is a *ceiling effect*.
- The probe's n=8 instances collapse: AUD6's independent implementation (the probe's own
  instance generator but AUD6's own 2-opt+Or-opt and a 40-construction start sweep) gets
  **one** descendable cost per 8-point instance (3332 and 3055) and **no** double bridge
  (200 seeds) below it — P(w ≤ 0) = 1.000, P(w < 0) = 0.000. This is the *same* mechanism
  as E5-A7-002 item 3 ("one attractor cost per instance"), and E5-A7-002 already says so.
- The transfer claim needs *both* arms at scale; the probe runs one arm at scale.

The correct experiment (not run by anyone in this block) is the one H6-B9-002 §13
already prescribes: fix the instance, the start, and the operator; move only the integer
**cost granularity** (m levels from ~10 to ~n); measure P0 for kick and zero-gain in both
cells. Until then, B9's "constant-offset artefact" is `[HYP]` at best, and the block
must not use it to retire E5-A7-002's control — but equally, H6-B6-002 and the other
hypotheses that take `P(return) < 0.124` as a *threshold for a solver-scale experiment*
should note that the number's n≤9 provenance is now contested (row 33b).

---

## 3. What this audit did not cover

- B6-006 probe repro, all route probes other than B1/B9 (no LKH runs, host loaded).
- The 24 `[MEASURED]` tags not adjacent to a command/artifact (row 14) — presentation only.
- B6's `## 9 Unverified background` list: standard references, no numbers used, correctly
  marked `[LIT-UNVERIFIED]`.
- The taxonomy's `occ_slot_ratio` normalisation constant (row 30(ii)) — needs
  `tsp/features/extract.py` read at code level, not done inside budget.

## 4. Verdict on the block

The block is **not ready to hand a ranking to S2** (rows 27–28) and **two records
should not be promoted as they stand** (B6's "α is the present price" headline, H6-B9-002's
"constant-offset artefact"). Everything else audited here passed or passed with a
documented unit or citation defect. None of the defects changes which mechanisms are
worth CPU; the three priority defects change *which order* they arrive in.

**Fix order (Lead):** (1) pick one priority formula, regenerate headers + domain tables +
INDEX + TABLE (scripted, one pass); (2) B6: replace "α is the present price" with the
corrected statement in §3.1 and §5, keep H6-B6-003; (3) B9: demote §1 Arg 3's
"constant-offset artefact" sentence to `[HYP]` with the granularity experiment named, and
add the pbetter column (0.35/0.15) to B9 §1 Arg 3; (4) B7: mark the probe as
optimal-start-initialised wherever its numbers are reused; (5) B1-001: relabel 0.215/0.205
as edge recall, not "edge mass".
