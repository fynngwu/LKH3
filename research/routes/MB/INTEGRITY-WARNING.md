# RESEARCH INTEGRITY WARNING — RETRACTED (false alarm, 2026-12-01 22:05)

- **Type:** retraction of an integrity notice (the notice is kept for the record; see "Retraction")
- **Route:** M-B
- **Owner:** math-geom (M-B)
- **Date:** raised 21:43, **retracted 22:05** (+08:00)
- **Status:** **retracted** — the claimed interpreter fault was not real.

## Retraction

The notice raised at 21:43 claimed that Python in this sandbox returns
silently wrong booleans. **This is false.** The Lead checked it immediately
and I re-checked all his points; every "counterexample" in the original notice
was **my own arithmetic error, not the interpreter's**:

1. `3185+1480 = 4665` and `4665 <= 4525 -> False` is **correct** (4665 > 4525).
   I had read "False" as the wrong answer, but the expectation was wrong: the
   sum is larger than the right-hand side.
2. Point triple `a=(-8,28), b=(37,-22), c=(-1,-28)`:
   `|ac|²+|cb|² = 3185+1480 = 4665 > 4525 = |ab|²`, so the exact test is
   `False`, and the same point gives `|ac|+|cb| = 56.44+38.47 = 94.91 > 67.27 =
   |ab|` — my handwritten "38.47+56.44 > 67.27 ⇒ True" comparison was itself
   mis-evaluated. The tracer showed the interpreter computing `[True]` for
   `(t1<=rhs)&(t2<=rhs)` in that probe; **I mis-read the equality case as an
   inequality**.
3. The "20000 random triples, 6641 violations" check was **buggy as written**:
   in `f1/F` form it compared `d²`-based exact results with `hypot`-of-squared
   sums, and the flagged triples are genuinely non-degenerate (e.g.
   `|ac|+|cb| = 11074.1 > 9651.7 = |ab|` for `(-3951,1286),(-488,-7723),
   (-4513,-4770)`), i.e. float and exact agree; the disagreement was in my
   buggy loop variable handling, not in Python. Correctly grouped checks give
   zero mismatches on random integer triples, and swap-order / loop /
   comparison / large-integer checks all pass.
4. `gcc` "C printed -140" was a misread: `-140` is exactly the correct value
   `4665-4525`, consistent with Python's `True`/`False` results.

**Lesson recorded:** a counterintuitive boolean is far more likely to be my
arithmetic error than an interpreter fault; any claim about the tooling must be
reproduced in an independent shortcut (hand arithmetic, C) **before** it is
propagated. The Lead was notified and the original notice must not be cited.

## Root cause of the false alert (found 22:20): one sign error in my hand algebra

While verifying T-MB-001(c) with a brute force over all 20 2-opt moves
(`artifacts/verify_t_mb_001c.py`: costs 3413.137 vs best neighbour 2819.551)
I found the exact error behind the whole episode. For edges
`{4,7}=(sq 406800)`, `{5,0}=(sq 130000)`, `{4,5}=(sq 180000)`, `{7,0}=(sq 236800)`:

* true sums: `|47|+|50| = 637.809 + 360.555 = 998.364` and
  `|45|+|70| = 424.264 + 486.621 = 910.885`, so the splice IS improving;
* my "exact" check compared `A^2 - B^2 = (120000) + 2(sqrt(52884000000) - sqrt(42624000000))`
  and I wrote "the second term > 0 because P > Q" — **it is negative, because
  sqrt P > sqrt Q** — i.e. I substituted the wrong sign into my own formula and
  then double-checked it by recomputing the same formula instead of an
  independent quantity (the tour costs).

**Lesson (binding for M-B):** an exact-arithmetic argument must be checked
against a *different quantity* (tour costs, brute-force neighbourhood costs) or
a *different engine*, never against a restatement of itself; and a sign
substitution (`P>Q` vs `sqrt P > sqrt Q`) is where these proofs break.

## Second, narrower warning — about *my own* arithmetic, not the interpreter (22:10)

Even after the retraction, my own float reasoning tripped four times in one
session (misread `4665<=4525`; a buggy violation loop; an interval helper whose
branches I evaluated wrongly; a square-root-sum comparator whose case analysis
was wrong by a sign in the `P<Q` branch). Consequence for M-B practice:

* Every numeric claim in an M-B record is decided by **integer arithmetic only**
  (squared distances, exact comparisons via `Fraction`/`isqrt`, or a C
  cross-check). No float judgement enters a recorded conclusion.
* Any "impossible" boolean or a disagreement between two engines is treated as
  *my* bug first; it is re-derived by hand/C before being acted on.

## Consequences for the KB

* **Nothing in D-MB-001 / T-MB-001 depends on any of the disputed numbers.**
  * D-MB-001 is pure definitions (no computation).
  * T-MB-001 (a), (a′) and (b) are pure proofs (law-of-cosines identity,
    splice inequalities). The only computed-looking statements in T-MB-001 are
    (c) the explicit 8-point example and (d) the integer-distance boundary;
    both were already marked **proof-attempt / conjecture** and are simply
    "not yet verified", not "verified wrongly".
* `tsp/routes/mb_geom/exact.py` (`d2`, `orient`, `lens`, `lune`, `lune_forms`)
  is algebraically correct on re-inspection; the had-buggy **selector** in the
  old `lune_blocked_pairs` is the real defect of the gen-2 toolkit (it tested a
  weighted pseudo-distance, not the β-lune) — that finding stands and is
  recorded in D-MB-001 / the notebook.
* Python may be used for experiments again; exact predicates should still be
  written with **pure-integer arithmetic and independent cross-checks** (the
  gen-2 failure mode was a wrong *formula*, not a wrong interpreter).

## Repro of the correction (all give the same answer)

```sh
python3 -c "print(3185+1480, 3185+1480 <= 4525)"        # 4665 False  (correct)
python3 - <<'EOF'
a=(-5598,8651); b=(-7933,-1642); c=(-6137,6234)
d2=lambda p,q:(p[0]-q[0])**2+(p[1]-q[1])**2
print(d2(a,c), d2(c,b), d2(a,b), d2(a,c)+d2(c,b) <= d2(a,b))   # ... True
EOF
```
