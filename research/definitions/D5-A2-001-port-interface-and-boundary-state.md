# D5-A2-001 — Port, interface matrix and boundary state of a path block

- **Type:** Definition
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved (definitions are exact; every assertion below is checked by computation)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (Held–Karp DP; the "block / supernode with two ports" object is the standard decomposition TSP state; the multi-port pairing state is the standard "path-cover / matching" state)
- **Review:** unreviewed
- **Dependencies:** `tsp/routes/r5_a2/core.py`

## Statement

Let `C` be a symmetric `n x n` matrix with integer or rational entries, zero
diagonal (distances used exactly as given). Let `S ⊆ V`, `|S| ≥ 2`.

**Interface matrix** `M_S : S x S → ℝ`, `i ≠ j`:

```
M_S(i, j) = min { c(seq) : seq = (i, v_1, ..., v_{|S|-2}, j), {v_t} = S \ {i, j} }
```

(cheapest Hamiltonian path of `S` **from `i` to `j`**, any internal order).
`M_S` is symmetric-in-value only if `C` is symmetric; the *indices* are ordered.

**Endpoint (terminal) form** `Mac_S({i,j}) = M_S(i,j)` (for symmetric `C`).

**Block** `(S; ports)`: `S` is the vertex set, `ports ⊆ S` the vertices through
which the block exchanges edges with the rest of the tour.

**Boundary state** of `(S, ports)` for a *tour fragment* interpretation: the
data `(S, ports, cost)` that the rest of the tour sees. Three states occur:

| state | object | size |
|---|---|---|
| 2-port / "one entry–exit pair" | `{(a, b) : a,b ∈ ports, a≠b} → M_S(a,b)` | `p(p−1)` |
| 4-port ("two placeholders") | `pairing of 4 ports → cost`, pairing = perfect matching (3 pairings) | 3 |
| 4-port, closed (T-form) | `(T, pairing)`: `T ⊆ ports` = ports that must be *interiors*, `pairing` = perfect matching of `ports \ T` | 10 for `p = 4` |
| k-port closed (T-hull) | same with `|ports| = k` | `Σ_{t≡k (2)} C(k,t)·(t−1)!!` = 2 (k=2), 10 (k=4), 76 (k=6), 764 (k=8) |

where `n!! = n(n−2)(n−4)…1` and `(−1)!! = 1`.

**Multi-entry run count.** For a tour `τ` (cyclic vertex sequence) and a block
`S`, `runs_S(τ)` = number of maximal contiguous runs of `S`-vertices in `τ`.
`runs_S(τ) = 1` is the *single-entry* (contiguous) restriction `S1`.

## Assumptions

Symmetric `C` (all statements here are stated for symmetric matrices; the
oriented interface matrix is defined for any `C` but the merges below use
symmetry of the port pairs through `M(a,b) = M(b,a)` in value only).
No triangle inequality is assumed unless stated. Ties are irrelevant (all
quantities are minima).

## Motivation

Q2 of the round: *which small mathematical object represents a path block while
preserving the connection information needed to merge and restore it?* `M_S` is
the answer for "a tour visits the block once, through two ports"; whether that
is enough is decided in T5-A2-001 and X5-A2-002.

## Derivation

Definitions only. `M_S` is computed by
`core.interface_matrix` (Held–Karp) and cross-validated against the raw
permutation enumeration `core.interface_matrix_perm` and against
`core.contiguous_path_min`.

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s1
```

The BRIEF fixture `x = (0,2,3,6)`, `A={0,1}`, `B={2,3}`:

| pair | `M_AB` |
|---|---|
| (0,3) | 6 |
| (0,2) | 9 |
| (1,3) | 8 |
| (1,2) | 11 |

## Counterexamples

None (definitions).

## Status

proved 2026-12-03 (definitions; tables computed).

## Dependencies

`core.interface_matrix`, `core.interface_matrix_perm`, `core.path_cover_states`.

## Implications

The state size `p(p−1)` for a block with `p` ports is the reason the coarse
solver is a DP over blocks with port-pair states (T5-A2-004) and why free port
pairs (T5-A2-002) must be carried explicitly.

## Open Questions

Exact state count when blocks have *more than one* internal optimum with
deleterious tie-breaking (X5-A2-004) — see HANDOFF.
