# Evaluation protocol for mathematics-derived algorithms (auxiliary until frozen)

The mathematics programme is primary; performance is one criterion. Any mechanism
that reaches an `ALG-*` record is evaluated under this protocol, and the eval is
reported even if negative.

## A. Preconditions (before any benchmark run)

1. The ALG record names the knowledge IDs it uses and states a **pre-registered
   prediction**: expected direction of effect, target regime (n range, instance
   family, budget), and the search obstacle addressed.
2. The mechanism is ablated against the *identical configuration* with the
   mechanism disabled. Controls required where applicable:
   * candidate-set changes: (a) round-trip control (LKH writes its own candidates,
     they are fed back unchanged), (b) random/size-matched control (same number of
     extra edges, random endpoints), (c) construction control (same size, different
     construction).
   * pruning/exclusion mechanisms: measure (i) fraction of edges certified
     excluded, (ii) whether any optimal/reference-tour edge is excluded
     (correctness), (iii) candidate coverage, (iv) time per decision.
   * search-control mechanisms: matched-budget control (same wall budget, default
     schedule), plus a random-control schedule with the same operation counts.
3. Reference optimal tours are NEVER inputs to the evaluated solver. Certified
   theoretical bounds derived from the mathematics are inputs and must be labelled.
4. Hyperparameters are selected on `dev`, confirmed once on `val`; `test` is
   frozen until the final report. All instances/seeds are recorded.

## B. Measurement (fixed harness protocol)

* One fresh solver process per (instance, budget, seed); wall-clock budget B.
* Anytime costs come from timestamped stdout events only (`tsp/harness.py`
  streaming logs); post-budget improvements never count. Grace = max(2 s, 0.3B)
  for graceful exit; DNF recorded, never dropped.
* Every final tour independently verified (permutation + recomputed length).
* Timing runs are serial, pinned to one core, on an idle programme; comparisons
  are interleaved (A,B,A,B) to cancel drift. Record load and actual wall+CPU.
* EAX baselines: CPU-clock cutoff with startup excluded (intrinsic), O(n^2)
  memory; only comparable at n<=~10k; label explicitly and give grace covering
  its precompute+one 50-generation block. Never quote EAX beyond n~11k as a
  measured competitor; state "not applicable".
* LKH baselines: LKH-3.0.6 default AND a best-fixed-config LKH (selected on dev,
  confirmed on val) AND (where relevant) best-of-{LKH,EAX} portfolio oracle, so
  that tuning gains are separated from new-mechanism gains.

## C. Reporting

* Primary metric: `cost_at_budget` (mean over seeds, per instance/budget).
* Paired comparison by (instance, budget, seed): mean/median relative difference,
  bootstrap 95% CI, sign test, wins/losses/ties; report DNF counts.
* Effect sizes in ppm where appropriate; never report a single favourable cell as
  the result. Ablation tables are mandatory; mechanism-only attribution is the
  target.
* Protocol limitations (load, EAX asymmetry, LKH overshoot) restated next to the
  table. Any number not traceable to `tsp/runs/**/meta.json` + verified tour is
  excluded.

## D. Status labels

`proposed` -> `tested` (mechanism works/does not in a controlled setting) ->
`validated` (reproduced on val with effect + CI) -> `failed` (kept honestly, with
the measured reason and the mathematical assumption that broke).
