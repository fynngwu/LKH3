# M2 aggregate tables

Source: `tsp/routes/r8_m2/data/campaign.jsonl` (deduplicated), optima: `research/routes/R8M2/optima.json`.

## By arm and budget

| arm | budget | cells | DNF | optimal | median gap % | p90 gap % | median wall s |
|---|---:|---:|---:|---:|---:|---:|---:|
| `lkh2` | 0.1 | 1000 | 79 | 0.341 | 0.06535 | 0.709 | 0.129 |
| `lkh2` | 1 | 1000 | 70 | 0.693 | 0.00000 | 0.274 | 0.579 |
| `lkh2` | 10 | 1000 | 0 | 0.742 | 0.00000 | 0.278 | 0.602 |
| `lkh3` | 0.1 | 1000 | 90 | 0.309 | 0.09003 | 0.760 | 0.128 |
| `lkh3` | 1 | 1000 | 90 | 0.678 | 0.00000 | 0.274 | 0.620 |
| `lkh3` | 10 | 1000 | 0 | 0.742 | 0.00000 | 0.278 | 0.636 |
| `lkh3-multi` | 0.1 | 1000 | 83 | 0.326 | 0.07775 | 0.782 | 0.115 |
| `lkh3-multi` | 1 | 1000 | 48 | 0.742 | 0.00000 | 0.205 | 0.870 |
| `lkh3-multi` | 10 | 1000 | 0 | 0.912 | 0.00000 | 0.000 | 8.589 |
| `lkh3-multi` | 60 | 125 | 0 | 0.840 | 0.00000 | 0.320 | 51.918 |
| `lkh3-gen` | 0.1 | 1000 | 41 | 0.361 | 0.06074 | 0.613 | 0.114 |
| `lkh3-gen` | 1 | 1000 | 20 | 0.778 | 0.00000 | 0.198 | 0.866 |
| `lkh3-gen` | 10 | 1000 | 0 | 0.913 | 0.00000 | 0.000 | 8.533 |
| `eax-restart` | 0.1 | 1000 | 111 | 0.163 | 0.55888 | 2.433 | 0.104 |
| `eax-restart` | 1 | 1000 | 0 | 0.617 | 0.00000 | 0.172 | 1.004 |
| `eax-restart` | 10 | 1000 | 0 | 0.746 | 0.00000 | 0.136 | 10.004 |
| `eax-restart` | 60 | 125 | 0 | 0.832 | 0.00000 | 0.155 | 60.009 |
| `eax-orig` | 10 | 200 | 0 | 0.585 | 0.00000 | 0.176 | 0.515 |

## By family at 10 s

| family | arm | cells | optimal | median gap % | p90 gap % |
|---|---|---:|---:|---:|---:|
| `eax_*` | `lkh3-multi` | 500 | 0.962 | 0.00000 | 0.000 |
| `eax_*` | `eax-restart` | 500 | 0.492 | 0.00383 | 0.222 |
| `lkh_*` | `lkh3-multi` | 500 | 0.862 | 0.00000 | 0.278 |
| `lkh_*` | `eax-restart` | 500 | 1.000 | 0.00000 | 0.000 |

## Genetic-feature activity (`lkh3-gen`)

* cells: 3000
* cells with at least one `Crossover(` event: 113
* cells with at least one `Merged with` event: 452
* total crossover events: 674
* total merge events: 1946

| budget | cells with crossover | cells without |
|---:|---:|---:|
| 0.1 | 0 | 1000 |
| 1 | 1 | 999 |
| 10 | 112 | 888 |
