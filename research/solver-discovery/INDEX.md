# solver-discovery — Round 4 index

Entry point for the Round-4 programme "learning-guided solver discovery".

| need | file |
|---|---|
| charter, rules, success criteria, evidence grades | [RESEARCH_PROMPT_ROUND4](../RESEARCH_PROMPT_ROUND4.md) |
| global state, budget, inherited facts, allocation | [RESEARCH_STATE_ROUND4](../RESEARCH_STATE_ROUND4.md) |
| method families, evidence, duplicates | [METHOD_REGISTRY_ROUND4](../METHOD_REGISTRY_ROUND4.md) |
| suites, baselines, verifier, measurement queue | [evaluation/README.md](evaluation/README.md) |
| feature catalogue (one file per feature) | [../features/](../features/) |
| per-route reports and handoffs | [../agents/R4/](../agents/R4/) |
| Lead log | [../notes/lead-log.md](../notes/lead-log.md) (newest section) |

## Directory purpose

- `knowledge/mathematics/` — pointers to the mathematical records produced this
  round (records themselves live in the Round 1–3 KB with `*-<ROUTE>-4NNN`-style
  Round-4 IDs).
- `knowledge/features/` — summary tables of the feature catalogue (the catalogue
  itself is `research/features/`), including feature-family evidence grades.
- `knowledge/algorithms/` — mechanism summaries, with links to `ALG4-*` records.
- `knowledge/experiments/` — registry of Round-4 experiments: id, pre-registered
  prediction, command, data path, verdict.
- `knowledge/counterexamples/` — index of Round-4 falsifications.
- `candidates/` — frozen solver candidates submitted for measurement (each with
  a manifest: code revision, binary digest, parameters, seeds, prediction).
- `experiments/` — experiment driver scripts shared across routes.
- `evaluation/` — EV lab: suite definitions, baseline recording, queue policy.
- `reports/` — Lead-level round reports.

## Round-4 ID namespaces

- Knowledge: `<TYPE>4-<ROUTE>-<NNN>` where TYPE ∈ {D, L, T, X, E, O} and
  `<TYPE>` carries the round, e.g. `T4-DU-001`, `X4-RK-002`, `E4-LS-003`,
  `ALG4-SD-001`, `AUD-V4-001`. Features: `F4-<ROUTE>-<NNN>`.
- Route codes: GE, PR, DU, RK, QV, LS, RE, SD, AT, EV (see charter §4).
