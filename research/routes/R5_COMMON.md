# R5 common instructions (binding for every Round-5 route lab)

Read with `AGENTS.md`, `research/MATHEMATICS_PROGRAM.md`,
`research/RESEARCH_STATE_ROUND5.md` and your own `BRIEF.md`.

## Method (the research loop — mandatory)

1. **Simplest concrete case first** (n = 3–8): write vertices, the full distance
   matrix, the current solution, the optimum, every operation considered, each
   operation's cost change, and its effect on feasibility/connectivity. Compute
   by hand, then verify by an independent program.
2. **Change one condition at a time**; record what changes, what stays invariant,
   what co-varies, where a threshold appears.
3. **Replace numbers by variables**; re-derive.
4. **State a falsifiable conjecture** (objects, hypotheses, claim, failure modes).
5. **Hunt counterexamples immediately**: full tour enumeration at n = 4–8,
   integer distance matrices, triangle-satisfying random matrices, Euclidean
   points, clustered/collinear/symmetric configurations.
6. **Ship the verified relation as a reusable tool** with a selftest whose check
   is *independent* of the way the tool computes it.
7. **Use the tool on a harder problem**, then restart the loop.

## Rules

- No new theory names, no renaming existing mechanisms, no re-reading summaries
  in place of computation. Three loops without a new conclusion → change the
  approach (shrink the instance, build an extreme counterexample, weaken the
  hypothesis, borrow another route's tool).
- Distances are used exactly as given (integer or rational); state the
  convention (Euclidean exact vs TSPLIB rounded vs Manhattan) in every record.
  Never generalise a Euclidean result to rounded or general matrices.
- Ties, tour reversal, multiple optima, and degree-4 decomposition ambiguity must
  be handled explicitly.
- Reference tours/optima may be used to *find* structure and to build
  counterexamples; never as input to a solver that is being evaluated for
  performance.
- Honest status labels only. Your conjecture stays a conjecture until
  `AUD-V-5-*` review.

## Deliverables per block (all in your own directories)

```
research/routes/A<N>/BRIEF.md        (given; do not rewrite)
research/routes/A<N>/REPORT.md       (what was proved/measured this block)
research/routes/A<N>/NOTES.md        (the working derivations, hand computations)
research/routes/A<N>/HANDOFF.md      (next block: exact next case / next proposition)
research/{type}/<ID>-<slug>.md       (knowledge records, template below)
tsp/routes/r5_a<N>/*.py             (code + selftest, runnable with .venv/bin/python)
```

Every number in a record or report must carry the command that regenerates it
and a small summary table, so raw data can be deleted.

## Knowledge-record template

See `research/templates/KNOWLEDGE_RECORD.md`. Mandatory sections: research
question / simplest case with the real numbers / hand computation / definition /
generalisation to variables / conjecture or theorem / assumptions / proof or
evidence / counterexamples / scope / relation to prior work / next concrete
action. Header fields: Type, Route, Owner, Date, Status, Strength, Provenance
(`[REDISCOVERED]` unless you checked the literature), Review (`unreviewed`
unless audited).

## Hard prohibitions

- Do **not** run `git add` / `git commit` / `git push`; the Lead commits. Do not
  edit `research/registry.md`, `research/INDEX-*.md`, `MATHEMATICS_PROGRAM.md`,
  `tsp/mathtools/coarsen.py`, or another route's files.
- Do not modify vendored LKH sources.
- Do not start heavy benchmarks: this block is exact small-case mathematics.
  Anything above n = 12 needs the Lead's compute queue.
