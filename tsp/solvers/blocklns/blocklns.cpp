// blocklns.cpp — exact block large-neighbourhood search for the TSP (route R2).
//
// Mechanism: take a TSP tour, cut it into contiguous segments of `m` nodes,
// and exactly re-optimise each segment with Held-Karp DP O(2^m m^2), keeping
// the two tour neighbours outside the segment fixed.  Accept improvements and
// iterate passes with different cuts until a pass finds nothing.
//
// Two segment semantics:
//   fixed_outside (default, stronger): window = m consecutive tour nodes
//     w_s..w_{s+m-1}; outside neighbours p = w_{s-1}, q = w_{s+m} are fixed
//     endpoints; DP finds the shortest Hamiltonian path p -> {window} -> q.
//     Both boundary edges may change.
//   fixed_inside: window = m consecutive tour nodes w_s..w_{s+m-1}; endpoints
//     w_s and w_{s+m-1} stay fixed, the m-2 interior nodes are re-ordered.
//
// Cut rules: uniform (regular blocks, random offset per pass), weak (blocks
// greedily chosen to cover the most expensive tour windows), random (control:
// random non-overlapping blocks).
//
// Deterministic for a given --seed.  Prints one JSON line of stats.
//
// Usage:
//   blocklns --instance I.tsp --tour T.tour --out O.tour --m 14 --passes 3
//            [--cut-rule uniform|weak|random] [--window-mode fixed_outside|fixed_inside]
//            [--seed 1] [--overlap 0] [--max-ms 0] [--accept-eq]
//            [--segments-out FILE] [--stats-out FILE] [--verify] [--selftest]
//
// Exit codes: 0 ok, 1 usage/IO error, 2 verification failure, 3 selftest failure.

#include <algorithm>
#include <chrono>
#include <climits>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <random>
#include <sstream>
#include <string>
#include <vector>

namespace {

using i32 = int32_t;
using i64 = int64_t;
using u64 = uint64_t;

constexpr i32 INF32 = 1000000000;
constexpr double PPM = 1e6;

// ---------------------------------------------------------------------------
// small helpers
// ---------------------------------------------------------------------------

std::string trim(const std::string& s) {
    size_t a = 0, b = s.size();
    while (a < b && (s[a] == ' ' || s[a] == '\t' || s[a] == '\r' || s[a] == '\n')) ++a;
    while (b > a && (s[b - 1] == ' ' || s[b - 1] == '\t' || s[b - 1] == '\r' || s[b - 1] == '\n')) --b;
    return s.substr(a, b - a);
}

std::string json_escape(const std::string& s) {
    std::string o;
    o.reserve(s.size() + 2);
    for (char c : s) {
        if (c == '"' || c == '\\') { o.push_back('\\'); o.push_back(c); }
        else if (c == '\n') o += "\\n";
        else if (c == '\t') o += "\\t";
        else if ((unsigned char)c < 0x20) o += '?';
        else o.push_back(c);
    }
    return o;
}

double now_ms() {
    using namespace std::chrono;
    return duration_cast<duration<double, std::milli>>(steady_clock::now().time_since_epoch()).count();
}

// ---------------------------------------------------------------------------
// instance
// ---------------------------------------------------------------------------

struct Instance {
    std::string name = "unnamed";
    int n = 0;
    std::string dist_type = "EUC_2D";
    std::vector<double> xs, ys;

    inline int dist(int a, int b) const {
        const double dx = xs[a] - xs[b];
        const double dy = ys[a] - ys[b];
        if (dist_type == "CEIL_2D") return (int)std::ceil(std::sqrt(dx * dx + dy * dy));
        if (dist_type == "ATT") {
            const double r = std::sqrt((dx * dx + dy * dy) / 10.0);
            const int t = (int)(r + 0.5);
            return t + (t < r ? 1 : 0);
        }
        return (int)(std::sqrt(dx * dx + dy * dy) + 0.5);  // EUC_2D nint
    }

    i64 tour_cost(const std::vector<int>& tour) const {
        i64 c = 0;
        const int n = (int)tour.size();
        for (int i = 0; i < n; ++i) c += dist(tour[i], tour[(i + 1) % n]);
        return c;
    }
};

bool read_instance(const std::string& path, Instance& inst, std::string& err) {
    std::ifstream f(path);
    if (!f) { err = "cannot open instance: " + path; return false; }
    std::string line;
    bool in_coords = false;
    long long declared = -1;
    std::vector<int> ids;
    std::vector<double> cx, cy;
    while (std::getline(f, line)) {
        const std::string t = trim(line);
        if (t.empty()) continue;
        if (!in_coords) {
            if (t == "EOF") break;
            if (t == "NODE_COORD_SECTION" || t == "DISPLAY_DATA_SECTION") { in_coords = true; continue; }
            const size_t pos = t.find(':');
            if (pos != std::string::npos) {
                const std::string k = trim(t.substr(0, pos));
                const std::string v = trim(t.substr(pos + 1));
                if (k == "NAME") inst.name = v;
                else if (k == "DIMENSION") declared = std::atoll(v.c_str());
                else if (k == "EDGE_WEIGHT_TYPE") inst.dist_type = v;
            }
        } else {
            if (t == "EOF") break;
            std::istringstream is(t);
            int id = 0; double x = 0, y = 0;
            if (is >> id >> x >> y) { ids.push_back(id); cx.push_back(x); cy.push_back(y); }
        }
    }
    if (cx.empty()) { err = "no NODE_COORD_SECTION coords in " + path; return false; }
    if (declared < 0) declared = (long long)cx.size();
    if ((size_t)declared != cx.size()) {
        std::ostringstream os;
        os << "DIMENSION " << declared << " != " << cx.size() << " coords";
        err = os.str();
        return false;
    }
    inst.n = (int)declared;
    inst.xs.assign(inst.n, 0.0);
    inst.ys.assign(inst.n, 0.0);
    std::vector<char> seen(inst.n, 0);
    for (size_t i = 0; i < ids.size(); ++i) {
        const int id = ids[i];
        if (id < 1 || id > inst.n) { err = "coord id out of range"; return false; }
        if (seen[id - 1]) { err = "duplicate coord id"; return false; }
        seen[id - 1] = 1;
        inst.xs[id - 1] = cx[i];
        inst.ys[id - 1] = cy[i];
    }
    return true;
}

bool read_tour_file(const std::string& path, std::vector<int>& tour, std::string& err) {
    std::ifstream f(path);
    if (!f) { err = "cannot open tour: " + path; return false; }
    std::string line;
    bool in_tour = false;
    tour.clear();
    while (std::getline(f, line)) {
        const std::string t = trim(line);
        if (t.empty()) continue;
        if (!in_tour) {
            if (t == "TOUR_SECTION") in_tour = true;
            continue;
        }
        if (t == "-1" || t == "EOF") break;
        std::istringstream is(t);
        long long v = 0;
        while (is >> v) {
            if (v == -1) return true;
            tour.push_back((int)v - 1);  // 1-based -> 0-based
        }
    }
    if (!in_tour) { err = "no TOUR_SECTION in " + path; return false; }
    return true;
}

bool is_permutation_0based(const std::vector<int>& tour, int n) {
    if ((int)tour.size() != n) return false;
    std::vector<char> seen(n, 0);
    for (int v : tour) {
        if (v < 0 || v >= n || seen[v]) return false;
        seen[v] = 1;
    }
    return true;
}

bool write_tour_file(const std::string& path, const Instance& inst, const std::vector<int>& tour,
                     i64 cost, std::string& err) {
    // rotate so the tour starts at node 1 (TSPLIB convention), like LKH output
    std::vector<int> out(tour);
    int start = 0;
    for (int i = 0; i < inst.n; ++i) if (out[i] == 0) { start = i; break; }
    std::rotate(out.begin(), out.begin() + start, out.end());
    std::ofstream f(path);
    if (!f) { err = "cannot write tour: " + path; return false; }
    f << "NAME : " << inst.name << "." << cost << ".tour\n";
    f << "COMMENT : Length = " << cost << "\n";
    f << "COMMENT : blocklns exact segment DP\n";
    f << "TYPE : TOUR\n";
    f << "DIMENSION : " << inst.n << "\n";
    f << "TOUR_SECTION\n";
    for (int i = 0; i < inst.n; ++i) {
        f << (out[i] + 1);
        if ((i + 1) % 25 == 0 || i + 1 == inst.n) f << "\n";
        else f << " ";
    }
    f << "-1\nEOF\n";
    return true;
}

// ---------------------------------------------------------------------------
// Held-Karp DP: shortest Hamiltonian path p -> nodes (all) -> q
// ---------------------------------------------------------------------------

struct BlockSolver {
    std::vector<i32> dp;
    std::vector<uint8_t> par;
    std::vector<i32> dloc;
    std::vector<int> nodes_buf;

    void ensure(int m) {
        const size_t need = ((size_t)1 << m) * (size_t)m;
        if (dp.size() < need) {
            dp.assign(need, INF32);
            par.assign(need, 255);
        }
        dloc.resize((size_t)m * (size_t)m);
    }

    // Returns the optimal path cost; fills `order` with node ids in path order.
    i32 solve(const Instance& inst, int p, const std::vector<int>& nodes, int q,
              std::vector<int>& order) {
        const int m = (int)nodes.size();
        order.clear();
        if (m == 0) { order.clear(); return (i32)inst.dist(p, q); }
        if (m == 1) { order.push_back(nodes[0]); return (i32)(inst.dist(p, nodes[0]) + inst.dist(nodes[0], q)); }
        ensure(m);
        const int full = (1 << m) - 1;
        const size_t total = ((size_t)1 << m) * (size_t)m;
        std::fill(dp.begin(), dp.begin() + total, INF32);

        for (int j = 0; j < m; ++j) {
            for (int k = 0; k < m; ++k) dloc[(size_t)j * m + k] = (i32)inst.dist(nodes[j], nodes[k]);
            dp[((size_t)1 << j) * (size_t)m + j] = (i32)inst.dist(p, nodes[j]);
        }

        for (int mask = 1; mask <= full; ++mask) {
            i32* dpm = dp.data() + (size_t)mask * (size_t)m;
            const int rem_all = full ^ mask;
            int mm = mask;
            while (mm) {
                const int j = __builtin_ctz((unsigned)mm);
                mm &= mm - 1;
                const i32 base = dpm[j];
                const i32* dl = dloc.data() + (size_t)j * (size_t)m;
                int rem = rem_all;
                while (rem) {
                    const int k = __builtin_ctz((unsigned)rem);
                    rem &= rem - 1;
                    const i32 v = base + dl[k];
                    const size_t idx = (size_t)(mask | (1 << k)) * (size_t)m + (size_t)k;
                    if (v < dp[idx]) { dp[idx] = v; par[idx] = (uint8_t)j; }
                }
            }
        }

        const i32* dfull = dp.data() + (size_t)full * (size_t)m;
        i32 best = INF32;
        int bj = 0;
        for (int j = 0; j < m; ++j) {
            const i32 v = dfull[j] + (i32)inst.dist(nodes[j], q);
            if (v < best) { best = v; bj = j; }
        }
        order.resize((size_t)m);
        int mask = full;
        int j = bj;
        for (int idx = m - 1; idx >= 0; --idx) {
            order[(size_t)idx] = nodes[(size_t)j];
            const int pj = (int)par[(size_t)mask * (size_t)m + (size_t)j];
            mask ^= (1 << j);
            j = pj;
        }
        return best;
    }

    static u64 transitions_per_call(int m) {
        if (m < 2) return 0;
        return (u64)m * (u64)(m - 1) * (((u64)1) << (m - 2));
    }
};

// ---------------------------------------------------------------------------
// optimization
// ---------------------------------------------------------------------------

enum class WindowMode { FIXED_OUTSIDE, FIXED_INSIDE };
enum class CutRule { UNIFORM, WEAK, RANDOM };

struct PassStat {
    int pass = 0;
    i64 gain = 0;
    int improved = 0;
    i64 windows = 0;
    u64 transitions = 0;
    double ms = 0.0;
};

struct RunResult {
    i64 initial_cost = 0;
    i64 final_cost = 0;
    i64 gain = 0;
    int improvements = 0;
    i64 windows_evaluated = 0;
    u64 dp_transitions = 0;
    int dp_size = 0;
    int passes_run = 0;
    bool truncated = false;
    bool converged = false;
    int accept_eq_applied = 0;
    std::vector<PassStat> passes;
    double ms_opt = 0.0;
};

struct WindowEval {
    i64 old_cost = 0;
    i64 new_cost = 0;
    bool improved = false;
    int max_edge = 0;
    int mean_edge = 0;  // integer average (sum/n_edges), deterministic
    int n_edges = 0;
    int sum_edge = 0;
};

struct Window {
    int s = 0;   // start position in cyclic tour
    i64 score = 0;
};

// Evaluate (and possibly apply) one window.  Positions outside the window are
// unchanged by an in-window reordering, so precomputed starts stay valid.
WindowEval eval_window(const Instance& inst, std::vector<int>& tour, int n, int m, WindowMode mode,
                       int s, BlockSolver& solver, bool accept_eq, std::vector<int>& order,
                       std::vector<int>& nodes) {
    WindowEval r;
    order.clear();
    if (mode == WindowMode::FIXED_OUTSIDE) {
        const int p = tour[(s - 1 + n) % n];
        const int q = tour[(s + m) % n];
        nodes.resize((size_t)m);
        for (int i = 0; i < m; ++i) nodes[(size_t)i] = tour[(s + i) % n];
        i64 old = inst.dist(p, nodes[0]);
        int sum = inst.dist(p, nodes[0]);
        int mx = sum;
        for (int i = 1; i < m; ++i) {
            const int d = inst.dist(nodes[(size_t)i - 1], nodes[(size_t)i]);
            old += d; sum += d; if (d > mx) mx = d;
        }
        {
            const int d = inst.dist(nodes[(size_t)m - 1], q);
            old += d; sum += d; if (d > mx) mx = d;
        }
        const i32 nw = solver.solve(inst, p, nodes, q, order);
        r.old_cost = old; r.new_cost = nw; r.n_edges = m + 1; r.sum_edge = sum; r.max_edge = mx;
        r.mean_edge = sum / (m + 1);
        if (nw < old) {
            for (int i = 0; i < m; ++i) tour[(s + i) % n] = order[(size_t)i];
            r.improved = true;
        } else if (accept_eq && nw == old) {
            bool differs = false;
            for (int i = 0; i < m; ++i) if (order[(size_t)i] != nodes[(size_t)i]) { differs = true; break; }
            if (differs) {
                for (int i = 0; i < m; ++i) tour[(s + i) % n] = order[(size_t)i];
                r.improved = true;
            }
        }
    } else {  // FIXED_INSIDE: endpoints fixed, interior m-2 reordered
        const int p = tour[s % n];
        const int q = tour[(s + m - 1) % n];
        nodes.resize((size_t)(m - 2));
        for (int i = 0; i < m - 2; ++i) nodes[(size_t)i] = tour[(s + 1 + i) % n];
        i64 old = inst.dist(p, nodes.empty() ? q : nodes[0]);
        int sum = (int)old;
        int mx = (int)old;
        for (int i = 1; i < m - 2; ++i) {
            const int d = inst.dist(nodes[(size_t)i - 1], nodes[(size_t)i]);
            old += d; sum += d; if (d > mx) mx = d;
        }
        {
            const int d = inst.dist(nodes.empty() ? p : nodes[(size_t)m - 3], q);
            old += d; sum += d; if (d > mx) mx = d;
        }
        const i32 nw = solver.solve(inst, p, nodes, q, order);
        r.old_cost = old; r.new_cost = nw; r.n_edges = m - 1; r.sum_edge = sum; r.max_edge = mx;
        r.mean_edge = sum / (m - 1);
        if (nw < old) {
            for (int i = 0; i < m - 2; ++i) tour[(s + 1 + i) % n] = order[(size_t)i];
            r.improved = true;
        } else if (accept_eq && nw == old) {
            bool differs = false;
            for (int i = 0; i < m - 2; ++i) if (order[(size_t)i] != nodes[(size_t)i]) { differs = true; break; }
            if (differs) {
                for (int i = 0; i < m - 2; ++i) tour[(s + 1 + i) % n] = order[(size_t)i];
                r.improved = true;
            }
        }
    }
    return r;
}

// Build the list of window starts for one pass.
std::vector<Window> build_windows(const Instance& inst, const std::vector<int>& tour, int n, int m,
                                  CutRule rule, int stride, std::mt19937& rng) {
    std::vector<Window> out;
    if (rule == CutRule::UNIFORM) {
        const int off = (int)(rng() % (unsigned)std::max(1, stride));
        int W = n / stride;
        if (W < 1) W = 1;
        out.reserve((size_t)W);
        for (int i = 0; i < W; ++i) {
            Window w;
            w.s = (off + i * stride) % n;
            w.score = 0;
            out.push_back(w);
        }
        return out;
    }
    // score of window starting at s: path cost p -> w_s..w_{s+m-1} -> q
    std::vector<i64> e((size_t)n);
    for (int i = 0; i < n; ++i) e[(size_t)i] = inst.dist(tour[(size_t)i], tour[(size_t)((i + 1) % n)]);
    std::vector<i64> pref((size_t)2 * n + 1, 0);
    for (int i = 0; i < 2 * n; ++i) pref[(size_t)i + 1] = pref[(size_t)i] + e[(size_t)(i % n)];
    std::vector<Window> cand((size_t)n);
    for (int s = 0; s < n; ++s) {
        // edges: s-1 .. s+m-1  (m+1 edges), in doubled coordinates with offset s-1+n
        const int a = s - 1 + n;
        cand[(size_t)s].s = s;
        cand[(size_t)s].score = pref[(size_t)(a + m + 1)] - pref[(size_t)a];
    }
    if (rule == CutRule::WEAK) {
        std::sort(cand.begin(), cand.end(), [](const Window& x, const Window& y) {
            if (x.score != y.score) return x.score > y.score;
            return x.s < y.s;
        });
    } else {  // RANDOM control: shuffled start order, then same greedy non-overlap
        std::shuffle(cand.begin(), cand.end(), rng);
    }
    std::vector<char> occ((size_t)n, 0);
    for (const Window& w : cand) {
        bool free = true;
        for (int i = 0; i < m; ++i) {
            if (occ[(size_t)((w.s + i) % n)]) { free = false; break; }
        }
        if (!free) continue;
        for (int i = 0; i < m; ++i) occ[(size_t)((w.s + i) % n)] = 1;
        out.push_back(w);
    }
    return out;
}

RunResult optimize(const Instance& inst, std::vector<int>& tour, int m, int max_passes, CutRule rule,
                   WindowMode mode, int overlap, int seed, bool accept_eq, double max_ms,
                   const std::string& segments_out) {
    RunResult res;
    const int n = inst.n;
    res.initial_cost = inst.tour_cost(tour);
    res.dp_size = (mode == WindowMode::FIXED_OUTSIDE) ? m : (m - 2);
    const int stride = std::max(1, m - overlap);
    std::mt19937 rng((unsigned)seed * 2654435761u + 12345u);
    BlockSolver solver;
    std::vector<int> order, nodes;

    std::ofstream seg;
    if (!segments_out.empty()) {
        seg.open(segments_out);
        seg << "pass,start,old_path,new_path,gain,improved,max_edge,mean_edge,n_edges\n";
    }

    const double t0 = now_ms();
    i64 current = res.initial_cost;
    int cap = (max_passes <= 0) ? 200 : max_passes;
    for (int pass = 0; pass < cap; ++pass) {
        const double pt0 = now_ms();
        PassStat ps;
        ps.pass = pass;
        std::vector<Window> windows = build_windows(inst, tour, n, m, rule, stride, rng);
        for (const Window& w : windows) {
            if (max_ms > 0 && (now_ms() - t0) > max_ms) { res.truncated = true; break; }
            WindowEval ev = eval_window(inst, tour, n, m, mode, w.s, solver, accept_eq, order, nodes);
            ++res.windows_evaluated;
            ++ps.windows;
            res.dp_transitions += BlockSolver::transitions_per_call(res.dp_size);
            ps.transitions += BlockSolver::transitions_per_call(res.dp_size);
            if (ev.improved) {
                const i64 d = ev.old_cost - ev.new_cost;
                current -= d;
                res.gain += d;
                ++res.improvements;
                ++ps.improved;
                ps.gain += d;
                if (accept_eq && d == 0) ++res.accept_eq_applied;
            }
            if (seg.is_open()) {
                seg << pass << ',' << w.s << ',' << ev.old_cost << ',' << ev.new_cost << ','
                    << (ev.old_cost - ev.new_cost) << ',' << (ev.improved ? 1 : 0) << ','
                    << ev.max_edge << ',' << ev.mean_edge << ',' << ev.n_edges << '\n';
            }
        }
        ps.ms = now_ms() - pt0;
        res.passes.push_back(ps);
        ++res.passes_run;
        if (res.truncated) break;
        if (ps.gain == 0) { res.converged = true; break; }
    }
    res.ms_opt = now_ms() - t0;
    res.final_cost = inst.tour_cost(tour);
    if (res.final_cost != current) {
        std::fprintf(stderr, "blocklns: WARNING accounting mismatch: final %lld != tracked %lld\n",
                     (long long)res.final_cost, (long long)current);
    }
    return res;
}

// ---------------------------------------------------------------------------
// verification / selftest
// ---------------------------------------------------------------------------

i64 brute_force_path(const Instance& inst, int p, std::vector<int> nodes, int q) {
    std::sort(nodes.begin(), nodes.end());
    i64 best = LLONG_MAX;
    do {
        i64 c = inst.dist(p, nodes[0]);
        for (size_t i = 0; i + 1 < nodes.size(); ++i) c += inst.dist(nodes[i], nodes[i + 1]);
        c += inst.dist(nodes.back(), q);
        if (c < best) best = c;
    } while (std::next_permutation(nodes.begin(), nodes.end()));
    return best;
}

struct VerifyResult {
    bool ok = true;
    bool permutation = true;
    bool cost_match = true;
    bool accounting = true;
    int brute_windows = 0;
    int brute_mismatch = 0;
    int order_mismatch = 0;
};

VerifyResult verify_run(const Instance& inst, const std::vector<int>& tour, const RunResult& res,
                        int seed) {
    VerifyResult v;
    v.permutation = is_permutation_0based(tour, inst.n);
    const i64 c = inst.tour_cost(tour);
    v.cost_match = (c == res.final_cost);
    v.accounting = (res.initial_cost - res.final_cost == res.gain);
    // DP vs brute force on a few random windows of the initial tour.
    std::mt19937 rng((unsigned)seed * 977u + 7u);
    const int mv = std::min(res.dp_size, 9);  // <= 9! permutations
    if (mv >= 2 && inst.n > mv + 2) {
        const int nwin = (mv <= 8) ? 6 : 4;
        BlockSolver solver;
        std::vector<int> order, nodes;
        for (int t = 0; t < nwin; ++t) {
            const int s = (int)(rng() % (unsigned)inst.n);
            const int p = tour[(s - 1 + inst.n) % inst.n];
            const int q = tour[(s + mv) % inst.n];
            nodes.resize((size_t)mv);
            for (int i = 0; i < mv; ++i) nodes[(size_t)i] = tour[(s + i) % inst.n];
            std::vector<int> bf_nodes = nodes;
            const i32 dpv = solver.solve(inst, p, nodes, q, order);
            const i64 bf = brute_force_path(inst, p, bf_nodes, q);
            ++v.brute_windows;
            if ((i64)dpv != bf) ++v.brute_mismatch;
            // order must be a permutation of nodes and have cost dpv
            std::vector<int> a = order, b = nodes;
            std::sort(a.begin(), a.end());
            std::sort(b.begin(), b.end());
            if (a != b) { ++v.order_mismatch; continue; }
            i64 oc = inst.dist(p, order[0]);
            for (size_t i = 0; i + 1 < order.size(); ++i) oc += inst.dist(order[i], order[i + 1]);
            oc += inst.dist(order.back(), q);
            if (oc != (i64)dpv) ++v.order_mismatch;
        }
    }
    v.ok = v.permutation && v.cost_match && v.accounting && v.brute_mismatch == 0 && v.order_mismatch == 0;
    return v;
}

struct RandomInst {
    Instance inst;
    std::vector<int> tour;
};

RandomInst make_random_instance(int n, std::mt19937& rng) {
    RandomInst ri;
    ri.inst.name = "random";
    ri.inst.n = n;
    ri.inst.dist_type = "EUC_2D";
    ri.inst.xs.resize((size_t)n);
    ri.inst.ys.resize((size_t)n);
    std::uniform_int_distribution<int> u(0, 1000);
    for (int i = 0; i < n; ++i) {
        ri.inst.xs[(size_t)i] = u(rng);
        ri.inst.ys[(size_t)i] = u(rng);
    }
    ri.tour.resize((size_t)n);
    for (int i = 0; i < n; ++i) ri.tour[(size_t)i] = i;
    std::shuffle(ri.tour.begin(), ri.tour.end(), rng);
    return ri;
}

int run_selftest() {
    std::mt19937 rng(20261201u);
    int trials = 0, dp_bf = 0, failures = 0;
    std::string first_failure;
    auto fail = [&](const std::string& msg) {
        if (failures == 0) first_failure = msg;
        ++failures;
    };
    // 1) DP vs brute force on random windows, fixed_outside semantics.
    for (int t = 0; t < 60; ++t) {
        const int n = 8 + (int)(rng() % 9);
        RandomInst ri = make_random_instance(n, rng);
        const int m = 3 + (int)(rng() % 7);  // 3..9
        if (m + 2 > n) continue;
        const int s = (int)(rng() % (unsigned)n);
        const int p = ri.tour[(s - 1 + n) % n];
        const int q = ri.tour[(s + m) % n];
        std::vector<int> nodes((size_t)m);
        for (int i = 0; i < m; ++i) nodes[(size_t)i] = ri.tour[(s + i) % n];
        std::vector<int> bf_nodes = nodes;
        BlockSolver solver;
        std::vector<int> order;
        const i32 dpv = solver.solve(ri.inst, p, nodes, q, order);
        const i64 bf = brute_force_path(ri.inst, p, bf_nodes, q);
        ++dp_bf;
        if ((i64)dpv != bf) {
            std::ostringstream os;
            os << "dp " << dpv << " != brute " << bf << " (n=" << n << " m=" << m << " s=" << s << ")";
            fail(os.str());
        }
        std::vector<int> a = order, b = nodes;
        std::sort(a.begin(), a.end()); std::sort(b.begin(), b.end());
        if (a != b) fail("dp order not a permutation");
        ++trials;
    }
    // 2) two m=10 brute-force checks
    for (int t = 0; t < 2; ++t) {
        const int n = 14;
        RandomInst ri = make_random_instance(n, rng);
        const int m = 10, s = (int)(rng() % (unsigned)n);
        const int p = ri.tour[(s - 1 + n) % n];
        const int q = ri.tour[(s + m) % n];
        std::vector<int> nodes((size_t)m);
        for (int i = 0; i < m; ++i) nodes[(size_t)i] = ri.tour[(s + i) % n];
        std::vector<int> bf_nodes = nodes;
        BlockSolver solver;
        std::vector<int> order;
        const i32 dpv = solver.solve(ri.inst, p, nodes, q, order);
        const i64 bf = brute_force_path(ri.inst, p, bf_nodes, q);
        ++dp_bf;
        if ((i64)dpv != bf) fail("dp m=10 != brute force");
        ++trials;
    }
    // 3) full pipeline sanity on random instances: cost never increases,
    //    permutation preserved, accounting consistent.
    for (int t = 0; t < 20; ++t) {
        const int n = 20 + (int)(rng() % 20);
        RandomInst ri = make_random_instance(n, rng);
        const int m = 5 + (int)(rng() % 5);
        for (int rep = 0; rep < 2; ++rep) {
            std::vector<int> tour = ri.tour;
            const i64 before = ri.inst.tour_cost(tour);
            RunResult res = optimize(ri.inst, tour, m, 0, rep == 0 ? CutRule::UNIFORM : CutRule::WEAK,
                                     WindowMode::FIXED_OUTSIDE, 0, 1 + t, false, 0, "");
            const i64 after = ri.inst.tour_cost(tour);
            if (after > before) fail("pipeline increased cost");
            if (after != res.final_cost) fail("pipeline final cost mismatch");
            if (!is_permutation_0based(tour, n)) fail("pipeline tour not a permutation");
            if (res.initial_cost - res.final_cost != res.gain) fail("pipeline accounting");
            ++trials;
        }
    }
    // 4) fixed_inside pipeline sanity
    for (int t = 0; t < 10; ++t) {
        const int n = 20 + (int)(rng() % 20);
        RandomInst ri = make_random_instance(n, rng);
        const int m = 5 + (int)(rng() % 5);
        std::vector<int> tour = ri.tour;
        const i64 before = ri.inst.tour_cost(tour);
        RunResult res = optimize(ri.inst, tour, m, 0, CutRule::UNIFORM, WindowMode::FIXED_INSIDE, 0,
                                 7 + t, false, 0, "");
        const i64 after = ri.inst.tour_cost(tour);
        if (after > before) fail("fixed_inside increased cost");
        if (after != res.final_cost) fail("fixed_inside final cost mismatch");
        if (!is_permutation_0based(tour, n)) fail("fixed_inside not a permutation");
        ++trials;
    }
    std::printf("{\"selftest\":true,\"ok\":%s,\"trials\":%d,\"dp_vs_bruteforce\":%d,\"failures\":%d",
                failures == 0 ? "true" : "false", trials, dp_bf, failures);
    if (failures) std::printf(",\"first_failure\":\"%s\"", json_escape(first_failure).c_str());
    std::printf("}\n");
    return failures == 0 ? 0 : 3;
}

// ---------------------------------------------------------------------------
// CLI
// ---------------------------------------------------------------------------

void usage() {
    std::fprintf(stderr,
                 "usage: blocklns --instance I.tsp --tour T.tour --out O.tour [options]\n"
                 "  --m N              block size in tour nodes (default 14; fixed_outside max n-2)\n"
                 "  --passes N         max passes (default 3; 0 = until convergence, cap 200)\n"
                 "  --cut-rule R       uniform | weak | random   (default uniform)\n"
                 "  --window-mode M    fixed_outside | fixed_inside (default fixed_outside)\n"
                 "  --seed S           RNG seed (default 1; deterministic)\n"
                 "  --overlap K        window overlap in nodes (default 0 = disjoint blocks)\n"
                 "  --max-ms T         wall-clock cap for the optimisation loop (0 = none)\n"
                 "  --accept-eq        accept equal-cost reorderings (plateau moves)\n"
                 "  --segments-out F   per-window CSV (pass,start,old_path,new_path,gain,...)\n"
                 "  --stats-out F      also write the JSON stats line to F\n"
                 "  --verify           self-check: permutation, cost, accounting, DP vs brute force\n"
                 "  --selftest         run synthetic correctness tests and exit\n");
}

bool parse_double(const char* s, double& out) {
    char* end = nullptr;
    out = std::strtod(s, &end);
    return end && *end == '\0';
}

bool parse_int(const char* s, long long& out) {
    char* end = nullptr;
    out = std::strtoll(s, &end, 10);
    return end && *end == '\0';
}

}  // namespace

int main(int argc, char** argv) {
    const double t_main = now_ms();
    std::string instance_path, tour_path, out_path, cut_rule_s = "uniform",
                window_mode_s = "fixed_outside", segments_out, stats_out;
    int m = 14, max_passes = 3, seed = 1, overlap = 0;
    double max_ms = 0.0;
    bool verify = false, accept_eq = false, selftest = false;

    for (int i = 1; i < argc; ++i) {
        const std::string a = argv[i];
        auto need = [&](const char* what) -> const char* {
            if (i + 1 >= argc) {
                std::fprintf(stderr, "blocklns: missing value for %s\n", what);
                std::exit(1);
            }
            return argv[++i];
        };
        if (a == "--instance") instance_path = need("--instance");
        else if (a == "--tour") tour_path = need("--tour");
        else if (a == "--out") out_path = need("--out");
        else if (a == "--m") { long long v; if (!parse_int(need("--m"), v)) { std::fprintf(stderr, "bad --m\n"); return 1; } m = (int)v; }
        else if (a == "--passes") { long long v; if (!parse_int(need("--passes"), v)) { std::fprintf(stderr, "bad --passes\n"); return 1; } max_passes = (int)v; }
        else if (a == "--cut-rule") cut_rule_s = need("--cut-rule");
        else if (a == "--window-mode") window_mode_s = need("--window-mode");
        else if (a == "--seed") { long long v; if (!parse_int(need("--seed"), v)) { std::fprintf(stderr, "bad --seed\n"); return 1; } seed = (int)v; }
        else if (a == "--overlap") { long long v; if (!parse_int(need("--overlap"), v)) { std::fprintf(stderr, "bad --overlap\n"); return 1; } overlap = (int)v; }
        else if (a == "--max-ms") { if (!parse_double(need("--max-ms"), max_ms)) { std::fprintf(stderr, "bad --max-ms\n"); return 1; } }
        else if (a == "--segments-out") segments_out = need("--segments-out");
        else if (a == "--stats-out") stats_out = need("--stats-out");
        else if (a == "--verify") verify = true;
        else if (a == "--accept-eq") accept_eq = true;
        else if (a == "--selftest") selftest = true;
        else if (a == "--help" || a == "-h") { usage(); return 0; }
        else { std::fprintf(stderr, "blocklns: unknown arg %s\n", a.c_str()); usage(); return 1; }
    }
    if (selftest) return run_selftest();

    if (instance_path.empty() || tour_path.empty() || out_path.empty()) {
        usage();
        return 1;
    }
    CutRule cut_rule;
    if (cut_rule_s == "uniform") cut_rule = CutRule::UNIFORM;
    else if (cut_rule_s == "weak") cut_rule = CutRule::WEAK;
    else if (cut_rule_s == "random") cut_rule = CutRule::RANDOM;
    else { std::fprintf(stderr, "blocklns: bad --cut-rule %s\n", cut_rule_s.c_str()); return 1; }
    WindowMode window_mode;
    if (window_mode_s == "fixed_outside") window_mode = WindowMode::FIXED_OUTSIDE;
    else if (window_mode_s == "fixed_inside") window_mode = WindowMode::FIXED_INSIDE;
    else { std::fprintf(stderr, "blocklns: bad --window-mode %s\n", window_mode_s.c_str()); return 1; }

    Instance inst;
    std::string err;
    if (!read_instance(instance_path, inst, err)) { std::fprintf(stderr, "blocklns: %s\n", err.c_str()); return 1; }
    std::vector<int> tour;
    if (!read_tour_file(tour_path, tour, err)) { std::fprintf(stderr, "blocklns: %s\n", err.c_str()); return 1; }
    if (!is_permutation_0based(tour, inst.n)) {
        std::fprintf(stderr, "blocklns: tour is not a permutation of 1..%d\n", inst.n);
        return 1;
    }

    bool m_clamped = false;
    int m_max = (window_mode == WindowMode::FIXED_OUTSIDE) ? (inst.n - 2) : inst.n;
    if (m > m_max) { m = m_max; m_clamped = true; }
    if (m < 3) { std::fprintf(stderr, "blocklns: m=%d too small (need >=3)\n", m); return 1; }
    if (overlap < 0) overlap = 0;
    if (overlap >= m) overlap = m - 1;

    RunResult res = optimize(inst, tour, m, max_passes, cut_rule, window_mode, overlap, seed,
                             accept_eq, max_ms, segments_out);
    if (!write_tour_file(out_path, inst, tour, res.final_cost, err)) {
        std::fprintf(stderr, "blocklns: %s\n", err.c_str());
        return 1;
    }
    VerifyResult vr;
    if (verify) vr = verify_run(inst, tour, res, seed);

    const double ms_total = now_ms() - t_main;
    const double gain_ppm = res.initial_cost > 0 ? (double)res.gain * PPM / (double)res.initial_cost : 0.0;
    const char* mode_name = (window_mode == WindowMode::FIXED_OUTSIDE) ? "fixed_outside" : "fixed_inside";

    std::ostringstream js;
    js.setf(std::ios::fixed);
    js << "{";
    js << "\"tool\":\"blocklns\",\"version\":1";
    js << ",\"instance\":\"" << json_escape(inst.name) << "\"";
    js << ",\"n\":" << inst.n;
    js << ",\"m\":" << m;
    js << ",\"m_clamped\":" << (m_clamped ? "true" : "false");
    js << ",\"window_mode\":\"" << mode_name << "\"";
    js << ",\"cut_rule\":\"" << cut_rule_s << "\"";
    js << ",\"seed\":" << seed;
    js << ",\"overlap\":" << overlap;
    js << ",\"accept_eq\":" << (accept_eq ? "true" : "false");
    js << ",\"passes_requested\":" << max_passes;
    js << ",\"passes_run\":" << res.passes_run;
    js << ",\"converged\":" << (res.converged ? "true" : "false");
    js << ",\"truncated\":" << (res.truncated ? "true" : "false");
    js << ",\"initial_cost\":" << res.initial_cost;
    js << ",\"final_cost\":" << res.final_cost;
    js << ",\"gain\":" << res.gain;
    js.precision(6);
    js << ",\"gain_ppm\":" << gain_ppm;
    js << ",\"improvements\":" << res.improvements;
    js << ",\"windows_evaluated\":" << res.windows_evaluated;
    js << ",\"dp_size\":" << res.dp_size;
    js << ",\"dp_nodes\":" << (res.windows_evaluated * (i64)res.dp_size);
    js << ",\"dp_transitions\":" << res.dp_transitions;
    js.precision(3);
    js << ",\"ms\":" << res.ms_opt;
    js << ",\"ms_total\":" << ms_total;
    js << ",\"passes\":[";
    for (size_t i = 0; i < res.passes.size(); ++i) {
        const PassStat& ps = res.passes[i];
        if (i) js << ",";
        js << "{\"pass\":" << ps.pass << ",\"gain\":" << ps.gain
           << ",\"improved\":" << ps.improved << ",\"windows\":" << ps.windows
           << ",\"transitions\":" << ps.transitions << ",\"ms\":" << ps.ms << "}";
    }
    js << "]";
    if (verify) {
        js << ",\"verify\":{\"ok\":" << (vr.ok ? "true" : "false")
           << ",\"permutation\":" << (vr.permutation ? "true" : "false")
           << ",\"cost_match\":" << (vr.cost_match ? "true" : "false")
           << ",\"accounting\":" << (vr.accounting ? "true" : "false")
           << ",\"bruteforce_windows\":" << vr.brute_windows
           << ",\"bruteforce_mismatch\":" << vr.brute_mismatch
           << ",\"order_mismatch\":" << vr.order_mismatch << "}";
    }
    js << "}";
    const std::string line = js.str();
    std::printf("%s\n", line.c_str());
    if (!stats_out.empty()) {
        std::ofstream sf(stats_out);
        if (sf) sf << line << "\n";
    }
    if (verify && !vr.ok) return 2;
    return 0;
}
