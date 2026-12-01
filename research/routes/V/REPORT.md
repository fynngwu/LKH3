# V — review board REPORT (state at handoff, 2026-12-01 ~17:45 Asia/Shanghai)

Independent review results produced by route V (verifier) since the
mathematics-programme pivot. Detailed infrastructure audit:
`research/audits/audit-20261201-1715.md` + `research/audits/artifacts-v1/`.
Independent exact tooling: `research/audits/tools-v1/` (+ `/tmp/v/math/` copy).

## Reviewed so far

### 1. FAIL — R6 note (`research/notes/r6-dual-candidates.md`) §1.4 "budget accounting"
Claim (presented as *verified fact used by M-E*): "LKH `TIME_LIMIT` … only the
trial loop counts against it; preprocessing CPU is NOT counted. THEREFORE
`TIME_LIMIT = B − preproc` gives equal total budget B."
Also embodied in `tsp/routes/r6_dual/exp_budget.py` (`budget_mode="equal_cpu"`).

Evidence it is wrong:
* Source: `vendor/lkh3-official/SRC/LKHmain.c:20` sets
  `StartTime = GetTime()` **before** `ReadProblem()` / `CreateCandidateSet()`;
  every limit test is `GetTime() − StartTime >= TimeLimit`
  (`LKHmain.c:72`, `FindTour.c:31`). Preprocessing is charged.
* Reviewer measurement (own runner): u5k, `TIME_LIMIT=1`, grace 600 →
  wall 37.46 s, CPU 37.45 s, `Time.total` 37.42 s, `preproc` 37.35 s,
  n_events=0, TLE=1, no tour. A 1 s trial loop after preprocessing would
  have produced events if preprocessing were not charged.
* R6's **own** probe data refute it: probe2 `c5k default, TIME_LIMIT=1`:
  preproc 43.29 s, wall 43.36 s (Δ 0.07 s < 1 s); `pcb3038`: 11.87 vs 11.89.

Consequence (actionable): `exp_budget.py equal_cpu` sets
`TIME_LIMIT = B − preproc`, which under the true semantics yields total
CPU ≈ `B − preproc` (or just `preproc` when `preproc ≥ B/2`) — i.e. it
**under-budgets high-preprocessing variants and biases cheap-preprocessing
variants upward**, the exact direction M-E hypothesises. The note states no
equal-CPU trial-quality comparison was completed (no `exp/results.jsonl`
exists), so no published number is affected, but the driver and the "verified
fact" must be corrected before M-E uses them. Correct statement: preprocessing
is charged to the budget but cannot be interrupted; a run whose preprocessing
alone exceeds `TIME_LIMIT` stops right after preprocessing. Required status
downgrade of §1.4: from verified fact to **wrong**; fix
`TIME_LIMIT = preproc + T_trial` if a fixed trial time is wanted (or keep
`TIME_LIMIT=B`, measure `wait4` CPU). Reported to Lead.

### 2. PASS — struct-stats non-Delaunay optimal-tour counterexample (R3 note §3, likely X-record)
Independent re-derivation with reviewer code (brute force over all 7!/2 cycles,
own weak-Delaunay test = per-pair linear feasibility for an empty circle).
P = [[101,281],[584,801],[461,702],[800,643],[819,950],[218,433],[226,415],[2,692]]:
* optimum cost **2448**, **unique** undirected optimal cycle (brute force);
* claimed tour `[0,7,2,1,4,3,5,6]` is that cycle (reverse representative, cost 2448);
* edge (3,5): **not** in weak-Delaunay graph, not Gabriel, not RNG, not β=1.5;
  lens witness reproduces: d(3,5)=619, d(3,1)=268, d(5,1)=519 < 619.
Verdict: counterexample VALID. Provenance note: the *existence* of optimal
tours outside the Delaunay triangulation is classical (mark
[LITERATURE/REDISCOVERED], source to locate); the measured rate can be
[ORIGINAL empirical].

### 3. PASS — struct-stats Delaunay-violation statistics (n=8..12)
Re-ran their exact instance stream (`np.random.default_rng(7)`,
`rng.integers(0,1000,(n,2))`, 300 per n) with own Held–Karp (C, with
multiplicity) / brute force and own Delaunay test. Rates reproduce exactly:

| n | their P(non-DT) | reviewer | their mean #non-DT | reviewer |
|---|---|---|---|---|
| 8 | 0.017 | 0.0167 | 0.017 | 0.0167 |
| 9 | 0.080 | 0.0800 | 0.083 | 0.0833 |
| 10 | 0.070 | 0.0700 | 0.070 | 0.0700 |
| 11 | 0.077 | 0.0767 | 0.077 | 0.0767 |
| 12 | 0.113 | 0.1133 | 0.117 | 0.1167 |
Also independently confirmed: whenever an optimal edge is non-Delaunay it is
also non-Gabriel / non-RNG / non-β1.5 in this sample (counts equal at every n).
Robustness note for the record: 2/300, 4/300, 5/300, 1/300, 5/300 instances have
**multiple** optimal tours; "P(optimal tour has non-DT edge)" must state which
optimal tour (or say "exists/all optimal tours"). Effect here is negligible.

### 4. PARTIAL/CAVEATED — R1 note (`research/notes/r1-anytime-scheduling.md`)
* Its §F5 harness time-axis claim is CORRECT and independently reproduced
  (per-trial `Time =` excludes preprocessing; harness legacy convention wrongly
  credits LKH with post-budget search). Now fixed in harness by Lead.
* §F1 "preprocessing is deterministic (seed-independent)" — true of the
  algorithm, but measured times are load-dependent ±20–35 % (their own caveat;
  reviewer saw 26.67→34.62 s for the same c5k cell). Do not quote absolute
  seconds or the fitted `n^2.16` law as mathematics; it is an order-of-magnitude
  auxiliary observation.
* §F2 decomposition is internally inconsistent: it labels the 4.08 s measured at
  `INITIAL_PERIOD=0` as "ascent", but with IP=0 the ascent does ~one 1-tree;
  that time is the O(n²) candidate generation (LKH's printed "Ascent time"
  spans the whole CreateCandidateSet). The claim "ascent cost linear in
  INITIAL_PERIOD ≈ 6–9 ms/unit" is not supported by their own non-monotone
  numbers (24 ms/unit IP 0→100 vs 5–10 ms/unit elsewhere). Mark auxiliary,
  do not promote.
* §P3 qualitative conclusion (extra trials do not buy cost at B=60/n=5k given
  a slow tail) is consistent with reviewer data but is single-seed,
  single-instance, load-affected — auxiliary only.
* Overall: R1 note is a performance note, properly labelled AUXILIARY; no
  mathematical claim to promote. Recommend the Lead keep it out of the KB.
