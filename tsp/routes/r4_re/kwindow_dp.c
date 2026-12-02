/* R4-RE: exact k-window segment-optimality DP (fixed-outside and free-boundary).
 *
 * Window: k+1 consecutive tour positions carrying the interior nodes 1..k-1 and
 * the two boundary nodes at positions 0 and k.
 *
 *  (A) FIXED-OUTSIDE  (the R2 block-LNS predicate, the stronger one):
 *        dp[mask][last], start = position 0 (or k), end at the opposite boundary.
 *  (B) FREE-BOUNDARY   (R2's *complement*, an upper bound, i.e. certification of
 *        non-locality when violated):
 *        no boundary notion at all; cheapest Hamiltonian path on the k+1 window
 *        nodes must equal the window's own path.
 *  (C) max 2-opt gain with both ends inside the window (32-bit distances).
 *
 * Build: cc -O3 -march=native -o kwindow_dp kwindow_dp.c
 * Input:  stdin "<n> <k> <offset0> <stride> <count>" then n*n int32 distances.
 * Output: one line per window: "<i> <fo_gain> <fb_gain> <max2opt>"
 *         gains > 0 <=> the respective window is IMPROVABLE (value = saving).
 * Window t has positions p -> (offset0 + t*stride + p) mod n.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

#define INF ((uint64_t)1 << 60)

static int n_, k_, kk_, full_;
static int32_t *Dm;
static int *Vk;
static uint64_t *dp;
static uint32_t *W2;

static inline uint64_t cost(int p, int q) { return (uint64_t)Dm[(size_t)Vk[p] * n_ + Vk[q]]; }

/* cheapest Hamiltonian path over positions perm on {0..k}: start 0, end k, interior 1..k-1 */
static uint64_t fixed_outside(void)
{
    size_t nb = (size_t)full_ * kk_;
    for (size_t i = 0; i < nb; i++) dp[i] = INF;
    for (int b = 0; b < kk_; b++)
        dp[(size_t)(1 << b) * kk_ + b] = cost(0, b + 1);
    for (int mask = 1; mask < full_; mask++) {
        uint64_t *row = dp + (size_t)mask * kk_;
        for (int last = 0; last < kk_; last++) {
            uint64_t cur = row[last];
            if (cur >= INF) continue;
            int rem = (~mask) & (full_ - 1);
            while (rem) {
                int b = __builtin_ctz(rem);
                rem &= rem - 1;
                uint64_t nx = cur + cost(last + 1, b + 1);
                uint64_t *t = dp + (size_t)(mask | (1 << b)) * kk_ + b;
                if (nx < *t) *t = nx;
            }
        }
    }
    uint64_t best = INF;
    uint64_t *rowf = dp + (size_t)(full_ - 1) * kk_;
    for (int last = 0; last < kk_; last++) {
        if (rowf[last] >= INF) continue;
        uint64_t c = rowf[last] + cost(last + 1, k_);
        if (c < best) best = c;
    }
    return best;
}

/* cheapest Hamiltonian path over ALL k+1 window positions (endpoints free) */
static uint64_t free_boundary(void)
{
    /* dp[mask][j] over vertices 0..k; mask holds vertices visited including the start;
       we seed from every start and keep the global minimum at the end. */
    int m1 = k_ + 1;
    int f1 = 1 << m1;
    size_t nb = (size_t)f1 * m1;
    uint64_t *d = (uint64_t *)malloc(sizeof(uint64_t) * nb);
    if (!d) return INF;
    for (size_t i = 0; i < nb; i++) d[i] = INF;
    for (int s = 0; s < m1; s++) d[(size_t)(1 << s) * m1 + s] = 0;
    for (int mask = 1; mask < f1; mask++) {
        uint64_t *row = d + (size_t)mask * m1;
        int rem = (~mask) & (f1 - 1);
        if (!rem) continue;
        for (int last = 0; last < m1; last++) {
            uint64_t cur = row[last];
            if (cur >= INF) continue;
            int r = rem;
            while (r) {
                int b = __builtin_ctz(r);
                r &= r - 1;
                uint64_t nx = cur + cost(last, b);
                uint64_t *t = d + (size_t)(mask | (1 << b)) * m1 + b;
                if (nx < *t) *t = nx;
            }
        }
    }
    uint64_t best = INF;
    uint64_t *rowf = d + (size_t)(f1 - 1) * m1;
    for (int j = 0; j < m1; j++) if (rowf[j] < best) best = rowf[j];
    free(d);
    return best;
}

int main(void)
{
    int off, stride, cnt;
    if (scanf("%d %d %d %d %d", &n_, &k_, &off, &stride, &cnt) != 5) return 1;
    if (k_ < 3 || k_ > 18) { fprintf(stderr, "k out of range (3..18)\n"); return 1; }
    kk_ = k_ - 1;
    full_ = 1 << kk_;
    Dm = (int32_t *)malloc(sizeof(int32_t) * (size_t)n_ * n_);
    for (size_t i = 0; i < (size_t)n_ * n_; i++)
        if (scanf("%d", &Dm[i]) != 1) { fprintf(stderr, "bad matrix\n"); return 1; }
    Vk = (int *)malloc(sizeof(int) * (k_ + 1));
    dp = (uint64_t *)malloc(sizeof(uint64_t) * (size_t)full_ * kk_);
    W2 = (uint32_t *)malloc(sizeof(uint32_t) * (size_t)(k_ + 1) * (k_ + 1));
    if (!Vk || !dp || !W2) { fprintf(stderr, "oom k=%d\n", k_); return 2; }
    for (int t = 0; t < cnt; t++) {
        for (int p = 0; p <= k_; p++) Vk[p] = (int)((off + (long)t * stride + p) % n_);
        uint64_t ident = 0;
        for (int p = 0; p < k_; p++) ident += cost(p, p + 1);
        for (int p = 0; p <= k_; p++)
            for (int q = 0; q <= k_; q++) W2[p * (k_ + 1) + q] = (uint32_t)cost(p, q);
        uint64_t fo = fixed_outside();
        uint64_t fb = free_boundary();
        long long fo_g = (long long)(ident - fo);
        long long fb_g = (long long)(ident - fb);
        int m2 = 0;
        for (int i = 0; i <= k_ - 3; i++)
            for (int j = i + 1; j <= k_ - 2; j++)
                for (int a = j + 1; a <= k_ - 1; a++)
                    for (int b = a + 1; b <= k_; b++) {
                        int g = (int)W2[i * (k_ + 1) + j] + (int)W2[a * (k_ + 1) + b]
                              - (int)W2[i * (k_ + 1) + a] - (int)W2[j * (k_ + 1) + b];
                        if (g > m2) m2 = g;
                        g = (int)W2[i * (k_ + 1) + j] + (int)W2[a * (k_ + 1) + b]
                          - (int)W2[i * (k_ + 1) + b] - (int)W2[j * (k_ + 1) + a];
                        if (g > m2) m2 = g;
                    }
        printf("%d %lld %lld %d %d\n", t, fo_g, fb_g, m2, Vk[0]);
    }
    return 0;
}
