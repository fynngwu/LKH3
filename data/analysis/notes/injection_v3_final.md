# Injection v3 (final protocol): TSP + CVRP
Protocol: PI_FILE + CANDIDATE_FILE (ascent skipped in every arm), constant 5
distinct candidates per node, 3 seeds, paired within seed.

## TSP pr2392, 50 trials (BKS 378032)
| arm | ratio | mean cost | gap | mean wall |
|---|---|---|---|---|
| control | 0% | 378079 | +0.012% | 0.83 s |
| oracle | 25% | 378078 | +0.012% | 0.66 s |
| oracle | 50% | 378058 | +0.007% | 0.59 s |
| oracle | 75% | 378051 | +0.005% | 0.27 s |
| oracle | 100% | 378082 | +0.013% | 0.24 s |
| random | 25% | 390523 | +3.30% | 0.68 s |
| random | 50% | 457192 | +20.9% | 0.77 s |
| random | 75% | 1113189 | +194% | 0.72 s |
| random | 100% | 1988240 | +426% | 1.26 s |

## CVRP X-n101-k25, 5 trials (BKS 27591; control infeasible on all seeds)
| arm | ratio | mean excess | mean cost | mean wall |
|---|---|---|---|---|
| control | 0% | 31.3 | 30242 | 71.8 s |
| oracle | 25% | 33.7 | 29661 | 61.9 s |
| oracle | 50% | 36.7 | 31289 | 58.0 s |
| oracle | 75% | 31.0 | 31003 | 46.7 s |
| oracle | 100% | 32.0 | 30367 | 70.9 s |
| random | 25% | 17.0 | 32268 | 92.6 s |
| random | 50% | 16.7 | 34820 | 73.5 s |
| random | 75% | 17.3 | 39977 | 46.5 s |
| random | 100% | 36.0 | 45521 | 17.5 s |

Paired cost delta vs control (same seed):
oracle 25%: [-59, -2095, +410]  -> inconsistent sign
oracle 50%: [-197, +260, +3077] -> inconsistent sign
oracle 75%: [+977, -1673, +2979]-> inconsistent sign
oracle 100%:[+705, -2071, +1739]-> inconsistent sign
random 25%: [+3156, +1452, +1468] -> consistent degradation
random 50%: [+5796, +2299, +5637] -> consistent
random 75%: [+11665, +8720, +8820] -> consistent
random 100%:[+17165,+14405,+14265] -> consistent

Conclusion: on CVRP the candidate set is *necessary* (removing reference edges
always hurts) but *sufficient candidate quality is not the limiter* (oracle
edges give no reliable gain). A single 101-customer instance at 5 trials; this
does not extend to larger CVRP without further runs.
