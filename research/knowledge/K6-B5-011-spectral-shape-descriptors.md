# K6-B5-011 — Spectral shape descriptors (HKS / wave kernel) as a TSP embedding: no admissible spectral kernel

- **Domain:** 3-D shape analysis (heat / wave kernel signatures)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** production (descriptors); research-frontier (the analytic kernels behind them)
- **Modules:** `CLASSIFY`
- **Scores:** gain=1 match=1 scope=2 overhead=2 difficulty=2 maturity=4 novelty=2 cheap=5 → priority=+9
  (1+1+2+4+2−2−2)
- **Sources:**
  - https://en.wikipedia.org/wiki/Spectral_shape_analysis — Laplace–Beltrami eigen-decomposition,
    the heat kernel `h_t(x,y) = Σ exp(−λ_i t) φ_i(x)φ_i(y)`, HKS `h_t(x,x)`, WKS as the
    Schrödinger analogue, and the "isometry invariance" justification of the descriptors.

## 1. Origin problem and history

HKS/WKS describe points by how heat (or a quantum particle) propagates around a *surface*. The
whole machinery is the spectral decomposition of an operator built from the surface's *intrinsic
metric*. [LIT] the fetched page gives the heat kernel formula and the isometry-invariance claim.

## 2. Core mechanism and data structure

Eigen-decompose the graph Laplacian (or Laplace–Beltrami), keep the first `k` eigenfunctions;
the descriptor at a point is `k` numbers; "where the heat flows" is encoded by the kernel's
decay, and the approximation to the *particle interacting with a potential* is exact for the
heat equation but not the wave equation.

## 3. Why it works (in its field) and why not for TSP

The heat kernel is built on an operator `L = D − A` with a *fixed graph*, and in graphics the
graph is the surface mesh — a representation of the object itself, not a decision structure. For TSP: any graph on `n` points (the k-NN graph, the
candidate graph, the tour edges + candidates) can be proposed. The programme's question is not
which graph but whether an *admissible* kernel exists: one whose value at `u` cannot change
when a near-optimal tour changes an edge at `u`. A tour edge change alters `L` at `u` and both
neighbours; the heat kernel is a *global* function of `L`, so `h_t(u,u)` changes even when the
tour change is 500 edges away. `[CAND/KILL]` For the class of **locally supported kernels**:
if the kernel vanishes outside a ball of size `t` (the only class that survives a tour-locality
requirement), it **is** a distance kernel and it is dominated by the Euler bound
(`X5-A5-003`) and by the candidate-edge literature (`E4-DU-001`); the spectral gap is 0 there
(uniform), and the only advantage of spectral methods — their non-local, global shape — is exactly
what makes them non-admissible here.

## 4. Complexity

Dense `O(n³)` eigensolve; sparse `O(n·k)` with ARPACK per descriptor; workspace `O(n)`.

## 5. Implementations

libigl (MPL-2.0 — https://github.com/libigl/libigl + licence text at
https://raw.githubusercontent.com/libigl/libigl/main/LICENSE.MPL2) exposes cotangent Laplacian and
mass matrices and HKS helpers; not vendored. The programme's `K6-B5-011` implementation is only the
naive dense `numpy.linalg.eigh` path, which does not scale past `n ≈ 2000` (cap n ≤ 5000 per the
charter).

## 6. Preconditions and known limitations

Needs a graph (paper-faithful: the surface mesh; TSP: a chosen graph — arbitrary); the descriptor
is only isometry-invariant on a metric surface. `EUC_2D` integer coordinates are *not*
isometry-invariant under the k-NN graph (k-NN breaks under scaling). Conclusion: the invariance
argument that made the descriptors useful in graphics does not survive on a k-NN graph of
points.

## 7. TSP sub-problem match

`CLASSIFY` only.

## 8. Transfer: `analogy-only`

The *concept* "use a heat kernel to compare local shapes" — with no admissible TSP kernel. Closed.

## 9. Target instance families

n/a.

## 10. Integration with LKH or our stack

None.

## 11. Expected gain and its source

[HYP] None over distance/edge features; in particular the descriptor cannot be computed from the
tour in a way that is invariant to far-away changes, so any classifier gain on dev instances
would be a memorisation of the instance family.

## 12. Expected cost

O(n³) dense at n = 1 400 ≈ seconds; O(nk) sparse.

## 13. Minimal falsifiable experiment

The cheapest decisive test of admissibility: take one tour, change one edge `500` edges away,
and measure `‖h_t(u,·) − h_t'(u,·)‖`; if it is non-zero (it is, by the global dependence), the
descriptor is not tour-local. Not run; the argument is structural.

## 14. Prior TSP attempts

`X5-A5-003` (spectral energy worse than edge count) is the same negative on a different spectral
quantity; `E5-A5-003` (exact nulls for coarse-residual prediction) also warns that spectral scales
do not predict. No HKS attempt in the records; none planned.

## 15. Risks and kill criteria

1. If a proposal reintroduces spectral methods under a new name (Laplacian spectra, random walks),
   the same admissibility argument applies; kill.
2. If the application is instance *retrieval* (not classification), spectra are fine — but that is
   S1/B2's job, not this route's.
3. Any evaluation must use group-CV over instances (the F2 warning in `X5-A3-002`).

## Cross-links

- `X5-A5-003`, `E5-A5-003`, `E4-DU-001`; B2 owns the spectral graph theory proper.
