# R4-EV — Evaluation & adversarial review lab notebook

Route: EV (Round 4). Opened 2026-12-02 17:37 Asia/Shanghai. Charter:
`research/RESEARCH_PROMPT_ROUND4.md` (§5, §6), `AGENTS.md`,
`research/algorithm_eval_protocol.md`, `research/solver-discovery/evaluation/README.md`.

## 0. Question of this block

Build the measurement layer that every Round-4 solver claim is held to, and
establish the baseline record. Not tuning any algorithm.

## 1. Pre-registered plan (written before running anything heavy)

| # | Task | Artifact | Falsification / "done" test |
|---|------|----------|-----------------------------|
| T1 | Verify reference data: parse 111 TSPLIB instances; recompute the 22 reference tours vs `published_optima.json`; list the missing ones; generate the 8 `*_r4_*` instances | `research/agents/R4/ev/data/reference_audit.json`, `generated_ledger.json` | Any reference tour whose recomputed length ≠ published optimum is an integrity alarm (report, do not "fix"). |
| T2 | `tsp/routes/r4_ev/bench.py` measurement driver | code | Must refuse to publish a row lacking `meta.json` + a tour that passes the independent verifier. |
| T3 | Baseline record: reference LKH on the dev suite, primary budgets, seeds 1–3, serial, `taskset`-pinned | `research/agents/R4/ev/data/baseline_dev.jsonl` + markdown | Total wall time < ~40 min; drop to 2 seeds if load ≥ 4 and record the reduction. |
| T4 | `tsp/routes/r4_ev/verify.py` independent verifier (+ selftest: 22 reference tours, ≥2 corrupted tours) | code + `data/verify_selftest.json` | Selftest must catch both corruptions and pass all 22 references. |
| T5 | HANDOFF.md in charter format; append measured facts to `research/solver-discovery/evaluation/README.md` | docs | — |

## 2. Commands run

(appended as executed)

## 3. Results

## 4. Vetoes and integrity findings

## 5. Open / next
