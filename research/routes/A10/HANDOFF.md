# A10 HANDOFF — next block

- **Written:** 2026-12-03 (Asia/Shanghai), end of Block 1 + 1b.
- **Deliverables closed:** `research/audits/AUD-V-5-001-round5-opening-cases.md`,
  this route's `REPORT.md`, code in `tsp/routes/r5_a10/`.
- **Selftest:** `.venv/bin/python -m tsp.routes.r5_a10.selftest` → **6/6**.

## State you inherit

`AUD-V-5-001` is **closed** on the objects that existed when it finished:
`RESEARCH_STATE_ROUND5.md` §4, `tsp/mathtools/coarsen.py`, `T5-AUX-001`,
`E5-AUX-001` and `tsp/routes/r5_aux/space_gap.py` (24 ledger rows).

**Still open:** no `L5-*`/`D5-*` record from routes A1–A9 had appeared when the
audit closed — every route directory still contained only `BRIEF.md`, though
code directories `tsp/routes/r5_a1` … `r5_a7` and `r5_a_aux` were being filled
in. **Auditing the route-lab Block-1 output is therefore not done** and is the
first duty of the next A10 session, as `AUD-V-5-002`.

Do not re-audit `AUD-V-5-001`'s objects from scratch; instead check whether the
Lead has corrected them. The corrections demanded are listed in the audit's
**Status actions** section, verbatim.

## The one thing that must not be lost

`solve_ports` in `tsp/mathtools/coarsen.py` is **not exact over the contiguous
tour space**, and the docstring says it is ("solved exactly in `O(2^k k^2)`",
"there is **no** decompression error"). The witness is in
`tsp/routes/r5_a10/selftest.py::test_coarsen_coarse_space_defect` and runs in
under a second:

```
C = [[0,5,1,13,12,8],[5,0,4,14,13,9],[1,4,0,12,11,7],
     [13,14,12,0,7,5],[12,13,11,7,0,10],[8,9,7,5,10,0]]
blocks = [[0,1,2],[3,4,5]]
contiguous tour 0,1,4,3,5,2 costs 38;  solve_ports returns 46
```

If any Round-5 record builds on `solve_ports` exactness without fixing this,
it inherits the defect. Check every such record for whether its blocks are all
of size 2 — that is precisely the case where the defect is invisible, and
therefore the case where a passing test proves nothing.

## Exact next case / next proposition

**Next proposition (AUD-V-5-002 scope, in priority order):**

1. **Repair analysis.** Restate the correct coarse object: the compressed space
   is `{tours contiguous on every block}` with the block's internal path
   re-optimised, of size **`(k−1)!·Π s_i! / 2`** (verified by exhaustive
   enumeration for `(2,2)`, `(3,3)`, `(2,2,2)`, `(3,3,2)`, `(2,2,2,2)`, `(4,4)`,
   `(2,3)` — all match: 2, 18, 8, 72, 48, 288, 6). Note this equals the coarse
   space `(k−1)!·2^(k−1)` **exactly when every block has size 2**, which is why
   the whole round's fixtures were blind to the defect. Derive the correct DP: the state
   must carry the block's *chosen ports*, and the inner cost must be the
   **minimum** spanning path for that port pair, not the cost of a given order.
   Then `states = p(2^{k−1} + (k−1)2^{k−2})` and the answer is exact over the
   contiguous space. Check whether LKH's own patching faces the same choice.
2. **Audit A1–A9 Block-1 records** as they appear, applying the same blind-then-
   compare discipline. The defect list to apply is in `BRIEF.md`; the one that
   has fired most often so far is **"number right, symbol undefined"** — always
   extract the claimant's `R` definition before checking any value.
3. **The `R`-symbol issue at programme level.** Three incompatible readings are
   in live use (probability / integer compression error / `dep`). Recommend to
   the Lead that `research/definitions/` get a single `D5-` record fixing `R`,
   and that every existing record be re-stamped. This is a *definition*
   question and A10 must not answer it unilaterally — it must be the Lead's.

## Second urgent item: space_gap.py assertion is backwards

`tsp/routes/r5_aux/space_gap.py` line 122 reads
`assert s2 <= s1_loc and s2 <= s1_opt`, justified in the source comment as
"S1 is a subset of S2". Set containment gives the **opposite** inequality
(`S1 ⊆ S2` ⟹ `min S1 ≥ min S2`), so the probe crashes on its second trial with
`438 > 374`. The probe's *measurement* is the best thing the round has produced
for Q2 — with the assertion removed:

```
family   opt  minS1  minS2  S1-S2        (n=9, blocks 3+3+3)
L1       386    528    528      0
L1       374    640    502    138   <-- fixing internal order costs 138
L1       356    528    528      0
L1       334    440    358     82
clustered 274   278    276      2
clustered 362   362    362      0
clustered 120   122    120      2
clustered 152   156    152      4
euclid   319    435    435      0
euclid   312    494    410     84
euclid   286    448    419     29
euclid   261    416    305    111
```

If the Lead does not fix it, the next A10 should report the corrected probe as
a finding in its own right — it is the quantified cost of the design choice
`solve_ports` hard-codes.

## Traps this block already fell into (avoid repeating)

- The sym4 regime switch is at **`a = b`**, not `a = 2b`. My own first draft got
  this wrong and so did the Lead's §4 scoping.
- The all-`b` tour in the sym4 family contains **one** `b`-edge pair, not four.
- A tour is a **cycle**: `[0,1,5,3,4,0]` is 6 entries with vertex 0 twice; use
  `[0,1,4,3,5,2]` for a 6-cycle. `vertex_seq_from_tour` now asserts length.
- `coarsen.solve_ports` computes a full `dp` then discards it (line 342). Do not
  treat the discarded `best` as a second opinion; read `_solve_ports_fixed_start`.
- `grid_chain_locks.py` prints `33 %` where the record says `half`. Both are
  right (different denominators). Do not "fix" either one without checking.

## Not run / out of scope

No LKH binary, no TSPLIB instance, no timing, no benchmark. Per `BRIEF.md` and
`R5_COMMON.md`, nothing above `n = 12` without the Lead's compute queue.

## Housekeeping

No `git add`/`commit`/`push` performed (rule: the Lead commits). Files written
are confined to `research/audits/`, `research/routes/A10/` and
`tsp/routes/r5_a10/`. `tsp/routes/r5_a10/__pycache__` may exist; it is
regenerable and should not be committed (add to `.gitignore` if the Lead
wishes).
