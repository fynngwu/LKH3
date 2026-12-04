/* B12 probe (Round 6): tour/node data-layout micro-benchmark.
 *
 * Question (B12 brief Q5): does the *layout* of the records a k-opt local search
 * touches change the per-node-test cost enough to multiply the trial budget?
 * This is NOT LKH. It replays LKH's access pattern over a tour stored implicitly
 * by Pred/Suc (as LKH: SRC/INCLUDE/LKH.h Node does -- LKH has no position array)
 * and measures the *same arithmetic* in three layouts:
 *
 *   AOS    struct Node { pred, suc, cnt, cand[] } array  (LKH's own layout)
 *   SOA    separate int32 arrays for pred / suc / cand
 *   PERM   SOA after renumbering node ids by *tour position* (maximal locality)
 *   SPACE  SOA after renumbering by a Morton-order cell sort (spatial locality)
 *
 * Work: the 2-opt gain test on every candidate pair of every node, REPS times,
 * over one random start order shared by all four variants.
 *
 * Build: gcc -O2 -march=native probe_layout.c -o probe_layout
 * Run:   ./probe_layout <n> <deg> <reps> <seed>   -> one CSV row on stdout
 * Memory: O(n*deg) int32; n=5000, deg=10 => 0.2 MB plus coordinates.
 *
 * Authors: b12-hpc, 2026-12-04. Programme code; no third-party code.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static double now(void){
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}
static uint64_t rs;
static inline uint64_t nextr(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static void shuffle(int32_t *a, int n){
    for (int i=n-1;i>0;i--){ int j = (int)(nextr()%(uint64_t)(i+1)); int32_t t=a[i]; a[i]=a[j]; a[j]=t; }
}

/* The measurement kernel: one body, four layouts. Args: PRED, SUC, CAND, ORD. */
#define RUN(P_, S_, C_, O_)                                                       \
  do {                                                                            \
    for (int r=0;r<reps;r++) for (int oi=0;oi<n;oi++){                            \
        int32_t t1 = (O_)[oi];                                                    \
        int32_t p1 = (P_)[t1], p2 = (S_)[t1];                                     \
        const int32_t *ck = (C_) + (int64_t)t1*deg;                               \
        for (int k=0;k<deg;k++){                                                  \
            int32_t t2 = ck[k];                                                   \
            if (t2 == p1 || t2 == p2) continue;                                   \
            double a1=x[p1],b1=y[p1],g1=x[p2],h1=y[p2],a2=x[t2],b2=y[t2];         \
            int32_t q2 = (S_)[t2];                                                \
            double g2=x[q2],h2=y[q2];                                             \
            double dold=(a1-a2)*(a1-a2)+(b1-b2)*(b1-b2)+(g1-g2)*(g1-g2)+(h1-h2)*(h1-h2); \
            double dnew=(a1-g1)*(a1-g1)+(b1-h1)*(b1-h1)+(a2-g2)*(a2-g2)+(b2-h2)*(b2-h2); \
            acc += (dold > dnew);                                                 \
        }                                                                         \
    }                                                                             \
  } while (0)

typedef struct { int32_t pred, suc, cnt, *cand; } Node;

int main(int argc, char **argv){
    if (argc < 5){ fprintf(stderr, "usage: %s n deg reps seed\n", argv[0]); return 2; }
    int n = atoi(argv[1]), deg = atoi(argv[2]), reps = atoi(argv[3]);
    rs = strtoull(argv[4], 0, 10) | 1;
    double *x = malloc(sizeof(double)*n), *y = malloc(sizeof(double)*n);
    for (int i=0;i<n;i++){ x[i] = (double)(nextr()%1000000)/1000.0; y[i] = (double)(nextr()%1000000)/1000.0; }

    int32_t *tour = malloc(sizeof(int32_t)*n);
    for (int i=0;i<n;i++) tour[i]=i;
    shuffle(tour, n);
    int32_t *P = malloc(sizeof(int32_t)*n), *S = malloc(sizeof(int32_t)*n);
    for (int i=0;i<n;i++){ P[tour[i]] = tour[(i+n-1)%n]; S[tour[i]] = tour[(i+1)%n]; }
    int32_t *C = malloc(sizeof(int32_t)*(int64_t)n*deg);
    for (int i=0;i<n;i++) for (int k=0;k<deg;k++) C[(int64_t)i*deg+k] = (int32_t)(nextr()%(uint64_t)n);

    int32_t *ord = malloc(sizeof(int32_t)*n); for (int i=0;i<n;i++) ord[i]=i;
    shuffle(ord, n);

    /* renumbering maps: new[old] = new id */
    int32_t *newTour = malloc(sizeof(int32_t)*n);   /* new id = position in tour */
    for (int i=0;i<n;i++) newTour[tour[i]] = i;
    int32_t *newSpace = malloc(sizeof(int32_t)*n);  /* Morton cell order */
    {
        const int B = 4096;
        int32_t *cnt = calloc(B+1, sizeof(int32_t)), *out = malloc(sizeof(int32_t)*n);
        uint32_t *key = malloc(sizeof(uint32_t)*n);
        for (int i=0;i<n;i++){
            uint32_t cx=(uint32_t)x[i], cy=(uint32_t)y[i], m=0;
            for (int b=0;b<10;b++){ m |= ((cx>>b)&1u) << (2*b); m |= ((cy>>b)&1u) << (2*b+1); }
            key[i] = m;
        }
        for (int i=0;i<n;i++) cnt[(int)(key[i]>>8 & (B-1))+1]++;
        for (int b=0;b<B;b++) cnt[b+1]+=cnt[b];
        for (int i=0;i<n;i++) out[cnt[(int)(key[i]>>8 & (B-1))]++] = i;
        for (int i=0;i<n;i++) newSpace[out[i]] = i;   /* stable: ties by old id */
        free(key); free(cnt); free(out);
    }
    #define MAP(ARR, M) for (int i=0;i<n;i++) ARR[i] = (M)[ARR[i]];

    volatile long acc = 0;
    double t0,t1,t2,t3,t4,t5,t6,t7;

    /* ---- 1. AOS, original ids (LKH layout) ---- */
    Node *A = malloc(sizeof(Node)*n);
    for (int i=0;i<n;i++){ A[i].pred=P[i]; A[i].suc=S[i]; A[i].cnt=deg;
        A[i].cand = malloc(sizeof(int32_t)*deg); memcpy(A[i].cand, C+(int64_t)i*deg, sizeof(int32_t)*deg); }
    t0 = now();
    for (int r=0;r<reps;r++) for (int oi=0;oi<n;oi++){
        int32_t t1_ = ord[oi];
        const Node *N = &A[t1_];
        for (int k=0;k<N->cnt;k++){
            int32_t t2 = N->cand[k];
            if (t2 == N->pred || t2 == N->suc) continue;
            double a1=x[N->pred],b1=y[N->pred],g1=x[N->suc],h1=y[N->suc],a2=x[t2],b2=y[t2];
            int32_t q2 = A[t2].suc; double g2=x[q2],h2=y[q2];
            double dold=(a1-a2)*(a1-a2)+(b1-b2)*(b1-b2)+(g1-g2)*(g1-g2)+(h1-h2)*(h1-h2);
            double dnew=(a1-g1)*(a1-g1)+(b1-h1)*(b1-h1)+(a2-g2)*(a2-g2)+(b2-h2)*(b2-h2);
            acc += (dold > dnew);
        }
    }
    t1 = now();

    /* ---- build maps (not timed) ---- */
    int32_t *Pt = malloc(sizeof(int32_t)*n), *St = malloc(sizeof(int32_t)*n);
    int32_t *Ct = malloc(sizeof(int32_t)*(int64_t)n*deg);
    memcpy(Pt,P,sizeof(int32_t)*n); memcpy(St,S,sizeof(int32_t)*n);
    memcpy(Ct,C,sizeof(int32_t)*(int64_t)n*deg);
    MAP(Pt, newTour); MAP(St, newTour); MAP(Ct, newTour);
    int32_t *Ps = malloc(sizeof(int32_t)*n), *Ss = malloc(sizeof(int32_t)*n);
    int32_t *Cs = malloc(sizeof(int32_t)*(int64_t)n*deg);
    memcpy(Ps,P,sizeof(int32_t)*n); memcpy(Ss,S,sizeof(int32_t)*n);
    memcpy(Cs,C,sizeof(int32_t)*(int64_t)n*deg);
    MAP(Ps, newSpace); MAP(Ss, newSpace); MAP(Cs, newSpace);
    int32_t *ordt = malloc(sizeof(int32_t)*n), *ords = malloc(sizeof(int32_t)*n);
    memcpy(ordt,ord,sizeof(int32_t)*n); memcpy(ords,ord,sizeof(int32_t)*n);
    MAP(ordt, newTour); MAP(ords, newSpace);

    /* ---- 2. SOA, original ids ---- */
    t2 = now(); RUN(P, S, C, ord); t3 = now();
    /* ---- 3. SOA, tour-order ids ---- */
    t4 = now(); RUN(Pt, St, Ct, ordt); t5 = now();
    /* ---- 4. SOA, Morton cell ids ---- */
    t6 = now(); RUN(Ps, Ss, Cs, ords); t7 = now();

    double tests = (double)n*deg*reps;
    printf("n,deg,reps,tests,aos_ns,soa_ns,soa_tourorder_ns,soa_morton_ns,map_ms_morton,acc\n");
    printf("%d,%d,%d,%.0f,%.3f,%.3f,%.3f,%.3f,%.3f,%ld\n",
           n, deg, reps, tests,
           (t1-t0)*1e9/tests, (t3-t2)*1e9/tests, (t5-t4)*1e9/tests, (t7-t6)*1e9/tests,
           (t4-t3)*1e3, (long)acc);
    return 0;
}
