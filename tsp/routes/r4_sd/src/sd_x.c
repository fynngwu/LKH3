/* sd_x.c — AB-cycle recombination on the candidate graph (route R4/SD)
 *
 * Reads a TSP instance and k parent tours, decomposes the union of two parents
 * into AB-cycles, applies an E-set (subset of AB-cycles), greedily repairs the
 * resulting subtour collection into one tour using ONLY candidate-graph edges,
 * and writes the children.
 *
 * Mathematical objects are defined in research/definitions/D4-SD-001*; the
 * identity and bound used here are L4-SD-001 / L4-SD-002.
 *
 * Usage:
 *   sd_x --instance F --parent P1 --parent P2 [--parent ...] --seed s
 *        [--children k] [--eset neg|single|double|mixed|bnb] [--knn K]
 *        [--out-prefix DIR/c] [--stats]
 *
 * Exit code 0 on success.  All diagnostics go to stderr.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>

#define MAXN 40000
#define INF 2000000000

static int n;
static double *X, *Y;
static int coordType;           /* 1 = coords present, 0 = explicit matrix */
static int *MAT;                /* explicit matrix n*n when coordType == 0 */
static int ewType;              /* 0 EUC_2D, 1 CEIL_2D, 2 ATT, 3 GEO, 4 EXPLICIT */
static int knn = 12;
static int *cand;               /* n*(knn+1), cand[i*knn] = count */
static int knnStride;

static inline int dist(int i, int j)
{
    double dx, dy, r;
    if (i == j) return 0;
    if (!coordType) return MAT[(i - 1) * n + (j - 1)];
    dx = X[i] - X[j]; dy = Y[i] - Y[j];
    switch (ewType) {
    case 0: return (int)(sqrt(dx * dx + dy * dy) + 0.5);
    case 1: return (int)ceil(sqrt(dx * dx + dy * dy) - 1e-9);
    case 2:
        r = sqrt((dx * dx + dy * dy) / 10.0);
        { int t = (int)(r + 0.5); return (t < r) ? t + 1 : t; }
    case 3: {
        const double PI = 3.141592;
        const double RRR = 6378.388;
        double deg, mn, lati, loni, latj, lonj, q1, q2, q3;
        deg = (double)(int)X[i]; mn = X[i] - deg; loni = PI * (deg + 5.0 * mn / 3.0) / 180.0;
        deg = (double)(int)Y[i]; mn = Y[i] - deg; lati = PI * (deg + 5.0 * mn / 3.0) / 180.0;
        deg = (double)(int)X[j]; mn = X[j] - deg; lonj = PI * (deg + 5.0 * mn / 3.0) / 180.0;
        deg = (double)(int)Y[j]; mn = Y[j] - deg; latj = PI * (deg + 5.0 * mn / 3.0) / 180.0;
        q1 = cos(loni - lonj); q2 = cos(lati - latj); q3 = cos(lati + latj);
        return (int)(RRR * acos(0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)) + 1.0);
    }
    }
    return INF;
}

/* ---------- parsing ------------------------------------------------------ */
static char *slurp(const char *path, long *len)
{
    FILE *f = fopen(path, "rb");
    char *buf; long sz;
    if (!f) { fprintf(stderr, "sd_x: cannot open %s\n", path); exit(2); }
    fseek(f, 0, SEEK_END); sz = ftell(f); fseek(f, 0, SEEK_SET);
    buf = malloc(sz + 1);
    if (fread(buf, 1, sz, f) != (size_t)sz) { fprintf(stderr, "sd_x: short read\n"); exit(2); }
    buf[sz] = 0; fclose(f); *len = sz;
    return buf;
}

static void parse_instance(const char *path)
{
    long len; char *buf = slurp(path, &len), *p;
    ewType = 0;
    if ((p = strstr(buf, "EDGE_WEIGHT_TYPE"))) {
        char *q = p;
        while (*q && *q != ':') q++;
        if (strstr(p, "CEIL_2D")) ewType = 1;
        else if (strstr(p, "ATT")) ewType = 2;
        else if (strstr(p, "GEO")) ewType = 3;
        else if (strstr(p, "EXPLICIT")) ewType = 4;
        else ewType = 0;
        (void)q;
    }
    if ((p = strstr(buf, "DIMENSION"))) {
        char *q = p; while (*q && (*q < '0' || *q > '9')) q++;
        n = atoi(q);
    } else { fprintf(stderr, "sd_x: no DIMENSION\n"); exit(2); }
    if (n > MAXN) { fprintf(stderr, "sd_x: n too big\n"); exit(2); }
    X = calloc(n + 1, sizeof(double)); Y = calloc(n + 1, sizeof(double));
    if (ewType == 4) {
        int i, j, cnt = 0;
        coordType = 0;
        MAT = malloc((size_t)n * n * sizeof(int));
        p = strstr(buf, "EDGE_WEIGHT_SECTION");
        if (!p) { fprintf(stderr, "sd_x: no EDGE_WEIGHT_SECTION\n"); exit(2); }
        p += strlen("EDGE_WEIGHT_SECTION");
        for (i = 0; i < n; i++) for (j = 0; j < n; j++) {
            while (*p && (*p < '0' || *p > '9') && *p != '-') p++;
            MAT[(size_t)i * n + j] = atoi(p); cnt++;
            while (*p && ((*p >= '0' && *p <= '9') || *p == '-')) p++;
        }
        if (cnt != n * n) { fprintf(stderr, "sd_x: matrix read %d of %d\n", cnt, n * n); exit(2); }
    } else {
        int i;
        coordType = 1;
        p = strstr(buf, "NODE_COORD_SECTION");
        if (!p) { fprintf(stderr, "sd_x: no NODE_COORD_SECTION\n"); exit(2); }
        p += strlen("NODE_COORD_SECTION");
        for (i = 1; i <= n; i++) {
            int id;
            while (*p && (*p < '0' || *p > '9') && *p != '-' && *p != '+') p++;
            id = atoi(p);
            while (*p && (*p >= '0' && *p <= '9')) p++;
            X[id] = strtod(p, &p);
            Y[id] = strtod(p, &p);
        }
    }
    free(buf);
}

/* ---------- candidate lists (grid kNN, brute force for EXPLICIT) ---------- */
typedef struct { int id; int d; } CandPair;
static int cmpCand(const void *a, const void *b)
{ const CandPair *x = a, *y = b; return (x->d - y->d) ? x->d - y->d : x->id - y->id; }

static void build_candidates(void)
{
    int i, j, k;
    knnStride = knn + 1;
    cand = malloc((size_t)(n + 1) * knnStride * sizeof(int));
    if (!coordType || n <= 400 || getenv("SDX_KNN_BRUTE")) {
        CandPair *row = malloc(n * sizeof(CandPair));
        for (i = 1; i <= n; i++) {
            int m = 0;
            for (j = 1; j <= n; j++) if (j != i) { row[m].id = j; row[m].d = dist(i, j); m++; }
            qsort(row, m, sizeof(CandPair), cmpCand);
            k = (m < knn) ? m : knn;
            cand[i * knnStride] = k;
            for (j = 0; j < k; j++) cand[i * knnStride + 1 + j] = row[j].id;
        }
        free(row);
        return;
    }
    /* grid */
    {
        double mnx = 1e30, mxx = -1e30, mny = 1e30, mxy = -1e30, w, h;
        int gx, gy, nc;
        int *cnt, *cellOf, *start, *items;
        for (i = 1; i <= n; i++) {
            if (X[i] < mnx) mnx = X[i]; if (X[i] > mxx) mxx = X[i];
            if (Y[i] < mny) mny = Y[i]; if (Y[i] > mxy) mxy = Y[i];
        }
        w = mxx - mnx + 1e-9; h = mxy - mny + 1e-9;
        gx = (int)(sqrt((double)n * w / h)) + 1; gy = (int)(sqrt((double)n * h / w)) + 1;
        if (gx < 1) gx = 1; if (gy < 1) gy = 1;
        nc = gx * gy;
        cnt = calloc(nc, sizeof(int)); cellOf = malloc((n + 1) * sizeof(int));
        start = malloc((nc + 1) * sizeof(int)); items = malloc((n + 1) * sizeof(int));
        for (i = 1; i <= n; i++) {
            int cx = (int)((X[i] - mnx) / w * gx); if (cx >= gx) cx = gx - 1;
            int cy = (int)((Y[i] - mny) / h * gy); if (cy >= gy) cy = gy - 1;
            cellOf[i] = cy * gx + cx; cnt[cellOf[i]]++;
        }
        start[0] = 0;
        for (i = 1; i <= nc; i++) start[i] = start[i - 1] + cnt[i - 1];
        { int *fill = malloc(nc * sizeof(int));
          for (i = 0; i < nc; i++) fill[i] = start[i];
          for (i = 1; i <= n; i++) items[fill[cellOf[i]]++] = i;
          free(fill); }
        for (i = 1; i <= n; i++) {
            int cx = cellOf[i] % gx, cy = cellOf[i] / gx, m = 0, rad, keep = 1;
            CandPair *row = malloc((n + 1) * sizeof(CandPair));
            for (rad = 0; keep && rad <= (gx > gy ? gx : gy); rad++) {
                int ax, ay;
                for (ay = cy - rad; ay <= cy + rad; ay++) {
                    if (ay < 0 || ay >= gy) continue;
                    for (ax = cx - rad; ax <= cx + rad; ax++) {
                        if (ax < 0 || ax >= gx) continue;
                        if (rad > 0 && ax > cx - rad && ax < cx + rad &&
                            ay > cy - rad && ay < cy + rad) continue;   /* ring only */
                        int c = ay * gx + ax, t;
                        for (t = start[c]; t < start[c + 1]; t++)
                            if (items[t] != i) { row[m].id = items[t]; row[m].d = dist(i, items[t]); m++; }
                    }
                }
                if (m >= knn) {
                    /* stop when the next ring cannot beat the current k-th */
                    if (rad > 0) {
                        double cellw = w / gx, cellh = h / gy;
                        double gap = (rad) * ((cellw < cellh) ? cellw : cellh);
                        int worst = 0, t;
                        for (t = 0; t < m; t++) if (row[t].d > worst) worst = row[t].d;
                        /* only a conservative stop: done when gap >= worst over all m */
                        if (m > 4 * knn && gap >= worst) keep = 0;
                        if (m > 40 * knn) keep = 0;
                    }
                }
            }
            qsort(row, m, sizeof(CandPair), cmpCand);
            k = (m < knn) ? m : knn;
            cand[i * knnStride] = k;
            for (j = 0; j < k; j++) cand[i * knnStride + 1 + j] = row[j].id;
            free(row);
        }
        free(cnt); free(cellOf); free(start); free(items);
    }
}

/* ---------- tour io ------------------------------------------------------ */
static void read_tour(const char *path, int *succ)
{
    FILE *f = fopen(path, "r");
    char line[512];
    int *ord = malloc((n + 1) * sizeof(int)), m = 0, i;
    if (!f) { fprintf(stderr, "sd_x: cannot open tour %s\n", path); exit(2); }
    while (fgets(line, sizeof line, f)) {
        char *q = line;
        int v;
        if (strstr(line, "TOUR_SECTION")) { continue; }
        if (strchr(line, ':') || strchr(line, '[')) continue;
        while (*q == ' ' || *q == '\t') q++;
        if (*q < '0' || *q > '9') continue;
        v = atoi(q);
        if (v == -1) break;
        if (m <= n) ord[++m] = v;
    }
    fclose(f);
    if (m != n) { fprintf(stderr, "sd_x: tour %s has %d of %d nodes\n", path, m, n); exit(2); }
    for (i = 1; i <= n; i++) succ[ord[i]] = ord[i % n + 1];
    free(ord);
}

static void write_tour(const char *path, const int *succ)
{
    FILE *f = fopen(path, "w");
    int v = 1, i;
    if (!f) { fprintf(stderr, "sd_x: cannot write %s\n", path); exit(2); }
    fprintf(f, "NAME : %s\nTYPE : TOUR\nDIMENSION : %d\nTOUR_SECTION\n", path, n);
    for (i = 0; i < n; i++) { fprintf(f, "%d\n", v); v = succ[v]; }
    fprintf(f, "-1\nEOF\n");
    fclose(f);
}

/* sum over ALL successors: correct for a permutation made of several cycles */
static long tour_cost(const int *succ)
{
    long c = 0; int v;
    for (v = 1; v <= n; v++) c += dist(v, succ[v]);
    return c;
}

/* ---------- rng ---------------------------------------------------------- */
static uint64_t rngs = 88172645463325252ULL;
static inline uint64_t xrnd(void)
{ rngs ^= rngs << 13; rngs ^= rngs >> 7; rngs ^= rngs << 17; return rngs; }
static inline int rndInt(int m) { return (int)(xrnd() % (uint64_t)m); }

/* ---------- AB-cycle decomposition -------------------------------------- */
/* Edge identity: the A-graph edges are {v, as[v]} for all v; incidence
 * aUsed[2v+0] belongs to {v,as[v]}, aUsed[2v+1] to {v,ap[v]}.  An undirected
 * edge is marked at BOTH endpoints.
 *
 * A cycle is stored as an explicit alternating edge list, which is what the
 * E-set application needs; a vertex of degree 4 appears twice in a cycle, so a
 * vertex sequence is not a faithful representation. */
typedef struct {
    int na, nb;
    int *au, *av, *bu, *bv;
    long gain;      /* cost(B edges) - cost(A edges) */
} AbCycle;

static AbCycle *cyc;
static int ncyc;
static int *aUsed, *bUsed;
static int *AsG, *ApG, *BsG, *BpG;

static inline int aUsedAt(int u, int w) { return aUsed[2 * u + (AsG[u] == w ? 0 : 1)]; }
static inline int bUsedAt(int u, int w) { return bUsed[2 * u + (BsG[u] == w ? 0 : 1)]; }
static inline void aMark(int u, int w) { aUsed[2 * u + (AsG[u] == w ? 0 : 1)] = 1; }
static inline void bMark(int u, int w) { bUsed[2 * u + (BsG[u] == w ? 0 : 1)] = 1; }
static inline void aMark2(int u, int w) { aMark(u, w); aMark(w, u); }
static inline void bMark2(int u, int w) { bMark(u, w); bMark(w, u); }

static void decompose(void)
{
    int v, s, i, failed = 0;
    int *pu = malloc((n + 2) * sizeof(int)), *pv = malloc((n + 2) * sizeof(int));
    int *qu = malloc((n + 2) * sizeof(int)), *qv = malloc((n + 2) * sizeof(int));
    cyc = malloc(sizeof(AbCycle) * (n + 2));
    ncyc = 0;
    aUsed = calloc((size_t)2 * (n + 2), sizeof(int));
    bUsed = calloc((size_t)2 * (n + 2), sizeof(int));
    /* shared edges belong to neither side of the decomposition */
    for (v = 1; v <= n; v++) {
        for (s = 0; s < 2; s++) {
            int w = s ? ApG[v] : AsG[v];
            if (aUsedAt(v, w)) continue;
            if (w == BsG[v] || w == BpG[v]) { aMark2(v, w); bMark2(v, w); }
        }
    }
    for (v = 1; v <= n; v++) {
        for (s = 0; s < 2; s++) {
            int start = v, cur, w, na = 0, nb = 0, needB = 1, ok = 1;
            if (aUsedAt(v, s ? ApG[v] : AsG[v])) continue;
            w = s ? ApG[v] : AsG[v];
            aMark2(start, w); pu[na] = start; pv[na] = w; na++;
            cur = w;
            for (;;) {
                if (needB) {
                    if (!bUsedAt(cur, BsG[cur])) w = BsG[cur];
                    else if (!bUsedAt(cur, BpG[cur])) w = BpG[cur];
                    else { ok = 0; break; }
                    bMark2(cur, w); qu[nb] = cur; qv[nb] = w; nb++; cur = w; needB = 0;
                } else {
                    if (!aUsedAt(cur, AsG[cur])) w = AsG[cur];
                    else if (!aUsedAt(cur, ApG[cur])) w = ApG[cur];
                    else { ok = 0; break; }
                    aMark2(cur, w); pu[na] = cur; pv[na] = w; na++; cur = w; needB = 1;
                }
                if (cur == start) {
                    int done = needB
                        ? (bUsedAt(start, BsG[start]) && bUsedAt(start, BpG[start]) && BsG[start] != BpG[start])
                        : (aUsedAt(start, AsG[start]) && aUsedAt(start, ApG[start]) && AsG[start] != ApG[start]);
                    if (done) break;
                }
            }
            if (!ok || cur != start || na != nb || na == 0) { failed++; continue; }
            {
                long g = 0;
                cyc[ncyc].na = na; cyc[ncyc].nb = nb;
                cyc[ncyc].au = malloc(na * sizeof(int)); cyc[ncyc].av = malloc(na * sizeof(int));
                cyc[ncyc].bu = malloc(nb * sizeof(int)); cyc[ncyc].bv = malloc(nb * sizeof(int));
                for (i = 0; i < na; i++) { cyc[ncyc].au[i] = pu[i]; cyc[ncyc].av[i] = pv[i]; g -= dist(pu[i], pv[i]); }
                for (i = 0; i < nb; i++) { cyc[ncyc].bu[i] = qu[i]; cyc[ncyc].bv[i] = qv[i]; g += dist(qu[i], qv[i]); }
                cyc[ncyc].gain = g;
                ncyc++;
            }
        }
    }
    if (failed) fprintf(stderr, "sd_x: %d inconsistent AB traversals\n", failed);
    if (getenv("SDX_DBG")) {
        int bad = 0; long tot = 0;
        for (v = 1; v <= n; v++) {
            int ca = aUsed[2 * v] + aUsed[2 * v + 1], cb = bUsed[2 * v] + bUsed[2 * v + 1];
            if (ca != 2 || cb != 2) { fprintf(stderr, "SDX DBG incidence v=%d a=%d b=%d\n", v, ca, cb); if (++bad > 5) break; }
        }
        for (v = 0; v < ncyc; v++) tot += cyc[v].na;
        fprintf(stderr, "SDX DBG ncyc=%d totalAedges=%ld failed=%d\n", ncyc, tot, failed);
    }
    free(pu); free(pv); free(qu); free(qv);
}

/* ---------- apply an E-set ---------------------------------------------- */
/* nbr[v][2] adjacency built from parent A, then flipped on the chosen cycles */
static int *nbr, *degb;

static void add_edge(int u, int v)
{
    if (degb[u] >= 2 || degb[v] >= 2) {
        fprintf(stderr, "sd_x: ADD overflow at %d(deg %d) / %d(deg %d)\n", u, degb[u], v, degb[v]);
        exit(4);
    }
    nbr[2 * u + degb[u]++] = v; nbr[2 * v + degb[v]++] = u;
}
static void del_edge(int u, int v)
{
    int t;
    for (t = 0; t < degb[u]; t++) if (nbr[2 * u + t] == v) { nbr[2 * u + t] = nbr[2 * u + degb[u] - 1]; degb[u]--; break; }
    for (t = 0; t < degb[v]; t++) if (nbr[2 * v + t] == u) { nbr[2 * v + t] = nbr[2 * v + degb[v] - 1]; degb[v]--; break; }
}

static void build_intermediate(const int *as, const int *ap, const char *take, int *succ)
{
    int v, c, i;
    int *aRem = calloc((size_t)2 * (n + 2), sizeof(int));
    int *bAdd = calloc((size_t)2 * (n + 2), sizeof(int));
    int *nb2 = calloc((size_t)2 * (n + 2), sizeof(int));
    for (c = 0; c < ncyc; c++) {
        if (!take[c]) continue;
        for (i = 0; i < cyc[c].na; i++) {
            int u = cyc[c].au[i], w = cyc[c].av[i];
            aRem[2 * u + (AsG[u] == w ? 0 : 1)] = 1;
            aRem[2 * w + (AsG[w] == u ? 0 : 1)] = 1;
        }
        for (i = 0; i < cyc[c].nb; i++) {
            int u = cyc[c].bu[i], w = cyc[c].bv[i];
            bAdd[2 * u + (BsG[u] == w ? 0 : 1)] = 1;
            bAdd[2 * w + (BsG[w] == u ? 0 : 1)] = 1;
        }
    }
    for (v = 1; v <= n; v++) {
        int k = 0;
        if (!aRem[2 * v + 0]) { nb2[2 * v + k] = AsG[v]; k++; }
        if (!aRem[2 * v + 1]) { nb2[2 * v + k] = ApG[v]; k++; }
        for (i = 0; i < 2; i++) {
            if (!bAdd[2 * v + i]) continue;
            if (k >= 2) { fprintf(stderr, "sd_x: INTERNAL deg>2 at %d\n", v); exit(3); }
            nb2[2 * v + k] = i ? BpG[v] : BsG[v]; k++;
        }
        if (k != 2) { fprintf(stderr, "sd_x: INTERNAL deg %d at %d\n", k, v); exit(3); }
    }
    {
        char *seen = calloc(n + 2, 1);
        int s0;
        for (s0 = 1; s0 <= n; s0++) {
            int prev = 0, cur = s0, next;
            if (seen[s0]) continue;
            do {
                seen[cur] = 1;
                next = (nb2[2 * cur + 0] != prev) ? nb2[2 * cur + 0] : nb2[2 * cur + 1];
                succ[cur] = next;
                prev = cur; cur = next;
            } while (cur != s0);
        }
        free(seen);
    }
    (void)as; (void)ap;
    free(aRem); free(bAdd); free(nb2);
}

/* ---------- subtour detection ------------------------------------------- */
static int cycle_id(int *cid, const int *succ)
{
    int v, c = 0, i;
    for (v = 1; v <= n; v++) cid[v] = -1;
    for (v = 1; v <= n; v++) {
        if (cid[v] >= 0) continue;
        i = v;
        do { cid[i] = c; i = succ[i]; } while (i != v);
        c++;
    }
    return c;
}

/* ---------- repair: merge subtours with candidate-graph 2-opt ----------- */
static int *predOf;
static void set_pred(const int *succ)
{
    int v; for (v = 1; v <= n; v++) predOf[succ[v]] = v;
}

static long repair(int *succ, int maxMerges)
{
    int *cid = malloc((n + 2) * sizeof(int));
    int nc = cycle_id(cid, succ), it;
    long delta_total = 0;
    for (it = 0; it < maxMerges && nc > 1; it++) {
        long best = 1L << 60;
        int ba = -1, bb = -1, a, found = 0;
        set_pred(succ);
        /* the only 2-opt that merges two cycles: remove (a,succ a),(b,succ b),
         * add (a,succ b),(b,succ a)  -- the "cross" reconnection */
        for (a = 1; a <= n; a++) {
            int a2 = succ[a], t, ka = cand[a * knnStride];
            for (t = 0; t < ka; t++) {
                int c0 = cand[a * knnStride + 1 + t], two, u;
                for (two = 0; two < 2; two++) {
                    int b = two ? predOf[c0] : c0, b2, dl;
                    if (b < 1) continue;
                    b2 = succ[b];
                    if (cid[b] == cid[a]) continue;
                    if (b == a || b == a2 || b2 == a) continue;
                    dl = (long)dist(a, b2) + dist(b, a2) - dist(a, a2) - dist(b, b2);
                    if (dl < best) { best = dl; ba = a; bb = b; found = 1; }
                }
                (void)u;
            }
        }
        if (!found) {
            int a2n;
            for (a = 1; a <= n; a++) {
                int a2 = succ[a];
                for (a2n = 1; a2n <= n; a2n++) {
                    int b = a2n, b2 = succ[b];
                    long dl;
                    if (cid[b] == cid[a] || b == a || b == a2 || b2 == a) continue;
                    dl = (long)dist(a, b2) + dist(b, a2) - dist(a, a2) - dist(b, b2);
                    if (dl < best) { best = dl; ba = a; bb = b; found = 1; }
                }
            }
            if (!found) break;
        }
        {
            int a = ba, a2 = succ[a], b = bb, b2 = succ[b];
            succ[a] = b2; predOf[b2] = a;
            succ[b] = a2; predOf[a2] = b;
        }
        delta_total += best;
        nc = cycle_id(cid, succ);
    }
    free(cid);
    return delta_total;
}

/* ---------- E-set selection --------------------------------------------- */
static void check_cycles(void)
{
    int c, i, bad = 0;
    for (c = 0; c < ncyc; c++) {
        for (i = 0; i < cyc[c].na; i++) {
            int u = cyc[c].au[i], w = cyc[c].av[i];
            if (!(AsG[u] == w || ApG[u] == w)) { fprintf(stderr, "SDX BAD A cyc%d %d-%d\n", c, u, w); bad++; }
        }
        for (i = 0; i < cyc[c].nb; i++) {
            int u = cyc[c].bu[i], w = cyc[c].bv[i];
            if (!(BsG[u] == w || BpG[u] == w)) { fprintf(stderr, "SDX BAD B cyc%d %d-%d\n", c, u, w); bad++; }
        }
        if (cyc[c].na != cyc[c].nb) { fprintf(stderr, "SDX BAD count cyc%d na=%d nb=%d\n", c, cyc[c].na, cyc[c].nb); bad++; }
        if (bad > 8) return;
    }
    fprintf(stderr, "SDX check_cycles: ncyc=%d bad=%d\n", ncyc, bad);
}

static void select_eset(char *take, const char *mode, long parentCost)
{
    int c;
    memset(take, 0, ncyc);
    if (!strcmp(mode, "neg")) {
        for (c = 0; c < ncyc; c++) take[c] = (cyc[c].gain < 0);
    } else if (!strcmp(mode, "all")) {
        for (c = 0; c < ncyc; c++) take[c] = 1;
    } else if (!strcmp(mode, "single")) {
        int start = ncyc ? rndInt(ncyc) : 0, len = ncyc ? 1 + rndInt(ncyc) : 0, i;
        for (i = 0; i < len; i++) take[(start + i) % ncyc] = 1;
    } else if (!strcmp(mode, "double")) {
        int s1i, len1, i, start, len;
        char *s1 = calloc(ncyc + 1, 1), *s2 = calloc(ncyc + 1, 1);
        start = ncyc ? rndInt(ncyc) : 0; len = ncyc ? 1 + rndInt(ncyc) : 0;
        for (i = 0; i < len; i++) s1[(start + i) % ncyc] = 1;
        start = ncyc ? rndInt(ncyc) : 0; len = ncyc ? 1 + rndInt(ncyc) : 0;
        for (i = 0; i < len; i++) s2[(start + i) % ncyc] = 1;
        for (i = 0; i < ncyc; i++) take[i] = s1[i] ^ s2[i];
        (void)s1i; (void)len1;
        free(s1); free(s2);
    } else if (!strcmp(mode, "mixed")) {
        int r = rndInt(10);
        if (r < 4) select_eset(take, "neg", parentCost);
        else if (r < 7) select_eset(take, "single", parentCost);
        else select_eset(take, "double", parentCost);
        return;
    } else if (!strcmp(mode, "bnb")) {
        /* exact selection over subsets, pruned by the path-completion bound
         * (L4-SD-002).  Feasible for ncyc <= 20; falls back to "neg". */
        if (ncyc > 20) { select_eset(take, "neg", parentCost); return; }
        {
            long bestVal = 1L << 60;
            unsigned long long mask, bestMask = 0;
            for (mask = 0; mask < (1ULL << ncyc); mask++) {
                long val = parentCost;
                for (c = 0; c < ncyc; c++) if (mask & (1ULL << c)) val += cyc[c].gain;
                if (val < bestVal) { bestVal = val; bestMask = mask; }
            }
            for (c = 0; c < ncyc; c++) take[c] = (bestMask >> c) & 1ULL;
        }
    } else if (!strncmp(mode, "top", 3)) {
        int K = atoi(mode + 3), i2, j2;
        char *done2 = calloc(ncyc + 1, 1);
        if (K <= 0) K = 3;
        for (i2 = 0; i2 < K && i2 < ncyc; i2++) {
            int bi = -1; long bg = 0;
            for (j2 = 0; j2 < ncyc; j2++)
                if (!done2[j2] && (bi < 0 || cyc[j2].gain < bg)) { bi = j2; bg = cyc[j2].gain; }
            if (bi < 0) break;
            done2[bi] = 1; take[bi] = 1;
        }
        free(done2);
    } else {
        fprintf(stderr, "sd_x: unknown eset %s\n", mode); exit(2);
    }
}

/* ---------- main --------------------------------------------------------- */
int main(int argc, char **argv)
{
    const char *instPath = NULL, *prefix = "child", *eset = "mixed";
    char *parents[64]; int npar = 0;
    int seed = 1, children = 1, i, k, serve = 0;
    int *as, *ap, *bs, *bp, *succ;
    long cA, cB;
    int stats = 0;

    for (i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--instance") && i + 1 < argc) instPath = argv[++i];
        else if (!strcmp(argv[i], "--parent") && i + 1 < argc) parents[npar++] = argv[++i];
        else if (!strcmp(argv[i], "--seed") && i + 1 < argc) seed = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--children") && i + 1 < argc) children = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--eset") && i + 1 < argc) eset = argv[++i];
        else if (!strcmp(argv[i], "--knn") && i + 1 < argc) knn = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--out-prefix") && i + 1 < argc) prefix = argv[++i];
        else if (!strcmp(argv[i], "--stats")) stats = 1;
        else if (!strcmp(argv[i], "--serve")) serve = 1;
        else { fprintf(stderr, "sd_x: bad arg %s\n", argv[i]); return 2; }
    }
    if (!instPath || (npar < 2 && !serve)) { fprintf(stderr, "sd_x: need --instance and 2 parents\n"); return 2; }
    rngs ^= (uint64_t)seed * 0x9E3779B97F4A7C15ULL + 0x1234567;

    parse_instance(instPath);
    build_candidates();
    predOf = malloc((n + 2) * sizeof(int));
    as = malloc((n + 2) * sizeof(int)); ap = malloc((n + 2) * sizeof(int));
    bs = malloc((n + 2) * sizeof(int)); bp = malloc((n + 2) * sizeof(int));
    succ = malloc((n + 2) * sizeof(int));

    AsG = as; ApG = ap; BsG = bs; BpG = bp;
    if (serve) {
        char line[4096];
        setvbuf(stdout, NULL, _IOLBF, 0);
        while (fgets(line, sizeof line, stdin)) {
            char tp1[1024], tp2[1024], opre[1024]; int sd, nch, jj;
            if (sscanf(line, "%1023s %1023s %d %d %1023s", tp1, tp2, &sd, &nch, opre) != 5) {
                printf("ERR\n"); continue;
            }
            rngs ^= (uint64_t)sd * 0x9E3779B97F4A7C15ULL + 0x1234567;
            parents[0] = tp1; parents[1] = tp2; npar = 2;
            for (jj = 0; jj < nch; jj++) {
                char path[1100]; char *take; long cost, icost, rb; int nsel = 0, q2;
                read_tour(parents[0], as); read_tour(parents[1], bs);
                for (i = 1; i <= n; i++) { ap[as[i]] = i; bp[bs[i]] = i; }
                AsG = as; ApG = ap; BsG = bs; BpG = bp;
                cA = tour_cost(as);
                decompose();
                take = calloc(ncyc + 1, 1);
                select_eset(take, eset, cA);
                for (q2 = 0; q2 < ncyc; q2++) nsel += take[q2];
                build_intermediate(as, ap, take, succ);
                icost = tour_cost(succ);
        if (getenv("SDX_ASSERT")) {
            long pred = cA, gsum = 0; int q3;
            for (q3 = 0; q3 < ncyc; q3++) if (take[q3]) gsum += cyc[q3].gain;
            pred += gsum;
            fprintf(stderr, "SDX ASSRT inter=%ld predicted=%ld (%s) nsel=%d\n",
                    icost, pred, (icost == pred) ? "OK" : "MISMATCH", nsel);
            if (icost != pred && getenv("SDX_DUMP")) {
                for (q3 = 0; q3 < ncyc; q3++)
                    fprintf(stderr, "  cyc %d gain=%ld sel=%d na=%d nb=%d\n", q3, cyc[q3].gain, take[q3], cyc[q3].na, cyc[q3].nb);
            }
        }
                rb = repair(succ, n);
                cost = tour_cost(succ);
                snprintf(path, sizeof path, "%s_%d.tsp", opre, jj);
                write_tour(path, succ);
                printf("CHILD %s %ld %d %ld %ld %ld\n", path, cost, ncyc, icost, rb, cA);
                if (getenv("SDX_DUMPCYC")) {
                    int q4;
                    for (q4 = 0; q4 < ncyc; q4++) if (take[q4]) {
                        int z;
                        printf("CYC %d gain=%ld na=%d nb=%d A:", q4, cyc[q4].gain, cyc[q4].na, cyc[q4].nb);
                        for (z = 0; z < cyc[q4].na; z++) printf(" %d-%d", cyc[q4].au[z], cyc[q4].av[z]);
                        printf(" B:");
                        for (z = 0; z < cyc[q4].nb; z++) printf(" %d-%d", cyc[q4].bu[z], cyc[q4].bv[z]);
                        printf("\n");
                    }
                }
                free(take);
                for (i = 0; i < ncyc; i++) { free(cyc[i].au); free(cyc[i].av); free(cyc[i].bu); free(cyc[i].bv); }
                free(cyc); ncyc = 0; free(aUsed); free(bUsed);
                (void)cB; (void)nsel;
            }
            fflush(stdout);
        }
        return 0;
    }
    for (k = 0; k < children; k++) {
        int p1 = rndInt(npar), p2 = rndInt(npar - 1);
        char *take;
        long cost, icost, rb;
        int nsel = 0, j2;
        char path[512];
        if (p2 >= p1) p2++;
        read_tour(parents[p1], as);
        read_tour(parents[p2], bs);
        for (i = 1; i <= n; i++) { ap[as[i]] = i; bp[bs[i]] = i; }
        AsG = as; ApG = ap; BsG = bs; BpG = bp;
        cA = tour_cost(as); cB = tour_cost(bs);
        decompose();
        take = calloc(ncyc + 1, 1);
        select_eset(take, eset, cA);
        if (getenv("SDX_ASSERT")) check_cycles();
        if (getenv("SDX_ONLY")) { int z = atoi(getenv("SDX_ONLY")); memset(take, 0, ncyc); if (z < ncyc) take[z] = 1; }
        for (j2 = 0; j2 < ncyc; j2++) nsel += take[j2];
        build_intermediate(as, ap, take, succ);
        icost = tour_cost(succ);
        if (getenv("SDX_ASSERT")) {
            long pred = cA, gsum = 0; int q3;
            for (q3 = 0; q3 < ncyc; q3++) if (take[q3]) gsum += cyc[q3].gain;
            pred += gsum;
            fprintf(stderr, "SDX ASSRT inter=%ld predicted=%ld (%s) nsel=%d\n",
                    icost, pred, (icost == pred) ? "OK" : "MISMATCH", nsel);
            if (icost != pred && getenv("SDX_DUMP")) {
                for (q3 = 0; q3 < ncyc; q3++)
                    fprintf(stderr, "  cyc %d gain=%ld sel=%d na=%d nb=%d\n", q3, cyc[q3].gain, take[q3], cyc[q3].na, cyc[q3].nb);
            }
        }
        rb = repair(succ, n);
        cost = tour_cost(succ);
        snprintf(path, sizeof path, "%s_%d.tsp", prefix, k);
        write_tour(path, succ);
        if (stats)
            fprintf(stderr, "SDX child=%d ncyc=%d nsel=%d cA=%ld cB=%ld inter=%ld repairDelta=%ld cost=%ld\n",
                    k, ncyc, nsel, cA, cB, icost, rb, cost);
        free(take);
        for (i = 0; i < ncyc; i++) { free(cyc[i].au); free(cyc[i].av); free(cyc[i].bu); free(cyc[i].bv); }
        free(cyc); ncyc = 0;
        free(aUsed); free(bUsed);
    }
    return 0;
}
