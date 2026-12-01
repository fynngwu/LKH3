# blocklns — exact block large-neighbourhood search (route R2)

**STATUS: AUXILIARY tool (demoted by the 2026-12-01 programme pivot).** It was
built as the R2 primal-improvement route; the programme turned mathematics-first,
so its role is now the *instrument* for segment-level local-optimality studies
of near-optimal tours. It is kept stable and reusable by other routes.

Single-threaded, deterministic C++17. It takes a TSP tour, cuts it into
contiguous segments of `m` nodes, and **exactly** re-optimises each segment with
a Held–Karp DP (`O(2^m m^2)`); improvements are accepted and passes repeat with
different cuts until a pass finds nothing.

## Build & correctness

```bash
cd tsp/solvers/blocklns && make          # -> bin/blocklns
./bin/blocklns --selftest                # DP vs brute force, pipelines, m<=10
```

`--selftest` runs deterministic synthetic tests (no files): Held–Karp against
brute-force permutation enumeration for `m=3..10`, plus full-pipeline sanity
(valid permutation, cost never increases, accounting exact). It must print
`{"selftest":true,"ok":true,...}` and exit 0. `--verify` additionally performs
per-run checks on the real instance: output tour is a permutation, length equals
an independent recomputation, `initial_cost - final_cost == gain`, and the DP
result on random windows matches brute force (`m<=9`). Exit code 2 on failure.

## Usage

```bash
./bin/blocklns --instance I.tsp --tour T.tour --out O.tour \
    --m 14 --passes 3 \
    [--cut-rule uniform|weak|random] [--window-mode fixed_outside|fixed_inside] \
    [--seed 1] [--overlap 0] [--max-ms 0] [--accept-eq] \
    [--segments-out F] [--stats-out F] [--verify]
```

* `--passes P`: maximum passes; `0` = iterate until a pass yields no strict
  improvement (cap 200). A pass with zero gain ends the run (`converged=true`).
* `--cut-rule uniform` (default): disjoint blocks of `m` tour nodes, random
  offset per pass. `weak`: blocks greedily selected (non-overlapping) to cover
  the most expensive windows — the window path cost `p→w_s..w_{s+m-1}→q` is the
  score. `random`: same greedy selection from a random start order (control).
* `--window-mode fixed_outside` (default, stronger): the two tour neighbours
  `p = w_{s-1}` and `q = w_{s+m}` are fixed endpoints; the DP finds the shortest
  Hamiltonian path `p → {w_s..w_{s+m-1}} → q`, so both boundary edges may change.
  `fixed_inside`: keeps `w_s` and `w_{s+m-1}` fixed and re-orders the `m-2`
  interior nodes (classic fixed-endpoint segment DP).
* `--overlap K`: stride `m-K` (overlapping windows, more work).
* `--accept-eq`: apply equal-cost reorderings (plateau moves; can cycle, bounded
  by passes).
* `--max-ms`: wall cap on the optimisation loop; `truncated=true` if hit.

Output: one JSON line on stdout (and optionally `--stats-out`). Key fields:
`instance,n,m,window_mode,cut_rule,seed,passes_run,converged,initial_cost,
final_cost,gain,gain_ppm,improvements,windows_evaluated,dp_size,dp_nodes,
dp_transitions,ms,ms_total,passes[]`, plus `verify{}` when requested.

`--segments-out` writes one CSV row per evaluated window:
`pass,start,old_path,new_path,gain,improved,max_edge,mean_edge,n_edges` — this
is the per-segment data used for the segment-level statistics
(improvable fraction, gain distribution, relation to boundary/internal edge
lengths).

## Limits / caveats

* DP state `2^m * m` int32 (`dp`) + `2^m * m` uint8 (`parent`): ~24 MB at
  `m=18`, ~50 MB at `m=19`; practical ceiling `m<=19` (asserted by clamping and
  documented here). `m >= n-2` is clamped (`m_clamped=true`).
* Cost: `m(m-1)2^{m-2}` transition updates per window. Measured (single core,
  3 concurrent max): ~2.4 ms/window at `m=14`, ~6 ms at `m=16` (5.3×), ~149 ms
  at `m=18` (26.6×) for a 2392-node instance; a full pass therefore costs
  `n/m` windows.
* Distances: TSPLIB EUC_2D (nint), CEIL_2D, ATT; EUC_2D is what all dev/test
  instances use. Tour files are TSPLIB `TOUR_SECTION` (1-based, `-1`/`EOF`).
* Strictly improving moves only (unless `--accept-eq`), so a run always
  terminates and never increases tour length; equal-cost plateaus are not
  explored by default.

## Measured use (R2, 2026-12-01)

Experiments: `tsp/runs/blocklns/scripts/` (`gen_lkh_inputs.py`,
`run_blocklns_sweep.py`, `analyze_r2.py`); inputs, cells and results under
`tsp/runs/blocklns/`. Findings: `research/findings/F2-*.md`, notebook
`research/notes/r2-block-lns.md`.

Headline: on 60 s LKH-3 tours of dev instances (n=2392..5000) the tours were
found to be **segment-optimal for every m in {10,12,14,16,18}** (zero improvable
windows, gain 0 ppm): exact block re-optimisation finds nothing that LKH-3's
heuristic 5-opt leaves behind on these near-optimal tours. On deliberately
suboptimal short-budget LKH tours the same operator does find gains, which
concentrate on windows containing long edges — see notebook for numbers.
