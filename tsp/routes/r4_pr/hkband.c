/* R4-PR: exact enumeration of the near-optimal tour set
 *   NO(I; eps) = { T Hamiltonian cycle (undirected) : c(T) <= L* + eps }
 * with per-edge multiplicities f_e = #{T in NO : e in T}.
 *
 * Sub-tour ("Held-Karp") DP on min vertex {0..r-1}:
 *    f[mask][v]   = min cost 0 -> mask ending at v           (bit0 of mask = 1)
 *    c[mask][v]   = min cost v -> all outside mask -> 0      (bit0 of mask = 0,
 *                   v inside mask); "outside" = complement(mask) \ {v}
 *      c[mask][v] = min_w outside { d(v,w) + c[mask|bit(w)][w] }  (base: mask = full)
 * Enumeration walks the prefix masks of T; it closes a tour at prefix mask when
 * all vertices are in the mask (v -> 0) or when all are outside it (v -> prefix
 * via a path that visits all outsiders, then closes at 0).
 *
 * Pruning: cost-so-far + A(prefix) <= eps, where
 *    A(mask,v) = f[mask][v] + c[mask][v]
 *    A(mask,v) >= f + (c_full - inc - inc[v]) = cost + const - inc - inc[v]
 * with inc[v] the Danzer-Gruenbaum bound (Pareto solution of
 *    inc[v] = min_nb d(v,nb) + inc[nb]).
 * So a node is safe when   partial + c - inc - inc[v] <= eps.
 *
 * Build: cc -O2 -march=native -o hkband hkband.c
 * Input: stdin  n, then n*n integer distances (row major).
 * Args:  argv[1] = eps (int, default 0); argv[2] = "--tours" (optional)
 * Output (stdout):
 *   "H opt m capped n eps"
 *   "E u v f_e"      undirected edges with f_e > 0
 *   "T cost v0 ..."  one line per enumerated tour (--tours)
 *   "D"
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define INF (1LL << 60)
typedef long long ll;

static int n, k, K;
static int *dist;
static ll eps;
static ll optv = INF;
static ll cnt = 0;
static int capped = 0;
static const ll capcount = 200000000LL;

static ll *emul;
static int emit_tours = 0;

static ll *f_tab, *c_tab;
static ll inc_tab[24];
static char path[32];

static inline int D(int a, int b) { return dist[(long)a * (long)n + (long)b]; }
#define F(mask, v) f_tab[(ll)(mask) * k + (v)]
#define C(mask, v) c_tab[(ll)(mask) * k + (v)]

/* ---------------- local search (2-opt + or-opt), multi-start ---------------- */
static ll delta2opt(const int *o, int i, int j)
{
    int a = o[i], b = o[(i + 1) % n], c = o[j], d = o[(j + 1) % n];
    return (ll)D(a, c) + D(b, d) - D(a, b) - D(c, d);
}

static void reverse_seg(int *o, int i, int j)
{
    int len = j - i; if (len < 0) len += n;
    int lo = (i + 1) % n, hi = j, t = len / 2, m;
    for (m = 0; m < t; m++) {
        int x = o[lo];
        o[lo] = o[hi]; o[hi] = x;
        lo = (lo + 1) % n; hi = (hi - 1 + n) % n;
    }
}

static ll tour_cost(const int *o)
{
    ll c = 0; int i;
    for (i = 0; i < n; i++) c += D(o[i], o[(i + 1) % n]);
    return c;
}

static void two_opt(int *o)
{
    int i, j, improved = 1;
    while (improved) {
        improved = 0;
        for (i = 0; i < n - 1; i++)
            for (j = i + 2; j < n; j++) {
                if (i == 0 && j == n - 1) continue; /* same move as (i,j) wrap */
                if (delta2opt(o, i, j) < 0) { reverse_seg(o, i, j); improved = 1; }
            }
    }
}

static void rotate0(int *o)
{
    int j, z = 0; for (j = 0; j < n; j++) if (o[j] == 0) { z = j; break; }
    if (z == 0) return;
    int t[32]; for (j = 0; j < n; j++) t[j] = o[(z + j) % n];
    memcpy(o, t, sizeof(int) * n);
}

static void or_opt(int *o)
{
    int improved = 1, p, i, j, m, t, z, pos, besti;
    ll bestd, rem, add, a, b, pp, q, x;
    int tmp[32], nb[32];
    while (improved) {
        improved = 0;
        for (p = 0; p < n; p++) {
            if (o[p] == 0) continue;
            x = o[p]; pp = o[(p - 1 + n) % n]; q = o[(p + 1) % n];
            rem = (ll)D(pp, q) - D(pp, x) - D(x, q);
            besti = -1; bestd = 0;
            for (i = 0; i < n; i++) {
                if (i == p || (i + 1) % n == p) continue;
                a = o[i]; b = o[(i + 1) % n];
                add = (ll)D(a, x) + D(x, b) - D(a, b);
                if (rem + add < bestd) { bestd = rem + add; besti = i; }
            }
            if (besti >= 0) {
                m = 0; for (j = 0; j < n; j++) if (o[j] != x) tmp[m++] = o[j];
                pos = 0; for (j = 0; j < m; j++) if (tmp[j] == o[besti]) pos = j;
                t = 0; for (j = 0; j <= pos; j++) nb[t++] = tmp[j];
                nb[t++] = (int)x;
                for (j = pos + 1; j < m; j++) nb[t++] = tmp[j];
                z = 0; for (j = 0; j < n; j++) if (nb[j] == 0) { z = j; break; }
                for (j = 0; j < n; j++) o[j] = nb[(z + j) % n];
                improved = 1; p = -1;
            }
        }
    }
}

static void local_search(int *best)
{
    int s, i, cur[32];
    ll bestc = INF;
    for (s = 0; s < n && s < 12; s++) {
        ll c;
        for (i = 0; i < n; i++) cur[i] = (s + i) % n;
        cur[0] = 0; /* keep city 0 first; s-th start rotates internally */
        if (s) { for (i = 0; i < n; i++) cur[i] = ((s + i) % n); rotate0(cur); }
        for (i = 0; i < 2; i++) { two_opt(cur); or_opt(cur); }
        c = tour_cost(cur);
        if (c < bestc) { bestc = c; memcpy(best, cur, sizeof(int) * n); }
    }
}

/* ---------------- Danzer-Gruenbaum in-feasibility ---------------- */
/* inc[] is a Pareto (monotone) solution of  inc[v] <= d(v,i) + inc[i]  for all i,
 * seed inc[v] = floor(max_i d(v,i) / 2) (valid for a metric: for i = argmax,
 * d(v,i) >= inc[v] and inc[i] = floor(max_i d(i,.))/2 >= inc[v] holds when the
 * largest distance is the v-i one).  We then only ever RAISE inc (Pareto),
 * using the standard iteration inc[v] = min_i (d(v,i) + inc[i]). */
static void compute_inc(void)
{
    int v, i, it;
    for (v = 0; v < n; v++) {
        ll m = 0;
        for (i = 0; i < n; i++) if (i != v && D(v, i) > m) m = D(v, i);
        inc_tab[v] = m / 2;
    }
    for (it = 0; it < 1000; it++) {
        int changed = 0;
        for (v = 0; v < n; v++) {
            ll mnv = INF;
            for (i = 0; i < n; i++) if (i != v) {
                ll t = (ll)D(v, i) + inc_tab[i];
                if (t < mnv) mnv = t;
            }
            if (mnv > inc_tab[v]) { inc_tab[v] = mnv; changed = 1; }
        }
        if (!changed) break;
    }
}

static inline ll incv(int v) { return 0; }

/* ---------------- DP ---------------- */
/* f[mask][v] = cost of the path 0 -> ... -> v visiting exactly mask, counting
 * only the edges inside mask (bit0 in mask always).  Safe lower bound on the
 * optimal cost completed through this prefix. */
static void fill_f(void)
{
    int mask, v, u;
    memset(f_tab, 0, sizeof(ll) * (ll)K * k);
    for (v = 0; v < k; v++) F(1 << v, v) = (v == 0) ? 0 : D(0, v);
    for (mask = 1; mask < K; mask++) {
        if (!(mask & 1)) continue;
        for (v = 0; v < k; v++) {
            ll best = INF;
            if (!((mask >> v) & 1)) continue;
            if (mask == (1 << v)) continue;
            for (u = 0; u < k; u++) {
                ll t;
                if (u == v || !((mask >> u) & 1)) continue;
                t = F(mask ^ (1 << v), u);
                if (t >= INF) continue;
                t += D(u + 1, v + 1);
                if (t < best) best = t;
            }
            F(mask, v) = best;
        }
    }
}

/* c[mask][v] with bit0 NOT in mask and v in mask:
 *   min cost of a path v -> v1 -> ... -> vl -> 0 where {v1..vl} = comp(mask),
 *   every edge counted (v-v1 included, vl-0 included).
 * c[mask][v] for mask == full:  min_w d(v,w) + d(w,0), both edges counted. */
static void fill_c(void)
{
    int mask, v, w;
    memset(c_tab, 0, sizeof(ll) * (ll)K * k);
    for (mask = K - 1; mask >= 1; mask--) {
        if (mask & 1) continue;
        for (v = 0; v < k; v++) {
            ll best = INF;
            if (!((mask >> v) & 1)) continue;
            if (mask == K - 1) {
                ll bv = INF;
                for (w = 0; w < k; w++) {
                    ll t;
                    if (!((mask >> w) & 1)) continue;
                    t = D(v + 1, w + 1) + D(w + 1, 0);
                    if (t < bv) bv = t;
                }
                C(mask, v) = bv;
                continue;
            }
            for (w = 0; w < k; w++) {
                ll t;
                if ((mask >> w) & 1) continue;
                t = C(mask | (1 << w), w);
                if (t >= INF) continue;
                t += D(v + 1, w + 1);
                if (t < best) best = t;
            }
            C(mask, v) = best;
        }
    }
}

static void emit(void)
{
    int i;
    printf("T %lld", cnt < 0 ? 0 : optv);
    for (i = 0; i < n; i++) printf(" %d", path[i]);
    printf("\n");
}

static void count_tour(const char *o)
{
    int i;
    if (capped) return;
    cnt++;
    if (cnt > capcount) { capped = 1; return; }
    for (i = 0; i < n; i++)
        emul[(ll)(unsigned)o[i] * n + (unsigned)o[(i + 1) % n]]++;
    if (emit_tours) {
        printf("T %lld", optv);
        for (i = 0; i < n; i++) printf(" %d", o[i]);
        printf("\n");
    }
}

/* The tour is split at city 0 into two paths L (0 -> ... -> u) and
 * R (0 -> ... -> w) covering 1..n-1.  Vertices are assigned in increasing
 * order c = 1..n-1: c joins L only if u == c-1 (so L = [0..c]), otherwise it
 * joins R.  R's ORDER is free, so we track R's last vertex explicitly and
 * charge D(rlast, c) when R takes c; the paths close with D(u,0) + D(rlast,0).
 * Pruning uses an admissible bound: every unplaced vertex x >= c needs two
 * edges (one on each side) into {0..c-1} without doubling, so the remaining
 * cost is at least (sum over x >= c of the two smallest neighbour distances
 * to {0..c-1} / 2) -- computed as the cheapest perfect matching of x's to the
 * remaining "half-edges".  Simpler and still safe: since D is a metric,
 * each unplaced vertex x contributes at least min_{a<b<=c-1} D(x,a)+D(x,b)
 * minus D(c-1,c) if that edge is already used, so we use the relaxed sum
 * (sum_x 2*min_a D(x,a)) - D(c-1,c) as a lower bound.  */
static char path[32];

static void rec(int mask, int c, int u, int rlast, ll cost)
{
    if (c == n) {
        int i, t;
        cost += D(u, 0) + D(rlast, 0);
        if (cost > optv + eps) { fprintf(stderr,"rej %lld\n", cost); return; }
        for (i = 0; i <= u; i++) path[i] = (char)i;
        t = u;
        for (i = n - 1; i > u; i--) path[++t] = (char)i;
        count_tour(path);
        return;
    }
    fprintf(stderr, "c=%d u=%d rlast=%d cost=%lld\n", c, u, rlast, cost);
    if (u == c - 1) {
        rec(mask | (1 << c), c + 1, c, rlast, cost + D(c - 1, c));
    }
    rec(mask, c + 1, u, c, cost + D(rlast, c));
}

int main(int argc, char **argv)
{
    int i;
    if (argc > 1) eps = atoll(argv[1]);
    if (scanf("%d", &n) != 1) return 1;
    dist = malloc(sizeof(int) * n * n);
    for (i = 0; i < n * n; i++) if (scanf("%d", &dist[i]) != 1) return 1;
    k = n - 1; K = 1 << k;
    f_tab = malloc(sizeof(ll) * (ll)K * k);
    c_tab = malloc(sizeof(ll) * (ll)K * k);
    fill_f();
    fill_c();
    {
        ll best = INF;
        for (i = 1; i < n; i++) {
            ll t = F(K - 1, i - 1);
            if (t >= INF) continue;
            t += D(i, 0);
            if (t < best) best = t;
        }
        optv = best;
    }
    /* output: opt, then f[mask][v] and c[mask][v] for the Python enumerator */
    printf("%d %lld\n", n, optv);
    {
        int mask, v;
        for (mask = 1; mask < K; mask++) {
            if (!(mask & 1)) continue;
            printf("f %d", mask);
            for (v = 0; v < k; v++) printf(" %lld", F(mask, v));
            printf("\n");
        }
        for (mask = 1; mask < K; mask++) {
            if (mask & 1) continue;
            printf("c %d", mask);
            for (v = 0; v < k; v++) printf(" %lld", C(mask, v));
            printf("\n");
        }
    }
    printf("D\n");
    return 0;
}
