# B3 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B3-*.md`,
`research/knowledge/K6-B3-*.md`, `research/hypotheses/H6-B3-*.md`,
`research/routes/B3/`, `tsp/routes/r6_b3/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** operations research, exact algorithms and mathematical programming

## Seeds (not a ceiling — add what you find)

- Concorde: branch-and-cut + Chained Lin–Kernighan, its actual control flow
- Subtour-elimination (SEC) separation, blossom inequalities, comb inequalities, cutting-plane management
- Held–Karp 1-tree relaxation; subgradient, volume algorithm, bundle methods
- Lagrangian relaxation and Lagrangian decomposition; penalty iteration
- Benders decomposition; Dantzig–Wolfe decomposition; column generation; branch-and-price
- Set-partitioning formulation of the TSP and its LP; the "cycle cover + patching" route
- Constraint programming: all-different, `circuit` constraint, propagation strength, cost-based filtering
- Dynamic programming over subsets (Held–Karp exact), DP with dominance, bounded-width DP
- Branch and bound: best-first vs depth-first, strong branching, pseudocost branching, dominance rules
- Reduced-cost fixing / variable fixing / probing
- Primal–dual methods; dual ascent; LP-based rounding
- Large neighbourhood search: ruin-and-recreate, Shaw removal, adaptive LNS, local branching, RINS
- Feasibility pump; MIP heuristics; "solution polishing"

## Questions that must be answered somewhere in your report

1. Which OR mechanisms give a **cheap, useful** bound at n=1k–10k in seconds — not a proof, just a ranking signal strong enough to prune candidates or fix edges? Quantify the bound's tightness versus its cost.
2. Round 5 showed 1-tree lock/ban certificates are *vacuous at maturity* (`E5-A4-001`). Is there an intermediate-maturity regime (first 10 % of the budget) where reduced-cost fixing is non-vacuous and pays? This is the sharpest open OR question we have.
3. Can column generation on a set-partitioning relaxation produce a **pool of promising paths/cycles** that a heuristic recombines — i.e. a candidate set with a dual certificate rather than a distance rank?
4. What does CP propagation on a `circuit` constraint actually fix on a 1k-node Euclidean instance, and at what cost?
5. Concorde is the only system that reliably beats LKH at large n. What in its architecture (not its theorems) is responsible — the LP, the separation order, the Chained LK start, or the branching? Name the transferable part.
6. Is there a decomposition (Benders/Dantzig–Wolfe) whose subproblems are *tours on subsets*, and does it compose with the Round-5 `CONTIG` exact block solver?

## Boundary — these belong to another route, do not duplicate

- SAT/CP conflict learning as a mechanism → B8 (you own CP *propagation*, B8 owns clause learning).
- Graph partitioning for decomposition → B2.
- Multilevel/multiscale numerics → B4.
- Statistical-physics-inspired search → B9.
- Any LKH timing comparison is out of scope this block.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `research/notes/me-dual.md` — M-E: the real α is MST forcing sensitivity with an O(n) exception; LP normalisation conventions; `dual.certified_exclusion` looked right and was not.
- `T-ME-003`, `DR-FUSION-001` — joint rooted forcing is supermodular and sound; **no measured computational payoff**.
- `L5-A4-001`, `E5-A4-001`, `X5-A4-001` — forced-edge/ban certificates are sound for any full-graph bound `L`, and **vacuous at `c(T)=OPT`**; exclusion is anti-monotone so it certifies dead ends, never locks.
- `E4-RE-002` — `OPT Δ LKH-LS` is 3–6 small cycles, or one large cycle in the same basin, or a near-zero plateau.
- `research/notes/r2-block-lns.md` — exact segment/window re-optimisation on mature tours: **0 ppm** yield.
- `T5-AUX-001` — grid-chain lock safety has an exact product law `(4/5)^r` for frequency-scored locks.
- LKH's α-candidate pipeline *is* a Held–Karp ascent; its cost (1.3 s @1.3–2.4k, ~24 s @5k) and the DELAUNAY escape are in `research/notes/lead-round4-candidates.md`.

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
