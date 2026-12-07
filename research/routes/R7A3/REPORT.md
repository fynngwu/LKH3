# R7A3 REPORT — Multi-solution consensus (Prototype C)

**Status:** route instrument (`consensus.py`) did not complete a selftest inside
the round's budget; the census was produced by the Lead from verified LKH tours.
**Record:** `E7-A3-001`. **No numbers from `consensus.py`.**

## Question and answer

Do K independent good solutions share structure that can be frozen into fragments?

* They do — but only where the ensemble is *not* converged: eil101 at 10 s has 5
  distinct optima, 11.5 % mean pairwise symmetric difference, 88 % common edges.
* Where they converge (u1k, c1k, pr1002 at 10 s), the 5 seeds return the *same*
  tour and the consensus fragment system is the whole tour (`m = 1`): zero
  degrees of freedom.
* Building the ensemble costs `K·B`, so the mechanism needs a **5× speedup** at
  equal end-to-end budget; and in the one regime with diversity (u1k, 2 s) the
  consensus has `m = 57` fragments, beyond the exact DP's reach.
* At `B = 1 s` on n = 1000 LKH emits no tour at all, so the most diverse
  affordable regime is not reachable by the warm-up solver.

Consequence in the loop: the `cons` arm DNFs in 11/16 equal-budget cells
(`E7-A9-001`).

## Reproduce
```
OMP_NUM_THREADS=1 taskset -c 20 .venv/bin/python -m tsp.routes.r7_a9.consensus_census
```

## Next block
* `tsp/routes/r7_a3/consensus.py` (~1000 lines) was written but never validated
  end-to-end; its `--selftest` did not finish in two minutes. Treat it as
  unverified source, not as an instrument.
* The interesting untested cell is a *multimodal* landscape at a moderate budget
  (n ≈ 5000, B ≈ 2 s), where an ensemble is diverse **and** cheap enough that
  K = 5 seeds is affordable. The host's memory did not allow it this round.
* `min_frac < 1.0` (quorum consensus) is untested; it freezes more edges but the
  frozen edges are then not common to all members, which weakens Corollary A.
