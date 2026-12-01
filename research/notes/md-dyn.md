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
