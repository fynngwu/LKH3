# K6-B4-013 — Quality-diversity (MAP-Elites) read as a multiscale archive over perturbation scales

- **Domain:** numerical mathematics / scientific computing — quality-diversity search (evolutionary computation)
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (robotics) / research-frontier (combinatorial)
- **Modules:** MEMORY, RESTART, PERTURB, GLOBAL
- **Scores:** gain=3 match=3 scope=4 overhead=2 difficulty=3 maturity=3 novelty=3 cheap=2 → priority=11
  (arithmetic: 3+3+3+3+3 − 2 − 3 = 10; the sheet value is **10**.)
- **Sources:** **No authoritative source fetched for this record this session** (arXiv
  queries for "MAP-Elites"/"quality diversity" returned nothing usable within this
  session's query budget). All of §1–§4 is therefore `[LIT-UNVERIFIED]` standard
  knowledge and carries no numbers.

## 1. Origin problem and history
`[LIT-UNVERIFIED]` MAP-Elites keeps an archive keyed by *behaviour descriptors*: the
best solution found for each cell of a discretised behaviour space. It was developed for
evolutionary robotics control and illumination, and its value is that the archive
supplies many diverse seeds and reveals structure of the objective landscape.

## 2. Core mechanism and data structure
`[LIT-UNVERIFIED]` Archive = dictionary `cell → (solution, fitness)`. Each iteration:
select an existing solution (uniform or fitness-weighted), mutate, evaluate, compute its
behaviour descriptor, insert if it beats the incumbent of its cell.

## 3. Why it wins
`[LIT-UNVERIFIED]` The archive is a *memory of qualitatively different regions*, so
mutations are re-targeted rather than drawn blind; high-performing cells act as seeds
for other cells.

## 4. Complexity
`[LIT-UNVERIFIED]` one evaluation and one dictionary update per iteration.

## 5. Implementations
`Sferes2` (C++), `pymap_elites` family. Not fetched, licences not read.

## 6. Preconditions and known limitations
Requires meaningful behaviour descriptors. For a tour the descriptor must be
multiscale to matter here — the natural candidate is the **perturbation scale
profile**: the multiset of "sizes" of the trading regions between the archived tour and
the reference tour (the cycle-length profile of `T Δ T*`-style differences), or the
number of runs at each of several anchor granularities.

## 7. TSP sub-problem match
`MEMORY`/`RESTART`: the archive replaces the single incumbent with a grid of incumbents
keyed by (number of long trading regions) × (tour cost band). The multiscale reading is
that each archive cell is a *different level of the coarse/fine hierarchy*: the cell key
is which scale the tour is currently "wrong at".

## 8. Transfer: whole algorithm or mechanism only
`mechanism`: the archive as a MEMORY. Note LKH already has `MULTIPLE_K` / multiple
runs and IPT tour merging; the archive is a structured version of "keep diverse
restarts", which the programme closed as *stall-triggered restarts* in one narrow form.

## 9. Target instance families
Multi-scale / clustered, where the descriptor is meaningful; uniform instances have a
degenerate descriptor.

## 10. Integration with LKH or our stack
Wrapper: run LKH with `MULTIPLE_K` seeds, bin the runs by descriptor, keep the archive,
and use archive members as inputs to LKH's tour-merging (IPT/GPX2) — i.e. drive merging
from the archive rather than from arbitrary pairs.

## 11. Expected gain and its source
`[HYP]` Source: better *pairs* for tour merging (merging two tours in different basins
is what EAX-style crossovers exploit). Predicted 0.5–2 % over LKH's own merging on
clustered dev instances; falsified if < 0.2 %.

## 12. Expected cost
Archive over `M` runs: `O(M)` memory and one descriptor computation per run.

## 13. Minimal falsifiable experiment
Instances: 3 clustered dev. Control: LKH `MULTIPLE_K` runs then its own merging. Treatment:
same runs, archive-selected merging pairs. Metric: best tour after equal wall time, 5
seeds. Threshold: ≥ 1 % median with 3/3 non-negative.

## 14. Prior TSP attempts
In-repo: EAX assembles alternating cycles already; LKH has IPT/GPX2 (`AGENTS.md` §"check
before claiming novelty"); stall-triggered restarts closed. Searched arXiv this session:
no relevant TSP quality-diversity source retrieved.

## 15. Risks and kill criteria
1. Descriptor has no structure on TSP (X5-A5-003 shows spectral descriptors fail; the
   cycle-length profile is the untested successor).
2. LKH's existing merging already does this.
Kill if archive-selected pairs are no better than random pairs at the same cost.
