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


## 1b. Data policy: summaries in git, raw data on disk (user directive, 2026-12-03)

The repository must stay small. **Raw experiment data is never committed.**
What may be committed:

- knowledge records (`research/{definitions,lemmas,theorems,counterexamples,
  empirical-findings,conjectures,open-problems,derivations,algorithms,features}/`),
- route reports, notebooks and handoffs (`research/**/*.md`),
- summary tables and small ledgers (`*.md`, small `*.json` indices such as
  `data/raw/tsplib/INDEX.json`, `published_optima.json`),
- code, tests, patches, and the dataset of record (`data/raw/tsplib/`).

What is ignored by `.gitignore` and must stay out of every commit:

- `tsp/routes/*/data/`, `research/agents/*/data/`, `data/analysis/{runs,coverage}/`,
  `data/runs/`, `tsp/runs/`, generated instances, build trees.

Every record or report that cites a number must carry the **command that
regenerates it** and the summary table, so the raw data can be deleted without
losing the conclusion. If a result exists only as a data dump, it is not yet a
result.

History was rewritten once on 2026-12-03 to remove the data payloads that had
accumulated (backup bundle at `/tmp/lkh3-backup/` on the originating host).
Do not re-add them.

## 1c. Round-completion checklist (binding)

A round is complete only when all of these hold:

1. `git status --short` is empty (no uncommitted research output).
2. `git add` covers knowledge records, route reports, patches and summary tables
   — and nothing matched by the data policy above.
3. One commit names the round and its headline results.
4. `git push origin master` succeeds.
5. `git ls-remote origin master` equals `git rev-parse HEAD` (verified against
   the remote, not against the local reflog).
6. The pushed hash and a one-line summary are appended to
   `research/notes/lead-log.md`.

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

## 5. Subagent dispatch: prefer the opencode channel, at most 8 in parallel

User directive (2026-12-03). **Every dispatched subagent goes through the opencode
model channel by default**, not through `wb2api`.

Route to prescribe explicitly on each call:

```
provider = "cc-switch-open-code-go"
model    = "deepseek-v4.1-flash"
```

This is the gateway the operator's own `~/.config/opencode/opencode.json` uses
(`opencode-go/deepseek-v4.1-flash`). Reasoning effort ids on this route are
`off`, `high`, `max`; use `high` for ordinary route-lab work and `max` for hard
judgment and independent review. Omit `provider`/`model` only if the route is
unavailable — a bare `subagent()` call falls back to the profile default, which
may be `wb2api`.

- **Never silently fall back to `wb2api`.** If the opencode route errors or is
  rate-limited, say so and stop, or wait and retry. Switching channels mid-round
  makes the round's provenance ambiguous.
- **Hard cap: at most 8 opencode subagents in flight at once.** Larger fan-outs
  must be batched into waves of ≤ 8, waiting for a wave to finish before starting
  the next. This applies to `subagent`, `subagent_fork`, and to `workflow`'s
  `parallel()` / `pipeline()` stages alike — size those scripts so no more than
  8 children are live at any moment.
- The cap is per-session and counts only opencode children; it is not a budget
  for how much work a round may do, only for how wide one wave may be.

Smoke test of the route (use `subagent` with the three fields above and a prompt
that asks for the single line `OK-OPENCODE-PROVIDER`). It was verified working on
2026-12-03.
