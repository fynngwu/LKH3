# Repository rules (binding for every agent session)

These rules are binding for the Lead agent and for every route lab that works in
this repository. The full research charter is `research/MATHEMATICS_PROGRAM.md`;
this file holds only the operational rules that must never be overlooked.

## 1. Push at the end of every research round

**A round is not finished until its commits are on `origin/master`.** This is a
user-mandated rule (2026-12-02). Unpushed work is lost work, because a session
can end at any moment.

At the end of each round, in this order:

1. `git status --short` — there must be no uncommitted research output. If a lab
   agent was killed mid-write, triage its partial files first: commit what is
   finished and self-consistent; finish or explicitly mark the rest.
2. `git add` the knowledge base (`research/`), route files, notebooks,
   instruments (`tsp/`), and summary artifacts. **Keep out** the
   heavy/regenerable paths already in `.gitignore`: `tsp/runs/`,
   `tsp/routes/*/data/raw/`, `tsp/routes/*/data/logs/`,
   `tsp/routes/*/data/tours/`, `tsp/instances/generated/`, `vendor/builds/`,
   `.venv/`.
3. Commit with a message naming the round and its headline results.
4. `git push origin master`.
5. Confirm: `git status -sb` shows no `ahead` marker, and
   `git log --oneline origin/master -1` is the new commit.
6. Record the pushed hash in `research/notes/lead-log.md` with the round summary.

## 2. Persistence and IDs

- Knowledge lives in files, not in context. Every agent must be able to resume
  from `research/registry.md` plus its own notebook.
- IDs are permanent: never renumber or delete a record. Retract with a status
  change, a `## Correction history` section quoting the offending sentence, and a
  new ID for the replacement.
- Namespaces in use are listed in `research/registry.md`. A successor must
  `ls research/` for its route's IDs before minting any.
- One live agent per route at a time.

## 3. Evidence standards (summary; full text in the charter §2)

- Numerical evidence never promotes a record to `proved`; only an independent
  `AUD-V-*` review can.
- Every published δ* must carry a `lpmatrix.verify_witness` result in the same
  table (`local=True, optimal=False, metric_ok=True`).
- Every cross-route comparison must state both sides' conventions (LP
  normalisation, directed vs undirected counting, marginal vs joint entropy,
  rooted vs unrooted duals). These four are the programme's most frequent error
  mode.
- A selftest must be checked against an *independent* quantity: a test derived
  from the same mistaken belief as the code passes reliably.
- A counterintuitive boolean is more likely to be the correct answer than a
  broken tool. An integrity alarm must be reproduced by a second party before it
  is propagated.

## 4. Reference tours are a research instrument only

TSPLIB reference optima and optimal tours may be used to *find* mathematical
structure, construct counterexamples and verify conjectures. No algorithm that is
evaluated for performance may read a reference tour or the true optimal value.
See `research/algorithm_eval_protocol.md`.
