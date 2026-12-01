/* R3 (struct-stats): exact TSP by Held-Karp DP for small n (n <= 16).
 *
 * Input (stdin):  n
 *                 n*n integer distance matrix (row major)
 * Output:         optimum_cost  n  perm_0 ... perm_{n-1}
 *
 * Build: cc -O2 -o /tmp/r3/bin/hk hk.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

#define INF (1LL << 60)

static int n;
static int *dist;
static long long *dp;
static signed char *par;

static inline int D(int a, int b) { return dist[a * n + b]; }

int main(void)
{
    int i, mask, j, nm, K;
    if (scanf("%d", &n) != 1)
        return 1;
    if (n > 16) {
        fprintf(stderr, "n too large: %d\n", n);
        return 2;
    }
    dist = (int *) malloc((size_t) n * n * sizeof(int));
    for (i = 0; i < n * n; i++)
        if (scanf("%d", &dist[i]) != 1)
            return 1;
    K = 1 << n;
    dp = (long long *) malloc((size_t) K * n * sizeof(long long));
    par = (signed char *) malloc((size_t) K * n);
    for (i = 0; i < K * n; i++) {
        dp[i] = INF;
        par[i] = -1;
    }
    /* start at node 0 */
    dp[(1 << 0) * n + 0] = 0;
    for (mask = 1; mask < K; mask++) {
        for (j = 0; j < n; j++) {
            long long base;
            if (!(mask & (1 << j)))
                continue;
            base = dp[mask * n + j];
            if (base >= INF)
                continue;
            for (nm = 0; nm < n; nm++) {
                int nmask;
                long long v;
                if (mask & (1 << nm))
                    continue;
                nmask = mask | (1 << nm);
                v = base + D(j, nm);
                if (v < dp[nmask * n + nm]) {
                    dp[nmask * n + nm] = v;
                    par[nmask * n + nm] = (signed char) j;
                }
            }
        }
    }
    {
        int full = K - 1, bestlast = -1, order[32], no = 0;
        long long best = INF;
        for (j = 1; j < n; j++) {
            long long v = dp[full * n + j] + D(j, 0);
            if (v < best) {
                best = v;
                bestlast = j;
            }
        }
        printf("%lld %d", best, n);
        {
            int mm = full, l = bestlast;
            while (l > 0) {
                order[no++] = l;
                {
                    int p = par[mm * n + l];
                    mm ^= (1 << l);
                    l = p;
                }
            }
            printf(" 0");
            for (i = no - 1; i >= 0; i--)
                printf(" %d", order[i]);
        }
        printf("\n");
    }
    free(dist);
    free(dp);
    free(par);
    return 0;
}
