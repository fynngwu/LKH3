# M-C — probability & statistics of TSP structure and search (lab notebook)

Owner: struct-stats. Append-only. Route M-C of the mathematics programme
(`research/MATHEMATICS_PROGRAM.md`), continuing from R3 (`task-3`).
Code: `tsp/analysis/struct/`. Raw intermediates: `/tmp/r3/`.

All LKH runs: one process per run, `taskset -c 12` (shards 12/13/14 during the
initial R3 block, now ≤1 process), wall-clock budgets, tours re-verified with our
own distance code (`tspio.py`, TSPLIB EUC_2D nint semantics).

---

## 0. R3 wrap-up: what was measured before the pivot (2026-12-01)

Instruments built (kept for M-C):

* **Instrumented LKH-3 copy** in `/tmp/lkhdump` (vendor tree untouched): env
  `LKH_DUMP_DT` dumps LKH's exact divide-and-conquer Delaunay triangulation;
  `LKH_DUMP_CAND` dumps LKH's candidate sets. Validated: our independent exact
  Delaunay graph (empty-circle-through-edge linear-feasibility test, handles
  collinear/cocircular degeneracy) == LKH's triangulation on 20/20 random
  instances n=20–60 (`counterexamples.py validate`).
* **Held–Karp exact tour** `hk.c` (n≤16, one optimum) and **exact fixed-endpoint
  segment DP** `segdp.c` (m≤18, cost + #tied optima + one optimal order); both
  validated against brute force. Binaries in `/tmp/r3/bin/`.
* **Tour corpus** `/tmp/r3/tours/<inst>/seed<k>.tour`: 84 verified tours = 10 dev
  instances (eil101,u1k,c1k,g1k,pr1002,u5k,c5k,pr2392,pcb3038,fnl4461) × 10 seeds
  (n≤1100) / 8 seeds (n≥2392); LKH default config, budgets 10/20/60/90 s.
  fnl4461 still finishing (2/8 at write time). Costs recomputed by us, not read
  from solver logs; TSPLIB optima reproduced (eil101 629, pr1002 259045).

### Empirical law L-A — edge rank of near-optimal tours (all dev instances)

For each verified best tour: integer length `d`, directed NN rank of each
endpoint (`rank_uv` = #points closer to u than v, lexicographic tie-break on id),
`minrank = min(rank_uv, rank_vu)`, `maxrank = max(...)`, `d/nn1` = edge length
over min(first-NN distance of its endpoints).

| inst | n | minrank≤0 | minrank≤1 | minrank≤2 | maxrank≤5 | maxrank≤10 | maxrank | d/nn1 q50 | q95 | ties |
|---|---|---|---|---|---|---|---|---|---|---|
| eil101 | 101 | .564 | .861 | **1.000** | .970 | 1.000 | 8 | 1.33 | 2.5 | .683 |
| u1k | 1000 | .584 | .820 | .913 | .952 | .995 | 13 | 1.51 | 6.7 | .002 |
| c1k | 1000 | .589 | .826 | .914 | .898 | .956 | 268 | 1.52 | 7.6 | .007 |
| g1k | 1000 | .577 | .866 | .962 | **1.000** | 1.000 | 5 | 1.10 | 1.5 | .005 |
| pr1002 | 1002 | .588 | .826 | .930 | .938 | .976 | 71 | 1.33 | 3.4 | .256 |
| u5k | 5000 | .589 | .832 | .922 | .952 | .997 | 24 | 1.47 | 6.4 | .004 |
| c5k | 5000 | .591 | .819 | .915 | .897 | .970 | 89 | 1.55 | 6.4 | .009 |
| pr2392 | 2392 | .582 | .850 | .945 | .972 | .992 | 20 | 1.12 | 3.1 | .419 |
| pcb3038 | 3038 | .590 | .877 | .967 | .978 | .997 | 19 | 1.09 | 2.2 | .212 |
| fnl4461 | 4461 | .591 | .859 | .948 | .986 | .999 | 16 | 1.27 | 2.5 | .233 |

Two candidate laws: (i) **minrank≤0 ≈ 0.58–0.59 across every instance/family**
(symmetric-NN edges carry ~58–59% of a near-optimal tour, remarkably
instance-independent, including clustered/grid); (ii) clustered instances have
rare long **bridge** edges with huge maxrank (up to 268) — candidate sets built
from 5-NN structurally cannot represent those tours (5-NN misses 4–14% of edges
on c1k/c5k/pr1002, while on jittered grid it misses 0). Ties matter for
`eil101/pr1002/pr2392/pcb3038/fnl4461` (21–68% of edges have a tied distance —
TSPLIB integer rounding).

### Empirical law L-B — exact segment reordering never improves converged tours

Exact DP over all orderings of the interior vertices of length-m tour windows
(fixed endpoints), m ∈ {8,10,12,14}, on verified best tours:
**fraction of improvable windows = 0.000 on all of eil101, u1k, c1k, g1k,
pr1002, u5k** (eil101/pr1002 etc. are optimal; u1k/c1k all 10 seeds returned the
identical tour). Number of *tied* optimal orderings per window >1 in 27–52% of
eil101 windows (exact multi-optimum structure in one instance). Consequence: the
value of exact block-LNS on a converged LKH tour is below the resolution of
segment DP at m≤14 — the interesting regime is *non-converged* tours
(see `local_structure.py` to re-run; `u5k` best tour also 0/1000 windows).

### Counterexample family X-1 — optimal tours are NOT contained in
Delaunay / Gabriel / RNG graphs (Euclidean, exact)

Exhaustive Held–Karp on random integer-coordinate instances (300 per n), exact
Delaunay graph (union over triangulations), Gabriel (β=1), β=1.5, RNG (β=2):

| n | P(optimal tour has a non-Delaunay edge) | mean #non-DT edges/tour |
|---|---|---|
| 8 | 0.017 | 0.017 |
| 9 | 0.080 | 0.083 |
| 10 | 0.070 | 0.070 |
| 11 | 0.077 | 0.077 |
| 12 | 0.113 | 0.117 |

Whenever non-Delaunay, also non-Gabriel/non-RNG (consistent β=2 ⊆ β=1.5 ⊆
Gabriel ⊆ Delaunay). Explicit counterexample (unique optimal cycle, verified by
full 7! enumeration; cost 2448):

```
P    = [[101,281],[584,801],[461,702],[800,643],[819,950],[218,433],[226,415],[2,692]]
tour = [0,7,2,1,4,3,5,6]                      # cost 2448
bad  = (3,5): d=619, not in Delaunay/Gabriel/RNG
       d(3,1)=268,d(5,1)=519 -> point 1 inside RNG lens; d(3,6)=618,d(5,6)=20 (near-tie)
```

So `optimal ⊆ DT` and `optimal ⊆ RNG` are **refuted** as general statements
(for general-position random Euclidean instances, violations ≈1–12% of
instances for n=8–12). This is an M-B-adjacent result; recorded here because it
was produced by this lab and is needed by M-C estimators (a naive candidate-set
model of edge probability fails on those edges).

### Backbone preview (near-optimal ensemble statistics, partial)

Pairwise common-edge statistics over independent LKH seeds (same instance,
different seed, same budget): u1k,c1k: all 10 tours identical (symdiff 0);
pr1002: symdiff 3.6/1002 mean; g1k: 35.3/1000; eil101: 12.9/101 but **all runs
optimal** (multiple optimal tours); u5k at 90 s: symdiff 273/5000 = 5.5% of
edges, cost spread 0.04%. This is the raw material for M-C's edge-occurrence
probability `p_e` on *near-optimal ensembles*.

---

## 1. M-C programme (task-14)

Objects (to be formalised as D-MC-*):
1. **Optimal-tour ensemble.** For instance I let OPT(I) = set of optimal tours
   (as undirected edge sets). Random variable T ~ Uniform(OPT(I)),
   `p_e = P(e ∈ T)`. Ground truth only for small n (exhaustive enumeration);
   estimators from exact DP multiplicity + backtracking enumeration.
2. **Near-optimal ensemble.** T_θ ~ distribution induced by an independent
   LKH-3 run at budget θ (default config, seed uniform); estimator
   `p̂_e^{(k)} = (1/k)Σ 1[e ∈ T_i]`; bias/variance vs k, vs θ; comparison to
   optimal p_e where both are available.
3. **Dependence.** Pairwise correlations `corr(1_e,1_f)`, conditional
   probabilities `P(f | e)`, Ising/random-cluster-style fit; test against the
   independent-Bernoulli null with matched marginals.
4. **Search process.** Improvement-time random variables from LKH anytime
   traces (existing `tsp/runs/**/solver.log` with TRACE_LEVEL=1, 117 logs
   available); hazard function, memorylessness tests, predictive model of
   "next improvement within Δ given current state".
5. **Models with out-of-sample validation** dev→val using geometry/duality
   features computable without reference optima.

Immediate next steps:
* enumerator for **all** optimal tours (DP counts + backtracking) for n≤14
  random instances and TSPLIB small cases; verify counts against brute force
  n≤9;
* multi-optimum dependence study: compare `1[one optimal tour]` vs `p_e`;
  quantify "single-optimum bias" and edge-indicator correlations on OPT;
* hazard-function analysis of existing LKH anytime traces.

---

## Command log (R3 block, for reproduction)

```bash
# instrumented LKH: cp -r vendor/lkh3-official/SRC /tmp/lkhdump/SRC ; patch ; make -C /tmp/lkhdump/SRC
cc -O2 -o /tmp/r3/bin/segdp tsp/analysis/struct/segdp.c
cc -O2 -o /tmp/r3/bin/hk    tsp/analysis/struct/hk.c
.venv/bin/python tsp/analysis/struct/acquire.py plan        # 150 LKH jobs
taskset -c 12 .venv/bin/python tsp/analysis/struct/acquire.py worker 0 3   # shard 0
.venv/bin/python tsp/analysis/struct/local_structure.py     # segment-DP law
.venv/bin/python tsp/analysis/struct/counterexamples.py delaunay
.venv/bin/python tsp/analysis/struct/counterexamples.py validate
# edge-rank law: /tmp/r3/edge_rank_summary.json (script in shell history; rerun via
#   graphs.knn_ranks + tspio; see local_structure.py for the nn1 pattern)
```

---

## 7. Session interrupt / handoff (2026-12-01, STOP-AND-HANDOFF)

Published records this block: **D-MC-001** (optimal-tour ensemble & p_e
definitions/estimators), **E-MC-001** (edge-rank law, 10 dev tours),
**E-MC-002** (near-optimal ensemble disagreement, partial 6/10 instances),
**X-MC-001** (explicit optimal tour with non-Delaunay edge; rates n=8–12,
exact Delaunay validated 20/20 vs LKH), **C-MC-001** (record-law conjecture;
single-trace hint only, unconfirmed). Formal report + handoff:
`research/routes/MC/REPORT.md`, `research/routes/MC/HANDOFF.md`.

Unfinished at interrupt: `optensemble.py` (all-optimal-tour ground truth; C
enumerator validated, run killed mid-way), trial-trace record-law analysis
(12 TRACE_LEVEL=2 traces collected, unparsed), out-of-sample p_e model.

---

## 8. Session 2026-12-02 (EXT1-04 block) — STOPPED EARLY BY LEAD

**What was done.**
1. `enumtours.c` compiles (`cc -O2`) and was fixed for a header-format bug:
   `capped` was declared `long long` but printed with `%d` (also `static`-mutable
   inside a recursive function). Fix applied in place:
   `static int capped;` + `fflush(stdout)` after the header print.
   **NOTE on the fix:** the header is still printed *after* `rec(...)` and the
   emitted tour lines precede it, so a caller must parse the LAST line as the
   header (or move the print before `rec`). Observed anomaly in this box's
   toolchain: with the header printed before `rec`, the values printed are the
   pre-recursion zeros (`4 0 0 0`) even though `ncnt` ends at 3/6 — an
   optimisation/register artefact; printing after `rec` is the working variant.
2. Validation vs brute force (all `(n-1)!` oriented tours) was **started but not
   completed**: the first validation harness mis-parsed the header (it is the
   last line, not the first) and reported `HDRBAD` on all rows, then the session
   was stopped. So **`enumtours.c` is NOT yet validated** — do not use it as an
   instrument until the re-run below passes.

**Exact next command (resume point).**

```bash
cc -O2 -o /tmp/mc/bin/enumtours tsp/analysis/struct/enumtours.c
taskset -c 10 .venv/bin/python - <<'PY'
import numpy as np, subprocess, itertools
rng=np.random.default_rng(7); bad=0
for trial in range(20):
    n=int(rng.integers(6,9)); P=rng.integers(0,8 if trial%3==0 else 1000,size=(n,2))
    D=np.rint(np.hypot(P[:,None,0]-P[None,:,0],P[:,None,1]-P[None,:,1])).astype(np.int64)
    inp=f"{n}\n"+"\n".join(" ".join(map(str,r)) for r in D)+"\n"
    costs=np.array([sum(int(D[(0,)+p][i],[(0,)+p][(i+1)%n]]) for p in itertools.permutations(range(1,n))])
    best=int(costs.min())
    for eps in (0,1,5):
        out=subprocess.run(["/tmp/mc/bin/enumtours",str(eps),"2000000"],input=inp,
                           capture_output=True,text=True).stdout.splitlines()
        hdr=list(map(int,out[-1].split())); opt,m,em,cap=hdr      # header = LAST line
        lines=[l for l in out[:-1]]
        canon={min(t[:1]+t[1:], (0,)+tuple(reversed(t[1:]))) for t in (tuple(map(int,l.split()[1:])) for l in lines)}
        bf=int((costs<=best+eps).sum())//2
        ok = cap==1 or (opt==best and m==bf and em==len(lines) and len(canon)==bf
                        and all(int(l.split()[0])<=best+eps for l in lines))
        bad += not ok; print(n,eps,best,m,bf,len(canon),cap,"OK" if ok else "BAD")
print("bad",bad)
PY
```
(Hand-check taken already: 4-point unit square, `eps=0` → `m=6` directed / 3
undirected optimal tours, `eps=1,2` → same 3 tours, exhaustive.)

**Records written this session:** none (D-MC-001 rewrite, E-MC-002 demotion,
E-MC-003 all NOT written — stoppage arrived before Step 1 output landed).

**Blockers:** (a) stop request; (b) enumerator header contract undocumented in
the C usage comment (line 13 says "line 1"), which is what broke the first
validation pass — fix the comment and move the print ahead of `rec` with a
`volatile` snapshot of the counters, or keep header-last and document it.

---

## 9. 2026-12-02 (Asia/Shanghai) — Mathematics Round 3, fresh MC block

- Base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`. Read charter, registry,
  Round 2 index, eval protocol, both templates, MC handoff and active/void
  baselines. At intake: D-MC-001, C-MC-001, L-MC-001, E-MC-001…007,
  X-MC-001 (one physical MC counterexample file in this checkout). Minted
  D-MC-002, L-MC-002/003, E-MC-008, T-MC-001. No old assertion used as a proof premise.
- **Repaired:** iid with replacement, $X_e$ for one tour, $Y_e=X_e(T)X_e(U)$
  for overlap. At $m=2$, same/opposite exclusive-class covariance is
  $+1/4,-1/4$ for $X$ and $+3/16,-1/16$ for $Y$; constant cases vanish.
  Both signed summation and four ordered pairs give $\operatorname{Var}(O)=d^2/16$.
  Fixed-size tours generally cannot have independent edges. Same-tour row sums
  vanish, not replica variance. Distinct-only mean explains legacy $d/4$ gap;
  a Gram transpose cannot do so (the matrix is symmetric). Population phi now
  uses denominator $m$ rather than $m-1$. Old artifacts remain unchanged.
- **Exact replay:** independent degree-bound DFS plus full permutations at
  $n\le9$, then ordered edge-set intersections versus inclusion counts. For
  3×3, shifted-column 4×3 (x=0,150,200,350), and 4×4, $m=8,4,6$, variance
  $63/64,27/16,308/81$; old 3×3 $3/16$ max includes diagonal, corrected distinct
  max is $3/32$. First strict off-diagonal assertion exposed the discrepancy.
- **Collinear:** two increasing paths up to complement prove $2^{n-3}$ and
  exact marginals. Full permutation checks $n=3..9$ and independent readback
  match 21 void E3 rows as 1-D. 12 E5 rows stay void as 2-D. Active `tie_rich`
  is separate. Active E5's 36 rows omit grid n=9/16; historical solver hit
  ratios 8/8 and 5/6 remain unverified, not disproved by missing evidence.
- **Joint law:** strict integer metric on $3r$ vertices, unique optimum and
  exact $2^r$-tour band. Binary path switches and a full-support parity tilt
  match up to $r-1$ joint edge indicators and overlap moments; the $r$th
  moment difference is $t^2r!$. Opposite parity alone failed as an overlap
  witness (identical XOR laws). Exact first marginals identify genuine uniform
  full sublevels (cost separator plus support-size ordering) and additive Gibbs
  laws (log-ratio monotonicity) within their respective classes. Neither implies
  identification of arbitrary band-supported weights, or an LKH/Euclidean transfer.
- **Reruns (CPU 10, no solver or reference inputs):**

  ```bash
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 10 python -B tsp/analysis/struct/mc_round3_verify.py | cmp - research/routes/MC/artifacts/round3-mc-exact.json
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 10 .venv/bin/python -B tsp/analysis/struct/mc_ensemble.py --selftest
  ```

  Exact artifact byte match; instrument `bad 0 of 38`. No raw/log/tour
  directories, background jobs, evaluation, staging, commit or push from MC.
- **Next:** V reviews signs, enumeration and $r=2$ boundary/threshold proof.
  With M-B, seek a planar three-switch product or an embedding obstruction;
  T-AUX-001 is separate planar optimum calibration. M-F: distinguish Bernoulli,
  occupation and joint entropies. M-D: exact line optimum count is not an
  attractor claim under float/tie conventions.
