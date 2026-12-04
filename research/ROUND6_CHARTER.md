# Round 6 charter — Cross-domain algorithm mining and transfer (CDM)

Opened 2026-12-04 by the Lead. Binding for every route of this round, in addition
to `AGENTS.md` and `research/MATHEMATICS_PROGRAM.md`.

Read order for any agent of this round:

1. `AGENTS.md` (repository rules; evidence standards; subagent channel).
2. this file;
3. `research/domains/PRIOR_COVERAGE.md` (what Rounds 1–5 already did — do not redo);
4. `research/RESEARCH_STATE_ROUND6.md` (state line, standing negatives, open items);
5. your own `research/routes/<route>/BRIEF.md`.

## 0. Why this round exists

Rounds 1–5 improved *decision rules inside LKH* and then *compression of degrees
of freedom*. Both were disciplined and both produced mostly negative results:
five rounds, no equal-budget win over LKH-3.0.6. The programme's own record says
the bottleneck is not the absence of a clever local rule but the absence of a
**different computational organisation** of the problem.

Round 6 therefore stops asking "which rule inside LKH" and asks:

> Which mature algorithm, from a field that has spent decades on problems with
> the same *computational shape* as the TSP, has a mechanism we have never
> tried — and what is the cheapest experiment that would show whether it
> transfers?

A transfer that fails is a result. A transfer that is claimed without a
falsifiable experiment is not a result.

## 1. Deliverables of the round (block 1 = knowledge base and research map)

| # | deliverable | where | owner |
|---|---|---|---|
| D1 | 12 domain reports | `research/domains/B*.md` | B1–B12 |
| D2 | ≥100 technique profiles, 10–14 per route | `research/knowledge/K6-*.md` + `INDEX.md` | B1–B12 |
| D3 | 2–3 transfer hypotheses per route (≥24 total) | `research/hypotheses/H6-*.md` | B1–B12 |
| D4 | TSP instance-structure taxonomy + feature extractor + measured feature table | `research/features/TAXONOMY_ROUND6.md`, `tsp/features/` | S1 |
| D5 | transfer matrix (16 solver modules × technique families), top-30…50 screen, consolidated hypothesis list | `research/transfer/` | S2 |
| D6 | 2–3 low-cost prototypes on the highest-ranked hypotheses, with controls | `tsp/routes/r6_*/`, `research/empirical-findings/E6-*.md` | S3+ |
| D7 | global index, state file, registry, lead log | `research/INDEX-ROUND6.md` etc. | Lead |

Block 1 is a *knowledge and map* block. It does not have to produce a solver.
It must produce a defensible answer to: **which 5 directions should the next
block spend CPU on, and why those five?**

## 2. Non-negotiable evidence discipline

Every sentence in a Round-6 record carries exactly one of four tags. A record
that mixes them without labels is rejected.

| tag | meaning | what it needs |
|---|---|---|
| `[LIT]` | established in the source literature | a fetched source and a locator |
| `[DOMAIN]` | the capability is demonstrated *in the origin field* (production system, benchmark, theorem) | a fetched source; state the origin benchmark, not a TSP claim |
| `[HYP]` | our conjecture that it transfers to TSP | an explicit falsification condition |
| `[MEASURED]` | we ran it and got this number | command + artifact path + instance IDs |

Hard rules:

1. **No invented citations.** Only cite URLs you fetched in this session, and say
   what each one supported. Textbook knowledge you did not fetch is written as
   `[LIT-UNVERIFIED]` with the standard reference and no page number. A DOI,
   arXiv ID, benchmark number or licence you did not read is a fabrication even
   if it is probably correct.
2. **No borrowed benchmark numbers.** "METIS partitions 1M-vertex graphs in 1 s"
   is only writable with the fetched source that says so. Otherwise: `[DOMAIN]`
   qualitative capability, no number.
3. **`[HYP]` is never written in the indicative.** "This gives LKH a 2 % gain" is
   forbidden; "predicted gain 0.5–2 %, falsified if < 0.1 % on 6 dev instances"
   is required.
4. **A failed transfer is archived, not deleted.** Use
   `research/negative_results/` or the record's `## Kill criteria` section.
5. Reference tours and published optima are **never** inputs to a proposed
   mechanism and never features of a solver (`algorithm_eval_protocol.md` §A.3).
   They may be used to *interpret* a measurement after the fact.

## 3. The 16 solver modules (fixed vocabulary for the transfer matrix)

Every technique profile must name at least one of:

`INIT` initial construction · `CAND` candidate-edge generation · `DECOMP` problem
decomposition · `COMPRESS` problem compression · `COARSE` coarse-grained solving ·
`SUBSOLVE` subproblem solving · `MERGE` path merging · `RESTORE` path restoration ·
`LOCAL` local search · `GLOBAL` global search / metaheuristic · `PERTURB`
perturbation · `MEMORY` search-history exploitation · `RESTART` restart policy ·
`BUDGET` compute-budget allocation · `CLASSIFY` instance classification ·
`SELECT` algorithm selection.

Do not invent new module names. If a technique does not fit any module, say so in
`## 7` and explain — that is itself information (it may mean the module
vocabulary is incomplete).

## 4. Record schemas

Three templates, all mandatory:

- technique profile: `research/templates/TECHNIQUE_PROFILE.md` →
  `research/knowledge/K6-<route>-NNN-<slug>.md` (15 numbered sections, one per
  required field; no section may be dropped, short answers are fine).
- transfer hypothesis: `research/templates/TRANSFER_HYPOTHESIS.md` →
  `research/hypotheses/H6-<route>-NNN-<slug>.md`.
- domain report: `research/templates/DOMAIN_REPORT.md` →
  `research/domains/<route>-<domain>.md`.

Existing record types (`research/{definitions,lemmas,theorems,conjectures,
counterexamples,empirical-findings,algorithms,features}/`) stay in use for
mathematical or measured results produced this round, with the `6` infix:
`D6-`, `L6-`, `T6-`, `C6-`, `X6-`, `E6-`, `ALG6-`, `F6-`.

## 5. ID namespaces and write scopes (Round 6)

One live agent per route. Mint only inside your namespace; `ls research/` for
existing IDs before minting.

| route | domain | record prefixes | write scope |
|---|---|---|---|
| B1 | computational geometry & spatial data structures | K6-B1 / H6-B1 | `research/domains/B1-*.md`, `research/routes/B1/`, `tsp/routes/r6_b1/` |
| B2 | graph algorithms & network science | K6-B2 / H6-B2 | …/B2/ |
| B3 | operations research & exact methods | K6-B3 / H6-B3 | …/B3/ |
| B4 | numerical mathematics & multiscale | K6-B4 / H6-B4 | …/B4/ |
| B5 | 3-D modelling & geometric processing | K6-B5 / H6-B5 | …/B5/ |
| B6 | EDA / VLSI physical design | K6-B6 / H6-B6 | …/B6/ |
| B7 | robotics & path planning | K6-B7 / H6-B7 | …/B7/ |
| B8 | constraint solving, SAT, compilers | K6-B8 / H6-B8 | …/B8/ |
| B9 | statistical physics & probability | K6-B9 / H6-B9 | …/B9/ |
| B10 | machine learning & algorithm selection | K6-B10 / H6-B10 | …/B10/ |
| B11 | signal/image processing, topology, bioinformatics | K6-B11 / H6-B11 | …/B11/ |
| B12 | HPC, databases, scheduling, open frontier | K6-B12 / H6-B12 | …/B12/ |
| S1 | instance structure | F6-S1 / D6-S1 | `research/features/`, `tsp/features/`, `research/routes/S1/` |
| S2 | transfer matrix synthesis | DR6-S2 | `research/transfer/`, `research/routes/S2/` |
| S3+ | prototypes | ALG6 / E6 / X6 | `tsp/routes/r6_*`, `research/routes/S3/` |
| AUD | independent audit | AUD-V-6-* | `research/audits/`, `research/routes/AUD6/` |

## 6. Resource discipline (binding; the host is shared and loaded)

- Host: 24 cores, ~15 GB RAM with 1–3 GB free, load 1.5–8. **Memory is the
  binding constraint, not CPU.**
- At most **one** CPU-heavy process per agent at a time; `OMP_NUM_THREADS=1`,
  `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`.
- Any Python that builds an `n × n` float matrix is capped at `n ≤ 5000`
  (5000² × 8 B = 200 MB). No exceptions without the Lead's approval.
- Knowledge-mining routes (B1–B12) run **no LKH timing runs** and no benchmark
  comparisons this block. Their only permitted computation is a ≤ 2-minute,
  single-process probe on ≤ 3 dev instances, and only if it decides something.
- Wave-1/2 concurrency is 8 and 5. Do not spawn sub-subagents.

## 7. Anti-duplication

`research/domains/PRIOR_COVERAGE.md` lists, per domain, what Rounds 1–5 already
established and which lines are closed. Each technique profile must answer
`## 14 Prior TSP attempts` with either citations or "searched X, found none".
A technique whose TSP analogue is already closed must either (a) name the closed
record and explain the *mechanism-level* difference, or (b) be marked
`screened-out` in one paragraph. Re-proposing a closed line without that
argument is the most expensive failure mode of this programme.

## 8. Scoring (used to order work, never to replace an experiment)

Each profile scores 0–5 on eight axes and states the score in the header:

`gain` potential performance benefit · `match` structural match to a TSP
sub-problem · `scope` breadth of instance families · `overhead` additional cost
(lower is better; record as `overhead=4` meaning expensive) · `difficulty`
implementation difficulty (lower is better) · `maturity` existing code maturity ·
`novelty` research novelty · `cheap` cheapness of the minimal decisive experiment.

Aggregate `priority = gain + match + maturity + cheap + novelty − overhead −
difficulty` (range −10…+25). Report the arithmetic, not a vibe.

## 9. What "deep dive" means

For 4–6 techniques per route (not all), the profile must contain: the actual
mechanism (data structure + update rule, enough to re-implement), the *reason*
it works in its own field (the invariant or the potential function), the
complexity with the constant that matters, the precondition that would fail on
TSP instances, and a concrete minimal experiment with instance IDs, control and
success threshold. Shallow entries are allowed for the rest, but they must still
fill all 15 sections.

## 10. End-of-route protocol

1. Write `research/routes/<route>/REPORT.md` (what was produced, top-3
   nominations, what could not be verified) and `HANDOFF.md` (state, next
   actions, open questions, files).
2. Append your route's rows to `research/knowledge/INDEX.md` (one table row per
   K6 record: ID, name, domain, modules, priority, status).
3. Do **not** commit; the Lead commits at the block boundary.
4. End your turn with a ≤ 15-line message: files written, top-3 nominations with
   one-line justification each, and every claim you could not verify.
