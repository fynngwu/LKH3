# Route B8 — Handoff (Round 6, block 1 → block 2)

**State:** block-1 deliverables complete (14 K6, 3 H6, domain report, notebook). No LKH
runs, **one** probe (≤ 2 min, single process), no git commit. Date 2026-12-04.

## 1. Where things stand

- The one measured fact of the route: **template-level sound nogoods do not fire at a
  mature incumbent** (0 S4 firings in 2 160 scans, 0/80–135 star clauses per instance, n = 8–9,
  9 cells). Everything else is design, argument and pre-registration.
- **Do not run** hard-exclusion clause learning at a mature incumbent — the probe answers
  it. If it is run, it must be re-run at a *non-mature* incumbent (25 % of budget), and
  with S4 (all closures scanned), not S4′ (first closure). S4′ as a filter is unsound.
- The best block-2 target is **H6-B8-001** (sign of the per-pair witness statistic) —
  it needs no solver patch, only a trial-log analysis and one uniform sample.

## 2. The probe (reproducible)

Exhaustive n = 8, 9; families from `tsp.routes.r5_a7.instances`
(`make(fam, n, seed)` with `fam ∈ {generic, symmetric, clustered}`, `seed ∈ {0,1}`).
Wall time ~10 s, one process, `OMP_NUM_THREADS=1`; no LKH; no LKH runs.

```python
# probe: template-clause (S4) recall and star-clause soundness
import itertools
from tsp.routes.r5_a7 import instances as I

def tc(D, t):
    n = len(t); return int(sum(D[t[i]][t[(i+1) % n]] for i in range(n)))
def eg(t):
    n = len(t); return frozenset(frozenset((t[i], t[(i+1) % n])) for i in range(n))
def tours(n):
    return [[0] + list(p) for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]

def run(fam, n, seed, K=12):
    D = I.make(fam, n, seed); ts = tours(n); E = [eg(t) for t in ts]; cs = [tc(D, t) for t in ts]
    cmin = min(cs); bE = [e for e, c in zip(E, cs) if c == cmin][0]
    star_ok = star_tot = templ_ok = templ_tot = fired = 0
    for v in range(n):                                   # star clauses: 2 non-tour edges at v
        cands = sorted((int(D[v][w]), w) for w in range(n)
                       if w != v and frozenset((v, w)) not in bE)[:K]
        for (d1, w1), (d2, w2) in itertools.combinations(cands, 2):
            f1, f2 = frozenset((v, w1)), frozenset((v, w2)); star_tot += 1
            if any(f1 <= e and f2 <= e for e in E): star_ok += 1
    tsrt = sorted((int(D[i][j]), i, j) for i in range(n) for j in range(i+1, n)
                  if frozenset((i, j)) not in bE)[:K]
    for a in tuple(bE):
        for b2 in tuple(bE):
            if b2 <= a: continue
            A = bE - {a, b2}                             # template clause candidate
            for d, i, j in tsrt:
                f = frozenset((i, j)); templ_tot += 1
                if not any(A <= e for e in E):           # S4 fires (exclusive extension)
                    fired += 1; break
                if any(A <= e and f <= e for e in E): templ_ok += 1; break
    return dict(fam=fam, n=n, seed=seed, star=f"{star_ok}/{star_tot}",
                templ_fired=f"{fired}/{templ_tot}", templ_covered=f"{templ_ok}/{templ_tot}")
```

The script above was re-run verbatim (session 2026-12-04, `OMP_NUM_THREADS=1 python
/tmp/b8_verify.py`, ~10 s) and printed: `fired 0/672` (n = 8) and `fired 0/864` (n = 9) on
**every** one of the 6 printed cells; `star 0/80` (n = 8), `star 0/135` (n = 9). The earlier
runs covered the same cells plus seeds 1 (symmetric/generic n = 8, symmetric n = 9) with the
same verdict; those seeds are not reproduced by the snippet above and must be re-run
before quoting a number beyond the 6 printed cells. `templ_covered` is the scan's
"neither exhausted nor covered within the `K`-restricted pool" remainder and is
implementation-defined; only `templ_fired` and `star` are the reported claims. Cost side (also measured, not a
formality): `np.argsort` on the 100 entries of a matrix gives **~3.5 µs** per call (200
repeats, n = 10), i.e. a pre-sorted global edge list is cheap but the O(n²) sort at
n = 5 000 is not (12.5 M entries) — any full-complement scan must be avoided (K6-B8-002 §4).

## 3. Next actions (block 2), in order

1. **H6-B8-001** — 3 instances (pr1002, c1k, g1k), 3 seeds, ~3 CPU-min. Reuse existing
   trial logs (`vendor/builds/r4-src/LKH`, `R4_TRIAL_FILE`) and, if the incumbent is too
   mature, stop each run at 25 % of its usual budget. Implement the witness count with the
   stub above (replace `K`-restricted closures with the true closure set: candidate pool ∪
   the two removed endpoints' candidate edges). **Pre-register the sign test before running.**
2. **H6-B8-002** — write the band automaton (K6-B8-010 §2 state machine) + an
   enumeration-complete 3-opt control (do **not** use `mathtools.three_opt`, alarm H).
   Validate the automaton against full enumeration at n = 10 for *all* port sets before any
   timing.
3. **H6-B8-003 offline gate** — read trial logs, fit the two-feature logistic model, AUC ≥
   0.60 stop/go. Costs ~10 CPU-min and prevents an r1 repeat.
4. **K6-B8-013 checker** — ~1 h, written by a *different* party from the producer; it is
   required before any pair is used as a hard exclusion (the `X5-A4-001` failure mode).

## 4. Open questions (for successors and for S2)

- Is there a **non-mature** regime on our instances where S4 fires? Try a deliberately
  weak incumbent (NN tour) on pr1002: `θ = c(NN)`, `OPT ≪ θ`, so `Ω_θ` is huge and S4
  should fire; that is the *only* place learned exclusions can pay. Predicted: fires often,
  but the exclusions are about tours nobody searches from. The experiment is exact and
  costs minutes.
- Is the e-graph verdict (K6-B8-004) accepted by S2 as "analogy-only, do not prototype"?
  Our argument says yes; the counter-evidence would be a zero-gain plateau whose
  components share subterms — impossible without congruence, so we do not expect one.
- Does the two-time-scale trigger belong to B8 or to BUDGET? The statistic is B8, the
  wrapper is BUDGET/SELECT. H6-B8-003 is filed under B8 because the mechanism is the
  statistic.

## 5. Files

`research/domains/B8-sat-compilers.md`; `research/knowledge/K6-B8-001…014-*.md`;
`research/hypotheses/H6-B8-001…003-*.md`; `research/routes/B8/NOTES.md`,
`REPORT.md`, `HANDOFF.md` (this file); index rows appended to
`research/knowledge/INDEX.md` and `research/hypotheses/INDEX.md`.

No files outside `research/domains/B8-*`, `research/knowledge/K6-B8-*`,
`research/hypotheses/H6-B8-*`, `research/routes/B8/` were written; the two INDEX files
were **appended only**.

## 6. Source pass (2026-12-04, after Lead review)

Source pass done: **all 14 K6 records now carry a `Sources (fetched 2026-12-04)` header line** and an updated `## 5 Implementations`. Records with a *real authoritative or repo/licence* source: **K6-B8-001** (CaDiCaL README + MIT registry, CryptoMiniSat README + MIT, MiniSat licence = NOASSERTION, DRAT-trim README + MIT), **002** (DRAT-trim README/page: addition steps must be redundancy-checked, `-c CORE`), **003** (CaDiCaL README/registry only; LBD/VSIDS deliberately **not** sourced), **004** (arXiv:2004.03082 abstract, egg CITATION.bib, egg README + MIT registry, egg project page), **006** (CryptoMiniSat README incremental interface; restart policy itself unsourced), **007/008/009/013** (DRAT-trim README/page, CryptoMiniSat README), **014** (egg README/registry). **Stayed unverified — "searched X; no authoritative source retrieved":** 003 §1 LBD/VSIDS definition, 005 phase saving, 006 Luby/glucose EMA, 010 band automaton (no upstream), 011 WalkSAT/probSAT, 012 register allocation/scheduling, 013 `cake_lpr`/CakeML claim, 014 dominance-pruning DP. Domain report §8 lists the 12 fetched URLs + 6 failed fetches; §9 lists what remains `[LIT-UNVERIFIED]`. Analysis and the 0/2 160 negative untouched.
