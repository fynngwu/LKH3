# R8AUD — independent audit of Round 8 (M1 + M2)

Status: **audit complete (2026-12-07)**. Read-only audit of commit `7be1550`
(+ `2210d65` lead-log). No solver campaign was rerun; no committed artifact was
modified. The only file written is this report. Reproduction scratch space:
`/tmp/r8aud/` (outside the repository).

## Verdict summary

| # | scope | verdict |
|---|---|---|
| 1 | Fairness (equal budget, seeds, pinning, 85 % / SIGTERM compensation) | **FAIL** |
| 2 | Correctness (verification, Concorde proofs, indexing, status) | **PASS WITH CAVEAT** |
| 3 | Leakage (optimum / reference tour / classification inputs) | **PASS** |
| 4 | Claims (headline numbers vs committed summaries) | **FAIL** |
| 5 | Provenance (hashes, versions, rebuild commands, QSopt risk) | **PASS WITH CAVEAT** |
| 6 | Reproducibility (compile + classifier rerun) | **PASS** |

Headline: the *aggregate* optimal rates that the index and the M2 tables quote are
reproducible from the committed ledger, but the **per-instance both-hard table in
the M2 report is wrong**, the **1 s composition claim is false**, one **60 s
success rate is wrong**, and the campaign's "equal wall budget" is **not** equal:
LKH arms consume 85 % of the budget or less in the same wall time (and frequently
far less), while `eax-restart` consumes 100 %. Evidence follows.

---

## 1. Fairness — **FAIL**

### F1 (major) — LKH arms effectively receive ≤ 85 % of the wall budget; LKH exits at its first found optimum

`tsp/routes/r8_common/runner.py:232-240` sets
`search_budget = 0.85 * budget` for both `TIME_LIMIT` and `TOTAL_TIME_LIMIT`,
and does not set `STOP_AT_OPTIMUM`. LKH's `StopAtOptimum` defaults to `1`
(`vendor/solvers/src/LKH-3.0.15/SRC/ReadParameters.c:629`) and is only acted on
when `MaxPopulationSize >= 1` (`SRC/LKHmain.c:166`) — so `lkh3-multi`/`lkh3-gen`
(population) terminate at their first run, while single-run arms stop at the
85 % cap. EAX is never cut early: it spends 100 % of the wall clock.

```
# per-arm diagnostic, from the committed ledger (tsp/routes/r8_m2/data/campaign.jsonl)
$ .venv/bin/python /tmp/r8aud/wall.py
lkh3-multi  b=   10 n=1000 median_wall=8.589  p10=8.532  short(<50%B)=25 of which optimal=25 (1.00)
lkh3        b=   10 n=1000 median_wall=0.636  p10=0.120  short(<50%B)=1000 of which optimal=742 (0.74)
# cells whose effective budget min(wall,B)/B < 0.875:
lkh3         b=10  -> 1000/1000      lkh2  b=10  -> 1000/1000
lkh3-multi   b=10  ->  690/1000      lkh3-multi b=60 -> 73/125
eax-restart  b= 0.1/1/10/60 -> 0 / 0 / 0 / 0
```

Stored raw evidence for one cell
(`tsp/routes/r8_m2/data/lkh3-multi/eax_instance-70_generation-101/b10_s1`):
`run.par` carries `TIME_LIMIT = 8.5`, the log ends with `Time.total = 8.50 sec.` and
`*** Time limit exceeded ***` twice, and MKL reports `* 1: Cost = 9967730` →
`* 9: Cost = 9967692` — i.e. LKH was still improving from a worse first
optimum when the 85 % cap halted it. On 25 of 1000 `lkh3-multi` cells the same
mechanism stops LKH after ~4 s because run 1 already matched `Cost.min`, which
means *those* cells happen to use less than EAX — the opposite of the intended
bias — so the defect is also non-systematic across instances.

Consequence: every "LKH vs EAX at equal budget" contrast in M2 compares
`≤ 0.85 B` (often `~0.6 B`, sometimes `~0.04 B` for `lkh3`/`lkh2` at 10 s) against
`1.0 B`. The 0.85 factor is a code constant with **no calibration artifact
anywhere in the repository** (grep over `research/`, `tsp/routes/r8_*`,
`research/notes/` finds only the code comment at `runner.py:229-231`, which
claims "CPU/wall can be ~0.9" but records no measurement). The CONTRIBUTING
charter's independent-selftest rule and M1 §4.2's "recorded in every parameter
file" make this an audit-visible defect rather than a documented choice.

Affected claims: M2 §3 "Restarts, not crossover, are the LKH gain"
(74.2 % → 91.2 %), M2 §4 win/loss counts (244/673/83), the 60 s complementary
pairs (§6, §8 of INDEX), and every "EAX-hard / LKH-easy" 60 s row where LKH exits
at 51 s to 60.5 s.

### F2 (major) — `over_budget` cells are not excluded from the reported optimal rates

INDEX §3 and M2 §2 state that an `over_budget` cell "is `over_budget` and excluded"
/"its cost is **not** used". The committed ledgers contain 77 `over_budget` cells,
yet `tsp/routes/r8_m2/summary.py` counts them as DNF and divides the numerator by
all cells:

```
('lkh2',1.0) {'ok': 908, 'no_tour': 70, 'over_budget': 22}
('lkh3',1.0) {'ok': 893, 'no_tour': 90, 'over_budget': 17}
('lkh3-multi',1.0) {'ok': 928, 'no_tour': 48, 'over_budget': 24}
('lkh3-gen',1.0) {'ok': 967, 'no_tour': 20, 'over_budget': 13}
('lkh3',0.1) {'ok': 909, ... 'over_budget': 1}
$
# summary.py computes  good = [r for r in v if r.get("verified_cost")]
# and  optr = optimal / len(v)   -> over_budget cells are in len(v)
```

The M2 report's own definition ("Optimal rate = fraction of cells whose verified
tour equals the Concorde optimum", §3) is therefore applied inconsistently:
the tour *was* verified (just late) and its cost is still counted in the
denominator. Effect on one quoted row: `lkh3-multi` at 1 s is 72.2 % over all cells
but 77.8 % over the 952 non-over-budget cells. At 10 s the effect is nil (0
`over_budget` cells), which is why the 10 s headline survives.

### F3 (major) — "one fresh process per cell" is false: 202 LKH cells ran to `B + 0.5` and still counted `ok`

`runner.py:248` gives LKH a **`budget + 0.5` s** subprocess timeout, while
`runner.py:262` accepts the tour up to `budget + 0.15` s. So a cell can be killed
after `B + 0.5` and still be scored `ok` if LKH wrote its tour before `B + 0.15`.
Observed overruns among `ok` cells:

```
lkh3-multi b=10 : 202 ok cells with wall > B+0.15, max_wall = 10.513
lkh3-gen   b=10 : 144 ok cells, max_wall = 10.508
lkh3-multi b=60 :  34 ok cells, max_wall = 60.517
eax-restart     :  0 ok cells past B+0.15 (max_wall 10.034 / 60.047)
# concrete: eax_70_101 lkh3-multi b=10 seeds 1,4,5 -> wall 10.501 / 10.502 / 10.504, status "ok"
```

At 60 s the same pattern appears (`lkh_44_95`: all five LKH cells at 60.50 s,
status `ok`). Combined with F1 this means an LKH `ok` cell can run between
`0.85 B` and `B + 0.5` s — a window, not a budget.

### F4 (moderate) — "single-core pinning" holds for the campaign, not for the 85 % justification

`taskset -c <core>` is applied to every cell (`runner.py:159-160`; 0/15 450
ledger rows lack a `core`; the 16 cores 8…23 are reused by a queue, never
concurrently). The *premise* of the 85 % rule — that CPU/wall ≈ 0.9 on the
shared host — is documented (`REPORT.md:227-234` "load average ≈12 … ≈30") but
the factor itself was chosen without a recorded calibration (F1).

### F5 (minor) — "0.1/1/10/60 s are separate fresh runs"

Confirmed for the campaign (`campaign.py:62-74`, one `Popen` per cell, one cell
directory per `(solver, instance, budget, seed)`, `_cell_dir` deletes any
pre-existing directory). The snapshots are **not** suffixes of one run, so the
0.1/1/10 s "anytime curve" is not a curve of a single trajectory — M2 §5 itself
admits this ("it does not record a continuous time-to-optimum curve"). No defect,
but the 0.1 s stage is dominated by process start-up: 41/1000 `lkh3-gen` cells,
83/1000 `lkh3-multi` cells and 111/1000 `eax-restart` cells are DNF.

**Seeds:** 1…5 for all seed-sensitive arms, exactly once per (instance, arm, budget)
(`seeds per arm/budget` audit above); `eax-orig` seed 1 only, documented
(`campaign.py:103-108`). PASS.

---

## 2. Correctness — **PASS WITH CAVEAT**

### What is correct

- **Independent verification.** `runner._accept` (`runner.py:196-216`) re-parses
  every tour with `check_tour` (permutation check `sorted(tour) == range(1, n+1)`
  plus `inst.tour_length`) from raw coordinates. Stored `reported` is never used
  as the result. Checked on the ledger: `ok but cost != verified_cost` = 0,
  `ok with cost None` = 0, `reported != verified_cost` = 0 rows.
- **Concorde 0-based indexing.** `_extract_tour(..., zero_based=True)` for
  `solver == "concorde"` (`runner.py:198`, `113`, `118`) adds +1 before the
  TSPLIB check; a 0-based tour read 1-based would fail the permutation test and
  be rejected as `no_tour`/`invalid_tour`, never silently mis-costed. The
  `concorde` column in `validation.csv` passes on all 8 TSPLIB instances,
  including `att532` (27686) and `pr2392` (378032) — the `att` scaling rule and
  large n both exercised.
- **Concorde proofs.** `exact_optima.py:50-53` requires `status in ("ok",
  "over_budget")` **and** `verified_cost == reported`. `optima.json` shows
  `n_proven = 200/200`, no `proven=false`, no null optimum, a tour sha256 for
  every instance, `max_wall_s = 69.01` (inside the 300 s cap), `total 1612 s`.
  The `over_budget` acceptance is reachable in principle but **not** exercised
  here (max 69 s ≪ 300 s). PASS with the caveat below.
- **EAX-restart log parsing.** `runner.py:285-302` extracts the last
  `n <bestval>` block, breaks at `Successful/Unsuccessful/Total time:/bestval`,
  checks it is a 1…n permutation, and passes it through `check_tour` before
  writing a tour file. The stored log (`eax_instance-70_generation-101/b10_s1`)
  ends `Signal (15) received.` → `Total time: 9` → `201 9967692` → tour; the
  parsed 10 s wall `10.0037 s` and `verified_cost == reported == 9967692`
  agree.
- **Status ordering.** `no_tour` / `invalid_tour` / `ok` / `over_budget` are
  assigned in the right precedence (`_accept` sets `over_budget` only after
  verification succeeded; `killed_no_tour` only overrides `no_tour`).

### Caveats

- **C1 (moderate) — `over_budget` is mis-scored in the aggregates** (see F2):
  a verified-but-late tour is counted as a DNF in the optimal rate while the
  report says such cells are "excluded". 77 cells affected, all at 0.1/1 s.
- **C2 (minor) — Concorde's `proven` flag accepts `over_budget`**
  (`exact_optima.py:50`). With `budget = 300 s` and `max_wall = 69 s` no cell
  triggered it, and the tour equality is still checked, so the exactness claim
  stands; the code path is nevertheless the wrong default for an oracle.
- **C3 (minor) — `_extract_tour` heuristic** (`runner.py:109`): for EAX/Concorde
  it prefers the first block `[n, n ints]` whose sorted content is
  `range(0,n)` (Concorde) or `range(1,n+1)` (EAX). A block preceded by an
  unrelated integer equal to `n` would be skipped, not mis-read; correctness is
  preserved by `check_tour`, but a wrong-but-valid permutation is only caught by
  the cost comparison (`reported` vs `verified_cost`), which is done for
  Concorde only.

---

## 3. Leakage — **PASS**

- No `OPTIMUM`, `INITIAL_TOUR_FILE`, `CANDIDATE_FILE` or `INPUT_TOUR_FILE` key is
  written by the runner (`runner.py:233-245`). Across all 12 130 stored
  `run.par` files under `tsp/routes/r8_m2/data/`:
  `grep -rl "OPTIMUM =\|INITIAL_TOUR\|CANDIDATE_FILE\|INPUT_TOUR" ... | wc -l` → **0**.
  (LKH echoes `# OPTIMUM …` in its own log header, but that echo is not an input.)
- `eax-restart` is invoked with `optimum = -1` (`runner.py:276`), `eax-orig`
  receives no optimum (`runner.py:330`), `concorde` is run only by
  `exact_optima.py` (after the fact) and by the M1 correctness check.
- The authors' `Suffering_TSP/run` script, which passes `OPTIMUM = <tour cost>`,
  is not called (`data/raw/suffering/README.md:21-24`).
- `classify.py` reads only `campaign.jsonl` + `optima.json` and filters
  `if not o.get("proven"): continue` (`classify.py:82-84`). Classification is
  strictly post-hoc. The M1 crossover probe uses `eax_100_83` but reads no
  optimum (verified from `probe.par`; `published_optimum: null` in
  `m1_validation.json`).
- **Not verifiable:** that no solver opened `data/raw/suffering/Suffering_TSP/TOURS/`
  or `research/routes/R8M2/optima.json` at run time. The stored per-cell
  `solver.log` files contain no path to either (spot-checked), and the runners
  pass `cwd=<cell dir>`, but there is no syscall-level or strace evidence.
  Third-party solver internals (Concorde's `-s` seed, EAX's RNG) were not
  inspected.

---

## 4. Claims — **FAIL**

Verified by recomputing from `campaign.jsonl` + `optima.json` (`/tmp/r8aud/verify.py`)
and by rerunning `classify.py` into `/tmp`.

| claim (source) | status | evidence |
|---|---|---|
| `lkh3-multi` 10 s optimal 0.912 (INDEX §1.3/§1.5, M2 §3) | **SUPPORTED** | recompute: 912/1000; `classification_10s.json` identical to fresh rerun |
| `eax-restart` 10 s optimal 0.746 (M2 §3) | **SUPPORTED** | recompute: 746/1000 |
| family table 0.962 / 0.862 / 0.492 / 1.000 (M2 §3.3, INDEX §1.3) | **SUPPORTED** | 481/500, 431/500, 246/500, 500/500 |
| both-hard = 5, all `eax_*` at 10 s (INDEX §1.4, M2 §4) | **SUPPORTED** (the *set*); **report table wrong** — see K1 | `hard_instances_10s.txt` = `eax_70_101, eax_22_90, eax_55_91, eax_6_104, eax_91_105` |
| paired 10 s W244 / T673 / L83 (INDEX §4, M2 §4) | **SUPPORTED** | 1000 cells, 0 both-DNF, arithmetic consistent |
| "at 1 s there are 36" (INDEX §1.4, M2 §8.1) | **FALSE** | `classification_1s.json`: `both-hard = 41` (v1 = 36). INDEX §4 itself says 41. |
| "41 both-hard (39 `eax_*`, 2 `lkh_*`)" (M2 §4) | **FALSE** | 41 `eax_*`, **0** `lkh_*` (`Counter({'eax': 41})`) |
| 1 s paired W295 / T491 / L214 | **SUPPORTED** | `classification_1s.json` `paired` |
| 60 s: common-failure set **empty** (INDEX §1.6, M2 §6) | **SUPPORTED** on the committed subset | every one of the five is 5/5 for ≥ 1 arm (see `/tmp/r8aud/s60.py` output); subset is 25 instances only, as disclosed |
| 60 s: `eax_10_101`/`eax_11_109`/`eax_12_103`/`eax_70_101` "EAX 0.2, LKH 5/5" | **PARTLY FALSE** | EAX = **1/5** for all four (0.2 is a *rate* equal to 1/5, printed as "0.2"/"0.2 success" in a column headed nowhere else; M2 §6 says "(0.2 success)"). No numeric error, but "EAX-hard" is 1/5, not 0/5. |
| 60 s: `eax_6_104` EAX 0.6 (M2 §6 table) | **SUPPORTED** | EAX 3/5; LKH 5/5 |
| 60 s: `eax_91_105` EAX 0.8 (table) | **SUPPORTED** | EAX 4/5 |
| 60 s: "the other 12 instances … are both-easy at 60 s" | **SUPPORTED structurally**; composition slightly off (see K2) | 12 instances have both arms ≥ 0.8 |
| `CROSSOVER=EAX` fired in 113 / 3000 cells = 3.8 % (INDEX §1.5, M2 §3.1) | **SUPPORTED** (cell count); the **percentage mislabels the denominator** | `summary.md`: 113 cells with ≥ 1 `Crossover(`; also 674 total events, 452 cells with merges. 113/3000 = 3.77 %. |
| probe: 30 crossover events, population 3, 49 runs (M1 §3) | **SUPPORTED** | `probe.log`: 30 × `Crossover(`, 3 × `Population:`, 49 × `^Run `; `m1_validation.json` matches |
| 47/48 M1 cells pass (M1 §2) | **NOT SUPPORTED by the count** | `validation.csv` has 48 lines + header: 47 `True` and 1 `skipped` → 47 pass **out of 48 runnable-or-skipped**, i.e. 47/47 run cells pass and 1 is skipped. "47 of 48 … pass. The one non-pass is an intentional skip" is self-contradictory prose, not a numeric error. |
| M1 "8/8" per solver | **SUPPORTED** | lkh2/lkh3/lkh3-gen/eax-restart/concorde: 8 `True` each; eax-orig 7 `True` + 1 skipped |
| 60 s runs are 25 instances × 5 seeds × 2 arms = 250 | **SUPPORTED** | 125 + 125 ledger rows |

### K1 (blocking) — M2 §4 per-instance table does not match the committed classification

`research/routes/R8M2/REPORT.md:140-144` vs `classification_10s.md`
(= `classification_10s.json`, byte-identical to a fresh rerun):

| instance | REPORT.md §4 (LKH gap/succ, EAX gap/succ) | committed v2 | v1 |
|---|---|---|---|
| `eax_70_101` | 0.289 / 2/5, 0.289 / 0/5 | 0.289206 / **0**/5, **0.238697** / **1**/5 | 0.289/2/5, 0.289/0/5 |
| `eax_91_105` | 0.156 / 1/5, 0.155 / 0/5 | **0.0** / **3**/5, 0.155344 / **1**/5 | 0.156/1/5, 0.155/0/5 |
| `eax_22_90` | 0.101 / 1/5, 0.000 / **3**/5 | 0.100541 / 1/5, 0.0 / **4**/5 | 0.101/1/5, 0.0/3/5 |
| `eax_55_91` | 0.058 / 0/5, 0.000 / **3**/5 | 0.058088 / 0/5, 0.0 / **4**/5 | 0.058/0/5, 0.0/3/5 |
| `eax_6_104` | 0.000 / 3/5, 0.320 / 1/5 | 0.0 / 3/5, 0.31985 / 1/5 ✔ | same |

Four of five rows are transcribed from the **withdrawn v1** campaign (three
exactly, one — `eax_22_90`/`eax_55_91` — v1 with the EAX success count silently
bumped 3→4). The committed v2 values are available and differ materially
(`eax_70_101`: LKH 0/5, not 2/5). The INDEX headline "the five-instance set is
identical across v1 and v2" is true for the *set* (this is the only claim that
survives), but the report's quantitative description of that set is stale.

### K2 (moderate) — INDEX §1.6 / M2 §6 complementary-pair list is incomplete and double-counted

INDEX §1.6 lists 3 + 4 complementary pairs; M2 §6 lists the same 7 "primary"
pairs after "(0/5 seeds for LKH, 5/5 for EAX)" and "(0.2 success)". The full
60 s table (from the ledger, `/tmp/r8aud/s60.py`) shows **13** instances with an
arm ≤ 0.8, and two of the INDEX "primary" pairs are contradicted by the
table: `eax_55_91` is EAX 5/5 **and LKH 3/5** (it is LKH-hard, not both-hard at
60 s — correct in §6's class column, but INDEX §1.6 lumps it as "eax_*-family",
and §1.4 still says "All 5 at 10 s are `eax_*`", which is true but misleading
because at 60 s two of the five flip to LKH-hard). INDEX §1.6's claim that the
five 10 s co-hard instances "are solved reliably by at least one arm at 60 s" is
supported; its claim that `eax_55_91` is 5/5 for EAX is also supported, but it
says nothing about LKH's 3/5 and §8 of M2 counts "36 one-second co-hard
instances" against the committed 41.

### K3 (minor) — the 3.8 % crossover figure conflates two denominators

INDEX §1.5: "`CROSSOVER=EAX` executed in 113 of 3 000 `lkh3-gen` cells (3.8 %)". The
committed `summary.md` also reports 674 total `Crossover(` events over those
cells, so the natural per-event rate is 674 events / 3000 cells, while 113/3000
counts *cells with at least one event*, not executions. The cell-level reading
is defensible and is the one printed; the prose "executed in 113 … cells" should
say "executed at least once in". Not a numeric error.

---

## 5. Provenance — **PASS WITH CAVEAT**

- All five binaries' sha256 (full, not just 16 chars) are in
  `PROVENANCE.json:16,26,41,50,59`, together with tarball hashes
  (`:12,22,56`) and the exact build commands. `build_all.sh` re-verifies all
  three tarball hashes with `sha256sum -c` and is otherwise the same recipe as
  the recorded `build_command`s. The dataset tarball is committed with a
  matching sha256 (`data/raw/suffering/README.md:7`; verified
  `e51d2499…cfdcaf133`).
- The binaries and source trees are `.gitignore`d (consistent with the data
  policy), but `vendor/solvers/qsopt64/{qsopt.a,qsopt.h}` **are** committed and
  their hashes are recorded — so a rebuild from a clean clone plus the recorded
  tarballs is deterministic up to compiler version (gcc 13.3.0, recorded).
- **QSopt risk is disclosed** (`R8M1/REPORT.md:34-43`, `REPORT.md:132-134`,
  `M2/REPORT.md:240-243`, `FETCH.md`): the official archive 404s, no Wayback
  snapshot, the third-party `ashish-kb/qsopt@566843d` copy is used, ELF objects
  verified x86-64, archive hash recorded, `-no-pie` required. This is adequate
  disclosure for a provenance risk.
- **Caveats:**
  - `PROVENANCE.json` carries no top-level campaign spec: no value of
    `--workers`, the budget grid, the seed list, the core pool (8…23) or the
    60 s subset are recorded in a committed file; they must be reconstructed
    from `campaign.py` defaults + the ledger. The 60 s instance list is only
    reconstructible from superseded `*_v1` files or the raw ledger.
  - `dataset.suffering_tsp.sha256` is the string `"see data/raw/suffering/Suffering_TSP.tgz"`
    (`PROVENANCE.json:75`) — the hash lives in a README, not in the machine-readable
    provenance.
  - The 85 % factor and the `B + 0.15` tolerance are not recorded as provenance
    parameters anywhere except the code.
  - The ledger is self-reported JSON produced by the same code under audit; the
    audit confirms internal consistency and file-mtime agreement on spot-checked
    cells, not cryptographic integrity of the raw data.

---

## 6. Reproducibility — **PASS**

```
$ python3 -m py_compile tsp/routes/r8_common/runner.py tsp/routes/r8_m1/validate.py \
      tsp/routes/r8_m2/exact_optima.py tsp/routes/r8_m2/campaign.py tsp/routes/r8_m2/classify.py
(no output; exit 0)                # git status --short unchanged
```

```
# classify.py rerun with OUTDIR redirected to /tmp/r8aud/repro (committed file untouched)
$ .venv/bin/python /tmp/r8aud/repro.py     # --budget 10 --lkh-arm lkh3-multi --eax-arm eax-restart
| both-easy | 107 |
| lkh-hard/eax-easy | 19 |
| eax-hard/lkh-easy | 69 |
| both-hard | 5 |
Paired seed cells: LKH wins **244**, ties **673**, losses **83**
$ diff -q /tmp/r8aud/repro/classification_10s.json research/routes/R8M2/classification_10s.json  -> IDENTICAL
$ diff -q ... classification_10s.md                              -> IDENTICAL
$ diff -q ... hard_instances_10s.txt / easy_instances_10s.txt    -> IDENTICAL (both)
```

`summary.py` likewise regenerates `summary.md` byte-for-byte (redirected to
`/tmp/r8aud/summary.md`): `SUMMARY_REPRO_IDENTICAL`. Note this means the
mislabelled `over_budget` handling in F2 is *faithfully* reproduced, not a
transcription slip.

---

## Claims I could NOT verify from the committed artifacts

1. That the 0.85 CPU/wall factor was measured on the actual host (no
   calibration run, no log, no note).
2. That the campaign never exceeded 14 concurrent cells and never had two
   active cells on one core (the core-pool code is consistent with this, but
   no timeline/concurrency log was committed; `campaign.py:8-9` says "12",
   `REPORT.md:53` says "14 concurrent").
3. That no solver process ever opened `Suffering_TSP/TOURS/` or `optima.json`
   (no syscall trace; only parameter files and logs are auditable).
4. That the five binaries were built from the recorded commits on the recorded
   host (binary hashes are recorded, but binaries are not committed and I did
   not rebuild).
5. That the supplied LKH reference tours match the proven optimum on 199/199
   instances (M2 §1) — I did not re-verify the 199 tour files against
   `optima.json`; `lkh_91_91` having no file is stated but not shown by a
   committed command.
6. That Concorde's reported `Optimal Solution` came from a *proven* branch-and-bound
   termination rather than a timeout at 69 s (the `proven` predicate is
   `status ∈ {ok, over_budget}` ∧ equality, `exact_optima.py:50-53`; it does not
   inspect `bbnodes` or the "Optimal Solution" certificate line beyond that).
7. The v1 campaign's role: it is described as "core collisions", but the v1
   ledger (`campaign_v1_contended.jsonl`) is not committed and I did not audit
   it.
8. M1 wall-time table values (§2) were spot-checked against `validation.csv`
   (`eil51` lkh2 0.03 ✔, `pr1002` lkh3 4.27 ✔, `pr2392` lkh3 34.06 ✔); remaining
   cells not individually re-derived.

---

## Blocking issues

1. **F1 — unequal effective budget.** LKH arms run at ≤ 85 % of the wall budget
   (`runner.py:232-240`) and, when the population is enabled,
   additionally stop at the first found optimum (`StopAtOptimum` default 1,
   `SRC/LKHmain.c:166`); `eax-restart` runs 100 % and until SIGTERM. Nothing
   in the repository calibrates or documents the 0.85 factor. Every LKH-vs-EAX
   comparative claim inherits this bias, in both directions (some LKH cells use
   < 5 % of the budget).
2. **K1 — M2 §4 per-instance table contradicts the committed v2
   classification** for 4 of 5 both-hard instances (values copied from the
   withdrawn v1). The committed CSV/MD/JSON are correct and reproducible; the
   report text is not.
3. **F2 — `over_budget` cells counted in the optimal-rate denominator**, contrary
   to INDEX §3 and M2 §2; 77 cells at 0.1 s and 1 s are affected (`lkh3-multi`
   1 s: 72.2 % all-cells vs 77.8 % non-over-budget).

Non-blocking but must be corrected before citing: M2 §4 "39 eax_* / 2 lkh_*"
(actual 41/0), INDEX §1.4 "at 1 s there are 36" (actual 41), M2 §8 "36
one-second co-hard instances" (actual 41), F3 "one cell = one budget" (202
`ok` LKH cells ran past `B + 0.15`, up to `B + 0.5`), and K3's "executed in 113
cells" reading.
