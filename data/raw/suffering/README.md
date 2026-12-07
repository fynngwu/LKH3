# Suffering-TSP dataset (dataset of record)

Downloaded 2026-12-07 from

    https://github.com/keldhelsgaun/LKH/releases/download/LKH-2-data/Suffering_TSP.tgz

sha256 `e51d24994609d62f7acef526ac3064e9c3cb02b5da7e6a2f2e5d736cfdcaf133`
(340 642 bytes).  The identical instance files are also in
`github.com/jonathan-h1/TSP-Instances` (commit `553b82d`), which is the
repository accompanying the paper.

Contents:

* `Suffering_TSP/INSTANCES/` — 200 EUC_2D TSP instances, `n = 128…221`.
  Two balanced families: `eax_*` (hard for GA-EAX) and `lkh_*` (hard for LKH);
  the trailing integer is the generator parameter.
* `Suffering_TSP/TOURS/` — 200 tours supplied by the authors (LKH best tours).
  They are **best-known reference solutions**, not ground truth; the exact
  optima proved in this repository are in
  `research/routes/R8M2/optima.json`.
* `Suffering_TSP/run`, `runAll` — the authors' LKH driver.  It passes
  `OPTIMUM = <tour cost>`, which is forbidden for our performance experiments;
  it is kept for provenance only and is not used by `tsp/routes/r8_m2/`.

Citation: J. Heins, A. Franke, M. Leyser, S. Dengel, P. Kerschke,
"The Suffering Salesperson: Measuring the Difficulty of TSP Instances and
Generating Instances with Weighted Anytime Runtime Performance",
Lecture Notes in Computer Science, vol. 16985, 2027.
