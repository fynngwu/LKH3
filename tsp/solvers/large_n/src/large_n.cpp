// large_n.cpp -- R4: large-n hierarchical-decomposition TSP solver.
//
// Contract (harness "ours"):
//   large_n --instance I.tsp --budget B --seed S --tour-out O.tour [--stats-out J]
//           [--variant kd|hilbert|nn] [--k K] [--cell C] [--no-ls] [--no-ils] [--debug]
// Prints anytime lines:  T <elapsed_s> <cost>
//
// Pipeline:  k-NN candidate lists (kd-tree)  ->  geometric construction
//   (a) variant kd     : recursive kd-bisection, small cells solved by
//                        NN+2-opt, cells merged bottom-up by best cross-cell
//                        2-opt reconnection found via a kd-tree nearest query;
//   (b) variant hilbert: Hilbert space-filling-curve order;
//   (c) variant nn     : greedy nearest neighbour (exact, grid search);
// then 2-opt + Or-opt local search with don't-look bits, then double-bridge
// iterated local search for the remaining budget.
//
// Single-threaded, EUC_2D/CEIL_2D/ATT (integer TSPLIB costs).

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <numeric>
#include <string>
#include <vector>

using namespace std;
using i64 = long long;

// ---------------------------------------------------------------- timing --
static std::chrono::steady_clock::time_point T_START;
static inline double now_s() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now() - T_START).count();
}

// ---------------------------------------------------------------- instance --
struct Instance {
    int n = 0;
    string name, edge_type = "EUC_2D";
    vector<double> X, Y;  // 0-based coordinates
    bool is_att = false, is_ceil = false;

    inline i64 D(int i, int j) const {
        const double dx = X[i] - X[j], dy = Y[i] - Y[j];
        if (is_att) {
            double r = sqrt((dx * dx + dy * dy) / 10.0);
            i64 t = (i64)(r + 0.5);
            return (t < r) ? t + 1 : t;
        }
        double d = sqrt(dx * dx + dy * dy);
        if (is_ceil) return (i64)ceil(d);
        return (i64)(d + 0.5);  // EUC_2D: nint
    }
};

static inline string trim(const string& s) {
    size_t a = s.find_first_not_of(" \t\r\n");
    if (a == string::npos) return "";
    size_t b = s.find_last_not_of(" \t\r\n");
    return s.substr(a, b - a + 1);
}

static bool parse_instance(const string& path, Instance& I) {
    FILE* f = fopen(path.c_str(), "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", path.c_str()); return false; }
    char buf[4096];
    bool in_coords = false;
    int dim = -1;
    vector<double> xs, ys;
    while (fgets(buf, sizeof(buf), f)) {
        string line = trim(buf);
        if (line.empty()) continue;
        if (!in_coords) {
            if (line == "EOF") break;
            if (line == "NODE_COORD_SECTION" || line == "DISPLAY_DATA_SECTION") { in_coords = true; continue; }
            size_t c = line.find(':');
            if (c != string::npos) {
                string k = trim(line.substr(0, c)), v = trim(line.substr(c + 1));
                string ku = k;
                for (auto& ch : ku) ch = (char)toupper(ch);
                if (ku == "DIMENSION") dim = atoi(v.c_str());
                else if (ku == "NAME") I.name = v;
                else if (ku == "EDGE_WEIGHT_TYPE") I.edge_type = v;
            }
        } else {
            if (line == "EOF") break;
            double x, y;
            int id;
            if (sscanf(line.c_str(), "%d %lf %lf", &id, &x, &y) == 3) { xs.push_back(x); ys.push_back(y); }
        }
    }
    fclose(f);
    I.n = (int)xs.size();
    if (dim > 0 && dim != I.n) { fprintf(stderr, "dim mismatch %d vs %d\n", dim, I.n); return false; }
    I.X = std::move(xs); I.Y = std::move(ys);
    string et = I.edge_type;
    for (auto& ch : et) ch = (char)toupper(ch);
    I.is_att = (et == "ATT");
    I.is_ceil = (et == "CEIL_2D");
    return I.n > 0;
}

static i64 tour_cost(const Instance& I, const vector<int>& t) {
    i64 c = 0;
    int n = (int)t.size();
    for (int i = 0; i < n; i++) c += I.D(t[i], t[(i + 1) % n]);
    return c;
}

// --------------------------------------------------------------------- rng --
struct Rng {
    uint64_t s;
    explicit Rng(uint64_t seed) {
        s = seed * 0x9E3779B97F4A7C15ULL + 0xD1B54A32D192ED03ULL;
        s ^= s >> 33; s *= 0xFF51AFD7ED558CCDULL; s ^= s >> 33;
        if (!s) s = 88172645463325252ULL;
    }
    inline uint64_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
    inline uint32_t u32() { return (uint32_t)(next() >> 32); }
    inline int below(int m) { return (int)(((uint64_t)u32() * (uint64_t)m) >> 32); }
    inline double unit() { return (double)(next() >> 11) * (1.0 / 9007199254740992.0); }
};

// ----------------------------------------------------------------- kd-tree --
// One point per node, balanced by nth_element; bbox per node for pruning.
struct KDTree {
    const vector<double>* X = nullptr;
    const vector<double>* Y = nullptr;
    struct Node { int pt = -1, l = -1, r = -1; double minx = 0, maxx = 0, miny = 0, maxy = 0; };
    vector<int> perm;
    vector<Node> nd;
    int root = -1;

    void build(const vector<double>& x, const vector<double>& y, const vector<int>* subset = nullptr) {
        X = &x; Y = &y;
        if (subset) perm = *subset;
        else { perm.resize(x.size()); std::iota(perm.begin(), perm.end(), 0); }
        nd.clear();
        if (perm.empty()) { root = -1; return; }
        nd.reserve(perm.size());
        root = buildrec(0, (int)perm.size());
    }

    int buildrec(int lo, int hi) {
        int id = (int)nd.size();
        nd.push_back(Node{});
        const vector<double>& xx = *X; const vector<double>& yy = *Y;
        double mnx = 1e300, mxx = -1e300, mny = 1e300, mxy = -1e300;
        for (int i = lo; i < hi; i++) {
            int p = perm[i];
            mnx = min(mnx, xx[p]); mxx = max(mxx, xx[p]);
            mny = min(mny, yy[p]); mxy = max(mxy, yy[p]);
        }
        nd[id].minx = mnx; nd[id].maxx = mxx; nd[id].miny = mny; nd[id].maxy = mxy;
        if (hi - lo == 1) { nd[id].pt = perm[lo]; return id; }
        int axis = (mxx - mnx >= mxy - mny) ? 0 : 1;
        int mid = (lo + hi) >> 1;
        if (axis == 0)
            std::nth_element(perm.begin() + lo, perm.begin() + mid, perm.begin() + hi,
                             [&](int a, int b) { return xx[a] < xx[b]; });
        else
            std::nth_element(perm.begin() + lo, perm.begin() + mid, perm.begin() + hi,
                             [&](int a, int b) { return yy[a] < yy[b]; });
        nd[id].pt = perm[mid];
        nd[id].l = buildrec(lo, mid);
        nd[id].r = (mid + 1 < hi) ? buildrec(mid + 1, hi) : -1;
        return id;
    }

    // k nearest to (qx,qy) by squared Euclidean distance (self skipped).
    void knn(double qx, double qy, int k, vector<pair<double, int>>& out) const {
        out.clear();
        if (root >= 0) knnrec(root, qx, qy, k, -1, out);
    }
    void knn(double qx, double qy, int k, int skip, vector<pair<double, int>>& out) const {
        out.clear();
        if (root >= 0) knnrec(root, qx, qy, k, skip, out);
    }
    void knnrec(int id, double qx, double qy, int k, int skip,
                vector<pair<double, int>>& out) const {
        const Node& n = nd[id];
        double dx = 0, dy = 0;
        if (qx < n.minx) dx = n.minx - qx; else if (qx > n.maxx) dx = qx - n.maxx;
        if (qy < n.miny) dy = n.miny - qy; else if (qy > n.maxy) dy = qy - n.maxy;
        double bbd = dx * dx + dy * dy;
        if ((int)out.size() >= k && bbd >= out.back().first) return;
        if (n.pt >= 0 && n.pt != skip) {
            double ddx = qx - (*X)[n.pt], ddy = qy - (*Y)[n.pt];
            double d2 = ddx * ddx + ddy * ddy;
            if ((int)out.size() < k || d2 < out.back().first) {
                auto it = std::lower_bound(out.begin(), out.end(), make_pair(d2, n.pt),
                                           [](const pair<double, int>& a, const pair<double, int>& b) {
                                               return a.first < b.first;
                                           });
                out.insert(it, make_pair(d2, n.pt));
                if ((int)out.size() > k) out.pop_back();
            }
        }
        // visit nearer child first
        const Node& L = n.l >= 0 ? nd[n.l] : n;
        const Node& R = n.r >= 0 ? nd[n.r] : n;
        auto dbox = [](const Node& c, double qx, double qy) {
            double dx = 0, dy = 0;
            if (qx < c.minx) dx = c.minx - qx; else if (qx > c.maxx) dx = qx - c.maxx;
            if (qy < c.miny) dy = c.miny - qy; else if (qy > c.maxy) dy = qy - c.maxy;
            return dx * dx + dy * dy;
        };
        double dl = dbox(L, qx, qy), dr = dbox(R, qx, qy);
        if (dl <= dr) {
            if (n.l >= 0) knnrec(n.l, qx, qy, k, skip, out);
            if (n.r >= 0) knnrec(n.r, qx, qy, k, skip, out);
        } else {
            if (n.r >= 0) knnrec(n.r, qx, qy, k, skip, out);
            if (n.l >= 0) knnrec(n.l, qx, qy, k, skip, out);
        }
    }
};

// ------------------------------------------------------------ Hilbert order --
static inline uint64_t hilbert_d2xy_index(uint32_t x, uint32_t y, uint32_t side) {
    uint64_t d = 0;
    for (uint32_t s = side / 2; s > 0; s /= 2) {
        uint32_t rx = (x & s) > 0;
        uint32_t ry = (y & s) > 0;
        d += (uint64_t)s * (uint64_t)s * (uint64_t)((3 * rx) ^ ry);
        if (ry == 0) {
            if (rx == 1) { x = s - 1 - x; y = s - 1 - y; }
            std::swap(x, y);
        }
    }
    return d;
}

static vector<int> hilbert_tour(const Instance& I) {
    int n = I.n;
    double mnx = 1e300, mxx = -1e300, mny = 1e300, mxy = -1e300;
    for (int i = 0; i < n; i++) {
        mnx = min(mnx, I.X[i]); mxx = max(mxx, I.X[i]);
        mny = min(mny, I.Y[i]); mxy = max(mxy, I.Y[i]);
    }
    const uint32_t SIDE = 1u << 17;
    double sx = (mxx - mnx) > 1e-12 ? (SIDE - 1) / (mxx - mnx) : 0.0;
    double sy = (mxy - mny) > 1e-12 ? (SIDE - 1) / (mxy - mny) : 0.0;
    vector<pair<uint64_t, int>> key(n);
    for (int i = 0; i < n; i++) {
        uint32_t gx = (uint32_t)((I.X[i] - mnx) * sx);
        uint32_t gy = (uint32_t)((I.Y[i] - mny) * sy);
        if (gx >= SIDE) gx = SIDE - 1;
        if (gy >= SIDE) gy = SIDE - 1;
        key[i] = {hilbert_d2xy_index(gx, gy, SIDE), i};
    }
    std::sort(key.begin(), key.end());
    vector<int> t(n);
    for (int i = 0; i < n; i++) t[i] = key[i].second;
    return t;
}

// ----------------------------------------------- greedy nearest neighbour --
// Exact greedy NN with a uniform grid (expanding-ring exact search).
struct GridNN {
    const Instance& I;
    int n, M;
    double minx, miny, cw, ch, cs;
    vector<int> gx, gy, cnt, start, items;
    explicit GridNN(const Instance& inst) : I(inst), n(inst.n) {}

    void build() {
        minx = 1e300; miny = 1e300; double maxx = -1e300, maxy = -1e300;
        for (int i = 0; i < n; i++) {
            minx = min(minx, I.X[i]); maxx = max(maxx, I.X[i]);
            miny = min(miny, I.Y[i]); maxy = max(maxy, I.Y[i]);
        }
        M = (int)ceil(sqrt((double)max(1, n)));
        if (M < 1) M = 1;
        double sxx = maxx - minx, syy = maxy - miny;
        cw = sxx > 1e-9 ? sxx / M : 1.0;
        ch = syy > 1e-9 ? syy / M : 1.0;
        cs = min(cw, ch);
        if (cs <= 1e-12) cs = 1.0;
        gx.resize(n); gy.resize(n); cnt.assign((size_t)M * M + 1, 0);
        for (int i = 0; i < n; i++) {
            int cx = (int)((I.X[i] - minx) / cw), cy = (int)((I.Y[i] - miny) / ch);
            cx = min(max(cx, 0), M - 1); cy = min(max(cy, 0), M - 1);
            gx[i] = cx; gy[i] = cy;
            cnt[(size_t)cy * M + cx]++;
        }
        start.assign((size_t)M * M + 1, 0);
        for (int c = 0; c < M * M; c++) start[c + 1] = start[c] + cnt[c];
        items.resize(n);
        vector<int> cur = start;
        for (int i = 0; i < n; i++) items[cur[(size_t)gy[i] * M + gx[i]]++] = i;
    }

    vector<int> construct() {
        vector<int> t; t.reserve(n);
        vector<char> used(n, 0);
        int first = 0;
        used[first] = 1; t.push_back(first);
        int scanCellCalls = 0;
        for (int step = 1; step < n; step++) {
            int curn = t.back();
            double cx = I.X[curn], cy = I.Y[curn];
            int ix = gx[curn], iy = gy[curn];
            int best = -1;
            double bd = 1e300;
            auto scan = [&](int ax, int ay) {
                if (ax < 0 || ax >= M || ay < 0 || ay >= M) return;
                int c = ay * M + ax;
                scanCellCalls++;
                for (int k = start[c]; k < start[c + 1]; k++) {
                    int j = items[k];
                    if (used[j]) continue;
                    double dx = I.X[j] - cx, dy = I.Y[j] - cy;
                    double d2 = dx * dx + dy * dy;
                    if (d2 < bd) { bd = d2; best = j; }
                }
            };
            for (int r = 0;; r++) {
                if (r == 0) scan(ix, iy);
                else {
                    for (int dx = -r; dx <= r; dx++) { scan(ix + dx, iy - r); scan(ix + dx, iy + r); }
                    for (int dy = -r + 1; dy <= r - 1; dy++) { scan(ix - r, iy + dy); scan(ix + r, iy + dy); }
                }
                if (best >= 0 && (double)r * cs > sqrt(bd)) break;
                if (r > M + 1) break;
            }
            if (best < 0) {  // safety fallback
                for (int j = 0; j < n; j++) if (!used[j]) {
                    double dx = I.X[j] - cx, dy = I.Y[j] - cy;
                    double d2 = dx * dx + dy * dy;
                    if (d2 < bd) { bd = d2; best = j; }
                }
            }
            used[best] = 1;
            t.push_back(best);
        }
        (void)scanCellCalls;
        return t;
    }
};

// ------------------------------------- recursive kd-bisection construction --
struct KDBuilder {
    const Instance& I;
    int cell;
    vector<int> pts;
    KDTree tw;                 // scratch tree for merge nearest queries
    vector<pair<double, int>> qbuf;
    vector<int> posB;
    vector<int> cellOf;        // leaf cell id per point (stats)
    int ncells = 0;
    long long leaf2opt = 0;

    KDBuilder(const Instance& inst, int cellSize) : I(inst), cell(cellSize) {
        cellOf.assign(I.n, 0);
        posB.assign(I.n, 0);
        qbuf.reserve(8);
    }

    vector<int> run() {
        pts.resize(I.n);
        std::iota(pts.begin(), pts.end(), 0);
        return solve(0, I.n);
    }

    vector<int> leaf_tour(int lo, int hi) {
        int m = hi - lo;
        const vector<double>& X = I.X; const vector<double>& Y = I.Y;
        vector<int> t; t.reserve(m);
        vector<char> used(m, 0);
        int cur = 0; used[0] = 1; t.push_back(0);
        for (int s = 1; s < m; s++) {
            int p = pts[lo + cur];
            double px = X[p], py = Y[p];
            double bd = 1e300; int bi = -1;
            for (int j = 0; j < m; j++) {
                if (used[j]) continue;
                double dx = X[pts[lo + j]] - px, dy = Y[pts[lo + j]] - py;
                double d2 = dx * dx + dy * dy;
                if (d2 < bd) { bd = d2; bi = j; }
            }
            cur = bi; used[cur] = 1; t.push_back(cur);
        }
        // unrestricted 2-opt on this small tour (local indices)
        vector<int> pos(m);
        for (int i = 0; i < m; i++) pos[t[i]] = i;
        auto Dloc = [&](int a, int b) { return I.D(pts[lo + a], pts[lo + b]); };
        bool improved = true;
        int guard = 0;
        while (improved && guard++ < 30) {
            improved = false;
            for (int i = 0; i < m; i++) {
                int a = t[i], b = t[(i + 1) % m];
                for (int j = i + 2; j < m; j++) {
                    if (i == 0 && j == m - 1) continue;
                    int c = t[j], d = t[(j + 1) % m];
                    i64 g = Dloc(a, b) + Dloc(c, d) - Dloc(a, c) - Dloc(b, d);
                    if (g > 0) {
                        for (int l = i + 1, r = j; l < r; l++, r--) {
                            std::swap(t[l], t[r]); pos[t[l]] = l; pos[t[r]] = r;
                        }
                        leaf2opt++;
                        improved = true;
                        a = t[i]; b = t[(i + 1) % m];
                    }
                }
            }
        }
        vector<int> out(m);
        for (int i = 0; i < m; i++) out[i] = pts[lo + t[i]];
        return out;
    }

    vector<int> solve(int lo, int hi) {
        int m = hi - lo;
        if (m <= cell) {
            for (int i = lo; i < hi; i++) cellOf[pts[i]] = ncells;
            ncells++;
            return leaf_tour(lo, hi);
        }
        const vector<double>& X = I.X; const vector<double>& Y = I.Y;
        double mnx = 1e300, mxx = -1e300, mny = 1e300, mxy = -1e300;
        for (int i = lo; i < hi; i++) {
            int p = pts[i];
            mnx = min(mnx, X[p]); mxx = max(mxx, X[p]);
            mny = min(mny, Y[p]); mxy = max(mxy, Y[p]);
        }
        int axis = (mxx - mnx >= mxy - mny) ? 0 : 1;
        int mid = (lo + hi) >> 1;
        if (axis == 0)
            std::nth_element(pts.begin() + lo, pts.begin() + mid, pts.begin() + hi,
                             [&](int a, int b) { return X[a] < X[b]; });
        else
            std::nth_element(pts.begin() + lo, pts.begin() + mid, pts.begin() + hi,
                             [&](int a, int b) { return Y[a] < Y[b]; });
        vector<int> A = solve(lo, mid);
        vector<int> B = solve(mid, hi);
        return merge(std::move(A), std::move(B));
    }

    // Merge two cycles into one by the best 2-opt reconnection, searching
    // cross-cell pairs via nearest-neighbour queries of A-nodes into B's kd-tree.
    vector<int> merge(vector<int> A, vector<int> B) {
        int ma = (int)A.size(), mb = (int)B.size();
        if (ma < 3 || mb < 3) {  // fallback for tiny cells
            A.insert(A.end(), B.begin(), B.end());
            return A;
        }
        tw.build(I.X, I.Y, &B);
        for (int j = 0; j < mb; j++) posB[B[j]] = j;
        i64 bestDelta = (i64)4e18;
        int bi = -1, bj = -1, bmode = 0;
        for (int i = 0; i < ma; i++) {
            int a1 = A[i], a2 = A[(i + 1) % ma];
            i64 dab = I.D(a1, a2);
            tw.knn(I.X[a1], I.Y[a1], 2, qbuf);
            for (auto& pr : qbuf) {
                int b = pr.second;
                int j = posB[b];
                int c = B[(j + 1) % mb];
                i64 dbc = I.D(b, c);
                i64 hab = I.D(a1, b), hac = I.D(a1, c), hbc = I.D(a2, c), hbd = I.D(a2, b);
                i64 d1 = hab + hbc - dab - dbc;  // {a1,b},{a2,c}
                if (d1 < bestDelta) { bestDelta = d1; bi = i; bj = j; bmode = 1; }
                i64 d2 = hac + hbd - dab - dbc;  // {a1,c},{a2,b}
                if (d2 < bestDelta) { bestDelta = d2; bi = i; bj = j; bmode = 2; }
            }
        }
        if (bi < 0) {  // cannot happen; safety
            A.insert(A.end(), B.begin(), B.end());
            return A;
        }
        vector<int> out;
        out.reserve(ma + mb);
        for (int t = 0; t < ma; t++) out.push_back(A[(bi + 1 + t) % ma]);
        if (bmode == 1) {
            for (int t = 0; t < mb; t++) out.push_back(B[(bj - t + 2 * mb) % mb]);
        } else {
            for (int t = 0; t < mb; t++) out.push_back(B[(bj + 1 + t) % mb]);
        }
        return out;
    }
};

// --------------------------------------------- statistics cell partition --
// Median-split leaves used only to measure how much tour cost crosses cells.
static void assign_cells(const Instance& I, int leafSize, vector<int>& cellOf) {
    int n = I.n;
    cellOf.assign(n, 0);
    vector<int> pts(n);
    std::iota(pts.begin(), pts.end(), 0);
    int ncells = 0;
    struct Rec {
        const Instance& I;
        vector<int>& pts;
        vector<int>& cellOf;
        int leaf;
        int& ncells;
        void go(int lo, int hi) {
            if (hi - lo <= leaf) {
                for (int i = lo; i < hi; i++) cellOf[pts[i]] = ncells;
                ncells++;
                return;
            }
            double mnx = 1e300, mxx = -1e300, mny = 1e300, mxy = -1e300;
            for (int i = lo; i < hi; i++) {
                int p = pts[i];
                mnx = min(mnx, I.X[p]); mxx = max(mxx, I.X[p]);
                mny = min(mny, I.Y[p]); mxy = max(mxy, I.Y[p]);
            }
            int axis = (mxx - mnx >= mxy - mny) ? 0 : 1;
            int mid = (lo + hi) >> 1;
            if (axis == 0)
                nth_element(pts.begin() + lo, pts.begin() + mid, pts.begin() + hi,
                            [&](int a, int b) { return I.X[a] < I.X[b]; });
            else
                nth_element(pts.begin() + lo, pts.begin() + mid, pts.begin() + hi,
                            [&](int a, int b) { return I.Y[a] < I.Y[b]; });
            go(lo, mid); go(mid, hi);
        }
    };
    Rec r{I, pts, cellOf, leafSize, ncells};
    r.go(0, n);
}

static double cross_share(const Instance& I, const vector<int>& t, const vector<int>& cellOf) {
    i64 total = 0, cross = 0;
    int n = (int)t.size();
    for (int i = 0; i < n; i++) {
        int a = t[i], b = t[(i + 1) % n];
        i64 d = I.D(a, b);
        total += d;
        if (cellOf[a] != cellOf[b]) cross += d;
    }
    return total > 0 ? (double)cross / (double)total : 0.0;
}

// ================================================================= solver ==
struct Solver {
    const Instance& I;
    int n, K;
    const vector<int>* cellOf = nullptr;
    vector<int> cand;      // n*K candidate neighbours
    Rng rng;

    vector<int> tour, pos;   // array representation
    i64 curCost = 0;

    vector<int> q;
    vector<char> inq;
    vector<int> dirty;
    vector<char> indirty;

    vector<int> nx, pv;      // linked-list representation for Or-opt
    vector<int> save, bestTour, tmp;
    i64 bestCost = 0;
    i64 costWorst = 0;

    double deadline = 1e18;
    bool timeup = false;

    // stats
    long long cnt2 = 0, cntOr = 0, ilsIters = 0, ilsAccept = 0;
    long long reportCount = 0;
    double lastReportT = -1e9;
    i64 lastReportCost = (i64)4e18;

    Solver(const Instance& inst, const vector<int>& candList, int k, uint64_t seed,
           const vector<int>* cells)
        : I(inst), n(inst.n), K(k), cellOf(cells), cand(candList), rng(seed) {
        pos.resize(n);
        q.reserve((size_t)n * 2);
        inq.assign(n, 0);
        indirty.assign(n, 0);
        dirty.reserve(n);
        nx.resize(n); pv.resize(n);
        save.resize(n); bestTour.resize(n); tmp.resize(n);
    }

    inline i64 D(int a, int b) const { return I.D(a, b); }
    inline int succ(int a) const { return tour[pos[a] + 1 == n ? 0 : pos[a] + 1]; }
    inline int pred(int a) const { return tour[pos[a] == 0 ? n - 1 : pos[a] - 1]; }

    void load(const vector<int>& t) {
        tour = t;
        rebuild_pos();
        curCost = tour_cost(I, tour);
    }
    void rebuild_pos() { for (int i = 0; i < n; i++) pos[tour[i]] = i; }

    inline void enqueue(int v) {
        if (!inq[v]) { inq[v] = 1; q.push_back(v); }
        if (!indirty[v]) { indirty[v] = 1; dirty.push_back(v); }
    }

    void report(bool force = false) {
        double t = now_s();
        if (!force) {
            double rel = (double)(lastReportCost - curCost) / (double)max<i64>(1, lastReportCost);
            if (rel < 1e-5 && t - lastReportT < 0.25) return;
        }
        printf("T %.3f %lld\n", t, (long long)curCost);
        fflush(stdout);
        reportCount++;
        lastReportT = t;
        lastReportCost = curCost;
    }

    void reverse_arc(int i, int j) {  // 0 <= i <= j < n
        while (i < j) {
            std::swap(tour[i], tour[j]);
            pos[tour[i]] = i;
            pos[tour[j]] = j;
            i++; j--;
        }
    }

    // remove edges {a,b},{c,d}, add {a,c},{b,d}; caller asserts gain g > 0.
    inline void apply2opt(int a, int b, int c, int d, i64 g) {
        curCost -= g;
        int pb = pos[b], pc = pos[c];
        if (pb < pc) reverse_arc(pb, pc);
        else reverse_arc(pos[d], pos[a]);
        cnt2++;
    }

    void activate4(int a, int b, int c, int d) {
        enqueue(a); enqueue(b); enqueue(c); enqueue(d);
        enqueue(succ(a)); enqueue(pred(a));
        enqueue(succ(c)); enqueue(pred(c));
    }

    int two_opt_pass() {
        int moves = 0;
        long long processed = 0;
        while (!q.empty()) {
            int a = q.back(); q.pop_back(); inq[a] = 0;
            if ((++processed & 63) == 0 && now_s() > deadline) { timeup = true; break; }
            int base = a * K;
            int b = succ(a);
            i64 dab = D(a, b);
            for (int ci = 0; ci < K; ci++) {
                int c = cand[base + ci];
                if (c == a || c == b) continue;
                int d = succ(c);
                if (d == a || d == b) continue;
                i64 g = dab + D(c, d) - D(a, c) - D(b, d);
                if (g > 0) {
                    apply2opt(a, b, c, d, g);
                    moves++;
                    activate4(a, b, c, d);
                    break;
                }
            }
        }
        return moves;
    }

    void build_linked() {
        for (int i = 0; i < n; i++) {
            int a = tour[i], b = tour[i + 1 == n ? 0 : i + 1];
            nx[a] = b; pv[b] = a;
        }
    }
    void sync_from_linked() {
        int cur = tour[0];
        for (int i = 0; i < n; i++) { tour[i] = cur; cur = nx[cur]; }
        rebuild_pos();
    }

    int or_opt_pass() {
        build_linked();
#ifdef R4_DEBUG_LINKED
        {
            static int once = 0;
            if (!once++) {
                int cur = 0; bool bad = false;
                vector<char> seen(n, 0);
                for (int t = 0; t < n; t++) {
                    if (cur < 0 || cur >= n || seen[cur]) { bad = true; break; }
                    seen[cur] = 1; cur = nx[cur];
                }
                fprintf(stderr, "LINKCHECK before pass: bad=%d endcur=%d\n", (int)bad, cur);
            }
        }
#endif
        int moves = 0;
        long long processed = 0;
        while (!q.empty()) {
            int a = q.back(); q.pop_back(); inq[a] = 0;
            if ((++processed & 63) == 0 && now_s() > deadline) { timeup = true; break; }
            bool did = false;
            for (int L = 1; L <= 3 && !did; L++) {
                int e = a;
                bool badseg = false;
                for (int k = 1; k < L; k++) {
                    e = nx[e];
                    if (e == a) { badseg = true; break; }
                }
                if (badseg) break;
                int p = pv[a], r = nx[e];
                if (p == e || r == a) continue;
                int seg[3]; seg[0] = a; if (L >= 2) seg[1] = nx[a]; if (L >= 3) seg[2] = nx[nx[a]];
                i64 rem = D(p, r) - D(p, a) - D(e, r);
                for (int which = 0; which < 2 && !did; which++) {
                    int baseNode = which == 0 ? a : e;
                    int base = baseNode * K;
                    for (int ci = 0; ci < K && !did; ci++) {
                        int c = cand[base + ci];
                        bool skskip = false;
                        for (int t = 0; t < L; t++) if (c == seg[t]) skskip = true;
                        if (skskip || c == p || c == r) continue;
                        int s = nx[c];
                        bool sskip = false;
                        for (int t = 0; t < L; t++) if (s == seg[t]) sskip = true;
                        if (sskip || s == p || s == r) continue;
                        // forward insertion only: relinking a reversed segment
                        // of length >= 2 needs its internal links reversed too.
                        i64 dd = rem + D(c, a) + D(e, s) - D(c, s);
                        if (dd < 0) {
                            nx[p] = r; pv[r] = p;          // detach segment a..e
                            nx[c] = a; pv[a] = c;          // insert between c and s
                            nx[e] = s; pv[s] = e;
                            curCost += dd;
                            cntOr++;
                            moves++;
#ifdef R4_DEBUG_LINKED
                            {
                                static int dbg = 0;
                                if (++dbg <= 30) {
                                    int cur = 0; bool bad = false;
                                    for (int t = 0; t < n; t++) {
                                        cur = nx[cur];
                                        if (cur < 0 || cur >= n) { bad = true; break; }
                                    }
                                    if (bad || cur != 0) {
                                        fprintf(stderr,
                                                "BADLINK move=%d a=%d L=%d which=%d c=%d s=%d p=%d r=%d e=%d dd=%lld bad=%d endcur=%d | nxc=%d nxcp=%d nxa=%d nxe=%d\n",
                                                dbg, a, L, which, c, s, p, r, e, (long long)dd, (int)bad, cur,
                                                nx[c], pv[c], nx[a], nx[e]);
                                        int cc = 0, steps = 0;
                                        vector<char> seen(n, 0);
                                        while (steps < n && !seen[cc]) { seen[cc] = 1; cc = nx[cc]; steps++; }
                                        fprintf(stderr, "  from 0 reached %d nodes, end=%d\n", steps, cc);
                                    }
                                }
                            }
#endif
                            enqueue(p); enqueue(r); enqueue(c); enqueue(s);
                            enqueue(a); enqueue(e);
                            did = true;
                        }
                    }
                }
            }
        }
        if (moves > 0) sync_from_linked();
        return moves;
    }

    // Local search from a set of seed nodes; alternates 2-opt and Or-opt until
    // no phase improves.  If seeds empty, optimize everything.
    void local_search(const vector<int>& seeds, double dl) {
        deadline = dl;
        timeup = false;
        vector<int> cur = seeds;
        if (cur.empty()) { cur.resize(n); std::iota(cur.begin(), cur.end(), 0); }
        for (int round = 0; round < 32; round++) {
            // 2-opt pass from the current active set
            q.clear();
            std::fill(inq.begin(), inq.end(), 0);
            std::fill(indirty.begin(), indirty.end(), 0);
            for (int v : cur) enqueue(v);
            two_opt_pass();
            if (timeup) break;
            // Or-opt pass seeded by everything touched by 2-opt
            vector<int> seed2;
            seed2.swap(dirty);
            q.clear();
            std::fill(inq.begin(), inq.end(), 0);
            std::fill(indirty.begin(), indirty.end(), 0);
            for (int v : seed2) enqueue(v);
            int m = or_opt_pass();
            if (timeup) { if (m > 0) sync_from_linked(); break; }
            if (m == 0) break;
            // next round: re-run 2-opt from nodes touched by Or-opt
            cur.clear();
            cur.swap(dirty);
            if (cur.empty()) break;
        }
    }

    // double bridge: A + C + B + D  (cycle cut at 4 places)
    vector<int> kickSeeds;
    void double_bridge() {
        int i1, i2, i3;
        // pick three cut positions 0<=i1<i2<i3<=n-2
        i1 = rng.below(n - 3);
        i2 = i1 + 1 + rng.below(n - 3 - i1);
        i3 = i2 + 1 + rng.below(n - 2 - i2);
        // new order: [0..i1] [i2+1..i3] [i1+1..i2] [i3+1..n-1]
        int cnt = 0;
        for (int i = 0; i <= i1; i++) tmp[cnt++] = tour[i];
        for (int i = i2 + 1; i <= i3; i++) tmp[cnt++] = tour[i];
        for (int i = i1 + 1; i <= i2; i++) tmp[cnt++] = tour[i];
        for (int i = i3 + 1; i < n; i++) tmp[cnt++] = tour[i];
        // delta: old edges (i1,i1+1),(i2,i2+1),(i3,i3+1),(n-1,0)
        int Aend = tour[i1], Bstart = tour[i1 + 1];
        int Bend = tour[i2], Cstart = tour[i2 + 1];
        int Cend = tour[i3], Dstart = tour[i3 + 1];
        int Dend = tour[n - 1], Astart = tour[0];
        i64 delta = D(Aend, Cstart) + D(Cend, Bstart) + D(Bend, Dstart) + D(Dend, Astart)
                  - D(Aend, Bstart) - D(Bend, Cstart) - D(Cend, Dstart) - D(Dend, Astart);
        std::swap(tour, tmp);
        curCost += delta;
        rebuild_pos();
        kickSeeds.clear();
        int touched[8] = {Aend, Bstart, Bend, Cstart, Cend, Dstart, Dend, Astart};
        for (int t = 0; t < 8; t++) {
            int v = touched[t];
            kickSeeds.push_back(v);
            kickSeeds.push_back(succ(v));
            kickSeeds.push_back(pred(v));
        }
        std::sort(kickSeeds.begin(), kickSeeds.end());
        kickSeeds.erase(std::unique(kickSeeds.begin(), kickSeeds.end()), kickSeeds.end());
    }

    void ils_loop(double dl) {
        deadline = dl;
        timeup = false;
        bestTour = tour;
        bestCost = curCost;
        save = tour;
        i64 saveCost = curCost;
        while (true) {
            if (now_s() >= deadline) break;
            save = tour;
            saveCost = curCost;
            double_bridge();
            vector<int> seeds = kickSeeds;
            local_search(seeds, deadline);
            ilsIters++;
            if (timeup) break;
            if (curCost < saveCost) {
                ilsAccept++;
                if (curCost < bestCost) {
                    bestCost = curCost;
                    bestTour = tour;
                    report();
                }
            } else {
                tour = save;
                rebuild_pos();
                curCost = saveCost;
            }
        }
        if (bestCost < curCost) {
            tour = bestTour;
            rebuild_pos();
            curCost = bestCost;
        }
    }

    // full sanity check: tracked cost vs recomputed, permutation validity
    bool check(const char* where) {
        vector<char> seen(n, 0);
        for (int i = 0; i < n; i++) {
            int v = tour[i];
            if (v < 0 || v >= n || seen[v]) { fprintf(stderr, "BAD tour at %s\n", where); return false; }
            seen[v] = 1;
            if (pos[v] != i) { fprintf(stderr, "BAD pos at %s\n", where); return false; }
        }
        i64 c = tour_cost(I, tour);
        if (c != curCost) {
            fprintf(stderr, "BAD cost at %s: tracked %lld recomputed %lld\n", where,
                    (long long)curCost, (long long)c);
            return false;
        }
        return true;
    }
};

// ------------------------------------------------------------------- misc --
static bool write_tour(const string& path, const Instance& I, const vector<int>& t) {
    FILE* f = fopen(path.c_str(), "w");
    if (!f) { fprintf(stderr, "cannot write %s\n", path.c_str()); return false; }
    fprintf(f, "NAME : %s.tour\nCOMMENT : R4 large_n\nTYPE : TOUR\nDIMENSION : %d\nTOUR_SECTION\n",
            I.name.c_str(), I.n);
    for (int i = 0; i < I.n; i++) {
        fprintf(f, "%d", t[i] + 1);
        if (i + 1 == I.n) fprintf(f, "\n");
        else if ((i + 1) % 25 == 0) fprintf(f, "\n");
        else fprintf(f, " ");
    }
    fprintf(f, "-1\nEOF\n");
    fclose(f);
    return true;
}

static void build_candidates(const Instance& I, int K, vector<int>& cand) {
    int n = I.n;
    cand.assign((size_t)n * K, 0);
    KDTree kd;
    kd.build(I.X, I.Y);
    vector<pair<double, int>> out;
    out.reserve(K);
    for (int i = 0; i < n; i++) {
        kd.knn(I.X[i], I.Y[i], K, i, out);
        int got = (int)out.size();
        for (int j = 0; j < K; j++) cand[(size_t)i * K + j] = j < got ? out[j].second : i;
    }
}

int main(int argc, char** argv) {
    T_START = std::chrono::steady_clock::now();
    string instPath, tourOut, statsOut, variant = "kd";
    double budget = 60.0;
    int seed = 1, K = 10, cellSize = 32;
    bool noLs = false, noIls = false, debug = false;
    for (int i = 1; i < argc; i++) {
        string a = argv[i];
        auto need = [&](const char* name) -> string {
            if (i + 1 >= argc) { fprintf(stderr, "missing value for %s\n", name); exit(2); }
            return string(argv[++i]);
        };
        if (a == "--instance") instPath = need("--instance");
        else if (a == "--budget") budget = atof(need("--budget").c_str());
        else if (a == "--seed") seed = atoi(need("--seed").c_str());
        else if (a == "--tour-out") tourOut = need("--tour-out");
        else if (a == "--stats-out") statsOut = need("--stats-out");
        else if (a == "--variant") variant = need("--variant");
        else if (a == "--k") K = atoi(need("--k").c_str());
        else if (a == "--cell") cellSize = atoi(need("--cell").c_str());
        else if (a == "--no-ls") noLs = true;
        else if (a == "--no-ils") noIls = true;
        else if (a == "--debug") debug = true;
        else { fprintf(stderr, "unknown arg %s\n", a.c_str()); return 2; }
    }
    if (instPath.empty() || tourOut.empty()) {
        fprintf(stderr, "usage: large_n --instance I --budget B --seed S --tour-out O [--stats-out J]\n");
        return 2;
    }
    if (K < 4) K = 4;
    if (K > 32) K = 32;
    if (cellSize < 8) cellSize = 8;

    Instance I;
    if (!parse_instance(instPath, I)) return 1;
    int n = I.n;
    if (n <= 4) {  // trivial: any order is optimal for n <= 3 (triangle inequality)
        vector<int> t(n);
        std::iota(t.begin(), t.end(), 0);
        write_tour(tourOut, I, t);
        printf("T %.3f %lld\n", now_s(), (long long)tour_cost(I, t));
        if (!statsOut.empty()) { FILE* f = fopen(statsOut.c_str(), "w"); if (f) { fprintf(f, "{\"n\": %d, \"variant\": \"trivial\"}\n", n); fclose(f); } }
        return 0;
    }
    double t_parse = now_s();
    double reserve = 0.35 + 0.005 * budget;
    double hardDeadline = budget - reserve;
    if (hardDeadline < t_parse) hardDeadline = t_parse + 0.05;

    // candidates
    double t0 = now_s();
    vector<int> cand;
    build_candidates(I, K, cand);
    double t_knn = now_s() - t0;

    // statistics cell partition (fixed granularity so variants are comparable)
    vector<int> cellOf;
    assign_cells(I, max(8, cellSize), cellOf);
    double t_cells = now_s() - t0 - t_knn;

    // construction
    t0 = now_s();
    vector<int> tour;
    long long leaf2opt = 0, ncells = 0;
    double t_cross_construct = 0.0;
    if (variant == "hilbert") {
        tour = hilbert_tour(I);
    } else if (variant == "nn") {
        GridNN g(I); g.build();
        tour = g.construct();
    } else {
        KDBuilder kb(I, cellSize);
        tour = kb.run();
        leaf2opt = kb.leaf2opt;
        ncells = kb.ncells;
    }
    double t_construct = now_s() - t0;
    i64 ccost = tour_cost(I, tour);
    t_cross_construct = cross_share(I, tour, cellOf);
    fprintf(stderr, "I parse=%.3f knn=%.3f cells=%.3f construct=%.3f cost=%lld cross=%.4f\n",
            t_parse, t_knn, t_cells, t_construct, (long long)ccost, t_cross_construct);

    Solver S(I, cand, K, (uint64_t)seed * 1000003ULL + 7, &cellOf);
    S.load(tour);
    {
        double t = now_s();
        printf("T %.3f %lld\n", t, (long long)ccost);
        fflush(stdout);
        S.lastReportT = t;
        S.lastReportCost = ccost;
    }
    double t_ls = 0, t_ils = 0;
    i64 lsCost = ccost;
    if (!noLs && now_s() < hardDeadline) {
        t0 = now_s();
        S.local_search({}, hardDeadline);
        t_ls = now_s() - t0;
        lsCost = S.curCost;
        S.report(true);
        if (debug) S.check("after-ls");
        fprintf(stderr, "I ls=%.3f cost=%lld twoopt=%lld oropt=%lld\n", t_ls,
                (long long)S.curCost, S.cnt2, S.cntOr);
    }
    if (!noIls && now_s() < hardDeadline) {
        t0 = now_s();
        S.ils_loop(hardDeadline);
        t_ils = now_s() - t0;
        if (debug) S.check("after-ils");
        fprintf(stderr, "I ils=%.3f iters=%lld accept=%lld cost=%lld\n", t_ils,
                S.ilsIters, S.ilsAccept, (long long)S.curCost);
    }
    if (!debug) {
        // cheap structural check only
    } else {
        S.check("final");
    }
    // final best
    vector<int> finalTour = S.tour;
    i64 finalCost = S.curCost;
    if (S.bestCost > 0 && S.bestCost < finalCost) { finalTour = S.bestTour; finalCost = S.bestCost; }
    if (!write_tour(tourOut, I, finalTour)) return 1;
    double t_end = now_s();
    printf("T %.3f %lld\n", t_end, (long long)finalCost);
    fflush(stdout);
    fprintf(stderr, "I final cost=%lld wall=%.3f cross=%.4f\n", (long long)finalCost, t_end,
            cross_share(I, finalTour, cellOf));

    if (!statsOut.empty()) {
        FILE* f = fopen(statsOut.c_str(), "w");
        if (f) {
            double crossFinal = cross_share(I, finalTour, cellOf);
            fprintf(f,
                    "{\"n\": %d, \"variant\": \"%s\", \"k\": %d, \"cell\": %d, \"seed\": %d, "
                    "\"budget\": %.3f, \"parse_s\": %.4f, \"knn_s\": %.4f, \"cells_s\": %.4f, "
                    "\"construct_s\": %.4f, \"construct_cost\": %lld, "
                    "\"cell_cross_share_construct\": %.5f, \"leaf_2opt\": %lld, \"ncells\": %lld, "
                    "\"ls_s\": %.4f, \"ls_cost\": %lld, \"ils_s\": %.4f, \"ils_iters\": %lld, "
                    "\"ils_accept\": %lld, \"twoopt_moves\": %lld, \"oropt_moves\": %lld, "
                    "\"final_cost\": %lld, \"cell_cross_share_final\": %.5f, "
                    "\"wall_s\": %.4f, \"reports\": %lld}\n",
                    n, variant.c_str(), K, cellSize, seed, budget, t_parse, t_knn, t_cells,
                    t_construct, (long long)ccost, t_cross_construct, leaf2opt, ncells,
                    t_ls, (long long)lsCost, t_ils, S.ilsIters, S.ilsAccept, S.cnt2, S.cntOr,
                    (long long)finalCost, crossFinal, t_end, S.reportCount);
            fclose(f);
        }
    }
    return 0;
}
