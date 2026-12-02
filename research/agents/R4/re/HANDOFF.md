# HANDOFF — Route RE (reverse engineering of reference solutions), Round 4

- **Route:** RE (MF-07 reference-solution reverse engineering)
- **Owner:** re (Round-4 block 1) → successor
- **Date:** 2026-12-02 19:30
- **Status:** block ends at ~90 % context. Instruments work; three KB findings written;
  Q3 (repair-path predictability) and the mechanism run are **not** done.
- **Read first:** `research/agents/R4/re/REPORT.md`, then
  `D4-RE-001`, `L4-RE-001`, `E4-RE-001`, `E4-RE-002`, `ALG4-RE-001`, `F4-RE-001..003`.

## 1. Current question (unchanged by this block)

What structure do optimal / near-optimal tours have that a local search can recognise —
(a) segment/ladder stability, (b) symmetric-difference decomposition, (c) the repair path.

## 2. Confirmed facts (with grade)

1. [PROVEN, L4-RE-001] `FB_k ⇒ FO_k` for the same window; `FO_n ⇔ FB_n ⇔ optimal`; no k < n
   implication in either direction.
2. [PROVEN, L4-RE-001(iii)] A tour 984 ppm above optimum (d1291, 60 s s2) is **FO-stable on all
   6 455 windows at k = 8,10,12,14,16**, and also FB-stable in the windows covering its defect.
   ⇒ **No k-window exact search (R2, or a naive "polish the best tour every X trials") can move a
   converged LKH tour.** This is the *explanation* of R2's 0 ppm, not a repetition of it.
3. [PROVEN by exhaustive enumeration of the X-MA-001 instance] "every window of size ≤ n−1 is
   segment optimal" is compatible with a 16.7 % gap (n = 5). ⇒ segment stability is not a
   certificate of global optimality at any k < n.
4. [EMPIRICAL, E4-RE-001] fixed-outside improvable windows: **0** in 41 cells / > 40 000 windows.
   Free-boundary instability: d1291 optimum 8.4 % (pooled k=8..16) vs 60 s 13.5 %, 1 s 16.9 % —
   monotone *within* instance; but pr1002's optimum is 39.8 % and fl1400 40.5 % ⇒ **the fraction is
   an instance property; use only as a within-instance rank / target**.
5. [EMPIRICAL, E4-RE-002] Repair-path decomposition has three regimes: (i) 3–6 small-gain cycles
   (d1291 10 s → opt: k=75, z=5, gains −102−79−29−6); (ii) ONE 38-vertex alternating structure
   carrying 92 % of the gap (3 s → 60 s, same basin); (iii) degenerate plateau (fl1400: k=298–478
   at 11–14 units of gap, best trail gain 5).
6. [EMPIRICAL, calibration] pr1002 = optimum at 2 s (both seeds): useless for gap questions.
   nrw1379 seed 1 is stuck at +88 ppm (5 units) at every budget; fl1400 plateaus at 1 838–2 534 ppm.

## 3. Instruments (use, do not rebuild)

| path | what | notes |
|---|---|---|
| `tsp/routes/r4_re/kwindow_dp.c` | C exact k-window DP (FO, FB, in-window max 2-opt) | `cc -O3 -march=native`; **1.4 s / 1 291 windows at k=11**; k ≤ 18 |
| `tsp/routes/r4_re/query_dp.py` | driver `segment_stats(D, tour, k)` | independent validation vs `kwin.py` |
| `tsp/routes/r4_re/kwin.py` | numpy Held–Karp (brute-force validated, slow) | reference implementation |
| `tsp/routes/r4_re/exp_q1.py` | Q1 experiment (all windows, append JSONL) | `--inst --tours --k --out` |
| `tsp/routes/r4_re/ensemble.py` | pairwise diffs, cycle gains, backbone | `diff_structure`, `cycle_gains` |
| `tsp/routes/r4_re/gen_tours.py` | LKH tours per budget/seed | `data/tours/<inst>/<B>s_seed<s>/` |
| `tsp/routes/r4_re/greedy_kick.py` | double-bridge damage ladder | damage 7 000–150 000 ppm |
| `tsp/routes/r4_re/climb.py` | 2-opt/Or-opt descent for *weak* local optima | **BUGGY** — see §6 |

Data: `tsp/routes/r4_re/data/raw/q1.jsonl`, `q1_multi.jsonl`; tours under `data/tours/`.
`tsp/mathtools/{tourio,altstruct}` are reliable; altstruct needs `costs=` for trail gains.

## 4. Falsified / dead

- **R2's fixed-outside exact LNS as a quality lever** — not re-run; *proved* empty on converged
  tours (L4-RE-001(iii)) and empirically 0 on 41 cells. Do not retry in that form.
- **"Optimal tours are segment-stable at a higher absolute rate"** (cross-instance): refuted
  (pr1002 optimum 39.8 % > nrw1379/fl1400 LKH tours).
- **"pr1002 is a useful gap instance"**: refuted (LKH optimal at 2 s).
- A z=3 symmetric-difference case: counting "number of alternating cycles" without stating the
  transition system is meaningless (2^z decompositions) — see E4-RE-002 §Derivation pitfall.

## 5. Open / next questions (ordered)

1. **Q3 repair-path predictability** (not started): for each LKH local optimum, enumerate the
   alternating cycles of `D = LKH Δ (better tour)` and label each *candidate* improving structure
   from the local state alone (max edge length in the cycle, z, cycle length in tour positions,
   window FB gain, cycle-vertex density) — can a model rank the ones that appear in the true repair
   path? Predicted from E4-RE-002: the informative variable is the *window* FB gain, not the cycle.
2. **Per-instance CIs** for Q1 (bootstrap over windows, paired by window across tours; the
   per-instance sample is n windows, independent across instances — stratify, never pool).
3. **A correct weak-local-optimum generator** (§6) so the gap ladder need not rely on LKH budgets.
4. Ladder/backbone: compute `θ`-backbone over an ensemble of LKH tours per instance (the code is in
   `ensemble.backbone`, never executed in this block).

## 6. The `climb.py` bug (exact symptom, for the successor)

`two_opt_descent` on a 60-vertex slice of d1291 executes a move that changes no cost
(claimed gain 464 = `d(16,27)+d(15,31)−d(16,15)−d(27,31)`), while the *same* arithmetic on the same
matrix reproduces 464 in isolation, and `D[t, np.roll(t,-1)].sum()` differs from a triangle-sum of
**9** terms (265+290−265−290 = 0) whereas 4 pairwise terms give 464 (279+290−25−80). This means the
`D[t, np.roll(t,-1)]` vector sum is **not** the sum of the 60 tour edges in that state; the
successor vector is inconsistent with the position array at that moment. A likely cause is that the
mutation and the arrays `s/pos` are out of step after the wrap branch (the `t = t[::-1]` path).
**Recommended fix:** assert after *every* move that `D[t, np.roll(t,-1)].sum()` decreased by exactly
the claimed gain, in a debug build, and bisect with `CLIMB` traces on the n=60 case
(`knn=10`, seed 0, `d1291[:60,:60]`). Do not trust `climb.py` output until then.

## 7. Reproduction commands

```bash
cc -O3 -march=native -o tsp/routes/r4_re/kwindow_dp tsp/routes/r4_re/kwindow_dp.c
.venv/bin/python tsp/routes/r4_re/exp_q1.py --inst d1291 \
  --tours 1s_seed1,3s_seed2,10s_seed2,60s_seed2,ref --k 8 10 12 14 16 --out /tmp/q1.jsonl
.venv/bin/python tsp/routes/r4_re/gen_tours.py --insts d1291 --budgets 3 10 60 --seeds 1 2 --core 15
```

## 8. Confidence

- Facts 1–3: high (proofs + exact enumeration, independent instrument cross-check).
- Facts 4–5: medium (4 dev instances, one or two seeds, no CIs; direction is consistent and it is an
  integer exact computation, but instance coverage is thin).
- Mechanism (ALG4-RE-001): **untested**; its premise is the correctness of fact 4's within-instance
  ordering.
- Reference tours were used only offline (charter §5.1 honoured: no evaluated code path reads them;
  `ALG4-RE-001` states this explicitly).
