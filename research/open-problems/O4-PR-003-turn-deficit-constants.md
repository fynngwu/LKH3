# O4-PR-003 — Closed-form proof of the turn-deficit suprema on balanced legs

- **Type:** Open Problem
- **Route:** PR
- **Owner:** route-pr (Round 4)
- **Date:** 2026-12-02
- **Status:** open
- **Dependencies:** [L4-PR-001](../lemmas/L4-PR-001-triangle-perimeter-bound.md) §5

## Problem

With `ρ(a, c, R) = (a + c − sqrt(a² + c² + 2ac cos R)) / (R·sqrt(a² + c²))`
prove, for `1/2 ≤ a/c ≤ 2`, that `sup ρ` equals `2(2 − √2)/π² = 0.11871` on
`R ≤ π/2` and `√2/π = 0.45016` on `R ≤ π`, attained at `a = c` (`R = π/2`;
`R → π`).

## What is known

The grid (1,200×2,000 log-spaced in `(c/a, R)`) places both maxima at `a = c`;
on `a = c` the function is `ρ(R) = 2(1 − sin(R/2))/(R√2)`, whose maximum is
at `R = π/2` (`0.11871`) restricted to `R ≤ π/2`, and its limit at `R → π`
(`0.2251... `? recompute) equals `√2/π`. The reduction "the worst case has
`a = c`" is what needs proving: numerically, for every `R` the maximum over
`c/a` of `ρ` is at `c/a = 1` (4,000-point scan, 2,000 values of `R`).

## Why it matters

[T4-PR-002](../theorems/T4-PR-002-turn-deficiency-bound.md) uses a *summary*
parameter rather than a sharp constant, so the programme does not depend on
this. A proof would let a solver compare turn prices against a per-instance
calibrated constant `K(R)` with a guarantee.

## Smallest decisive step

Prove that for fixed `R`, `ρ` as a function of `λ = ac/(a²+c²)` is maximised at
`λ = 1/2`. `ρ = (a+c−g)/(R sqrt(a²+c²))` and both `(a+c)/sqrt(a²+c²)` and
`g/sqrt(a²+c²)` depend on `(a, c)` only through `λ` and `sqrt(a/c) + sqrt(c/a)`,
so the derivative can be computed explicitly.
