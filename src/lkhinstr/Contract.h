#ifndef _CONTRACT_H
#define _CONTRACT_H

/*
 * Constraint-contract instrumentation (experiment B) -- measurement only.
 *
 * Question: LKH's CVRP penalty re-scans whole routes on every tentative move.
 * How many route scans does one *accepted* improvement need, and how much of
 * the scanning happens inside rejected candidates?
 *
 * Every Penalty_CVRP call is classified with LKH's own acceptance test:
 *
 *   accepted  P < CurrentPenalty, or P == CurrentPenalty and CurrentGain > 0
 *   rejected  otherwise
 *   early     rejected *before* the route scan completed, because the partial
 *             penalty already exceeded the bound (Penalty_CVRP.c's early exits)
 *
 * route_entries counts route loop heads; units_walked counts customers walked.
 *
 * The report is written to LKH's SINTEF_SOLUTION_FILE (the file
 * SINTEF_WriteSolution writes) with a `# contract.` prefix, so a run carries
 * its numbers next to its solution and the runner can parse them out.
 *
 * Cost: five counter increments per call and two per walked customer (see
 * Contract.c).  The ATT overhead is therefore measured, not assumed -- a
 * penalty call is ~90 ns on X-n101-k25, so five increments are of the same
 * order and the *times* are valid for the uninstrumented build while the
 * *counts* are exact.
 */

typedef struct {
    long long calls;
    long long accepted;
    long long rejected;
    long long early_exit;
    long long route_entries;
    long long units_walked;
} ContractCounter;

extern ContractCounter Contract_Total;
extern long long Contract_ScanRoutes;   /* per-call counters used by the hook */
extern long long Contract_ScanUnits;

void contract_init(void);
void contract_finish(void);

#endif
