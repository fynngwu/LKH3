# B6 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B6-*.md`,
`research/knowledge/K6-B6-*.md`, `research/hypotheses/H6-B6-*.md`,
`research/routes/B6/`, `tsp/routes/r6_b6/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** electronic design automation: VLSI/PCB physical design

## Seeds (not a ceiling — add what you find)

- Fiduccia–Mattheyses partitioning, Kernighan–Lin, gain buckets, multi-level FM
- Analytical placement: quadratic placement, spreading/legalisation, force-directed placement, ePlace/electrostatics analogy
- Multilevel placement; clustering-based placement; timing-driven placement
- Global routing: rip-up and reroute, negotiated congestion (PathFinder: present + history congestion), Lagrangian-based routing
- Detailed routing: maze routing (Lee/A*), channel routing, design-rule-aware routing, via minimisation
- Steiner trees: RMST, FLUTE, rectilinear Steiner minimal tree, buffer insertion
- Congestion estimation and congestion-driven optimisation; congestion maps as error indicators
- Hierarchical/hierarchical-timing-driven flows; partitioning with terminal propagation
- Simulated-annealing placement (TimberWolf), quadratic placement + legalisation
- Clock-tree synthesis; buffering; wirelength models (HPWL, RSMT)
- Design-rule checking as a constraint system; incremental ECO (engineering change order)

## Questions that must be answered somewhere in your report

1. **Negotiated congestion** is a penalty-iteration scheme on a shared resource with a *history term*. TSP's shared resource is node degree (every node used exactly twice). Is there a formulation in which over-used nodes accumulate history penalties and a tour emerges from rip-up/reroute — and how does it differ from Held–Karp Lagrangian degree penalties (which LKH already runs)?
2. The **history term** is the part with no TSP counterpart yet: it remembers *past* congestion across iterations. Map it to `MEMORY`. Is there a cheap, bounded-memory version that improves LKH's perturbation target selection?
3. Rip-up-and-reroute is destroy-and-repair. Round 2's exact segment LNS got **0 ppm**. What does EDA do differently — net ordering, rip-up radius, congestion-driven net selection, acceptance rule — and which difference is the operative one?
4. Congestion maps are *a-posteriori error indicators* over space. Do they outperform the trial-gain heuristics LKH uses for its perturbation choice?
5. HPWL/RSMT wirelength models are cheap surrogates for routing cost. Is there a cheap surrogate for tour cost that ranks partitions better than the true cost does (for `DECOMP`/`CLASSIFY`)?
6. Placement's quadratic-then-legalise pattern = continuous relaxation then discrete repair. Does that pattern have a TSP analogue that survives contact with the tour structure?

## Boundary — these belong to another route, do not duplicate

- FM/KL as a *graph partitioning algorithm* → B2 (you own the gain-bucket implementation and the EDA usage).
- A*/maze routing as a *search algorithm* → B7 (you own routing-specific congestion mechanisms).
- Multilevel frameworks → B2; electrostatics/continuum analogies → B4.
- SAT-based DRC → B8.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `research/notes/r2-block-lns.md` — exact block LNS, 0 ppm on mature tours.
- `E4-RE-002` — the structure of what is left to fix.
- `E5-A5-001` — coarse-scale moves are empty at 2-opt optima; a congestion-driven rip-up is a *fine*-scale destroy, so it is not covered by that negative.
- `E5-A7-002` — a zero-gain structural exit is *worse* than a double bridge at matched move count (P(return) 0.553 vs 0.124). Any destroy-and-repair proposal must beat that control.
- `research/notes/lead-round4-candidates.md` — per-trial cost 8–13 ms at n≈2.4k; a cheaper trial multiplies the budget. This is the strongest unclaimed lever in the programme.
- LKH already has patching and non-sequential moves (`RESEARCH_STATE_ROUND5.md` §0.6) — check before claiming novelty.

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
