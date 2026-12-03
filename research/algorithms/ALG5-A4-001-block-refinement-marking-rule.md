# ALG5-A4-001 — Mark-or-stop rule for block refinement (measured, mostly a non-result)

- **Type:** Algorithm (marking rule)
- **Route:** A4
- **Owner:** a4 (Round-5 route lab A4)
- **Date:** 2026-12-03
- **Status:** tested (mature incumbents: degenerate / non-result; non-optimal control: a real, measured ordering)
- **Strength:** numerical
- **Provenance:** [LITERATURE: Dörfler, "A convergent adaptive algorithm for Poisson's equation", SIAM J. Numer. Anal. 33(3), 1996 — the marking heuristic "mark a minimal set carrying a fixed fraction θ of the estimated error"; applied here as an analogue only, no convergence claim] / [ORIGINAL] the measurement.
- **Review:** unreviewed
- **Dependencies:** L5-A4-001, E5-A4-001, X5-A4-001, D4-RE-001 (segment stability predicates), `tsp/mathtools/coarsen.py`

## Statement (the mechanism, as a procedure)

Exact small-instance setting. Given the incumbent `T`, a partition of the tour into
`n / b` contiguous **blocks** of size `b` (default `b = 2`), and a budget `m` blocks:

1. `est(B) := min{ c(S) : S a tour containing block B as a sub-path } − OPT`
   (exact here; in a large instance replace `OPT` by `c(T)`, which is what the
   coarse marker would use).
2. **Rule `top`**: mark the `m` blocks with the largest `est`.
3. **Rule `dorfler(θ)`**: mark the smallest set `M` with `Σ_{B∈M} est(B) ≥ θ · Σ_B est(B)`.
4. **Rule `dorfler_k(θ)`**: take `M` from (3) and, if `|M| > m`, keep its `m` largest.
5. Evaluation (exact): the best tour consistent with all marks,
   `min{ c(S) : S ⊇ every marked block path }`, reported as `excess = that − OPT`,
   plus the true total error of the marked blocks.

The "mark-or-stop" part: if `Σ_B est(B) = 0` (equivalently `c(T) = OPT` for the
block partition) **stop**; otherwise mark.

## Derivation chain

- The estimate `est(B)` is the exact compression error of a path block; on a mature
  incumbent every block satisfies `est(B) = 0` (E5-A4-001: `R(e) = 0` for all edges).
- Dörfler's rule needs a non-degenerate error estimator: with `Σ est = 0` the
  "smallest set carrying θ of the total" is ill-posed (every set carries 100 % of
  zero). The implementation therefore marks one block for every `θ` (see table).
- Under an exact estimator, **any** rule that marks a set containing all blocks with
  `est > 0` recovers `OPT`; conversely marking blocks with `est = 0` cannot change
  the optimum. So a marking rule can only lose by marking *too few* positive blocks;
  `top` and `dorfler` differ only in *which* blocks get the budget, not in whether
  the optimum is reached — unless the estimator is inexact (the realistic case).

## Evidence

Command: `.venv/bin/python -m tsp.routes.r5_a4.experiment --dorfler`
(n = 8, 10 Euclid, block size 2, budget `m = n/2`; incumbent = mature LKH tour and,
as control, the half-median-cost tour of the enumerated space).

**Mature incumbent (degenerate).** Every block has `est = 0`, `Σ est = 0`; every rule
gives `excess = 0` with `n_marked ∈ {1, m}`:

| rule | n=8 | n=10 |
|---|---|---|
| `top` | 4 blocks, excess 0 | 5 blocks, excess 0 |
| `dorfler(0.3…0.9)` | 1 block, excess 0 | 1 block, excess 0 |
| `dorfler_k(0.3…0.9)` | 1 block, excess 0 | 1 block, excess 0 |

**Non-optimal control (well posed).** `T` = half-median-cost tour, so `est ≠ 0`
(n = 8: `est = [..]`, `Σ est = 2476`; n = 10: `Σ est = 2349` etc.):

n = 8, `c(T) = 4831`, `OPT = 2816`:

| rule | blocks | excess over OPT | true marked error |
|---|---|---|---|
| `top` (m = 4) | 4 | **2015** | 2476 |
| `dorfler(0.3)` | 1 | **751** | 751 |
| `dorfler(0.5)` | 2 | **1405** | 1388 |
| `dorfler(0.7)` | 3 | **2015** | 1967 |
| `dorfler(0.9)` | 4 | **2015** | 2476 |

n = 10, `c(T) = 5882`, `OPT = 3074`, `m = 5`:

| rule | blocks | excess over OPT | true marked error |
|---|---|---|---|
| `top` (m = 5) | 5 | **2536** | 3879 |
| `dorfler(0.3)` | 2 | **1465** | 1835 |
| `dorfler(0.5)` | 3 | **1794** | 2654 |
| `dorfler(0.7)` | 4 | **2529** | 3389 |
| `dorfler(0.9)` | 6 | **2536** | 4355 |

Reading (measured, not assumed): at equal or *smaller* budget, the Dörfler set
reaches a **strictly lower residual excess** than `top` — 751 vs 2015 at n = 8 for one
block vs four, 1465 vs 2536 at n = 10 for two vs five. `dorfler_k` equals `dorfler`
whenever Dörfler's own set already fits the budget (so the budget is not the binding
constraint at small θ). Beyond `θ ≥ 0.7` the rules converge to `top`'s answer because
the covered-error criterion forces almost every positive block. **Caveat**: the
estimator is exact, so these numbers compare *marking choices*, not estimator
quality; with an inexact estimator the ranking may change. n = 2 instances only.

## Counterexamples / limits

- With an exact estimator and a partition into path blocks, `top` and `dorfler`
  agree whenever the positive-error blocks fit in the budget; the difference
  becomes real only with (a) a **non-exact** estimator and (b) a budget smaller
  than the number of positive blocks. Both are untested here.
- Dörfler's convergence guarantee requires a *reliable* (upper) estimator and
  nested meshes; neither exists for this block partition, so no convergence claim
  is implied.

## Status

`tested` 2026-12-03. On mature incumbents the question is degenerate (non-result);
on a non-optimal control the Dörfler set at fixed budget leaves a strictly smaller
residual (751 vs 2015 at n = 8). Two instances only; not a solver improvement and
not a reason to change any solver.

## Implications

- A "mark the smallest set carrying a fraction of the error" rule cannot be
  evaluated on mature incumbents: there is no error to carry.
- On a non-optimal state the Dörfler set is measurably more efficient per marked
  block than "top-m". That is a statement about *block choice under an exact
  estimator*; it is not a solver improvement and says nothing about wall time.
- The negative identification stands: the ACC marking question inherits exactly
  the vacuity of the 1-tree certificate when the state is mature.

## Open Questions

1. Non-optimal `T` (e.g. `T` = exact-window local optimum, gap 1–3): does `top`
   beat `dorfler_k` at fixed `m`? Reported metric: excess over `OPT` after marking.
2. Inexact estimator (replace `OPT` by the incumbent, or by an HK bound): does the
   ranking change and does `dorfler` become better than `top`?
3. Block size `b = 3, 4` and non-contiguous blocks (e.g. partition by candidate
   structure) — the only setting where the block structure could matter.

## Review Notes

(unreviewed)
