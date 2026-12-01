/* R3 (struct-stats): exact fixed-endpoint segment DP.
 *
 * For a path segment v_0, v_1, ..., v_{m-1} of a tour (both endpoints FIXED,
 * interior vertices freely permutable) compute the minimum-length ordering
 * between the fixed endpoints and compare with the given order.
 *
 * Input (stdin):
 *   nseg
 *   for each segment: m
 *                     m*m integers: integer TSPLIB distance matrix (row major)
 * Output (stdout), one line per segment:
 *   m current_cost optimum_cost n_optima perm_0 ... perm_{m-1}
 * where n_optima is the number of optimal orderings (saturated at 2^31-1) and
 * the perm is one optimal ordering as indices 0..m-1.
 *
 * Build: cc -O2 -o /tmp/r3/bin/segdp segdp.c
 * Complexity: O(2^(m-2) * (m-2)^2); m <= 20 is fine.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

static int m, k;                 /* k = number of interior vertices = m-2 */
static int *dist;                /* m*m distances */
static long long *dp;            /* (1<<k) * k */
static int *cnt;                 /* (1<<k) * k number of optimal paths */
static signed char *par;         /* predecessor: index of previous interior or -1 */

#define INF (1LL << 60)

static inline int D(int a, int b) { return dist[a * m + b]; }

int main(void)
{
    int nseg, s;
    if (scanf("%d", &nseg) != 1)
        return 1;
    for (s = 0; s < nseg; s++) {
        int i, a, b, mask, last, nmask;
        long long cur = 0;
        if (scanf("%d", &m) != 1)
            return 1;
        k = m - 2;
        dist = (int *) malloc((size_t) m * m * sizeof(int));
        for (i = 0; i < m * m; i++)
            if (scanf("%d", &dist[i]) != 1)
                return 1;
        for (i = 0; i + 1 < m; i++)
            cur += D(i, i + 1);
        if (k <= 0) {
            printf("%d %lld %lld 1", m, cur, cur);
            for (i = 0; i < m; i++)
                printf(" %d", i);
            printf("\n");
            free(dist);
            continue;
        }
        {
            int K = 1 << k;
            long long best = INF;
            int bestcnt = 0, bestlast = -1;
            dp = (long long *) malloc((size_t) K * k * sizeof(long long));
            cnt = (int *) malloc((size_t) K * k * sizeof(int));
            par = (signed char *) malloc((size_t) K * k);
            for (i = 0; i < K * k; i++) {
                dp[i] = INF;
                cnt[i] = 0;
                par[i] = -1;
            }
            /* interior vertex j is tour index j+1; distance from start v0 */
            for (last = 0; last < k; last++) {
                dp[(1 << last) * k + last] = D(0, last + 1);
                cnt[(1 << last) * k + last] = 1;
                par[(1 << last) * k + last] = -1;
            }
            for (mask = 1; mask < K; mask++) {
                for (last = 0; last < k; last++) {
                    long long base;
                    if (!(mask & (1 << last)))
                        continue;
                    base = dp[mask * k + last];
                    if (base >= INF)
                        continue;
                    for (nmask = 0; nmask < k; nmask++) {
                        int nm2;
                        long long v;
                        if (mask & (1 << nmask))
                            continue;
                        nm2 = mask | (1 << nmask);
                        v = base + D(last + 1, nmask + 1);
                        if (v < dp[nm2 * k + nmask]) {
                            dp[nm2 * k + nmask] = v;
                            cnt[nm2 * k + nmask] = cnt[mask * k + last];
                            par[nm2 * k + nmask] = (signed char) last;
                        } else if (v == dp[nm2 * k + nmask]) {
                            long long c = (long long) cnt[nm2 * k + nmask]
                                          + cnt[mask * k + last];
                            cnt[nm2 * k + nmask] = (int)
                                (c > INT_MAX ? INT_MAX : c);
                        }
                    }
                }
            }
            {
                int full = K - 1;
                for (last = 0; last < k; last++) {
                    long long v = dp[full * k + last];
                    if (v >= INF)
                        continue;
                    v += D(last + 1, m - 1);
                    if (v < best) {
                        best = v;
                        bestcnt = cnt[full * k + last];
                        bestlast = last;
                    } else if (v == best) {
                        long long c = (long long) bestcnt + cnt[full * k + last];
                        bestcnt = (int) (c > INT_MAX ? INT_MAX : c);
                    }
                }
            }
            printf("%d %lld %lld %d", m, cur, best, bestcnt);
            /* reconstruct one optimal ordering */
            {
                int order[32], no = 0, mm = (1 << k) - 1, l = bestlast;
                while (l >= 0) {
                    order[no++] = l + 1;
                    {
                        int p = par[mm * k + l];
                        mm ^= (1 << l);
                        l = p;
                    }
                }
                printf(" 0");
                for (i = no - 1; i >= 0; i--)
                    printf(" %d", order[i]);
                printf(" %d", m - 1);
            }
            printf("\n");
            free(dp);
            free(cnt);
            free(par);
        }
        free(dist);
    }
    return 0;
}
