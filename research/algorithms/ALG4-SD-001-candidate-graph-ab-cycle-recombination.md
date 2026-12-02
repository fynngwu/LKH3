# ALG4-SD-001 — Candidate-graph AB-cycle recombination with warm-start descents

- **Type:** Algorithm
- **Route:** SD (Round 4)
- **Owner:** route-sd
- **Date:** 2026-12-02
- **Status:** implemented and measured (dev, E4-SD-001); **not** a benchmark candidate
- **Strength:** EMPIRICAL (dev); the assembly law is proved (L4-SD-001)
- **Provenance:** [ORIGINAL] fusion of Nagata–Kobayashi EAX (vendored baseline
  `tsp/baselines/eax/`) with LKH's warm-start descent; the candidate-graph
  restriction and the E-set selection rules are this route's contribution
- **Review:** unreviewed
- **Dependencies:** D4-SD-001, L4-SD-001, L4-SD-002, X4-SD-001, E4-SD-001

## Why this shape

GA-EAX is strong at n ≤ 1 000 but needs O(n²) memory for its distance matrix, and
the programme's candidate-admission result (E4-RK-001) says the *edge set* is
saturated. The design question was therefore: can the crossover advantage be had
**without** O(n²) memory and **without** a full local search per child? The answer
this route obtained is: the memory restriction is free (distances on the fly,
candidate lists from a grid k-d structure), the local-search restriction is not
(E4-SD-001 C3).

## Components

1. **Candidate graph.** k-NN (k = 12) with a uniform-grid ring search; O(n·k) time,
   O(n·k) memory. Verified equal to brute-force k-NN (identical child costs on
   pr2392 at k = 12, `SDX_KNN_BRUTE=1` control).
2. **AB-cycle decomposition** of the difference graph (D4-SD-001), as explicit
   alternating *edge lists* (a vertex of degree 4 appears twice in a cycle, so a
   vertex sequence is not faithful — this was a real bug source; the edge-list form
   plus the runtime assertions `SDX_ASSERT` removed it).
3. **E-set selection** (`--eset`): `neg` = all negative-gain cycles (assembly-optimal
   by L4-SD-001(4), offspring-suboptimal by X4-SD-001); `topK` = the K most negative
   (best in practice, K = 1); `single`/`double` = EAX-style random contiguous
   segment and XOR of two segments (uses the group law L4-SD-001(3)); `mixed` =
   random choice; `bnb` = exact subset search with the bound of L4-SD-002(a)
   (measured: prunes nothing, so `topK` is used).
4. **Candidate-restricted repair**: repeated minimum-Δ 2-opt *cross* merge, at
   `|CR| = 12` candidate partners per endpoint (both `c` and `pred(c)` of each
   candidate are tried); O(n·k) per merge, O(n²) fallback only when no candidate
   edge bridges two cycles. The cross reconnection is the only one that *merges*
   two cycles (the parallel one splits — this cost a debugging cycle; recorded so
   the next implementer does not repeat it).
5. **Individual = LKH local optimum.** One individual is produced by
   `MAX_TRIALS=1` + `INITIAL_TOUR_FILE` (one LK descent, 0.036–0.074 s at
   n = 1400–2392). Diversity in the initial population comes from
   `INITIAL_TOUR_ALGORITHM ∈ {WALK, GREEDY, NEAREST-NEIGHBOR, BORUVKA}` × seeds.
6. **Steady-state GA**: population P = 8, parents drawn uniformly, one child per
   generation, replace the worst individual iff better; anytime `T <t> <cost>` on
   every incumbent improvement; stop at `budget − max(0.2, 0.06·B)`.
7. **Matched control** (`--mode kick`): identical loop and identical LKH
   invocations, but the "child" is the incumbent itself, so LKH performs one
   ordinary random kick + descent. This isolates the crossover.

## Files, binaries, commands

```
tsp/routes/r4_sd/src/sd_x.c      crossover engine (C99, gcc -O3 -march=native)
tsp/routes/r4_sd/bin/sd_x        sha256 b232e6b75559a1d20f26f6e1eb582fbc13d6e3559a71584e8de3bdd9282c0a45
tsp/routes/r4_sd/sd_ga.py        driver (md5 ccba9af5e129a9a88f60c9f26033e6d3)
tsp/routes/r4_sd/dev_run.py      paired dev probe (harness run_lkh / run_external)
tsp/routes/r4_sd/data/dev10s.json, dev10s.log, cand_bound_witness.txt
```

```bash
gcc -O3 -march=native -o tsp/routes/r4_sd/bin/sd_x tsp/routes/r4_sd/src/sd_x.c -lm
# harness contract
.venv/bin/python tsp/routes/r4_sd/sd_ga.py --instance data/raw/tsplib/instances/pr2392.tsp \
    --budget 10 --seed 1 --tour-out /tmp/t.tour --stats-out /tmp/t.json --mode eax --eset top1
# crossover alone (usable as a tool by other routes: recombine two tours, N children)
tsp/routes/r4_sd/bin/sd_x --instance X --parent a.tour --parent b.tour \
    --seed 7 --children 4 --eset top1 --stats --out-prefix /tmp/c
# server mode (one instance parse, many recombinations) — what the GA uses
tsp/routes/r4_sd/bin/sd_x --instance X --eset top1 --serve   # stdin: "p1 p2 seed n out"
# self-checks
SDX_ASSERT=1 SDX_DBG=1 ... sd_x ...        # asserts inter == cA + sum(g), cycle validity
```

## Verdict

Keep as an **instrument**, not as a candidate. The crossover engine is the only
artefact in the repository that can recombine two tours on a candidate graph in
O(n·k); E4-SD-001 says the surrounding architecture is the bottleneck, so the engine
should be re-used by anyone who has a *cheap* in-process local search to pair it
with (e.g. the LS route's incremental descent). Do not submit to the queue as a
beating candidate: it loses 0/8 dev cells against the best baseline.
