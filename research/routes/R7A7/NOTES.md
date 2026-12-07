# R7A7 notebook (route A7, Round 7)

Appended as work proceeds. Earliest entries first.

- 10:25 Read `BRIEF.md`, `ROUND7_CHARTER.md` (§4 interface, §5 ownership, §6 rules),
  `K6-B8-002`, `K6-B8-003`, `X-ME-001`, `tsp/routes/r7_common/tourlib.py`.
  Ran `.venv/bin/python -m tsp.routes.r7_common.tourlib --selftest` -> **0 failures**.
- 10:26 Inputs: `tsp/runs/r7_a7/inputs/` does not exist yet. The Lead's base tours
  (LKH-3.0.6, 10 s, seeds 1-3) are at `tsp/runs/r7_base/inputs/*_s{1,2,3}_B10.tour`
  and cover eil101, u1k, c1k, g1k, pr1002. I will copy (not move) the three the brief
  names into my own `inputs/`, and additionally run 2 short LKH cells **inside my own
  run dir** so that a real trial stream (feasible tours + per-trial times) is on disk;
  `harness.run_lkh` deletes its run dir on every call, so cached logs are the only way
  to get a trial stream without paying again for an LKH run.

## Plan (fixed before coding)

Semantics of a **nogood** on `Ω_θ = {T : c(T) < θ}` (K6-B8-002 prelab). Clause families
implemented, all *sound*:

- `S1` **anchoring**: `A = E(T*) \ {a}` -> only tour containing `A` is `T*`; a nogood on
  `Ω_θ` iff `c(T*) >= θ`.
- `S4` **template** (`A = E(T*) \ {a, b}`): the `n-2` kept edges are 3 paths whose six
  endpoints admit exactly **6** completions (3 pairings x 2 pair-orders; the cyclic tour
  is the same, the *length* is not). The extension space is exhausted exactly, not scanned
  through a candidate list: cost is `c(T*) - d(a) - d(b) + min over the 6`; `A` is a
  nogood iff that min `>= θ`. This is the "∀ q ∈ K" form *closed* against an exact
  enumeration of all extensions, so the K6-B8-002 inconclusive case cannot arise.
- `deduct` **forced edge** (unit propagation): from any family of nogoods, `e` is sound to
  delete iff every completion that uses `e` is covered by a listed clause `A ⊆ E(T') \ {e}`.
  Clauses are indexed on a fixed anchor tour, so a template clause with anchor `T*` and
  ports `{a,b}` is the **pair predicate** `P_{ab} = {T' : a,b ∈ E(T')}`; a completion using
  `e` is covered iff some recorded pair `{a,b} ⊆ (E(T*) ∪ {e}) \ E(T')`. Unit propagation
  therefore lands on the same objects as 2-opt moves (ports) and is the only place where
  a *single* edge can be declared dead by pair facts alone.
- `union` **facility location**: edge `e` dies iff no tour through `e` exists with `e` plus
  the cheapest facility tour below θ (nearest-neighbour / greedy as facilities). Unsound in
  principle, used only as a **positive control**.

Definition of "failed arrangement" (firing-rate denominator): one `S4` check, i.e. one
anchor tour `T*` x one unordered pair `{a, b} ⊆ E(T*)`. There are `C(n,2)` per tour; a
`theta`-scan evaluates all of them. "Fires" = the check certifies a nogood.

Kill criterion: any deleted edge that lies in *some* tour `< ub` under exhaustive
enumeration (n <= 12) stops the route.

## Log

- 10:25 tourlib selftest: 0 failures.
- 10:26–10:34 Wrote `tsp/routes/r7_a7/nogood.py`. Several structural bugs found and
  fixed while trying to validate `extmin` against a permutations oracle:
  `cyc_edges` used for an open path (added `path_edges`); two-bit mask decoding
  (`bits & (bits-1)` self-clears — must be `bits ^ (1 << j)`); numpy fancy-index
  results are views, so in-place edits to `cutA` corrupted `cutC`.
- **10:35 Lead stopped the route (subagent concurrency capped at 3).** No
  `--selftest`, no `--experiment`, no propagation, no LKH run, no results table.
- Unresolved at stop: `extmin` still disagrees with the brute-force oracle on
  n = 7 (all valid pairs), and `learn()` reports `checks = 0` where it should
  report 4949. `propagate()` raises `NotImplementedError`.
- Decision recorded, not weakened: with an unvalidated extension minimum there
  is **no soundness evidence**, so the route ships **no numbers**, **no**
  `E7-A7-001`/`X7-A7-001` record, and is **not** a measured negative. The
  Round-6 0/2160 finding is neither reproduced nor refuted.
- Full state, the correct formula to finish, and the commands: `HANDOFF.md`.
