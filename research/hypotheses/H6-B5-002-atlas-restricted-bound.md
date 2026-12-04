# H6-B5-002 — A 1-tree lower bound restricted to a gate subgraph prunes ≥ 30 % of a CONTIG search's nodes at equal solution quality

- **Type:** transfer hypothesis
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B5-001, K6-B5-002, K6-B5-003
- **Target module(s):** `DECOMP`, `SUBSOLVE` (dominance test inside the exact `CONTIG` search)
- **Regime:** Euclidean dev instances 1 291–1 655; block sizes 5–12; search node budgets
  (no wall-clock claims)
- **Priority:** gain=3 + match=4 + maturity=2 + cheap=3 + novelty=4 − overhead=2 − difficulty=4 = **+10**

## Statement

In a `CONTIG`-style exact search over 5 ≤ |B| ≤ 12 blocks on `fl1400` and `d1655`, adding the
level prune "reject a partial assignment whose block-confined 1-tree lower bound
`LB_T(G_level)` already exceeds the incumbent" reduces the number of expanded search nodes by
**≥ 30 %** versus the identical search with only `cost_at_k`-style block bounds, at identical final
tour cost, where the level families `G_t` are the gate families of K6-B5-001 at `t` from the 4-NN to
the 10-NN neighbourhood depth.

## Mechanism

The `CONTIG` search expands block orders (and port pairs) by cost; a lower bound on
`OPT` restricted to the surviving block set lets it discard an order *before* paying for its port
DP. Round 5's bounds are global; a gate family supplies a *subgraph-local* bound whose 1-tree is
computed in `O(K·|G| log n)` (K6-B5-002 §4). The invariant is the only one that matters: for every
`π`, every tour living in `G` has length ≥ `1-tree_G(π) − 2Σπ`, so the bound is valid **only if the
tour space being pruned is itself confined to `G`** — do not chase an "atlas that still contains
`OPT`"; that is what the probe falsified (confined tour cost 0.79–0.97 × `OPT`). The gain comes from
*validity under restriction*, which is exactly the containment property a BVH has for boxes.

## Prediction (pre-registered)

| metric | direction | bracket | unit |
|---|---|---|---|
| expanded nodes | lower with prune | −30 % … −80 % | per (instance, block set), mean over 5 block sets |
| final tour cost | equal | difference = 0 (exact search) | exact integer |
| prune calls per 100 nodes | — | 20–60 | diagnostic |
| level with a valid prune | exists | ≥ 1 of 5 levels | per instance |

Written before running; do not edit.

## Falsification condition

Any of: (a) the node reduction is < 10 % on both instances; (b) the search's final cost changes
(the bound is not valid); (c) no level `G_t` admits a spanning 1-tree on `fl1400` (the family is
disconnected at a scale where the block DP needs it); (d) the bound computation costs more
1-tree evaluations than it saves.

## Known blockers from Rounds 1–5

- `E5-A8-003`: multilevel coarsening is exact containment in the `FIX` objective — a *warning*: a
  coarse bound over blocks is not an atlas bound over edges; this hypothesis uses edges.
- `T5-A2-001`: the DP needs ports, so a "level" is useless unless it constrains edges, which is why
  the prune operates inside the DP over block-port assignments, not over blocks only.
- The probe (§ REPORT 5): `LB_T(G_10) = cost_at_k(G_10)` on 3/3 instances, so the `G_10` level is
  a *weak* pruner; the claim is about all levels, and the pre-registered 30 % is deliberately
  aggressive given this.

## Minimal experiment

| item | value |
|---|---|
| instances | `fl1400`, `d1655` (dev only) |
| control | identical search, prune disabled |
| budget | node budget 20 000 expansions per run; no LKH runs |
| seeds | 1 (deterministic search), 5 block sets |
| success threshold | ≥ 30 % fewer expanded nodes on each instance with identical final cost |
| cost estimate | ≈ 20 CPU-min (ports DP ≤ 6 s at `p = 4`/block, 12 blocks) |
| artifact path | `tsp/routes/r6_b5/atlas_probe.py` + JSON under `tsp/routes/r6_b5/data/` (git-ignored) |

## Expected payoff if true

The `CONTIG` branch-and-bound (round-5 `F*` DP) has no dominance rule; a valid level prune is the
first one, and it is exact-preserving. It also gives the `DECOMP` component a *proof* to attach to
partial block orders — the kind of object the programme's evidence standard prefers.

## Kill criteria

1. The confined search never needs the prune (all nodes resolved by port DP at the bottom).
2. `LB_T` is so loose at all levels that it prunes < 5 % — then the atlas idea is dead and only
   the RNG-certification part of K6-B5-003 remains.
3. The valid level `G_t` does not contain any block-port edge the DP uses — a sign that the gate
   family and the `CONTIG` blocks are built at incompatible scales.

## Dependencies and links

- Competes with: `H6-B5-001` (partition quality). Composes with: `H6-B5-003` only via the
  search harness (both are exact-search users).
- S1 features needed: none beyond coordinates.
- Matrix rows: `SUBSOLVE × restricted 1-tree`, `DECOMP × gate family`.
- Probe evidence: `research/domains/B5-3d-graphics.md` §5, `tsp/routes/r6_b5/data/b5_probe.json`.
