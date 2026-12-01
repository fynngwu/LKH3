/* R3/M-C (struct-stats): enumerate ALL optimal tours of a small symmetric TSP.
 *
 * Input (stdin):  n
 *                 n*n integer distance matrix (row major)
 * Output:
 *   line 1: "<opt_cost> <n_directed_optima> <enumerated_flag>"
 *   following lines: every optimal tour as a directed sequence starting at 0
 *   (each undirected tour appears twice, once per orientation; the caller
 *   canonicalises).  Enumeration is skipped (flag 0) when the count exceeds CAP.
 *
 * DP: Held-Karp over subsets of {1..n-1} with path counts; O(2^(n-1)(n-1)^2).
 * n <= 18 comfortable.  Build: cc -O2 -o /tmp/r3/bin/allopt allopt.c
 */
#include <stdio.h>
#include <stdlib.h>

#define INF (1LL << 60)
#define CAPCNT 1000000000000000LL   /* counting saturation (int64) */
#define ENUMCAP 400LL               /* enumerate tours only up to this many */

static int n, k, full;
static int *dist;
static long long *dp;            /* (1<<k)*k */
static long long *cnt;           /* (1<<k)*k, saturated at CAP */
static int *path;
static long long opt, nopt, enumerated;

static inline int D(int a, int b) { return dist[a * n + b]; }

static void rec(int mask, int last, int depth)
{
    int q;
    if (enumerated >= ENUMCAP)
        return;
    if (mask == full) {
        long long c = dp[full * k + (last - 1)] + D(last, 0);
        if (c == opt) {
            int i;
            for (i = 0; i < n; i++)
                printf(i ? " %d" : "%d", path[i]);
            printf("\n");
            enumerated++;
        }
        return;
    }
    for (q = 1; q < n; q++) {
        int bit = 1 << (q - 1), nmask;
        if (mask & bit)
            continue;
        nmask = mask | bit;
        if (dp[nmask * k + (q - 1)] != dp[mask * k + (last - 1)] + D(last, q))
            continue;
        path[depth] = q;
        rec(nmask, q, depth + 1);
        if (enumerated >= ENUMCAP)
            return;
    }
}

int main(void)
{
    int i, mask, j, nm, K;
    if (scanf("%d", &n) != 1)
        return 1;
    if (n > 18) {
        fprintf(stderr, "n too large\n");
        return 2;
    }
    dist = (int *) malloc((size_t) n * n * sizeof(int));
    for (i = 0; i < n * n; i++)
        if (scanf("%d", &dist[i]) != 1)
            return 1;
    k = n - 1;
    K = 1 << k;
    full = K - 1;
    dp = (long long *) malloc((size_t) K * k * sizeof(long long));
    cnt = (long long *) malloc((size_t) K * k * sizeof(long long));
    for (i = 0; i < K * k; i++) {
        dp[i] = INF;
        cnt[i] = 0;
    }
    for (j = 1; j < n; j++) {
        dp[(1 << (j - 1)) * k + (j - 1)] = D(0, j);
        cnt[(1 << (j - 1)) * k + (j - 1)] = 1;
    }
    for (mask = 1; mask < K; mask++) {
        for (j = 1; j < n; j++) {
            long long base;
            if (!(mask & (1 << (j - 1))))
                continue;
            base = dp[mask * k + (j - 1)];
            if (base >= INF)
                continue;
            for (nm = 1; nm < n; nm++) {
                int nmask;
                long long v;
                if (mask & (1 << (nm - 1)))
                    continue;
                nmask = mask | (1 << (nm - 1));
                v = base + D(j, nm);
                if (v < dp[nmask * k + (nm - 1)]) {
                    dp[nmask * k + (nm - 1)] = v;
                    cnt[nmask * k + (nm - 1)] = cnt[mask * k + (j - 1)];
                } else if (v == dp[nmask * k + (nm - 1)]) {
                    long long c = cnt[nmask * k + (nm - 1)] +
                                  cnt[mask * k + (j - 1)];
                    cnt[nmask * k + (nm - 1)] = c > CAPCNT ? CAPCNT : c;
                }
            }
        }
    }
    opt = INF;
    nopt = 0;
    for (j = 1; j < n; j++) {
        long long v = dp[full * k + (j - 1)] + D(j, 0);
        if (v < opt) {
            opt = v;
            nopt = cnt[full * k + (j - 1)];
        } else if (v == opt) {
            long long c = nopt + cnt[full * k + (j - 1)];
            nopt = c > CAPCNT ? CAPCNT : c;
        }
    }
    printf("%lld %lld %d\n", opt, nopt, nopt <= ENUMCAP ? 1 : 0);
    if (nopt <= ENUMCAP) {
        path = (int *) malloc((size_t) (n + 1) * sizeof(int));
        path[0] = 0;
        enumerated = 0;
        for (j = 1; j < n; j++) {
            if (dp[(1 << (j - 1)) * k + (j - 1)] != D(0, j))
                continue;
            path[1] = j;
            rec(1 << (j - 1), j, 2);
        }
        printf("# emitted %lld\n", enumerated);
    } else {
        printf("# skipped enumeration (count > ENUMCAP)\n");
    }
    return 0;
}
