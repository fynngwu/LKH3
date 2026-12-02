# Round 3 execution and reproduction record

Date: 2026-12-02, Asia/Shanghai. The clean base and `origin/master` were both
`eea38e6eabcbac2f37303d8b8da8bf82fc76e787` when the work began. The ten route
write scopes did not overlap; Lead owns the current index, registry, protocol
and archive. Formal V analysis first uses a frozen base; author files and
independent audit artifacts are separate.

| Route | Core for bounded experiments | Role of the calculation |
|---|---:|---|
| MA | 8 | exact neighbourhood enumeration, finite certificates and witnesses |
| MB | 9 | integer orientation and rigorous length comparisons |
| MC | 10 | exact moments and small support checks |
| MD | 11 | exact tiny fixtures and cache reconciliation, not the full landscape sweep |
| MF | 12 | decoder, cached/recovered trace audit and exact null calculations |
| MG | 13 | exact LP certificates plus finite tour/2-factor checks |
| ME | 14 | exact forced 1-tree queries and independent small enumeration |
| TOOL | 15 | bounded offline tour-difference and graph verification |
| V | 16 | independent reproduction, using no author implementation as its only oracle |
| FUSION | 17 | joint mechanism fixtures, not comparative solver timing |
| Lead | 18 | directed-count/edge-count checks, integer forcing and grid testbeds, integration |

`taskset -pc` showed CPUs 0–23 available; run the commands unpinned (or change
core IDs) on hosts without those identifiers. NumPy/SciPy cases use
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` and the repository virtual environment.
These are experimental allocations, not claimed CPU-efficiency measurements;
route records give seed, instance and actual computation caps.

The harness allowed eight active children, not ten. The initial nine-slot
launch failed before editing. The next attempt rotated V and TOOL, but after a
session interruption only partial files were durable. Lead stopped the stale
workflow and resumed the same route writers directly from their existing files,
without parallel duplicate writers. Fusion and independent post-submission
review use fresh contexts after the needed files are written. Only reproducible
completed portions, or explicitly marked provisional material, are archived.

During the session interruptions the branch advanced concurrently with
Round 4 work. The initial Round 3 material was incorporated into the branch in
that advance; `c6c3730` already contains the draft Round 3 index and
`0ca96e3` adopted part of TOOL's then-incomplete work. The closing Round 3
integration uses the latest shared history and stages only Round 3 paths;
no history rewrite or staging of concurrent Round 4 results. Their
experiments and claims are outside this round's review and tests.

No fair LKH/EAX quality trial was undertaken during Round 3 mathematics
processing; serial, isolated timing and held-out test inputs are reserved for
the later evaluation gate. Compact source and raw controls are archived;
existing ignored sweep data, binaries, raw solver logs and tour directories
are not force-added.
