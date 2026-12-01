# M-D — dynamics & topology of TSP solution space (lab notebook, append-only)

Route M-D, registry owner `math-dyn`; this session owner `large-n`, shared task `task-10`.
ID namespace for this route: `<TYPE>-MD-nnn` (see `research/MATHEMATICS_PROGRAM.md`).

**STATUS (2026-12-01, session end): code-ready, unmeasured. No KB records published.**
Handoff: `research/routes/MD/HANDOFF.md`; definitions in full: `research/routes/MD/REPORT.md`.
Engine: `tsp/routes/md_dyn/descent.py`; data dir `tsp/routes/md_dyn/data/` (empty).

## 2026-12-01 — block 1 (interrupted by session end): engine + self-test only

Planned object: exact 2-opt descent dynamics on the full canonical tour space
`X_n` (`|X_n| = (n-1)!/2` = 60/360/2520/20160 for n=6/7/8/9), best- and
first-improvement descent maps, attractor count `K`, basin partition/size distribution,
optimal-basin mass, descent depth; double-bridge attractor transition graph (connectivity,
diameter, kick-failure/self-loop rate, spectral gap). Fixed move order and canonicalisation
are written down in REPORT.md so the computation is deterministic and independently
checkable.

What was actually done: wrote and debugged the full vectorised engine
(`descent.py`: exhaustive state enumeration, all-neighbours construction + canonical
lookup, descent maps with strict-descent assertion, pointer-doubling roots, depths, basin
sizes/entropy, optimal-basin mass, basin-connectivity label propagation, double-bridge kick
enumeration, transition graph + eigen-statistics). Independent check: a naive pure-Python
implementation inside the same file (`--selftest`) reproduces root assignment and basin
sizes exactly.

Exact commands run (both PASS; pinned core 11, single process):

```bash
cd /home/wufy/projects/LKH3
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 6
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 7
```

Output: `selftest op=best: roots_equal=True basin_sizes_equal=True K=1` and the same for
`op=first`, then `SELFTEST PASS`, for both n=6 and n=7. The selftest instance is random
coords `[0,1)^2` from `numpy.random.default_rng(12345)`; K=1 there means all canonical tours
descend to the unique fixed point (necessarily the optimum). **Single-instance selftest
artifact — not family evidence, do not cite as a result.**

Not done (next): the family sweep (`descent.py --n 6,7,8,9`), aggregation, KB records
(D-MD-001..004, E-MD-001, conjectures). No failed methods yet.

Dead ends / notes for next owner:
- Keep `n <= 9` exhaustive (10^4 states at n=9); n=10 ((9)!/2 = 181,440) is plausible but
  untested — check memory/time before extending.
- Ties matter: the regular-polygon family has exact distance ties; tie-breaking rule is
  "first move in the fixed order", and the number of equal-cost neighbour pairs is recorded
  (`n_ties`) so this is not hidden.
- Basin-connectivity is the cheapest interesting attack: the sweep records
  `n_multi_component_basins` exactly (label propagation restricted to same-basin 2-opt
  edges), so it yields either a clean lemma candidate or an explicit counterexample.

## 2026-12-02 — block 2 (order to STOP arrived mid-STEP-1): kick-enumerator bug confirmed and fixed

**Predecessor's claim 1 is CONFIRMED — the bug was real, and it was worse than reported
(it was in the enumerator itself, not only in its selftest).**

Reproduction before any edit (pinned core 11, single process):

```
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 6
# selftest op=best/first PASS, then:
# selftest_kicks n=6 trial=0: |got|=5 |want|=6 equal=False   -> AssertionError
```

Diagnosis (scratch script over X_6, tour t=(0,3,1,2,4,5)):
* The *selftest* criterion was `len(directed_edges(t) & directed_edges(k)) == n-4`.
  That is not a double-bridge characterisation: when a path comes out traversed
  backwards, every edge of that path looks "changed". Its predicted set therefore
  held each genuine kick **together with its reversal** — 6 instead of 3 at n=6.
  So yes: the test counted reversed 2-opt-type cycles (exactly the reported failure).
* The *enumerator* applied the same directed filter (`require_4edge`), giving the
  observed 5: 3 of the 5 kept tours were **undirected 3-edge reconnections**
  (2-cycle + 3-cycle symmetric difference — reversed-path artefacts), and one
  genuine double bridge with two reversed paths was **dropped**.
* The 4-cut reconnection machinery (no path reversal, 4!/4 paths, canonicalise +
  dedupe) was already correct: it generated the 3 genuine candidates, 2 of which
  are double bridges after the correct filter.

Fix in `tsp/routes/md_dyn/descent.py` (uncommitted at STOP; see HANDOFF):
* new `_undirected_edges(t)`; `double_bridge_kicks` now filters with undirected
  edges (`len(eset & _undirected_edges(c)) == n-4`), so it accepts exactly the 2
  non-identity 4-edge reconnections per 4-subset and rejects 3-edge reconnections;
  reversals are never double-counted (canonical form + one `seen` set; checked by
  the reversal-invariance assertion).
* `selftest_kicks` rewritten to use two *independent* undirected characterisations,
  neither reusing the enumerator's path code:
  (U) share exactly n-4 undirected edges (Rivest, 4 paths);
  (R) |symdiff| = 8 and the alternating cycles are vertex-disjoint (Rivest 4-opt
  criterion, implemented by `_alternating_cycles`); plus the combinatorial count
  `2*C(n,4)` (30/70/140/252 for n=6/7/8/9) and reversal-invariance of the set.
  `selftest` (engine vs naive descent) is unchanged and still passes.

**Not finished — states are now RED, and this is the exact point to resume from.**
After the fix `selftest_kicks n=6 trial=0` reports `|got|=1 |U|=15 |R|=0`. Both are
off by a *constant*: the filtered enumerator returns only kicks reached from the 4-cut
partition `p=(0,1,2,3)`-style *position order* while U gives 15 = 2*C(6,4)/2 and
R gives 0 (my `_alternating_cycles` says the shared-edge tours are not 4 disjoint
cycles). Two hypotheses, untested because of the STOP:
 (a) the enumerator yields only 1 of 15 distinct kick tours for this t — i.e. the
     `perm` loop's path splicing still loses candidates (most likely: the segment
     construction uses `t[p[k]+1 .. p[k+1]]` positions of the *input* orientation,
     fine for the 4 paths but the concatenations of the 4 paths then re-canonicalise
     to tours whose edge count must be compared on the *path* level, not the tour
     level) — this is a code bug, not a definition issue;
 (b) `_alternating_cycles`/R is mis-specified for a 4-opt move on 6 vertices (with
     n=6 a "path" may be a single vertex, so "vertex-disjoint cycles" degenerates and
     the count must allow an isolated vertex as a degenerate cycle).
 Because U and R disagree with each other (`U==R=False`), the selftest is correctly
 refusing to pass; do not trust any kick/transition number until U==R==got.

Consequence: **the transition-graph numbers in the sweep (STEP 2) and everything
downstream (D-MD-003, C-draft-2, E-MD-002 transition statistics) are INVALID.**
Descent/basin numbers are unaffected (they never call `double_bridge_kicks`), but
the sweep was not run in this block, so there is still **zero family data**.

Exact state at STOP: only `descent.py` modified (uncommitted); data dir still holds
just the predecessor's `uniform_n6_s0_best.npz` / `_first.npz`; no records published.
