# A7 HANDOFF — next block

Owner `a7`, Round 5 → successor.  Read `REPORT.md` first, then the three
`E5-A7-*` records, `T5-A7-001`, `X5-A7-001`.

## State

- **Q5 answered negatively** with a mechanism: a gain-0 exit cannot raise cost,
  so it never leaves the starting optimum's level set, while the descent that
  follows it is cost-non-increasing (E5-A7-002, 200 seeds/cell, 5 operators,
  γ = 1,2,3, three families reported separately).
- **No `ALG5-A7-001` exists and none should be created** unless a successor
  overturns E5-A7-002 with a new mechanism.
- **No timing claims** were made anywhere; everything is exact/combinatorial.
- Code is green: `PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.selftest`
  → `SELFTEST PASSED (all checks)`.  Re-run it after any edit to
  `tsp/mathtools/local.py`: the route depends on `or_opt`/`two_opt` gain
  conventions and on `or_opt` returning a self-loop for some descriptors.

## The three defects a successor must not re-introduce

1. **Self-loop moves.** `local.or_opt(T, s, L, p, rev)` can return `T` itself
   with gain 0.  Every descent and every kick must drop moves whose edge set is
   unchanged.  Without this, `zero_gain` measurements are silently "do nothing"
   (measured: was SOD 0 for all γ, became SOD 2–3 after the filter).
2. **Barrier threshold sweep.** Activate a whole cost level *before* unioning,
   and activate both endpoints explicitly — the cheaper endpoint is otherwise
   never scanned.  Both bugs produced false `β = None`; the independent
   DFS cross-check in `selftest.py` caught them.
3. **Budgeted descent cycles.** Keep a `seen` set; use a simple path.

## Exact next computation (ranked)

### N1 (highest value) — a family with a non-empty "better optimum" channel

E5-A7-003 shows every shipped family has one local-optimum cost level at n ≤ 9,
so P(better) and P(worse) are structurally 0.  The re-run below is the only way
to make the BRIEF's third column meaningful.

- Build a **far-group** family: a clump of points pushed far from the rest,
  giving local optima that differ in *where the far group attaches*, so
  `loc > opt` (measured during the survey: `loc 2 … loc 32`, `opt 1 … 6`).
- Re-run the identical migration table on it:
  `migration.py --families far --seeds 200 --gammas 1,2,3`.
- **Falsifiable prediction:** `zero_gain` still loses to `double_bridge` on
  P(better), because gain-0 moves still cannot raise cost.  If it *wins*, the
  mechanism in E5-A7-002 §Mechanism is wrong somewhere and that is the record to
  write.

### N2 — does the 2-opt fragmenting grow with n?

At `symmetric n=9` three instances have the optimum set split into two isolated
2-opt components.  Extend to n = 10..12 (enumerable: `all_local_optima` is
feasible for n = 10 in minutes) and record `#components(G_{2-opt}({c ≤ c*}))`
versus n.

- **Falsifiable prediction (from T5-A7-001):** the number of components increases
  with n and `sup β_{2-opt}` is unbounded in n.  If components stay at 1, the
  n=9 observation is a size effect and must not be extrapolated.

### N3 — the n = 12..16 exact-optimum path (Lead's instrument)

`coarsen.locked_min_ports` / `opt_ports` give an exact optimum at n ≤ 16, so
per-tour neighbourhood scans on *sampled* tours become meaningful:

- sample tours at n = 12..16, compute exact `c(T)` and a locked-optimum bracket
  `locked_min_ports(F)` on the tour's edge set;
- count non-trivial zero-gain moves per sampled tour (cheap, O(n²));
- **prediction:** on clustered geometry the number of zero-gain moves per tour
  grows with n while their cost is still 0, so a zero-gain walk can wander a
  large level set without ever raising cost — which is a *stronger* version of
  the null result, not a contradiction of it.
- **Do not** use it to compare barriers: the barrier sweep needs the whole tour
  space, which does not exist at n ≥ 12.

## Do not re-run

- The family survey in `NOTES.md` §6 (uniform, Gaussian clumps, ring, annulus,
  circle, rectangle, flat, grid, reflection layout) — all single-optimum at
  n = 7..9 and therefore useless for Q5.
- Random symmetric integer matrices as a stand-in for a metric family; they give
  multiple local-optimum levels but are non-metric and outside the BRIEF.

## Open problems for the Lead

- Is "a gain-0 exit cannot cross a positive barrier" worth a **Lemma** record?
  The argument is one line (gain 0 ⇒ same level; non-increasing descent ⇒ no
  upward move) but it needs a precise statement of which descent is assumed.
  Currently it lives in prose inside E5-A7-002; promoting it requires
  `AUD-V-5-*` review of the descent convention.
- The n=9 `[1,1]` component case and the n=9 `β = 8` case are the same instance;
  a reviewer should confirm that is not a coincidence of the generator (it is
  the reason the symmetric family was built, so it probably is not).
