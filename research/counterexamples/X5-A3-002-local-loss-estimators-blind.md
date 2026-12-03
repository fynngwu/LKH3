# X5-A3-002 — Local (per-block) loss estimators are blind to joint lock cost

- **Type:** Counterexample
- **Route:** A3
- **Owner:** a3b (A3 route lab, Round 5, second launch)
- **Date:** 2026-12-03
- **Status:** refuted ("loss is predictable from local data only" — refuted for S1; the numerical evidence for S2 is in E5-A3-002)
- **Strength:** proved by explicit witness (S1) + numerical (S2)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** L5-A3-001, L5-A3-002, E5-A3-002

## Statement

The BRIEF asks whether the loss of compressing a block is predictable from
**local data only** (block length, internal edge lengths, port gaps) — no
reference optimum. This record refutes the strong form ("the loss of a lock set
equals the sum of the losses of its members") and identifies the exact reason:
`R` is a *minimum over tours*, and the cheapest tour can be globally
incompatible with a combination of individually free locks.

Witness (the Round-5 A1 fixture, reproduced with `a3strat.f1_*`):
`c(0,1) = c(2,3) = a`, every other edge `b = 2a`:
`R({01}) = R({23}) = 0` **but** `R({01, 23}) = 2(b − a) = 2a > 0`.

## Assumptions

Exact-integer symmetric matrix, a = 1, b = 2 (4 nodes). No metric assumption
needed for the S1 fact; the instance is not Euclidean.

## Motivation

A9's decision rule was going to rank blocks by a local loss estimate. This record
says which estimates are *sound* (an upper bound on the true loss of a set) and
which are not: only estimators that come with the joint structure (`L5-A3-002 §3`
exact test, or `M_B` interface data) are sound.

## Derivation

The fixture: tours on 4 labelled vertices are the three cycles
`{01,12,23,30}` (cost `2a+2b`), `{01,13,32,20}` (cost `2a+2b`), `{02,21,13,30}`
(cost `4b`). With `b > a`, the optimum is `2a+2b`, achieved by both cheap tours,
each of which contains exactly one of `{01, 23}`. So each singleton lock is free.
Locking both `{01, 23}` leaves only the all-`b` tour, cost `4b`; the loss is
`4b − (2a+2b) = 2(b−a)`.

Formally `I(e,f) = R({e,f}) − R(e) − R(f) = 2(b−a) > 0`, the strictly positive
Möbius interaction already recorded by the instrument selftest
(`tsp/mathtools/coarsen.py`, "A1 case 2").

## Evidence

```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all S
```

prints, under `=== constructed failure cases === F1`:

```
F1 4-node matrix (a=1, b=2) ... local freeze gain per singleton block : [0, 0, 0, 0]
   R(each cheap edge)                                   : 0
   R(both cheap edges jointly)                          : 2
```

and the second constructed case:

```
F2 uniform 8x8 matrix: opt=8 s1=8 s2=8   (every loss 0, zero discriminating power)
F3 6-point witness  : opt=38 s2=38 s1=46 (S1 pays 8, S2 pays 0)
```

**F2 is itself a failure case of the predictability study:** on a uniform matrix
every local feature is identical and every loss is zero, so any predictor — right
or wrong — scores perfectly. A predictability claim must be validated on
non-degenerate, mixed-length instances (E5-A3-002 uses L1/incumbent-port
features and group-CV, and reports the negative result on S1 as well).

## Counterexamples

The A1 fixture (above) refutes additivity of per-edge `R`. `R` is additive
**only** in the special case where no interaction term is positive; `L5-A3-002 §3`
gives the exact test.

## Status

Refuted in the strong (additive / per-edge local) form. Weaker statements —
"local features explain a fraction of the variance of the S1 loss" — are tested
numerically in E5-A3-002.

## Implications

- Local estimators may be used to *propose* candidates (cheap, no re-solve) but
  a decision must be certified by `locked_min_ports(C, F ∪ {g})` or by comparing
  the S2 optimum against `opt(C)`.
- Any "predictability" experiment must include a uniform-matrix control arm (F2)
  and a size-≥3 control (L5-A3-001 L4).

## Open Questions

1. Is there a local *certificate* (a quantity computable from `M_B` alone) that
   lower-bounds the true loss of a block set? None is known; the interface
   matrices give an exact value for S2 per partition but not a per-block bound.

## Review Notes

Unreviewed.
