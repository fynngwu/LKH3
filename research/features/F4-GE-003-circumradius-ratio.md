# F4-GE-003 — Delaunay in-circle / circumradius ratio

- **Name:** `circ_r_hi`, `circ_r_mean`, `circ_r_lo` (code: `features.py::_circum_ratio`)
- **Expression:** `circ_r(p,q) = max_{x ∈ 10NN(p)\{q}} |px| / |pq|`; edge value = max (hi)
  and mean over endpoints. Equals the largest `ρ` such that the circle through
  `(p, q, x)` has centre at distance `ρ|pq|` from `p`: "how long is `pq` relative to a
  circumradius formed with a nearest neighbour".
- **Meaning:** a *long* Delaunay-type edge is one whose in-circle ratio to its nearest
  neighbour is small (it is a near-degenerate/spanning edge); tour edges should be
  mid-range.
- **Computation:** kNN + one division per neighbour.
- **Conditions:** needs a kNN list; float geometry.
- **Complexity:** O(k) per edge after kNN.
- **Data source:** as F4-GE-001.
- **Predictive contribution:** best-ranked pure *geometric* feature unconditionally
  (AUC 0.92–0.95 on pr1002/d1291), but conditional residual only median +0.068
  (9/9 positive) — the unconditional signal is distance rank in disguise
  (`dt_len_ratio` AUC 0.93).
- **Real solver contribution:** untested. It is the only feature whose conditional signal
  survives on the grid instance (g1k +0.052) where the lune features collapse.
- **Evidence grade:** EMPIRICAL (E4-GE-002). **Not** evidence of a geometric law: the
  pre-registered P1 (AUC > 0.6) was satisfied by a length artefact (Report R1).
