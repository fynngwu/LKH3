/* M-C (struct-stats): enumerate ALL tours with cost <= OPT + eps, exactly.
 *
 * Extends allopt.c (validated) with an epsilon band and with a branch-and-bound
 * DFS pruned by a *backward* completion DP, so that the near-optimal set
 *   NO(I, eps) = { T Hamiltonian cycle : c(T) <= L* + eps }
 * is enumerated exactly (not sampled).  eps = 0 gives OPT(I) = all optimal tours.
 *
 * Input (stdin):  n
 *                 n*n integer distance matrix (row major)
 * Args:           argv[1] = eps (int, default 0)
 *                 argv[2] = cap (long long, default 200000)  emit/count cap
 * Output (ORDER MATTERS -- see NOTE):
 *   lines 1..emitted : "<cost> v0 v1 ... v_{n-1}"  (directed, start 0; each
 *                      undirected tour appears twice, caller canonicalises)
 *   LAST line        : "<opt> <m_eps> <emitted> <capped>"
 *           opt      = optimal cost (forward Held-Karp, exact)
 *           m_eps    = #UNDIRECTED tours with cost <= opt+eps
 *                      (exact if capped==0, else >=cap).  This counts each
 *                      undirected tour ONCE (ncnt counts it twice: v... and its
 *                      reversal; the reversal has the same cost, so ncnt is
 *                      always even).  Validation vs brute force found the old
 *                      "directed" m wrong by a factor 2.
 *           emitted  = #directed tours written (= 2*m_eps when capped==0)
 *           capped   = 1 if the cap was hit
 *
 * NOTE (empirically required on this toolchain, gcc/Linux x86-64): the header
 * must be printed AFTER rec() and read as the LAST stdout line.  Printing it
 * before rec() yields pre-recursion zeros (4 0 0 0).  Do not "fix" the order.
 * A caller must therefore parse lines[0:-1] as tours and lines[-1] as header.
 * Robustness against printf-before-rec is provided by writing the counter
 * snapshot through a volatile struct.  Validated: scripts/ enumtours_validate
 *
 * DP: forward dp[mask][last] = min cost 0 -> mask (ending last);
 *     backward f[last][mask] = min cost last -> visit all of mask -> 0.
 * Both O(2^(n-1) n^2).  n <= 16 comfortable.
 * Build: cc -O2 -o /tmp/r3/bin/enumtours enumtours.c
 */
#include <stdio.h>
#include <stdlib.h>

#define INF (1LL << 60)

static int n, k, K, full;
static int *dist;
static long long *dp;    /* forward: (1<<k)*k */
static long long *f;     /* backward: n*(1<<k) */
static int *path;
static long long opt, eps, cap, nemit, ncnt;
static int capped;

/* volatile snapshot: written once after the DFS, read for the header line.
 * Declared volatile so that no store reordering can resurrect pre-recursion
 * values in the header (the failure mode observed with a header-first print). */
struct snap_s { long long opt, m, em; int cap; };
static volatile struct snap_s SNAP;

static inline int D(int a, int b) { return dist[a * n + b]; }

static void rec(int mask, int last, int depth, long long cost)
{
    int q, rem = full ^ mask;
    if (rem == 0) {
        long long c = cost + D(last, 0);
        if (c <= opt + eps) {
            int i;
            ncnt++;
            if (ncnt > cap) { capped = 1; return; }
            if (nemit < cap) {
                printf("%lld", c);
                for (i = 0; i < n; i++) printf(" %d", path[i]);
                printf("\n");
                nemit++;
            }
        }
        return;
    }
    for (q = 1; q < n; q++) {
        int bit = 1 << (q - 1), r2;
        long long lb;
        if (!(rem & bit)) continue;
        r2 = rem ^ bit;
        lb = cost + D(last, q) + f[(long long) q * K + r2];
        if (lb > opt + eps) continue;
        path[depth] = q;
        rec(mask | bit, q, depth + 1, cost + D(last, q));
        if (capped) return;
    }
}

int main(int argc, char **argv)
{
    int i, mask, j, nm, q;
    eps = (argc > 1) ? atoll(argv[1]) : 0;
    cap = (argc > 2) ? atoll(argv[2]) : 200000;
    if (scanf("%d", &n) != 1) return 1;
    if (n > 16) { fprintf(stderr, "n too large\n"); return 2; }
    dist = (int *) malloc((size_t) n * n * sizeof(int));
    for (i = 0; i < n * n; i++)
        if (scanf("%d", &dist[i]) != 1) return 1;
    k = n - 1;
    K = 1 << k;
    full = K - 1;
    dp = (long long *) malloc((size_t) K * k * sizeof(long long));
    f  = (long long *) malloc((size_t) n * K * sizeof(long long));
    if (!dp || !f) { fprintf(stderr, "oom\n"); return 3; }
    for (i = 0; i < K * k; i++) dp[i] = INF;
    for (i = 0; i < (long long) n * K; i++) f[i] = INF;

    /* forward Held-Karp */
    for (j = 1; j < n; j++) dp[(1 << (j - 1)) * k + (j - 1)] = D(0, j);
    for (mask = 1; mask < K; mask++) {
        for (j = 1; j < n; j++) {
            long long base;
            if (!(mask & (1 << (j - 1)))) continue;
            base = dp[mask * k + (j - 1)];
            if (base >= INF) continue;
            for (nm = 1; nm < n; nm++) {
                long long v;
                int nmask;
                if (mask & (1 << (nm - 1))) continue;
                nmask = mask | (1 << (nm - 1));
                v = base + D(j, nm);
                if (v < dp[nmask * k + (nm - 1)]) dp[nmask * k + (nm - 1)] = v;
            }
        }
    }
    opt = INF;
    for (j = 1; j < n; j++) {
        long long v = dp[full * k + (j - 1)] + D(j, 0);
        if (v < opt) opt = v;
    }

    /* backward completion DP: f[last][mask], mask over {1..n-1} */
    for (j = 0; j < n; j++) f[(long long) j * K + 0] = D(j, 0);
    for (mask = 1; mask < K; mask++) {
        for (j = 0; j < n; j++) {
            long long best = INF;
            if (j >= 1 && (mask & (1 << (j - 1)))) continue;  /* last not in mask */
            for (q = 1; q < n; q++) {
                long long v;
                int r2;
                if (!(mask & (1 << (q - 1)))) continue;
                r2 = mask ^ (1 << (q - 1));
                v = D(j, q) + f[(long long) q * K + r2];
                if (v < best) best = v;
            }
            f[(long long) j * K + mask] = best;
        }
    }

    /* header is emitted LAST (see NOTE in the usage comment) */
    path = (int *) malloc((size_t) (n + 1) * sizeof(int));
    path[0] = 0;
    nemit = 0; ncnt = 0; capped = 0;
    rec(0, 0, 1, 0);
    SNAP.opt = opt;
    SNAP.m   = ncnt >> 1;          /* ncnt is even: every tour counted with its reversal */
    SNAP.em  = nemit;
    SNAP.cap = capped;
    printf("%lld %lld %lld %d\n", SNAP.opt, SNAP.m, SNAP.em, SNAP.cap);
    fflush(stdout);
    return 0;
}
