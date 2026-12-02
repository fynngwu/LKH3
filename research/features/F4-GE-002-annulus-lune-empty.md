# F4-GE-002 — Gabriel-lune (β=1) and β=√2 emptiness

- **Name:** `lune1`, `luneS2` (code: `features.py::_lune_closed(beta=1)` and `beta=√2`)
- **Expression:** `lune_β(p,q) = 1[ L_β(p,q) ∩ X = {p,q} ]`, double-disk convention,
  `L_β = B(p,β|pq|) ∩ B(q,β|pq|)`.
- **Meaning:** β=1 is the "hyperbolic Gabriel" test (diameter disk enlarged by √2);
  β=1 gives the classic diameter-disk crossing-free condition in this convention only
  approximately; β=√2 is the value that appears in the M-B splice argument for the
  centre-moving family, not this one.
- **Computation:** as F4-GE-001.
- **Conditions:** as F4-GE-001. Nesting: `lune2 ⊆ lune√2 ⊆ lune1` (D4-GE-001).
- **Complexity:** as F4-GE-001.
- **Data source:** as F4-GE-001.
- **Predictive contribution:** conditional median +0.138 (β=1); rank-band AUC
  0.64–0.93. Strictly weaker than β=2 on 8/9 instances.
- **Real solver contribution:** untested; redundant with F4-GE-001 under nesting.
- **Evidence grade:** EMPIRICAL (E4-GE-002), non-sound (X4-GE-001).
