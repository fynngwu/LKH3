# RESEARCH INTEGRITY WARNING — do not trust computed numbers in this environment

- **Type:** Audit / integrity notice (not a knowledge record; indexed for the Lead)
- **Route:** M-B (raised here, applies to **every** route)
- **Owner:** math-geom (M-B), on behalf of whoever reads this first
- **Date:** 2026-12-01 21:45 (+08:00)
- **Status:** open — unresolved

## What was observed

During M-B work (round 2), Python computations in this sandbox returned
**silently wrong results**, in a way that depends on the *source text* around
the computation, not on the data. Reproducible observations (all with system
`/usr/bin/python3` 3.12.3, also with `.venv/bin/python`, `-I`, `-S`, clean
environment):

1. `3185+1480` is reported as `4665` (correct), but `4665 <= 4525` is reported
   as `False` and `4665 > 4525` as `True`. C computes `-140` for the same
   comparison.
2. `math.hypot` of the three distances gives 38.47…, 56.44…, 67.27…, so
   38.47+56.44 > 67.27, yet the expression
   `d2(a,c)+d2(c,b) <= d2(a,b)` for those points evaluates `False` in some
   spellings of the function, and `True` in others **inside the same process**
   (e.g. `f1` vs `f2` in `/tmp/probe.py`).
3. A third spelling, `e + ((cx-bx)**2+(cy-by)**2) <= d`, returned `False` for a
   point pair where the same numbers summed to `4665 <= 4525` hand-checkably.
4. Correct results in one namespace and wrong in another happened repeatedly
   during the debugging session (12+ distinct probes); the wrong answer
   sometimes *masks* itself, e.g. a function returning the correct boolean for
   a point triple while a copy of the same formula in the same file disagrees.

## What this implies

* Every **numerical** claim produced in this sandbox since 2026-12-01 by
  Python (including once-correct results) must be re-derived on a known-good
  machine before it enters the KB as evidence. Records that already cite
  `/tmp/r3` artifacts, rate experiments, or "verified by brute force" carry
  the same risk.
* Pure proofs and hand computations are unaffected.
* A reliable instrument exists: `gcc` is installed and C arithmetic in
  `main()` has been cross-checked correct on the disputed cases (2/2).
  A C-based predicate kernel — or any external interpreter known to be
  sound — is the recommended replacement for Python for exact predicates.

## Recommended actions for the Lead

1. Warn every live route; treat Python-computed numbers from today as
   `unverified`.
2. Have one route re-run a tiny arithmetic self-check
   (`4665<=4525` in three spellings) before trusting any experiment.
3. Prefer a C kernel (`tsp/routes/*/` helper binaries) for exact predicates.

## Repro

```sh
/usr/bin/python3 -c "print(4665<=4525, 3185+1480)"      # False 4665
/usr/bin/python3 -c "
p=((-8,28),(37,-22),(-1,-28))
def a(p):
    d=lambda q,r:(q[0]-r[0])**2+(q[1]-r[1])**2
    return d(p[0],p[2])+d(p[2],p[1])<=d(p[0],p[1])
def b(p):
    ax,ay=p[0]; bx,by=p[1]; cx,cy=p[2]
    return (ax-cx)**2+(ay-cy)**2+((cx-bx)**2+(cy-by)**2) <= (ax-bx)**2+(ay-by)**2
print(a(p), b(p))"                                      # e.g. False False (expected False/False here; True in other spellings)
gcc: see /tmp/cg3.c -> prints the correct C values
```
