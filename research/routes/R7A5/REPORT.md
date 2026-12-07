# R7A5 REPORT — Exact fragment order and orientation (Prototype B)

**Status:** route instrument **failed its own check**; the mechanism was measured
with the Lead's independent, brute-force-validated DP instead.
**Records:** `ALG7-A5-001`, `E7-A5-001`. **No numbers from `segdp.py`.**

## What happened

Route A5 wrote `tsp/routes/r7_a5/segdp.py` (a vectorised `O(m²2^m)` DP with an
internal cross-check). Its cross-check never went green:

```
AssertionError: DP result failed independent check: dp=693904 expanded=759899 valid=True (ok)
```

i.e. the value the DP reports is not the cost of the arrangement it reconstructs.
Two defects of the same family are documented in `ALG7-A5-001` (closure against the
wrong start orientation; reconstructing from another run's parent table). The same
class of defect appeared in the Lead's independent implementation and was caught
by the same assertion — which is why the assertion is in the record.

**Final state of the route's selftest (after its last edit, same day): 15 failures
of 30 systems, all of the form `bruteforce arrangement costs X != claimed Y` with
`Y < X`** (6 954 800 arrangements enumerated by brute force). The DP therefore
*under-estimates* the optimum — it is unsound, not only inconsistent — so it must
not be reused for any decision, including as a heuristic, until its selftest is
green. The likely cause (start-orientation seeding vs. closure indexing) is written
up in `ALG7-A5-001` "Instrument status".

## What was measured instead

`tsp/routes/r7_common/reference.py::exact_arrangement_dp` (Lead-owned,
validated against **all** `(m−1)!2^m` arrangements at `n = 10…20`, `m = 4…7`, 0
mismatches) produced `E7-A5-001`: on converged LKH tours the fragment class
contains **nothing better in 45/45 cells** across three fragment sources, and the
positive control recovers **1.000** of a deliberate 3–16 % damage once the cut
points align with the damage.

## Reproduce
```
.venv/bin/python -m tsp.routes.r7_common.reference --selftest
OMP_NUM_THREADS=1 taskset -c 18 .venv/bin/python -m tsp.routes.r7_a9.dp_ceiling
# positive control: the snippet saved in tsp/runs/r7_a9/results/positive_control.txt
```

## Next block
* `segdp.py` is worth one more hour: its outer DP is correct in structure and
  faster than the reference at `m = 14…16`; only the reconstruction is wrong.
  Do not quote it until `--selftest` reaches 0.
* The `m > 16` regime (greedy over supernodes + exact per-order orientations) is
  implemented in `r7_a9/amso.py` and unmeasured at scale.
