# O4-DU-001 — Is there a cheap rule that is α-shaped without an ascent?

- **Type:** Open problem
- **Route:** R4-DU. **Date:** 2026-12-02.
- **Motivation.** The α ascent is the whole preprocessing cliff at n ≥ 1k
  (`research/notes/lead-round4-candidates.md`), and T4-DU-001 shows no
  length-monotone surrogate can be α-shaped.  Yet E4-DU-001 shows LKH's list is
  93 % inside the distance ball, so the *list* is nearly free.  The open question
  is what α's ordering buys beyond the ball.

- **Question.** Characterise the set of pairs on which the tree-path correction
  `b^π` (L4-DU-001) changes the *membership* decision of a per-node k-list,
  i.e. `B_k = {i : the distance top-k of i ≠ the α top-k of i}`.  Is `B_k`
  predictable from `O(k)` local data around `i` (e.g. the weight profile of the
  dad path, the local NN-graph density), and does it carry a positive
  anytime-gap effect at equal wall clock when used to *prioritise* which nodes
  get an ascent?
- **Sub-question, more concrete.** Can a *partial* ascent be scheduled on
  `O(n/k)` nodes (those whose `B_k` is likely nonempty) and still improve
  LKH's anytime gap, given that the Lead's two-phase result already captures
  most of the benefit by scheduling?
- **Known partial answers.** (i) `MaxAlpha` never binds (E4-DU-001) — the
  threshold parameter is dead at defaults; (ii) on d1291 (circle) 26 % of LKH's
  entries lie outside the 8-NN ball, the largest deviation measured; (iii) the
  printed α is a sub-path quantity (E4-DU-002), so any comparison must use LKH's
  own table, not a textbook formula.
- **What would settle it.** A pre-registered equal-budget experiment on dev
  cells (2 s, 10 s) with three arms: ALPHA, DIST-order, mixed, using
  `vendor/builds/r4-src` + `R4_TRIAL_FILE`; metric = mean gap at budget and
  time-to-first-improvement (the cliff metric).
