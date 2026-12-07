# GA-EAX-restart 85 % budget calibration

Same 20 instances × 5 seeds as `budget_calibration.md`, 10 s nominal.
`1.00B` is the committed campaign cell; `0.85B` is the same arm killed at
8.5 s (its `SIGTERM` handler prints the incumbent).  Both costs are verified.

* paired cells: 100
* 0.85B better: **0**; equal: **69**; worse: **31**
* median gap change (0.85B − 1.00B): **0.00000 pp**
* mean gap change: **+0.03075 pp**

Cutting EAX by the same 15 % that LKH is already charged makes EAX worse in
31/100 cells and never better.  The campaign's asymmetry (LKH 85 %, EAX 100 %)
therefore **favours EAX**, not LKH; the LKH-vs-EAX conclusions in the report are
conservative for LKH.

Raw cells: `tsp/routes/r8_m2/data/calibration_eax/calibration.jsonl` (ignored).
Regenerate with `tsp/routes/r8_m2/calibrate_budget.py` plus the `--arm eax`
branch (added in the follow-up commit).
