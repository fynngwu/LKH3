/* R4-PR helper: exact shortest-cycle DP (Held-Karp) over 0..n-1.
 *
 * Output (stdout):
 *   line 1:      "<n> <opt>"
 *   F lines:     "F <mask> <p_0> ... <p_{k-1}>"   (bit0 of mask set only)
 *                p_v = min cost of a path 0 -> ... -> (v+1) covering exactly
 *                      the vertices {0, v+1} + (vertices whose bit is in mask),
 *                      counting only edges inside that set.
 *   W lines:     "W <S> <a_0> ... <a_{n-1}>"   for every S not containing 0
 *                a_a = min cost of a path a -> (chain through exactly S) -> 0
 *                with every edge counted (a itself is not in S, a != 0).
 *
 * All costs are integer; distances come from stdin as n*n integers.
 * Build: cc -O2 -o hkdp hkdp.c
 */
#include <stdio.h>
#include <stdlib.h>

#define INFC (1LL << 60)
typedef long long ll;

static int N, k, K;
static int *dist;
static ll *F;             /* K * k */
static ll *W;             /* K * N  : W[S*N + a] */

static ll D(int a, int b) { return dist[(long)a * (long)N + (long)b]; }
#define FB(m, v) F[(ll)(m) * k + (v)]
#define WB(s, a) W[(ll)(s) * N + (a)]

int main(void)
{
    int i, mask, v, a, b;
    ll best = INFC;
    if (scanf("%d", &N) != 1) return 1;
    dist = malloc(sizeof(int) * (long)N * (long)N);
    for (i = 0; i < N * N; i++) { long long r; if (scanf("%lld", &r) != 1) return 1; dist[i] = (int)r; }
    k = N - 1;
    K = 1 << k;               /* subsets of {1..N-1} */
    F = malloc(sizeof(ll) * (ll)K * k);
    W = malloc(sizeof(ll) * (ll)K * N);
    for (i = 0; i < K * k; i++) F[i] = INFC;
    for (i = 0; i < K * N; i++) W[i] = INFC;

    /* F[mask][v], mask a subset of {1..N-1} (bit v <-> vertex v+1), bit0 of
     * the STORED mask is "vertex v+1 in the set" only for v = 0.  We use the
     * convention: mask bits index vertices 1..N-1 directly (bit j <-> vertex
     * j+1), and the DP is over all masks (no special bit-0 role). */
    for (v = 0; v < k; v++) FB(1 << v, v) = D(0, v + 1);
    for (mask = 1; mask < K; mask++) {
        for (v = 0; v < k; v++) {
            ll bst = INFC;
            if (!((mask >> v) & 1)) continue;
            if (!(mask & (mask - 1))) continue;          /* singleton: base */
            for (a = 0; a < k; a++) {
                ll t;
                if (a == v || !((mask >> a) & 1)) continue;
                if (FB(mask ^ (1 << v), a) >= INFC) continue;
                t = FB(mask ^ (1 << v), a) + D(a + 1, v + 1);
                if (t < bst) bst = t;
            }
            FB(mask, v) = bst;
        }
    }
    /* optimum */
    for (v = 0; v < k; v++) {
        ll t = FB(K - 1, v);
        if (t >= INFC) continue;
        t += D(v + 1, 0);
        if (t < best) best = t;
    }
    /* W[S][a] = min over chains through S of a -> c1 -> ... -> 0 */
    for (mask = 0; mask < K; mask++)
        for (a = 0; a < N; a++) WB(mask, a) = INFC;
    for (a = 1; a < N; a++) WB(0, a) = D(a, 0);

    for (mask = 1; mask < K; mask++) {
        for (a = 1; a < N; a++) {
            ll bst = INFC;
            for (b = 0; b < k; b++) {
                ll t;
                if (!((mask >> b) & 1)) continue;
                if (b + 1 == a) continue;
                t = WB(mask ^ (1 << b), b + 1);
                if (t >= INFC) continue;
                t += D(a, b + 1);
                if (t < bst) bst = t;
            }
            WB(mask, a) = bst;
        }
    }
    /* W[S][0] is not a table entry (a must be a vertex outside S); make the
     * "close straight back to 0" case explicit for the caller. */
    for (mask = 0; mask < K; mask++) WB(mask, 0) = 0;
    printf("%d %lld\n", N, best);
    for (mask = 0; mask < K; mask++) {
        printf("F %d", mask);
        for (v = 0; v < k; v++) printf(" %lld", FB(mask, v));
        printf("\n");
    }
    for (mask = 0; mask < K; mask++) {
        printf("W %d", mask);
        for (a = 0; a < N; a++) printf(" %lld", WB(mask, a));
        printf("\n");
    }
    printf("D\n");
    return 0;
}
