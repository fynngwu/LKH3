# PORTFOLIO_ROUND6 — specialist library, selector, and the ideal-selector upper bound

- **Route:** S2, Round 6 block 1. **Date:** 2026-12-04.
- **What this file answers** (`RESEARCH_STATE_ROUND6.md` §4.4): does the "specialist
  library + selector" plan have an ideal-selector upper bound worth chasing, computed from
  existing LKH/EAX data without touching the frozen test set?
- **Short answer: no — not with the data that exists, and probably not with any data this
  suite can produce.** The bound is ≈ **196 ppm** on the only library with ≥ 2 seeds, the
  seed-noise floor of the same cells is **371–4350 ppm** once the dominated `kick` entry is
  removed (§3.1; B10 stated 445–1468 ppm), and the {LKH default, LKH
  QUADRANT, EAX} library named by the user has **no cell at all** in which all three appear
  at the same budget and seed. The B10 computation is **reproduced** (§3) and its
  *coverage claim* is **corrected** (§3.3).

---

## 1. Definitions (precise, in the order a reader needs them)

Let `Ω` be a library of solver entries (a solver plus a fixed configuration), `i` an
instance from the dev split, `b` a budget (wall seconds), `s` a seed. A run yields
`C(i, b, s, a)` = `cost_at_budget`, verified, from `tsp/runs/<family>/<instance>/<b>s/seed<s>/meta.json`.

1. **Cell** `κ = (i, b, s)`. A cell is *complete* for `L ⊆ Ω` if every `a ∈ L` has a
   verified cost in it.
2. **Relative gap** of entry `a` in cell `κ`: `g_κ(a) = 10⁶ · (C(κ,a) / min_{a'∈L} C(κ,a') − 1)`
   (ppm; 0 for the cell winner).
3. **Ideal selector (per-cell oracle)**: `G_oracle = (1/|K|) Σ_{κ∈K} min_{a∈L} g_κ(a) = 0`
   *by construction* — it is not an interesting number, and this is the trap the plan must
   avoid.
4. **The interesting quantity is the *earned* gap** — what a selector that cannot see the
   cell's outcome could obtain:
   * **single best fixed entry** `a*`: `G_fix = (1/|K|) Σ_κ g_κ(a*)`, `a* = argmin_a (1/|K|)Σ_κ
     g_κ(a)`;
   * **leave-one-instance-out selector** (the honest version): for each instance `i`, train
     `a*_{-i}` on all cells of the *other* instances, evaluate on `i`'s cells:
     `G_LOIO = (1/|I|) Σ_i (1/|K_i|) Σ_{κ∈K_i} g_κ(a*_{-i})`. This is what a *learned*
     selector on instance-level features can at best approximate, because an instance-level
     model cannot memorise a seed.
     * `G_LOIO` requires ≥ 2 instances. With one instance it is undefined; with four it is
       the rule "pick the entry that is best on the other three", which is exactly what
       `libsel_bound.py` computes.
5. **Seed-noise floor** `σ_K`: the resolution below which two entries' gaps cannot be told
   apart with `s` seeds. Operationally (`K6-B10-011`): the spread of the *LKH-only* entries
   within a cell, `max_{a∈L_LKH} C(κ,a)/min_{a∈L_LKH} C(κ,a) − 1`, measured per cell and
   reported as its range over cells. A selection claim is **admissible** iff
   `G_fix − G_LOIO ≥ κ_res` and `κ_res ≥ max_κ σ` (the record's rule: "claimed_gain >
   max_σ_cell on ≥ 4 of 6 cells").
6. **Upper bound on the benefit of the whole plan** (what the user asked for): the
   benefit of adding a *new specialist* `a_new` to a library with one fixed incumbent is
   `UB(a_new) = (1/|K|) Σ_κ 10⁶·(C(κ, incumbent)/C(κ, a_new) − 1)` when positive — note
   this is measured **against the incumbent, not against the cell min**, because in
   deployment there is no oracle; the cell-min version (`g_κ(a_new)`) measures something
   the selector cannot use unless it asked `a_new` and the incumbent both.
7. **Estimator of the best fixed configuration** (the baseline the programme lacks):
   `B = min_{θ ∈ Θ} (1/|K|) Σ g_κ(a(θ))`, with `θ` confirmed on the val split.
8. **Break-even for the selector's own cost**: let `c_f` be the wall time to compute the
   selector's features, `T_B` the budget, `p` the fraction of instances on which the
   selector switches away from `a*`, `δ` the gain on those instances (ppm), `β` the
   fraction of the potential gain the selector actually realises (i.e. `G_fix − G_LOIO`
   divided by `G_fix`). The selector is admissible at budget `B` iff

   ```
   c_f / T_B  ≤  (δ / 10⁶) · p · β          ⇔      c_f ≤ T_B · δ · p · β / 10⁶
   ```

   (K6-B10-006; S1's feature costs: class-A features ≤ 0.1 s at n = 10⁴, ≈ 0.2 % of 60 s
   but > 10 % of 1 s.)

---

## 2. The specialist library implied by the matrix

The matrix (`MATRIX_ROUND6.md`) says which modules have grounded mechanisms and which
specialists those mechanisms imply. A specialist here = a solver *variant* that can be run
as a complete entry in a library (i.e. from an instance + budget + seed to a verified tour),
not a component inside one solver.

| specialist | impl. from | module | grounded? | regime it is expected to own | exists today? |
|---|---|---|---|---|---|
| **S1 LKH default** | `vendor/lkh3-official/LKH` | all | — | general | yes |
| **S2 LKH + candidate provider switch** (DELAUNAY vs NEAREST, `Runs`, `SEED`) | LKH parameters | CAND | LIT (B1-004 recall; DELAUNAY recall 0.966 on c1k vs KNN5 0.814) | clustered / sparse | yes (parameters), measured in `r1sched` |
| **S3 LKH + DELAUNAY initial tour** (`CANDIDATE_SET_TYPE=DELAUNAY` + IP) | parameters | INIT | no | clustered | yes, `p2_delau*` families |
| **S4 EAX** (EAX top-1 / mixed) | `tsp/baselines/eax/` | GLOBAL | MEASURED (no equal-quality win; O(n²) memory; comparable only ≤ ~11k) | uniform, mid n | yes |
| **S5 EAX + LKH seed** (EAX assembles, LKH refines) | wrapper | MERGE/GLOBAL | HYP (K6-B9-001's rebuttal only) | — | no |
| **S6 LKH + history-targeted kick** | wrapper + patch | PERTURB/MEMORY | DOMAIN (VPR history table; **not** an α analogue — AUD-V-6-001) | clustered | no (H6-B6-003); needs per-trial instrument |
| **S7 LKH + bottleneck-radius kick** | harness-level | PERTURB | DOMAIN | clustered | no (H6-B6-002) |
| **S8 LKH + problem-level partition + exact CONTIG** | `coarsen.py` + LKH on blocks | DECOMP/COMPRESS | closed at maturity (`E5-A5-001`, `r2-block-lns.md`) | — | shouldn't |
| **S9 LKH + a-posteriori allocator** | patch | BUDGET | HYP | clustered | no (H6-B4-001) |
| **S10 SoA-layout LKH** | patch | BUDGET | MEASURED kernel only | all (cost) | no |

**Which of these the matrix *implies*:** S1–S4 (existing) plus S6, S7, S9, S10 if their
hypotheses are funded. **Which a selector could plausibly choose between now:** only S1,
S2, S3, S4 — and the data (§3) says the choice between them is below the noise. S5–S10
are *specialists to be built*, and each is a block-2 prototype, not a library entry.

---

## 3. The B10 bound, reproduced and audited

### 3.1 Reproduction

```
OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound      # 1.5 s, 195 meta.json files
# → tsp/routes/r6_b10/data/libsel_bound.json
```

Reproduced this session; the printed `slices` agree with B10's REPORT table to the decimal:

| slice | library | cells | single-best `G_fix` | `G_LOIO` | seeds |
|---|---|---|---|---|---|
| A1 (1 s, seed 1) | `p1_nn, p1_quadrant, p2_delau_ip0, p2_delau_ip100` | 2 | 79.8 ppm | **520.5 ppm** | 1 |
| A2 (60 s, seed 1) | 10 `p3_*` configs | 1 | 0.0 ppm | n/a (1 instance) | 1 |
| A3 (1 s, seed 1) | 7 configs incl. default | 1 | 0.0 ppm | n/a | 1 |
| B1 (10 s, seeds 1–2) | `alpha, quad, kick, eax_mixed, eax_top1` | 8 | **195.9 ppm** | **195.9 ppm** | 2 |

Cell-level `B1` detail (from `cell_detail.B1`), recomputed by S2 as per-cell gaps in ppm
against the cell's best entry:

| instance | seed | winner | quad | alpha | eax_mixed | eax_top1 | LKH-only spread (alpha/quad/kick) | non-outlier spread |
|---|---|---|---|---|---|---|---|---|
| d1291 | 1 | alpha | 807 | 0 | 3346 | 1437 | 30 905 | 3346 |
| d1291 | 2 | quad | 0 | 2618 | 2775 | 4350 | 22 282 | 4350 |
| fl1400 | 1 | eax_mixed | 0 | 1888 | 0 | 0 | 1987 | 1888 |
| fl1400 | 2 | quad | 0 | 1987 | 497 | 497 | 13 415 | 1987 |
| nrw1379 | 1 | alpha | 18 | 0 | 371 | 371 | 724 | 371 |
| nrw1379 | 2 | alpha | 18 | 0 | 1059 | 441 | 1624 | 1059 |
| pr2392 | 1 | alpha | 392 | 0 | 966 | 1241 | 8600 | 1241 |
| pr2392 | 2 | alpha | 333 | 0 | 884 | 1024 | 4214 | 1024 |

The winner flips between seeds on d1291 and fl1400 and is stable on nrw1379/pr2392.

**Reading, and a correction to the noise figure.** The "LKH-only spread 445–1468 ppm" that
B10 and `K6-B10-011` use as the noise floor is computed over `{alpha, quad, kick}`, and
`kick` is a dominated entry (it alone creates the 30 905 ppm and 22 282 ppm cells). S2
recomputed the floor over the *realistic* library (alpha, quad, eax_mixed, eax_top1):

```bash
# per-cell, non-outlier spread (ppm), excluding the dominated `kick` entry
OMP_NUM_THREADS=1 .venv/bin/python - <<'EOF'
import json
d=json.load(open('tsp/routes/r6_b10/data/libsel_bound.json'))
for r in d['cell_detail']['B1']:
    c=r['cost']; L=['sd_dev_alpha','sd_dev_quad','sd_dev_eax_mixed','sd_dev_eax_top1']
    b=min(c[a] for a in L); print(r['instance'], r['seed'], round(1e6*(max(c[a] for a in L)/b-1),0))
EOF
```

| cell | non-outlier spread (ppm) |
|---|---|
| nrw1379 s1 | **371 (cell minimum)** |
| nrw1379 s2 | 1059 |
| pr2392 s2 | 1024 |
| pr2392 s1 | 1241 |
| fl1400 s1 | 1888 |
| fl1400 s2 | 1987 |
| d1291 s1 | **3346 (cell maximum)** |
| d1291 s2 | 4350 |

So the honest seed-noise floor of **this** library is **371–4350 ppm** — not
445–1468 ppm. The B1 selection gap (196 ppm) is therefore below the floor by a factor of
1.9–22, not 2.3–7.5. The conclusion is unchanged (the gap is inside the noise) but the
margin is larger, and `K6-B10-011`'s number must be read as "LKH-only **with the dominated
kick entry**, which is itself an artefact of averaging two solvers that differ by ~3 %".

re is **one** cell in `tsp/runs/` containing both an EAX run and an
LKH run of the same instance+budget+seed (`eax_lkh_overlap = 1`)". Re-reading the data
and the program, this is **wrong in three ways**:

1. **The "1" is not an overlap count.** `eax_lkh_overlap = |eax_cells ∩ (r1sched ∪ lkh)|`.
   `lkh_cells` is built from families `{"r1sched","lkh"}`; `sd_lkh` from **lib keys**
   `("alpha","quad","kick")`, which are the *family* names `sd_dev_alpha`,
   `sd_dev_quad`, `sd_dev_kick` — so `sd_lkh` is **empty**. The single hit is
   `lkh/eil101/5s/seed1` (an EAX run at eil101 5 s seed 1 exists too). The 4 instances where
   EAX does share a cell with LKH configurations (d1291, fl1400, nrw1379, pr2392 at 10 s)
   are **not counted at all**, because the LKH side there is `sd_dev_*` and the script does
   not look at those families for the overlap. So the true overlap is *larger* than 1 and
   the "1" is an artefact.
2. **The overlap that exists is too thin to bound anything:** 10 s only, seeds 1–2, on four
   instances in family `sd_dev_eax_mixed/top1` vs `sd_dev_alpha/quad/kick`.
3. **The {LKH default, LKH QUADRANT, EAX} triple never co-occurs**: `sd_dev_*` has no
   default, `r1sched` has no EAX, the `eax` family has no quadrant. **No cell in the
   repository contains all three named entries.** For the *named* library B10's conclusion
   (not computable) is right; its stated reason (1 overlap) is not.

Additional data facts S2 measured that B10 did not state:

* 195 `meta.json` files: `eax` 53 (47 verified with cost, 6 `status=error`), `lkh` 3
  (1 verified: eil101 @ 5 s; 1 unverified; 1 killed), `r1sched` 91 (35 with a cost; 56
  with no `cost_at_budget`), `sd_dev_alpha` 8, `sd_dev_eax_mixed` 8, `sd_dev_eax_top1` 12,
  `sd_dev_kick` 8, `sd_dev_quad` 12.
* The `eax` family's 47 verified runs cover instances {berlin52, ch130, eil101, kroA100,
  pr1002, pr2392, u1000, u1k, u5000, gen_n11000} but **at budgets 5/20/30/60/120 s, never
  at 10 s** — so even the 10 s B1 slice has no EAX from that family.
* `sd_dev_eax_*` runs exist only at n ≤ 2392 and at 10/20/60 s for seed 1, 10 s for seed 2
  — i.e. **EAX has never run at 10 s with two seeds on more than four instances.**
* The 30 905 ppm d1291 outlier is the `kick` entry, which is a dominated configuration: a
  selector would never need to learn it, so the "cell spread" number overstates the
  decision problem.

**What the correction changes:** the bound is *even less* computable than B10 said for
the named library (zero common cells, not one), while for the *B1 library* (alpha, quad,
kick, eax_mixed, eax_top1) it is computable and equals 196 ppm — which B10 did compute
and S2 reproduced. The distinction matters: B10's headline ("bound not computable") is
right for the user's named library and its stated reason is wrong; its second sentence
("≈ 200 ppm on the only multi-seed library") is right.

---

## 4. The ideal-selector upper bound for the current {LKH default, LKH QUADRANT, EAX} library

**Not computable. Exactly what is missing, entry by entry:**

| requirement | state in `tsp/runs/` | missing |
|---|---|---|
| ≥ 6 dev instances with all three entries at one budget | 0 cells | **all cells** |
| LKH **default** at 10 s on the `sd_dev` instances (d1291, fl1400, nrw1379, pr2392) | absent (only alpha/quad/kick/eax) | 4 instances × 2 seeds = 8 runs |
| LKH **QUADRANT** on the `eax`-family instances (berlin52, u1000, pr1002, u5000) | absent | 4 × 2 = 8 runs |
| EAX at **10 s** (the dev budget of every other slice) | absent (5/20/30/60/120 s only) | 6 instances × 3 seeds = 18 runs |
| EAX at n > 2392 | absent (protocol: EAX comparable only ≤ ~11k) | 2 instances (pr2392 ok; u5k needs a check) |
| ≥ 3 seeds per cell | `r1sched` seed 1 only; `eax` seeds 1–2; `sd_dev` seeds 1–2 | third seed everywhere |
| frozen-test exclusion | any plan must exclude `brd14051, u10k, c10k, g10k, m10k, u50k` | — |

**Minimum run set to make the bound computable to the `K6-B10-011` standard** (≥ 6 dev
instances × 2 budgets {10 s, 60 s} × 3 seeds × 3 entries = **108 runs**; at 10 s ≈ 0.3
CPU-h of 10 s runs + 1.8 CPU-h of 60 s runs ≈ **2.2 CPU-hours**), **plus** the prior for
EAX being comparable only at ≤ ~11k (use pr2392, fl1400, d1291, nrw1379, pr1002, u1k).

**Even if it were computed, the expectation is ≤ 196 ppm** — the B1 library, which is at
least as diverse (EAX appears in it), yields 196 ppm against a 371–4350 ppm floor. Building a
132-run grid to confirm a number that is already inside the noise is not the best use of
block 2's CPU.

---

## 5. The cheap-feature ladder (what a selector could actually see)

S1 ships 44 features in four cost classes (`tsp/features/extract.py --list`): 27 class A
(O(n log n), < 0.1 s at n = 10⁴), 12 class B (seconds), 4 class C (O(nk)), 1 class D. The
measured table (`features/TABLE_ROUND6.md`, 179 rows) gives the ranges.

Ladder (each rung must earn its cost via §1.8):

| rung | features | cost at n = 5k | what it can separate (S1, measured) | verdict |
|---|---|---|---|---|
| 0 | `geo_n`, `geo_aspect`, `dir_dup_frac` | < 1 ms | nothing (scale-free) | free, always |
| 1 | `align_axis_purity`, `occ_slot_ratio` (with a *matched-n* reference), `dns_nn_cv` | ≈ 0.2 s | grid (purity 4.4–7.1) vs everything; uniform > mixed > clustered (occ 0.99 / 0.92 / 0.36–0.69) | **the only rung that has been shown to work**, and only ordinally |
| 2 | + `mst_max_over_nn`, `hier_gini_knn`, `knn_ncomp5`, `cnt_ncut10` | ≈ 2 s | clustered (mst_max 12–29 vs 3–4); adds nothing to rung 1 for the harness families | redundant for this suite |
| 3 | + class B/C (`cand_bp_ratio`, `hull_frac`, α-shape holes) | 5–60 s | the TSPLIB classes the suite lacks (lattice, low-occupancy) | **breaks the break-even at 10 s** (`c_f/T_B` > 0.5 for class B at n = 20k) |

**Consequence for the plan:** a selector can only run at budgets ≥ 10 s, using rung 0–1
(≈ 0.2 s at n = 5k), and its decision set (the four harness families) is nearly
orthogonal to the structure classes that would justify a different *organisation*
(`taxonomy §3.5`). The ladder is therefore **not the bottleneck**; the library is
(`G_fix` = 196 ppm) and the noise is (`σ_K` = 371–4350 ppm).

---

## 6. The specialist-library plan, stated and priced

**Plan.** Build a library of specialists `{S1 … Sk}` (table §2), measure a
(instance × budget × seed) matrix for them on dev, fit a selector on rung-1 features, and
switch per instance.

**Price (from the definitions in §1):**

| term | value / estimate | source |
|---|---|---|
| library's maximum portable gain `G_fix` | 196 ppm (B1 library) | §3.1 |
| relaxation: B10's oracle bounds (gaps to the cell min) | 195.9 ppm = what an *oracle* earns over the best fixed entry; the average per-cell oracle gap to the **incumbent** (alpha) is **812 ppm** (the deployment value of an oracle that could always pick the cell winner) | §3.1 table |
| noise `σ_K` | 371–4350 ppm (recomputed, §3.1) | K6-B10-011, corrected |
| number of specialists that exist and are comparable | 4 (LKH, LKH-QUADRANT/DELAUNAY, LKH-nearest, EAX) | §2 |
| grid needed to compare 6 specialists on 6 dev instances × 2 budgets × 3 seeds | 216 runs ≈ 4.4 CPU-h (10 s + 60 s mix) | §4 arithmetic |
| selector feature cost | 0.2 s (rung 1) | S1 |
| break-even `c_f/T_B ≤ p·δ·β/10⁶` | at `T_B` = 10 s, `p` = 0.5, `β` = 0.5: needs `δ ≥ 80 ppm` — with `G_fix` = 196 ppm and a 371–4350 ppm floor, `δ` is **not resolved** | §1.8 |
| configurator (the alternative) | 40 configs × 4 dev × 3 seeds × 10 s ≈ 1.5 CPU-h, best fixed config | H6-B10-002 |

**Verdict.**
1. The plan's *ideal* bound is behaviourally zero: the per-cell oracle is a tautology
   (`G_oracle = 0`), the earned bound is `G_fix` = 196 ppm, and it is inside the noise.
2. The cheaper alternative — **configure one solver** (H6-B10-002, ~1.5 CPU-h) — dominates:
   it produces a *best fixed configuration baseline* the repository lacks (every claim of
   "beats LKH default" in this programme is currently against an unoptimised entry), and
   its predicted gain (≥ 300 ppm) is of the same order as the entire selection prize.
3. The plan should not be funded this block. If it is revisited, the first step is not a
   selector but a **library**: build S6/S7/S9/S10 (each a funded hypothesis in
   `TOP50_ROUND6.md` §B.1) and measure `UB(a_new)` per entry against the incumbent
   (§1.6). A selector over entries whose individual `UB` is < 371 ppm cannot pay for its own
   features.

---

## 7. Estimator, in code-shaped form (ready for block 2)

```python
# Given mean.json-like rows: (entry a, instance i, budget b, seed s, cost C) all verified.
def upper_bound(rows, incumbent, new_entries=(), frozen=()):
    """Return: G_fix, G_LOIO, sigma_K, UB(new) per entry. Frozen instances are EXCLUDED."""
    cells = {}  # (i,b,s) -> {a: C}
    for (a, i, b, s, C) in rows:
        if i in frozen: continue
        cells.setdefault((i, b, s), {})[a] = C
    # gap of a against the INCUMBENT (deployment) and against the cell min (oracle-tautology)
    def gap_vs_inc(k, a): return 1e6 * (cells[k][incumbent] / cells[k][a] - 1)
    def gap_vs_min(k, a): return 1e6 * (cells[k][a] / min(cells[k].values()) - 1)
    G_fix = sum(gap_vs_min(k, incumbent) for k in cells) / len(cells)          # >= 0 slippage
    # single best fixed entry
    entries = sorted({a for k in cells for a in cells[k]})
    mean_g = {a: sum(gap_vs_min(k, a) for k in cells) / len(cells) for a in entries}
    a_star = min(entries, key=mean_g.get)
    # LOIO
    insts = sorted({k[0] for k in cells})
    loio = []
    for i in insts:
        train = [k for k in cells if k[0] != i]; test = [k for k in cells if k[0] == i]
        pick = min(entries, key=lambda a: sum(gap_vs_min(k, a) for k in train))
        loio.append(sum(gap_vs_min(k, pick) for k in test) / len(test))
    G_LOIO = sum(loio) / len(insts) if len(insts) > 1 else None
    # seed-noise floor: spread among LKH entries within a cell
    lkh = [a for a in entries if a.startswith('lkh') or a in ('alpha', 'quad', 'kick', 'default')]
    sigma = [1e6 * (max(cells[k][a] for a in lkh) / min(cells[k][a] for a in lkh) - 1)
             for k in cells if all(a in cells[k] for a in lkh) and len(lkh) > 1]
    # deployment value of a new entry
    UB = {a: sum(gap_vs_inc(k, a) for k in cells if a in cells[k]) /
             max(1, sum(1 for k in cells if a in cells[k])) for a in new_entries}
    return dict(G_fix=mean_g, a_star=a_star, G_LOIO=G_LOIO,
                sigma_min=min(sigma) if sigma else None, sigma_max=max(sigma) if sigma else None,
                UB_vs_incumbent=UB)
```

The one line of the plan that this file changes: **the bound is not the per-cell oracle
(always 0); it is `G_fix` against the seed floor `σ_K`, and for a *new specialist* it is
`UB(a_new)` measured against the incumbent, not against the cell minimum.**

---

## 8. Lead addendum (2026-12-04, after B10's reconciliation)

B10 reconciled its diagnostic against the audit's objections; the final numbers
supersede both its first report and this file's §3.1 estimates:

- 195 `meta.json` rows → 132 with a verified cost → **56 cells** (21 with more
  than one entry); slices use 131 rows. "132 verified runs" was a row count.
- `eax_lkh_overlap = 1` is **withdrawn** (a string-join artefact: EAX `u5000` vs
  LKH `u5k`). Real overlap: **3 cells, 2 instances, single-seed each**.
- **0 cells** contain all of {LKH default, LKH-QUADRANT, EAX}. The named library
  does not exist in the data.
- Ideal-selector gap **195.9 ppm**. Non-dominated per-cell spread **371–4 350
  ppm**; **leading-pair floor 987–2 649 ppm**; per-entry seed range 0.00–1.14 %.

Ratio gap/floor = **0.07–0.20**. The conclusion is unchanged and stronger:
selection over this library is below the noise floor by roughly an order of
magnitude, and the leading-pair comparison — the one a selector would actually
have to win — is the strictest of the three floors.
