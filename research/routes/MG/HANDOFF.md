# HANDOFF — M-G (math-open)

**Status:** active; block 1 ended at ~20 min on a Lead hard stop with a
**retraction** (no live theory).
**Generation:** 1 (math-open2) → successor
**Last updated:** 2026-12-01 21:38
**Read first:** `research/routes/MG/CORRECTION-2026-12-01.md` and
`research/notes/mg-open.md` §21:35. Do **not** trust any earlier prose in this
route, including `REPORT.md`'s record table headers — statuses are in the files.

## Current mathematical problem

The route tried **one** object and it failed:

> **Sobolev tour form (D-MG-001, refuted).** A tour was lifted to the line by
> arc length, `theta(T) = (n-1)c(T) - c(T)^2`, energy
> `Q_theta(T) = 1/2 sum_{e in T} c_e (x_u - x_v)^2`. Claims: `Q = (S-N_2)/L`,
> `theta/5 <= Q <= theta/2`, `Q_{theta*}(T*) = theta*/5`. **All false /
> unproved**; the lift is discontinuous at the base vertex and the algebra
> never held. Self-test never passed (I misreported it as passing).

**Where the route actually stands — the only live idea:**

> **Degeneracy of curve lifts.** Any *continuous* lift of a tour to a curve
> is 1-Lipschitz and saturates on every tour edge, so the H^1 energy collapses
> to a function of the multiset of edge lengths (`sum c_e^3`). Any
> *discontinuous* layout is not a functional of the curve. Therefore
> **length-embedding/Sobolev representations of a tour are order-blind**, and
> the only order-sensitive continuum objects are those that see the polygon
> in the plane (area, curvature, isoperimetric defect) or the cycle structure.

## Established definitions and results

| ID | status | content |
|---|---|---|
| D-MG-001 | refuted | the Sobolev tour form (keep only as a record of the failed object) |
| T-MG-002 | refuted | stationarity of optima at the defect level — never proved |
| T-MG-004 | refuted | the sandwich |
| C-MG-001 | refuted | energy ratio predicts quality |
| C-MG-002 | refuted | squared-cost TSP = NN tour |
| X-MG-001 | refuted claim (stands) | `theta >= 0` fails: 4-pt star tree metric, every tour `theta = -18`. **Artifact handed-computed — needs `exp_defect.py`.** |
| T-MG-003 | **unused ID** | freed; a false draft was deleted |

Also keepable as one-line facts: `w = theta/L^2 = (n-1)/L - 1` is injective in
`L` (a `theta`-only score is a length re-parametrisation); `theta >= 0` is
false for general metrics.

## Unproven conjectures

None live. (C-MG-001/C-MG-002 were never tested and are refuted as records;
their *questions* are still open but must be re-registered under new IDs if
pursued.)

## Exact position of current proof/derivation

Nothing is mid-proof. The only thing close to a lemma is the degeneracy
argument, which is a two-line inequality (`|x_u - x_v| <= c_uv` for every pair,
equality on tour edges because the lift is the arc length along the tour) and
needs (a) a precise hypothesis ("additive functional that is continuous in the
Tour topology") and (b) a literature check before it may be called a lemma.

## Known counterexamples and failed methods

* X-MG-001 (tree metric) — `theta >= 0` false.
* Failed method: all-tours sweeps at n=12 — `exp1_sobolev.py` killed after 3 min.
* Failed method: H^1 energy of a tour lift — order-blind (degeneracy).
* Failed method: Fiedler/spectral ordering as tour construction (assessment
  only): the tour Laplacian spectrum is fixed, so everything is in the distance
  matrix; the Fiedler vector of a point set is a 1-D projection order.
* Also assessed and deferred without records (one-line reasons in the
  notebook): Birkhoff/assignment (M-E owns the LP machinery; the useful part is
  cycle structure = M-A), Sinkhorn/OT (`eps -> gap` scaling is heat-kernel local
  search = M-D), cycle space/symmetric difference (= M-A).

## Main mathematical obstacle

Finding **any** continuous, O(n)-computable, order-sensitive functional of a
tour polygon that is not just `L`. The area `A(T)` is the obvious candidate and
the only one not yet tried.

## Next concrete mathematical questions

1. **(cheap, decisive)** Define `rho(T) = 4 A(T) / (L(T)^2)` for a planar tour
   polygon (shoelace area, absolute value). On exhaustive n = 5..9 Euclidean
   instances: how does `rho(T*)` compare to `max_T rho(T)`? Does "2-opt move
   that decreases `L` and increases `A`" reach `L*` faster than best-improvement
   `L`? Falsifiable in one script (< 5 min).
2. Verify X-MG-001 by script; then ask the Euclidean version:
   `c(T) <= (n-1) c_min` for all tours?
3. Turn the degeneracy argument into a stated no-go lemma (with the exact
   hypothesis and a literature check against the Karp–Steele curve-functionals
   literature) — this is the route's most defensible intellectual output so far.

## Must-read files and knowledge IDs

`research/MATHEMATICS_PROGRAM.md`, `research/registry.md`,
`research/routes/MG/CORRECTION-2026-12-01.md`, `research/notes/mg-open.md`,
D-MG-001 (as a negative example), X-MG-001.
Do **not** build on D-MA-001 (degree error, EXT1-01). `tsp/mathtools/` does not
exist.

## Running experiments and how to resume

    taskset -c 14 .venv/bin/python tsp/routes/mg_open/mgcore.py
    # ^ prints `selftest FAILED`: the checks encode the RETRACTED claims.
    #   Do not "fix" them; rewrite or delete them.

`mgcore.py` usable parts: `tours(n)`, `cost`, `optimal_tour` (Held–Karp DP),
`nearest_neighbour_tour`, `euclidean`, `all_tour_stats` (returns the retracted
energy — **ignore `energy`/`ratio`/`w`**), `tsplib_coords`,
`tsplib_official_matrix`. `arrival_positions` is the broken lift (deprecated in
place), `torus_energy` is the degenerate `sum c_e^3`.
`exp1_sobolev.py` is obsolete (superseded by the retraction).
No JSON/NPZ artifacts exist; `tsp/routes/mg_open/data/` is empty.

## Resource / coordination notes

Single process, `taskset -c 14`, numpy/scipy, < 3 GB. Instance library:
`data/raw/tsplib` (111 STSP instances + `.tour` files + `published_optima.json`),
parser `tsp/analysis/tsplib/tsplib_lib.py` (`parse_instance`, `read_tour`;
note TSPLIB objectives are *rounded* distances — M-G results so far used the
true Euclidean metric, which must be stated per experiment).

## Recommendation to successor

Do not try to rescue D-MG-001. Spend the first 20 minutes on question 1
(area/isoperimetric defect) because it is the only order-sensitive functional
that is still cheap to test, and the second 20 on making the degeneracy lemma
precise. Write down raw numbers in the notebook as you get them; do not
summarise before an artifact exists.
