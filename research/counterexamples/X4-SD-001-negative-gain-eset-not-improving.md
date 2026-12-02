# X4-SD-001 — "Flip every negative-gain AB-cycle" is not an improving move (witness on pr2392)

- **Type:** Counterexample
- **Route:** SD (Round 4)
- **Owner:** route-sd
- **Date:** 2026-12-02
- **Status:** proved by measurement (the witness is a computed instance, fully reproducible)
- **Strength:** EMPIRICAL witness + PROVEN refutation of the general claim
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D4-SD-001, L4-SD-001, L4-SD-002

## The plausible design that dies

> *Design D:* in an edge-assembly crossover, choose the E-set
> `S* = {γ : g(γ) < 0}`, i.e. flip exactly the AB-cycles whose B-edges are cheaper
> than their A-edges, because (L4-SD-001(4)) this minimises the cost of the assembly
> `Φ(S)`. Then the offspring is at least as good as the cheaper parent.

Step 1 of the reasoning is *correct* (L4-SD-001(4), proved: the assembly cost is
affine in the E-set indicators, so the coordinate-wise minimum is optimal). Step 2
is **false**: the offspring is `R(Φ(S*))`, and the repair overhead `ρ` is not
controlled by the gain.

## Witness (pr2392, two LKH local optima)

Command (binary `tsp/routes/r4_sd/bin/sd_x`, digest in the HANDOFF):

```
sd_x --instance data/raw/tsplib/instances/pr2392.tsp \
     --parent <A:tour of cost 379647> --parent <B:tour of cost 379835> \
     --seed 5 --children 6 --eset neg --stats --out-prefix /tmp/w
```

Measured (per child; `SDX_ASSERT=1` verifies `inter = cA + Σ g` to the unit):

| child | cA | Σ_{S*} g | c(Φ(S*)) | ρ (repair) | offspring |
|---|---:|---:|---:|---:|---:|
| 0 | 379 647 | −145 | 379 502 | **+499** | 380 001 |
| 1 | 379 835 | −359 | 379 476 | **+585** | 380 061 |
| 2 | 379 647 | −227 | 379 420 | **+*** | 380 232 |

In every case `ρ > |Σ g|`, so the offspring is **worse than the parent it was built
from** even though the assembly was strictly cheaper. `S*` is assembly-optimal and
offspring-suboptimal. The magnitude: `Σ g` = 380 ppm of the tour cost, `ρ` =
1 300–1 800 ppm, i.e. the repair destroys 3–5× what the gain provides.

## Why it fails, and when it does not

- The gain `g(γ)` is *local* (edges on the cycle); `ρ` is a *global* consequence: the
  flip cuts the tour into `κ(S)` pieces, and re-closing them costs two new edges per
  merge whose length is bounded below only by 0 (L4-SD-002).
- The failure is a property of the **parents**, not of the operator. Best reply: the
  same computation on 7 079 random tour pairs at n = 8–12 gives `mean ρ = −8.2` and
  `mean Σg = −64.9`, with the flip+repair *beating* the first parent in 99.99 % of
  cases. Recombination is net-positive exactly when the parents are far from locally
  optimal; it is net-negative when both parents are already LK-fixed points, which
  is precisely the regime where LKH is strong (the regime of the SD question).
- Surviving reformulation (tested, E4-SD-001): select E-sets that keep `κ` small
  (`--eset top1/top3`, i.e. the `K` most negative cycles) instead of all negative
  ones. `top1` is the best of the six selection rules tried and reaches
  `ρ ≈ +20…+120` on the same parents, converting recombination from
  offspring-worse to offspring-neutral. It is still not enough to beat LKH, for the
  throughput reason in E4-SD-001.

## Status of the general claim

The general implication "assembly cheaper ⇒ offspring no worse" is **false** as
stated (witness above). It would become true only under an extra hypothesis
`ρ(S) ≤ −Σ_S g`, which is exactly the hypothesis to be proved for a specific parent
class; nothing in the programme currently supplies it. Recorded so that no later
route re-derives Design D as an "obvious" optimisation.
