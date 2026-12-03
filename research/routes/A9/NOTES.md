# A9 NOTES — working derivations of the ACC v0 block (block 1)

These are the hand computations behind `acc_v0.py`. Everything that needs a machine is
in `REPORT.md` §3–§5; nothing here depends on this session's interpreter.

## N1. Why S2 needs two seam edges and S1 needs one (the formula trap)

Fix a partition into path blocks and a block order. Between consecutive blocks the tour
must cross **twice** if the blocks are "one run each" on the cycle: the tour enters
block `B_{i+1}` at one port and leaves it at another, so the boundary between
`B_i` and `B_{i+1}` carries **two** edges (one leaving `B_i`, one returning to it), not
one.

- **S1** (internal path fixed): the two ports of each block are fixed, so the coarse
  problem is exactly the cyclic port DP: state (mask, current block, which port it is
  entered at), transition `c(exit(prev), entry(next)) + internal(next)`. That is
  `coarsen.solve_ports` and `acc_v0._port_dp`. Its value on the D5-AUX-001 witness is
  **46** (recomputed with `coarsen.solve_ports`).
- **S2** (internal order free): each block is replaced by its **interface matrix**
  `M_B(e, f)` = cheapest Hamilton path of `B` from `e` to `f`. The seam cost is paid
  twice per boundary; the DP state is `(mask, current block, entry port, exit port)`
  with a single-port "closure" to block 0. Writing the S2 DP with a *single-port* state
  (as in the first implementation) silently gives the **S1** value or an infeasible
  value, never the S2 value — this is the exact trap D5-AUX-001 warns about ("never
  quote `solve_ports` as the free-internal-contiguous optimum").

Hand-check on the witness, `M_A(0,1) = 5` (`path 0-1`), `M_B(4,5) = 12`
(`path 4-3-5`), `c(1,4) = 13`, `c(5,0) = 8`: `5 + 13 + 12 + 8 = 38 = opt`. Note the
38 value needs the *second* seam `c(5,0)` — the expression quoted in D5-AUX-001 as
"interface composition" omits the general case of it (it names four terms but relies on
the particular ports). Correct statement: the S2 optimum is
`min over cyclic block orders and ordered port pairs of sum over boundaries
[c(f_i, e_{i+1}) + M_{i+1}(e_{i+1}, f_{i+1})]` — **two** edges per boundary.

## N2. Size of the coarse move at a 2-opt optimum

`T` is a 2-opt optimum, blocks `B_1..B_k` are consecutive runs of `T` and each keeps its
`T`-order. A tour of `Sigma_1` keeps `k-1` block-boundary edges of `T` and uses 2 seam
edges. The supernode graph `H_k` is 3-regular (`3k/2` edges), so a re-ordering exchanges
at most `3(k-2)` edges of `T` for that many non-`T` edges.

| k | removed T-edges at most | 3-opt? | fine control that reaches the same set |
|---|---|---|---|
| 3 | 3 | yes | exact 3-opt descent step |
| 4 | 6 | no | 6-exchange (or k = 3 with one block of size 3) |
| 5 | 9 | no | — |

**Conclusion:** "ACC_S1 is contained in 3-opt" is true only for `k = 3`. For the
*matched* experiment the control must be a fine search with (at least) the same edge
deletion budget: for `k = 3`, exactly one exact 3-opt step per coarse solve
(`run_fine`). For larger `k` a simple 3-opt control is a *weaker* control and would
flatter ACC — do not use it to argue "ACC beats fine search".

## N3. Why the S2 gain is also a fine move

At a 2-opt optimum, an S2 move that changes only one block's internal order and keeps
the block in place is an Or-opt / within-block 3-opt move of `T` (the block is a path
of consecutive vertices of `T`; re-ordering its interior while keeping its two end
vertices is an intra-segment rearrangement, reachable by 2h-opt on an h-block). Any
S2 gain therefore belongs to the *fine* move set once `h` is large; only the **block
re-scheduling** part is coarse, and E5-A5-001 measures that part to be 0 at every 2-opt
optimum in 17/17 exact optima.

## N4. Loss accounting (C2) is bookkeeping, not a mechanism

`loss(F) = min{c(S) : F subset S} - opt`. For a frozen path block the only loss realized
by the coarse solve is the difference between the coarse optimum and the true optimum;
the adaptive rule "unfreeze the block with the largest re-entry gain"
(`gain_g = c_coarse(all frozen) - c_coarse(all frozen except g)`) is exact *if* the
re-entry gain is computed by a second coarse solve, and then it **doubles the solve
count**. With a 12-solve budget it therefore halves the granularity reached. That, and
not predictiveness, is what the c2 on/off ablation must isolate: the c2-on and c2-off
runs have to be compared **at equal solve count**, which the static variant (unfreeze
in incumbent order) provides for free.

## N5. Instrumentation defect log (why REPORT §3 has no ACC rows)

Recorded so the next block does not have to rediscover it:

1. `itertools.product((0,1), repeat=2)` inside a loop was observed to iterate six
   direction combinations in one invocation and four in the next (same source,
   `python -B`, no `.pyc`).
2. The same 7-edge tour on the same `np.int64` matrix costed 126 in one invocation and
   208 in the next, both by `sum(int(C[a][b]) for ...)`.
3. `seq in cands` returned `False` for a `seq` printed in `cands`.
4. `solve_s2` returned the correct witness value 38 and later an infeasible 126 for a
   block whose contiguous minimum is 208.

A wrong algorithm is deterministic; these contradictions are not. Treat any number from
that session as untrusted. Reproduce `research/definitions/D5-AUX-001`'s and
`E5-A5-001`'s numbers with the repository instrument (`tsp/mathtools/coarsen.py`,
`tsp/routes/r5_a5/census.py`) rather than with A9's code until this is cleared.
