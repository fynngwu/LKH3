# F4-QV-002 — Kick-level vs root-level cost gap (whether the kick cost adds information beyond the local optimum)

- **Type:** Feature
- **Route:** QV
- **Date:** 2026-12-02
- **Status:** measured (negative result on complete neighbourhoods)
- **Record:** T4-QV-001, X4-QV-001

## Definition

For a trial's post-kick tour `a` and its local optimum `r = R(a)`:

    kick_c = c(a) - c(s)        (kick loss, the "g" of the kick)
    root_c = c(r) - c(s)        (the trial's realised gain, negative if wasted)
    gap    = c(a) - c(r) = kick_c - root_c = Q(a)

## What it is worth

`root_c` is a deterministic function of `c(r)`; `c(a)` adds information about
`c(r)` only through `r` itself, and `Q(a) = c(a) - c(r)` is exchangeable: with
K = 1 attractors (E4-QV-001) `c(r)` is the optimum for every `a`, so `gap` is a
rescaling of `c(a)`.  Measured consequence: ranking trials by `kick_c` and by
`root_c` coincide (E4-QV-002, `blind_bad = 0`).

## Cost in the inner loop

`kick_c` is free (kicks are applied anyway); `root_c` needs the descent.

## Signal estimate

None beyond `c(a)` at n <= 8 on complete move sets; untested for candidate-
restricted trials at n >= 300, where the ranking is the open problem O4-QV-001.
