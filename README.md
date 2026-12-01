# TSP mathematics research — Phase-1 snapshot (2026-12-01)

This repository is the archival snapshot of the TSP mathematics programme as of
**2026-12-01 17:45 Asia/Shanghai**. It preserves the knowledge base, route
reports and handoffs, proofs/derivations, conjectures, counterexamples, negative
results, the research registry, the fusion plan, the evaluation protocol, and
the instrument code that existed at the close of the session. No mathematical
work was performed after that timestamp; this snapshot only archives and
packages the state.

## Start here

| entry point | purpose |
|---|---|
| [`research/INDEX.md`](research/INDEX.md) | **research index**: every route, every knowledge record, status, and original file path |
| [`ROOT_HANDOFF.md`](ROOT_HANDOFF.md) | global state, obstacles, next-session plan |
| [`research/MATHEMATICS_PROGRAM.md`](research/MATHEMATICS_PROGRAM.md) | charter, knowledge-base rules, evidence standards |
| [`research/registry.md`](research/registry.md) | route registry, owners, statuses, write scopes |
| [`reports/session-2026-12-01-summary.md`](reports/session-2026-12-01-summary.md) | what was produced, verified, refuted, or left incomplete |
| [`research/algorithm_eval_protocol.md`](research/algorithm_eval_protocol.md) | frozen evaluation rules for future `ALG-*` work |

## Review status — read before quoting

* The knowledge base contains **24 records + 1 fusion plan (25 files)**.
* **Every record currently carries `Review: unreviewed`.** No formal
  `Review: reviewed-by-AUD-V-*` link exists for any mathematical record.
* The independent verifier (route V) reports one **PASS** on `X-MC-001` and the
  n=8–12 non-Delaunay rate statistics, and one **FAIL** on the R6 §1.4 budget
  model; these verdicts are in [`research/routes/V/REPORT.md`](research/routes/V/REPORT.md),
  but they are not yet formal audit records.
* No `ALG-*` record exists and no new performance table is claimed. Numbers in
  route reports and notebooks are research measurements under the stated
  (often load-sensitive) conditions, not peer-reviewed results.

## Repository layout

```
research/                  knowledge base, routes, notes, audits, templates
  INDEX.md                 this snapshot's research index
  definitions/             D-* records (6)
  lemmas/                  L-* records (3)
  theorems/                T-* records (2)
  empirical-findings/      E-* records (4)
  counterexamples/         X-* records (2)
  conjectures/             C-* records (5)
  open-problems/           O-* records (1)
  derivations/             DR-* records (1) + fusion plan (1)
  routes/                  per-route REPORT.md / HANDOFF.md
  notes/                   lab notebooks (12)
  audits/                  infrastructure audit, verifier tools/artifacts
tsp/                       harness, baselines, route code, solvers
data/raw/tsplib/           111 TSPLIB instances, metadata, 19 verified tours
reports/                   phase reports and this session's summary
vendor/                    LKH-3 / EAX sources (binaries and builds excluded)
```

## Exclusions

The snapshot intentionally excludes credentials, caches, virtual environments,
compiled binaries, raw run directories, and regenerable experiment artefacts:
`.venv/`, `.pytest_cache/`, `__pycache__/`, `tsp/runs/`, `data/runs/`,
`vendor/builds/`, `tsp/**/bin`, `tsp/**/build`, `tsp/instances/generated/`,
and raw LKH trace logs under `tsp/routes/mf_info/data/logs/`. Generated
benchmark instances are reproducible from the fixed seeds in
`tsp/harness.py::SUITE_SPEC`. Reports may reference `/tmp/...` paths from the
original session; those local artefacts are not part of this repository.

Vendored LKH-3 and GA-EAX sources retain their upstream licences; see
`vendor/` and `tsp/baselines/eax/LICENSE`.
