# TSPLIB case library — sources, validation and research use

Status: **partial checkpoint** (2026-12-01T09:23:52Z); see
`data/raw/tsplib/README.md` § Gaps and `research/routes/DATA/HANDOFF.md`.
Task-7 deliverable; owner DATA route.

## 1. Sources (all probed 2026-12-01)

| what | source | coverage |
|---|---|---|
| instances | `https://github.com/mastqe/tsplib` (raw master/<name>.tsp) | 111/111 symmetric TSPLIB |
| optimal values | Wayback snapshot `20120121114754` of Reinelt's `comopt.ifi.uni-heidelberg.de/software/TSPLIB95/STSP.html`; corroborated by mastqe `solutions` | 111/111 |
| optimal tour | `https://www.math.uwaterloo.ca/tsp/pla85900/data/pla85900_opt.tour` (Concorde) | 1 (pla85900) |
| good published tour | `https://www.math.uwaterloo.ca/tsp/d18512/d18512.tour` (645244, +6 of optimum) | 1 (d18512) |
| other reference tours | LKH-3.0.6 generated, single core 23, provenance in `generation_ledger.json` | 17 |

Dead: Heidelberg TSPLIB95 host, iwr.uni-heidelberg.de, elib.zib.de, tsp.gatech.edu.
Wayback has **no** archived `.opt.tour` files from the Heidelberg tree, so
published per-instance optimal tours are not recoverable from mirrors found so
far; `pla85900`'s official optimal tour was the only one obtainable. LKH-3
generated tours whose recomputed length equals the published optimum are
certified optimal *by length equality* (documented per tour in INDEX.json).

## 2. Validation evidence

- 111/111 parse with two independent parsers: Lead-extended `tsp/harness.py`
  and `tsp/analysis/tsplib/tsplib_lib.py` (own TSPLIB95 implementation).
- DIMENSION == coordinate count for all coordinate instances; EXPLICIT matrices
  size-checked against all 9 TSPLIB edge-weight formats.
- GEO/ATT/EXPLICIT semantics validated by LKH-3 reproducing published optima:
  gr96=55209, ulysses16=6859, ulysses22=7013, att48=10628, att532=27686,
  si175=21407, pa561=2763, gr17=2085, gr21=2707, gr24=1272, fri26=937,
  hk48=11461, brazil58=25395, brg180=1950.
- Every tour file present is verified: permutation of 1..n, two independent
  length recomputations agree, and agree with the file header length.
  Trust `INDEX.json.verified`; unverified bulk data are not included.
- The 10 legacy programme instances (eil101 629, pr1002 259045, pr2392 378032,
  att532 27686, vm1084 239297, pcb3038 137694, fnl4461 182566, rl5915 565530,
  pla7397 23260728, brd14051 469385) are used as cross-checks; completed
  re-generations reproduce the listed values exactly.

## 3. What is proven optimal vs merely good

- **Published optimum known for all 111** (table above); 0 invented values.
- **Verified optimal reference tour: 18** (a280, ali535, att48, att532, bayg29, bays29, berlin52, bier127, brazil58, brg180, burma14, ch130, ch150, d1291, eil51, gr96, pa561, pla85900).
- Generous reference tours not proven optimal: 1 published (d18512, +6) and
  0 LKH-generated at this checkpoint.
- The remaining 92 instances have a published optimal **value** but
  no reference tour yet (generation interrupted); see Gaps.

## 4. Per-class counts (this checkpoint)

| size_class | instances | has tour | tour == published optimum |
|---|---|---|---|
| small_exact | 58 | 13 | 13 |
| medium | 40 | 4 | 4 |
| large | 11 | 1 | 0 |
| xl | 2 | 1 | 1 |
| **total** | **111** | **19** | **18** |

Edge-weight types: `{"EUC_2D": 78, "GEO": 10, "ATT": 2, "EXPLICIT": 17, "CEIL_2D": 4}`.
Size classes: small_exact n<=300 (58), medium 300<n<=3000 (40), large
3000<n<=20000 (11), xl n>20000 (2: pla33810, pla85900).

## 5. Recommended research subsets

- **Exact ground-truth small set (math research, local optima, enumeration)**:
  all 58 `small_exact` instances — every one has a published optimum; after the
  pipeline resumes each will have an optimal tour; good for Held–Karp/DP
  calibration (n<=26: fri26, gr17, gr21, gr24, burma14, ulysses16/22,
  dantzig42? n=42 too big for exact DP), backbone/local-optimum statistics.
- **Structured medium set**: `drilling` class (d198, d493, d657, d1291, d1655,
  d2103, fl417, fl1400, fl1577, a280, p654, pcb442/1173/3038, u159…u2319)
  — clustered/strip structure for block-LNS and structural laws.
- **Geographic set**: 10 GEO instances (ulysses16/22, burma14, gr96/137/202/229/
  431/666, ali535) — real-world coordinates, non-uniform density.
- **Explicit-matrix set**: brg180, si175/535/1032, gr120, pa561, si1032,
  bayg29, bays29, brazil58, dantzig42, fri26, gr17/21/24/48, hk48, swiss42 —
  non-Euclidean/general symmetric TSP; useful to test whether structural
  findings depend on Euclidean geometry (Program §Evidence 4).
- **Grid / random / clustered controls**: rat99/195/575/783 ("rattled grid"),
  kroA/B/C/D/E (EUC_2D random), rd100/400 (random), dsj1000 (cluster random),
  pla* (VLSI), pcb* (drilling), u*/d*/fl* (drilling).
- **Large/xl scale studies**: brd14051, d15112, d18512, rl11849, usa13509,
  pla7397/33810/85900 — but only `pla85900` has an official optimal tour
  (142382641); `d18512` has a published +6 tour. Keep out of timing test splits.

## 6. Math-research usage (per joint protocol)

```python
import json, tsp.harness as h
idx = {e["name"]: e for e in json.load(open("data/raw/tsplib/INDEX.json"))["instances"]}
e = idx["gr666"]
inst = h.parse_tsplib("data/raw/tsplib/instances/gr666.tsp")   # GEO-aware
tour = h.read_tour(e["tour_file"])
ok, L, note = h.check_tour(inst, tour)        # exact objective, permutation check
assert ok and L == e["tour_length"]
# reference value for gap only (never feed to a solver under study):
e["optimum"], e["optimum_source"], e["tour_optimal"]
```
- Use `optimum` only for **reporting** (PROGRAM.md rule); solvers must not read
  reference tours/values (MATHEMATICS_PROGRAM §Evidence 5).
- For exact-object claims prefer n<=26 instances where held–karp is feasible;
  for n<=300 use published optimum as ground truth (no exact solver needed).
- Statistical ensembles: 40 medium + 11 large EUC instances give a size ladder
  for scaling laws; `pla85900` official optimal tour is the only true optimum at
  xl scale available here.

## 7. Gaps and risks

- 92/111 reference tours missing at checkpoint (generation
  interrupted); resume command in README/HANDOFF. No silent holes: INDEX.json
  has `tour_file: null` exactly for these.
- Published `.opt.tour` files could not be recovered; optimality of LKH tours
  rests on length equality with the published value (sound, but not a published
  tour). If a future session finds a `.opt.tour` mirror, replace and re-verify.
- mastqe mirror is a third-party copy of TSPLIB95; structural validation and
  optimum reproductions are strong but not a byte-identical provenance check
  against Heidelberg files (host dead).
- `dsj1000` variant caveat: file is CEIL_2D (optimum 18660188), not the EUC_2D
  18659688 variant; documented in INDEX.json.
- No optimal tour for `d18512` (best here: published 645244, +6), none for other
  large/xl instances except pla85900.
