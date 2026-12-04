# <K6-ROUTE-NNN> — <Technique name>

- **Domain:** <origin field, e.g. computational geometry>
- **Route:** <B1…B12>
- **Owner:** <agent name>
- **Date:** <YYYY-MM-DD>
- **Status:** profiled | deep-dive | screened-out | nominated
- **Maturity:** textbook | production | research-frontier
- **Modules:** <INIT|CAND|DECOMP|COMPRESS|COARSE|SUBSOLVE|MERGE|RESTORE|LOCAL|GLOBAL|PERTURB|MEMORY|RESTART|BUDGET|CLASSIFY|SELECT> (≥1)
- **Scores:** gain=N match=N scope=N overhead=N difficulty=N maturity=N novelty=N cheap=N → priority=N
- **Sources:** <fetched URLs only; one per line, each with what it supported>

## 1. Origin problem and history
<Which problem, when, why it mattered, what displaced it. 2–6 sentences.>

## 2. Core mechanism and data structure
<The actual algorithm: the object stored, the update rule, the invariant. Enough
that a competent implementer could reproduce it from this section.>

## 3. Why it wins
<The reason, not the reputation: which quantity is bounded, which redundancy is
removed, which decision is made once instead of many times.>

## 4. Complexity
<Time and space with the constants that matter on this host. Mark `[LIT]` when
from a source, `[LIT-UNVERIFIED]` when from memory.>

## 5. Implementations
<Repo/package, language, licence, maturity, whether we could vendor it. Only
licences you actually read.>

## 6. Preconditions and known limitations
<What must hold for the mechanism to work; which of those fails on Euclidean TSP,
on EXPLICIT matrices, on clustered instances.>

## 7. TSP sub-problem match
<Which module(s) of §3 of the charter, and *what exactly* the technique would
compute there. If nothing fits, say so and why.>

## 8. Transfer: whole algorithm or mechanism only
<`whole` | `mechanism` | `analogy-only` + what survives the transfer and what does not.>

## 9. Target instance families
<From the S1 taxonomy or the harness suite: uniform / clustered / grid / mixed /
multi-scale / holey / elongated / boundary-rich; n range; distance type.>

## 10. Integration with LKH or our stack
<Concretely where it plugs in: candidate file, tour file, patch to `SRC/`,
preprocessing, a wrapper, or a standalone stage. Name the interface.>

## 11. Expected gain and its source
<`[HYP]` Direction, magnitude bracket, and *where the gain physically comes from*
(fewer trials, cheaper trials, better tours, less wasted budget).>

## 12. Expected cost
<Preprocessing time at n=1k/5k/20k if estimable, memory, per-decision cost, and
whether the cost is amortised or repeated.>

## 13. Minimal falsifiable experiment
<≤1 CPU-hour, ≤3 dev instances named by ID, one control, one pre-registered
threshold, the command shape. If it cannot be tested cheaply, say what the
cheapest decisive test is and its cost.>

## 14. Prior TSP attempts
<What has already been tried on TSP, with citations, and why it succeeded or
failed. If none found: "searched <terms>; found none" — that is a finding.>

## 15. Risks and kill criteria
<The three ways this fails on TSP, and the observation that would make us stop.>
