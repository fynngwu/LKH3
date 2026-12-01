# HANDOFF — MA (Graph theory & combinatorics of TSP tours)

**Status:** continue
**Generation:** successor of `ma-correction` (stopped early) → `route-ma` round 3 (2026-12-02, ~2 h)
**Last updated:** 2026-12-02
**Context trigger:** round 3 delivered STEP 1 (all 8 correction records) and STEP 2 (L-MA-003
threshold table with exact certificates), plus a **second-pass correction of `2^{z(D)}`** that
invalidated a claim in D-MA-001 and X-MA-001. STEP 3 (superposition) is **not** finished.

## Current mathematical problem

The M-A route is now consistent after two correction passes. The corrected picture:

1. `D = T△T'` is Eulerian with `deg_D(v) = 4 − 2m(v) ∈ {0,2,4}`; its parts are alternating
   closed **trails**, not vertex-disjoint cycles (D-MA-001 corrected).
2. `#transition systems = 2^{z(D)}`; `#distinct decompositions ≤ 2^{z(D)}` and **not a function
   of `z` alone** — `z=1` gives **1**, and `z ≥ 2` gives fewer than `2^z` in general. This is the
   second-pass correction (see below).
3. Move families must be named: `N_2 = N^2 ⊂ N_3 ⊆ N_trail`, `N^k ⊆ N_cyc ⊆ N_trail`, and
   **`N_3 ⊄ N_cyc`** (X-MA-001).
4. The threshold table (L-MA-003) is now the central object, and it is *small*: 3-opt is exact
   up to `n = 5`, fails at `n = 6`; strict cycle exchange fails from `n = 5`.

## Established results (trustworthy — all recomputed this round)

- **D-MA-001 (corrected twice).** Degree formula; alternating-trail decomposition; `#TS = 2^{z(D)}`
  vs `#decompositions`; `|T\T'| = |D|/2`. Verified by `altstruct.py --table 7`.
- **D-MA-002 (corrected).** `N_3 ⊄ N_cyc`; the trail vs strict-cycle distinction.
- **L-MA-001 (re-audited).** Gain additivity holds for *any* decomposition; per-piece gains are
  not invariant across decompositions (but vacuous at `z(D) = 1`, where the partition is forced).
- **L-MA-002 — REFUTED** (all three clauses). Superseded by L-MA-003.
- **L-MA-003 — the threshold table** (normalisation `Σ_e c_e = 1`):

  | `n` | family | δ* non-metric | δ* metric |
  |---:|---|---:|---:|
  | 4 | all | vacuous | vacuous |
  | 5 | `N_2 = N^2 = N_cyc` | **1/3** | **1/9** |
  | 5 | `N_k`, `k ≥ 3` | 0 (certified) | 0 (certified) |
  | 5,6,7 | `N_trail` | vacuous (all tours) | vacuous |
  | 6 | `N_2` | 1/4 | 2/17 |
  | 6 | `N_3` | 1/6 | 1/16 |
  | 6 | `N^3` (genuine) | 2/5 | 4/25 |
  | 6 | `N_cyc` | 1/5 | 2/21 |
  | 6 | `N_4` and `k ≥ 4` | 0 (certified) | 0 (certified) |

  **Headline: 3-opt-local ⇒ optimal for `n ≤ 5`, for every symmetric cost matrix, no metric
  assumption.** 3-opt first fails at `n = 6` (ratio 1/6). 4-opt is exact at `n = 6`.
- **X-MA-001 (repaired).** Still the minimal 2-opt-local *and* strict-`N_cyc`-local non-optimal
  metric instance. Its "two decompositions" claim is **withdrawn** (one decomposition).
- **DR-MA-001 — VOID.** **C-MA-001, C-MA-002 — superseded.** **O-MA-001 — rewritten.**

## The second-pass correction (most important thing in this file)

`2^{z(D)}` counts **transition systems**, not decompositions. Reversing a closed trail gives the
same trail, so swapping the pairing at a lone degree-4 vertex changes nothing.

- `research/audits/artifacts-v2/ext1-five-point.py` **line 124 hardcodes** the two strings
  `["0-4-2-1-3-2-0", "0-4-2-3-1-2-0"]`; they are one trail in two directions.
- `altcycle.canonical_trail` canonicalises only up to rotation (about the minimum vertex), not up
  to reversal, so `altcycle.decompositions` over-counts.
- **Smallest genuine non-uniqueness: `n = 6`, `T = (0,1,2,3,4,5)`, `T* = (0,1,3,5,4,2)`**,
  `z(D) = 2`, 4 transition systems, **2** decompositions (one 8-trail; one pair of 4-gons).

`altcycle.py --selftest` still passes because it checks `len(set(decs)) == 2**z`, which holds
under its over-counting convention. **Do not treat that selftest as evidence for the
decomposition count.**

## Known counterexamples and failed methods

- X-MA-001; the `(6, N_3)` witness; padding (§5 of L-MA-003).
- **`lpthresh.py`** uses a slack-based normalisation and is **not comparable** with L-MA-003's
  table (values differ by a constant factor per row). `lpthresh.py --selftest` also still
  asserts the old, now-known-false numbers. **Superseded by `exactlp.py`.**
- **`superpose.py`** was written this round, found buggy (decomposition walk + LP signs) and
  **deleted**. Do not cite it. `altstruct.py` replaces its decomposition logic.

## Main mathematical obstacle

**STEP 3 — the superposition obstruction — is open.** The question: can two negative-gain
alternating exchanges coexist while every single connected exchange is non-negative?

What is settled:
- If two legal pieces `P1, P2` with disjoint supports are both legal *and* `P1 ∪ P2` is legal,
  then `g(P1 ∪ P2) = g(P1) + g(P2) ≥ 0`. So an obstruction **needs a non-legal union**.
- At `z(D) = 1` there is one decomposition ⇒ no superposition is possible there.
- The first multi-decomposition instance (`n = 6`, above) was tested with the 2-opt, strict
  `N_cyc`, and `N_trail(k ≤ 3)` neighbourhoods: `δ* = 0` in all three. **It is not a
  superposition witness.** An exhaustive 2-opt scan over all far tours at `n = 6` also gave 0.

## Next concrete steps (ordered, small, each persists a file)

1. **Finish STEP 3.** Write the LP over the `|D|` costs of a combinatorial type with the
   constraint set = *all* legal single moves over *all* decompositions of `D` (use
   `altstruct.enumerate_structure` to get them), and scan types at `z(D) = 2, 3, 4`. Decide
   existence; if it exists, emit the integer matrix + brute-force verification as X-MA-002.
   If it does not exist at `z ≤ 4`, record that with the certificate.
2. **Fix `lpthresh.py`** or retire it: its selftest asserts values that disagree with
   L-MA-003, and the two normalisations must not be mixed. Cheapest correct action is to make
   `--selftest` delegate to `exactlp.py`.
3. **Fix `altcycle.decompositions`** to dedupe up to direction reversal (`canonical_trail`
   should also take the reversed rotation), then re-run its selftest; it will then assert
   `#decompositions ≤ 2^z` rather than `= 2^z`.
4. **δ*(7, X)** exact values: needs an exact two-phase rational simplex (float→rational loses
   the optimum at degenerate faces, see STATE.md).
5. **`INDEX.md` / `registry.md` rows** for D-MA-001, D-MA-002, L-MA-002, L-MA-003, X-MA-001,
   C-MA-001, C-MA-002, DR-MA-001, O-MA-001 — **not done this round**.

## Exact position / gaps

- L-MA-003's `k = 4` combinatorics (Lemma D) is a **sketch**; the `(6, N_4)` row rests on the
  exact Farkas certificate for every far tour, not on a complete case analysis. Stated in the
  record's Status/Strength.
- The `(5, N_3)` exactness is *proved* but partly trivially (`N_3(5)` = all tours).
- X-MA-001's metric-but-not-Euclidean argument is numerical (Schoenberg eigenvalues).

## Must-read files and code

- `research/counterexamples/X-MA-001-*.md` — the minimal witness (repaired).
- `research/lemmas/L-MA-003-*.md` — the threshold table (the central result).
- `research/definitions/D-MA-001-*.md` — **read `Correction history 2` first**.
- `tsp/routes/ma_graph/altstruct.py` — correct decomposition counting (**use this**).
- `tsp/routes/ma_graph/exactlp.py` — exact rational LP + Farkas certificates + brute force.
- `tsp/routes/ma_graph/repro_ext1.py` — independent reproduction of X-MA-001.
- `tsp/routes/ma_graph/altcycle.py` — still useful, but its decomposition count is wrong.
- `tsp/routes/ma_graph/lpthresh.py` — **superseded**, wrong normalisation.

## Running experiments / resume

None running; no partial compute state. Reproduce everything with:
```
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altstruct.py --selftest
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altstruct.py --table 7
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --selftest
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --grid4to6
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/repro_ext1.py --repro
```

## Resource/coordination notes

Pinned `taskset -c 8`; ≤2 processes; ~3 GB. Write scope: `tsp/routes/ma_graph/**`,
`research/notes/ma-*`, `research/routes/MA/**`, `*-MA-*` KB records. `research/routes/MA/STATE.md`
holds the running state, including the second-pass correction in full.

## Recommendation to successor

**Do STEP 3 first** (it is the only genuinely open mathematics left in this route) but read
`STATE.md` before touching any decomposition code — the whole point of this round is that
counting alternating trails correctly is harder than it looks. Then fix `altcycle` and
`lpthresh` so the repo has no self-contradicting scripts. Do not re-derive the threshold table;
it is done, and its certificates are on disk.
