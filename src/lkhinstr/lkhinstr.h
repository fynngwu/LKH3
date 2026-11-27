#ifndef _LKHINSTR_H
#define _LKHINSTR_H

/*
 * Lightweight instrumentation for LKH-3.
 *
 * Purpose: attribute wall time to the modules the research question cares
 * about (candidate construction/ascent, initial tour, local search, penalty
 * checks, kicks, tour merging).  Function-level profilers see the call sites
 * but not the *semantics*: no single function is "local search" or "constraint
 * checking", so the mapping has to be declared in code.
 *
 * Design constraints:
 *  - it must NOT change the search: no extra random numbers, no reordering,
 *    no change to any value LKH reads.  Only clock reads and counter
 *    increments are added.
 *  - it must be cheap enough for the timing to stay meaningful.  A clock read
 *    is ~20 ns; hooks are placed on coarse-grained functions only, never in
 *    per-edge inner loops.
 *  - it must be switchable off (`-DLKHINSTR_OFF`) so the instrumentation's own
 *    overhead can be measured against a build with identical call sites.
 *
 * Output: a report on stderr at exit, so LKH's stdout log stays directly
 * comparable with the uninstrumented build.
 */

typedef struct {
    const char *name;
    long long calls;
    double seconds;
} InstrCounter;

enum {
    INSTR_ASCENT = 0,      /* CreateCandidateSet: alpha-nearness / ascent */
    INSTR_CANDIDATES,      /* GenerateCandidates                          */
    INSTR_INITIAL_TOUR,    /* ChooseInitialTour                           */
    INSTR_LOCAL_SEARCH,    /* LinKernighan: per-trial search              */
    INSTR_IMPROVEMENT,     /* Improvement: accept/reject a tentative move  */
    INSTR_PENALTY,         /* Penalty_*: constraint evaluation            */
    INSTR_KICK,            /* Kick: perturbation                          */
    INSTR_MERGE,           /* MergeWithTour                               */
    INSTR_FLIP,            /* Flip / Flip_SL: tour update                 */
    INSTR_NCOUNTERS
};

void instrumentation_init(void);
void instrumentation_report(void);
long long instr_begin(int k);
void instr_end(int k, long long token);

/* Manual scope macros: instr_tick(k) ... instr_tock(k, tok) */
#define INSTR_TICK(k) instr_begin(k)
#define INSTR_TOCK(k, tok) instr_end((k), (tok))

#endif
