# S1 — HANDOFF (Round 6)

- **Route:** S1 (instance structure) · **from:** s1-features · **date:** 2026-12-04
- Read with `REPORT.md`, `research/features/TAXONOMY_ROUND6.md`,
  `research/features/TABLE_ROUND6.md`, `research/routes/S1/NOTES.md`.

## 1. State

Everything in the brief is delivered and measured. **Nothing is committed**
(the Lead commits at the block boundary). No LKH run was made.

| item | state |
|---|---|
| `tsp/features/extract.py` | 44 features, `FEATURES` registry, CLI (`--tsp/--out/--selftest/--list`), `--selftest` **95/95** |
| `tsp/features/synth.py` | 11 generators, `GEN_VERSION = s1-synth-1.0.0`, TSPLIB writer, `--manifest`, `--selftest` **51/51** |
| `research/routes/S1/measure.py` | the one regeneration command; 179 rows in ~35 s |
| taxonomy / table / 14 records / report | written |
| raw data | `research/routes/S1/data/` (git-ignored: `features.json`, `synth/`) |

`research/routes/S1/` is in **this route's write scope** but was not in
`.gitignore`; I appended `research/routes/S1/data/` to `.gitignore` so the raw
JSON stays out of git (charter §1b). Revert that line if the Lead prefers a
different location.

## 2. Run it

```bash
.venv/bin/python -m tsp.features.extract --selftest     # 95/95
.venv/bin/python -m tsp.features.synth --selftest       # 51/51
OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all   # 179 rows, ~35 s
.venv/bin/python -m tsp.features.extract --list         # registry by family
.venv/bin/python -m tsp.features.extract --tsp data/raw/tsplib/instances/a280.tsp --out /tmp/a280.json
```

`measure.py --tsplib/--harness/--synth` run the groups separately.
`extract.py --classes A` restricts to the cheap ones; `--include-d` adds the
class-D `spec_k_hi` (not run anywhere so far).

## 3. Traps that will bite the next person

1. **`Ctx` normalises coordinates by the diameter.** Every radius passed to
   `_ripley_factor_counts` / `query_ball_point` must be in `ctx.Y` units. Mixing
   raw and normalised units gave plausible wrong answers for ~20 min.
2. **`query_ball_point(..., return_length=True)` includes the query point** on
   this scipy (1.18.1) build for self-queries. The contract is pinned by a
   brute-force check in `--selftest` — **rerun it after any scipy upgrade**.
3. **`@_register` returns a wrapper**, not the `Feature`. In-module calls like
   `mst_weights(ctx)` work; calling `mst_cv(ctx)` by accident returns a
   `Feature` object (and `max(k, 0)` on it does not raise).
4. **Fixtures whose truth is implementation-defined** (cKDTree tie-breaking,
   Qhull collinear ties) are **bands** with a reason. A fixture edited to match
   the code without such a note is a bug. Several of my "hand-computed" values
   were wrong, not the code.
5. **`gridchain` must use `scale = 1`.** At `scale ≥ 2` neighbouring blocks
   overlap in our writer (degrees 1–2 appear). The verified scale-1 construction
   gives 24X intra-block unit edges and 2(X−1) seam edges at rows y = 2,3.
6. **`occ_slot_ratio` is n-dependent for clustered sets** (0.355 at n=1000 →
   0.688 at n=20000). Never use a fixed threshold across n.

## 4. Open questions (ordered by value)

1. **Does the taxonomy predict solver behaviour?** Nothing here does. The only
   test that makes it operational is TAXONOMY §6: same harness, equal budget,
   `INIT`/`CAND`/`DECOMP` variants per class, dev split only. This needs LKH
   runs and belongs to block 2.
2. **Run `spec_k_hi`** (`--include-d`) on the clustered/hierarchical/mixed
   cells: `hierarchical` is the one class with **no** A/A∪B separator and this is
   the route to one.
3. **Replace `occ_hole_frac`** with a class-C α-shape hole count; the grid
   version never fires at n ≈ 1000.
4. **Make `occ_slot_ratio` n-free** by normalising against a matched-n Poisson
   reference rather than a threshold. That would turn it from a table lookup
   into a genuine class-A clustered detector.
5. Revisit `uni_ripley_L*` at radii chosen relative to the cluster scale (the
   current radii make it dominated by `1/r`).

## 5. Claims NOT verified by this route (do not inherit as facts)

- `[LIT-UNVERIFIED]` GridS/regex lattice classification; Yao's kNN-contains-MST;
  Goldreich–Ron best-pair. No source fetched this session.
- All solver-module expectations are `[HYP]`; no LKH run was made.
- No claim that any structure class predicts performance.
- `uni_ripley_L*` and `occ_hole_frac` are **negatives**: measured, but not
  diagnostic. See `F6-S1-006` and `F6-S1-005` before using them.
- The nearest-prototype confusion table is 13 instances; it is weak evidence.
  The 45-row synthetic sweep is the real evidence.

## 6. Files written by this route

```
tsp/features/__init__.py
tsp/features/extract.py
tsp/features/synth.py
research/routes/S1/NOTES.md
research/routes/S1/measure.py
research/routes/S1/REPORT.md
research/routes/S1/HANDOFF.md
research/features/TAXONOMY_ROUND6.md
research/features/TABLE_ROUND6.md
research/features/F6-S1-001-geo.md   … F6-S1-014-xray.md
.gitignore                            (+1 line: research/routes/S1/data/)
research/routes/S1/data/              (git-ignored raw JSON + synthetic instances)
```
