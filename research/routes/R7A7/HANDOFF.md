# R7A7 — HANDOFF (route A7, Round 7)

**Status: STOPPED BY THE LEAD (concurrency cap, 10:35). No experiment was run.
No measured table, no pruning numbers, no record minted — deliberately: the
instrument does not pass a soundness check, so publishing numbers from it would
violate ROUND7_CHARTER §9 and the route's own kill criterion.**

## 1. What exists

| file | state |
|---|---|
| `tsp/routes/r7_a7/nogood.py` | written; imports; `template_clauses` / `learn` implemented; **`propagate` raises `NotImplementedError`**; **no `--selftest`, no `--experiment`** |
| `research/routes/R7A7/NOTES.md` | plan + log (this file's companion) |
| `tsp/runs/r7_a7/` | created, empty (inputs/results); **no base tours copied, no runs** |
| records | **none** (no `E7-A7-001`, no `X7-A7-001`) |

`tourlib --selftest` was run first as instructed: **0 failures**.

## 2. What works

* `Anchor` — cut tables of an anchor tour (`cutA[j] = d(u_j, u_{j+1})` over the
  closed cycle, `cutB[j] = d(u_j, u_{j+2})`, `cutC[i,j] = d(u_i,u_j)`), cost
  verified equal to `harness.check_tour` length.
* `theta_int(cost, mult) = cost + ceil(mult*cost)` — exact integer thresholds,
  no tolerance anywhere.
* `learn(inst, tours, theta)` — counts `checks` (valid template pairs,
  `C(n,2) - n` per anchor with `c(T*) >= theta`), `eval`, `fired`,
  `impossible`, `edges`, plus the `union` positive-control counters.
  **Its firing count is correct by construction but has never been compared to
  an independent enumeration**, so treat it as unverified.
* `certified_pairs`, `facility_tours` (nn-tour family with `c < theta`),
  `canonical` de-duplication of anchors.

Borderline result that is *plausibly* right and worth keeping: on the mature
eil101 LKH tour (c = 629, verified) `learn` reports

| theta multiplier | theta | checks | fired | fired/1000 |
|---|---|---|---|---|
| 1.00 | 1258 | 0 | 0 | 0 |
| 1.01 | 1265 | 0 | 0 | 0 |
| 1.05 | 1290 | 0 | 0 | 0 |

but `checks = 0` at **all** thresholds is a red flag, not a result: `checks`
should be `C(101,2) - 101 = 4949` for an anchor that qualifies. The counter
path in `learn` is therefore buggy (or `singletons` is 0); do not quote the
table. This is exactly why nothing was recorded.

## 3. What is broken (the honest failure list)

1. **`propagate` is not implemented.** The design (see §4) needs the
   forced-edge separation test, which needs `overlap_generator` /
   `two_opt_neighbours`; those were drafted and deleted rather than left
   half-working.
2. **`extmin` is wrong.** The exact-extension minimum over the two completions
   does not match a brute-force oracle (`itertools.permutations` over all tours
   containing `E(T*) \ {a,b}`, n = 7, eil101). It mismatched every valid pair
   tested. Concretely, the two completions of a template pair `{b_i, b_j}` are
   `T*` itself and the 2-opt rejoin `u_i u_{i+2} + u_j u_{j+2}`; my first
   completion was mis-indexed (I used `d(p,q)` of the wrong port pair). **Any
   clause count derived from `extmin`/`family_bits` is currently unsound in the
   direction that matters: it can certify a pair that is not a nogood.**
3. **No exhaustive soundness test exists.** The brief's whole point —
   n ≤ 12 exhaustive enumeration of all tours below a threshold, 0 unsound
   deletions, plus a positive control — was **never written**. Nothing in this
   route has been validated against exhaustive ground truth.
4. Earlier fixes in the session (kept for the next owner): `cyc_edges` must not
   be used for a *path* (`path_edges` added); `int.bit_length` decoding of a
   two-bit mask needed `bits ^ (1 << j)`, not `bits & (bits - 1)`; numpy
   fancy-indexing results must be copied, not viewed (`cutA[-1] = ...` was
   silently corrupting `cutC`).

## 4. The design that should be finished

Kept here because it is the valuable part and it is short.

**Template clause (§S4, exact).** Anchor path `T* = u_0..u_{n-1}`, pair
`{b_i, b_j}` = `{u_i u_{i+1}, u_j u_{j+1}}`, valid iff `i < j`, `j-i >= 2`,
`j <= n-2`. Completions of `E(T*) \ {b_i, b_j}`: exactly two,
`T*` and `u_i u_{i+2} + u_j u_{j+2}`. So
`extmin = min(c(T*), c(T*) - d(b_i) - d(b_j) + d(u_i,u_{i+2}) + d(u_j,u_{j+2}))`.
Certified iff `extmin >= theta`. **Write this as a direct 4-distance formula and
unit-test it against permutations on n = 7..8 before anything else.**

**Firing-rate denominator.** One template check = one pair `{a,b}` on an anchor
`c(T*) >= theta`: `C(n,2) - n` per anchor.

**Propagation (forced edge).** A tour through an off-anchor edge `e` differs
from `E(T*)` by an alternating cycle `{e, t_1..t_k}`; it is covered iff some
anchor pair `{e, t_l}` is certified (`P` is downward closed). Because `e ∉
E(T*)`, every `t_l` is an anchor edge *sharing an endpoint with a non-anchor
edge of that cycle*, so only the two endpoints of `e` matter: **both must be
saturated with certified `{e, t}` pairs**. That reduction (two saturation
questions per edge, `O(deg)`) is what makes propagation cheap and is far simpler
than the separation machinery I was fighting with.

**Positive control.** Facility family: `e` dies iff no nn-tour of cost
`< theta` uses it. Unsound in general; must be caught by the exhaustive test.

**Kill criterion.** Any deleted edge lying in a tour `< ub` under exhaustive
enumeration (n ≤ 12) stops the route; write the witness instance into the
record and here.

## 5. Exact commands

```bash
cd /home/wufy/projects/LKH3
OMP_NUM_THREADS=1 taskset -c 8 .venv/bin/python -m tsp.routes.r7_common.tourlib --selftest
# current state of the module (imports, learn() on the mature eil101 anchor):
OMP_NUM_THREADS=1 taskset -c 8 .venv/bin/python -c "
import sys; sys.path.insert(0,'.')
from tsp.routes.r7_a7 import nogood as G
from tsp.routes.r7_common.tourlib import load_instance, dmat
import tsp.harness as H
inst=load_instance('eil101'); D=dmat(inst)
tour=H.read_tour('tsp/runs/r7_base/inputs/eil101_s1_B10.tour')
A=G.Anchor(inst,tour); print('cost', A.cost, G.cerr(inst,tour))
for m in (1.00,1.01,1.05):
    th=G.theta_int(A.cost,m); r=G.learn(inst,[tour],th,control=False)
    print(m, th, r['checks'], r['fired'], round(r['fired_per_1000'],3))"
```

Inputs: LKH tours (10 s, seeds 1–3) for eil101/u1k/c1k are at
`tsp/runs/r7_base/inputs/*_s{1,2,3}_B10.tour` (Lead-owned; **not** copied into
`tsp/runs/r7_a7/inputs/`). Note `harness.run_lkh` deletes its run directory on
every call, so trial streams must be copied out to stay.

## 6. What the next owner must know

* Do **not** trust `extmin`, `family_bits`, `certified_pairs`, `learn` until
  they agree with a permutations oracle at n = 7..9. The bug is in the number,
  not the plumbing.
* The `0/2160` K6-B8-002 result is **not** reproduced or refuted here. In
  particular the claim that a closed (exhaustive) template check "cannot be
  inconclusive" is still a *conjecture* of mine, not a measurement.
* `X-ME-001` was respected in design (only integer forcing quantities, never
  α), but nothing was measured, so nothing here bears on it.
* CPU spent: ~10 min of interactive debugging, **0 solver processes, 0 LKH
  runs, 0 experiment cells**. Budget unused.
