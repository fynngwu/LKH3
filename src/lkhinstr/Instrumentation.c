#include "LKH.h"
#include "lkhinstr.h"

#include <stdio.h>
#include <time.h>

/*
 * See INCLUDE/lkhinstr.h for the contract.  Timing uses CLOCK_MONOTONIC so it
 * is unaffected by wall-clock adjustments (LKH's own GetTime uses the wall
 * clock, which is fine for a budget but not for attribution).
 */

static InstrCounter Counters[INSTR_NCOUNTERS] = {
    /* name, calls, seconds */
    {"ascent", 0, 0.0},
    {"candidates", 0, 0.0},
    {"initial_tour", 0, 0.0},
    {"local_search", 0, 0.0},
    {"improvement", 0, 0.0},
    {"penalty", 0, 0.0},
    {"kick", 0, 0.0},
    {"merge", 0, 0.0},
    {"flip", 0, 0.0},
};

static double instr_nested_penalty;   /* time spent inside penalty within LS */

static double now_seconds(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double) ts.tv_sec + (double) ts.tv_nsec * 1e-9;
}

void instrumentation_init(void)
{
    /* nothing to allocate; kept for symmetry and future extensibility */
}

long long instr_begin(int k)
{
    (void) k;
    Counters[k].calls++;
    /* encode the timestamp as an integer number of nanoseconds */
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long) ts.tv_sec * 1000000000LL + (long long) ts.tv_nsec;
}

void instr_end(int k, long long token)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    double elapsed = (double) (ts.tv_sec * 1000000000LL + ts.tv_nsec - token) * 1e-9;
    Counters[k].seconds += elapsed;
    if (k == INSTR_PENALTY)
        instr_nested_penalty += elapsed;
}

void instrumentation_report(void)
{
    int k;
    double total = 0.0;
    for (k = 0; k < INSTR_NCOUNTERS; k++)
        if (k != INSTR_PENALTY)
            total += Counters[k].seconds;
    FILE *f = fopen("instrumentation.log", "a");
    if (!f)
        return;
    fprintf(f, "# INSTRUMENTATION (exclusive-of-penalty total = %.6f s)\n", total);
    for (k = 0; k < INSTR_NCOUNTERS; k++)
        fprintf(f, "# instr.%s.calls = %lld\n# instr.%s.sec = %.6f\n",
                Counters[k].name, Counters[k].calls,
                Counters[k].name, Counters[k].seconds);
    fprintf(f, "# instr.penalty_share_in_local_search = %.4f\n",
            Counters[INSTR_LOCAL_SEARCH].seconds > 0
                ? instr_nested_penalty / Counters[INSTR_LOCAL_SEARCH].seconds : 0.0);
    fclose(f);
}
