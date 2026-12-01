# M-E notebook — duals, α-nearness, certified edge exclusion (append-only)

Owner: dual-lab. Started 2026-12-01 on the mathematics pivot. Scope:
`tsp/routes/r6_dual/**` code, `research/routes/ME/**`, KB tagged ME.
Cores `taskset -c 14`. Python: `.venv/bin/python` (numpy/scipy/networkx).
Legacy instrument notes: `research/notes/r6-dual-candidates.md` (candidate/π-file
injection, round-trip control bit-identical; READ the correction in §1.4/§6).

## 2026-12-01 first block — what was done

1. Read LKH source (`Ascent.c`, `Minimum1TreeCost.c`, `GenerateCandidates.c`,
   `CreateCandidateSet.c`, `GetTime.c`, `LKHmain.c`, `Connect.c`).
   Established: transformed costs r = c + π_i + π_j; subgradient π += t(deg−2);
   α(i,j) = r_ij − max_{path in MST} r; LKH's `Minimum1TreeCost` = MST + one
   edge from a leaf (longest "second nearest" among leaves), which numerically
   equals `max_v` classic v-rooted min 1-tree (checked: eil101 π=0 → 564 =
   max_v, root0 = 558; u1k/pr2392/pcb3038 with LKH's own π: lkh-style exactly
   equals LKH's printed BestW, classic(root0) is 0.1–0.4% weaker). Therefore
   LKH's printed bound is a valid bound that is *stronger* than the fixed-node
   HK bound at the same π (max of valid lower bounds is valid).
2. Built `me_dual.py`: rooted 1-tree + brute-force Prufer check (n=5–7, exact
   match), MST Prim, Held–Karp DP exact runs, random instances, α matrix.
   `me_experiments.py`: exact small-n exclusion study (32 instances) + naive
   criterion checks + AUC ranking.
3. Results → KB D-ME-001, L-ME-001, T-ME-001, T-ME-002, X-ME-001, E-ME-001.
   Headline numbers in `research/routes/ME/REPORT.md`.

## Key findings (one line each)

* α_LKH = MST forcing sensitivity exactly (L-ME-001, proved): α(e) = r_e −
  max path r, = min extra MST cost to force e. NOT an exclusion certificate.
* Certified exclusion (T-ME-001, proved): UB (any tour) + π; if
  min_{v-rooted 1-tree ∋ e} Σr − 2Σπ > UB ⇒ e ∉ T*; never excludes optimal edges.
* O(1) forcing-gain formulas (T-ME-002, proved): tree edges gain 0; non-tree
  gain r_e − max path (MST of K_n−v); v-incident case split.
* Naive rules fail (X-ME-001, decisive): α>0 optimal edges ubiquitous (50
  across 32 instances); reduced-cost rule "r_e > UB−LB" flags nearly all edges
  including optimal ones — unsound.
* Power (E-ME-001): at UB=OPT(1+1%), 40–73% of edges certifiably excluded
  (n=9–12); AUC for optimal-edge ranking Δ 0.980 > α 0.964 > length 0.871 >
  reduced cost 0.823.

## Failed/dead ends (do not repeat)

* `exp_budget.py` equal-CPU budget model (TIME_LIMIT = B − preproc) is WRONG:
  LKH `StartTime` is set in LKHmain before ReadProblem, so TIME_LIMIT includes
  preprocessing (checked at trial boundaries). Corrected in file and in
  `r6-dual-candidates.md` §1.4/§6. No equal-budget performance numbers are
  claimed.
* Naive "α>0 ⇒ exclude" / "reduced cost > gap ⇒ exclude" — refuted; see X-ME-001.
* LKH-style 1-tree attempted as brute-force min over tree+edge for n≤7: it is
  not the *global* min 1-tree; taking max over special nodes is what matches.
  Don't model LKH's W as a min over a fixed family.

## Next commands (resume points)

```
taskset -c 14 .venv/bin/python tsp/routes/r6_dual/me_experiments.py   # 2 min, rewrites me/small_random.json
```
Next block plan (in `research/routes/ME/HANDOFF.md`): forced dual per edge
(max_π L_{v,e}), subtour-LP reduced-cost exclusion with linprog+networkx
min-cut for n≤80, TSPLIB published-optima realistic-gap study.
