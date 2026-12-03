import itertools, random
def tour_cost(D, t):
    n = len(t); s = 0.0
    for i in range(n): s += D[t[i]][t[(i+1) % n]]
    return s
def capped_opt2(D, cap):
    def descend(t):
        n = len(t); t = list(t); cnt = 0
        while True:
            best = 0.0; bm = None
            for i in range(n-1):
                hi = n if i > 0 else n-1
                for j in range(i+2, hi):
                    cnt += 1
                    if cnt > cap:
                        return tuple(t)
                    a, b = t[i], t[(i+1) % n]; c, d = t[j], t[(j+1) % n]
                    dl = D[a][c] + D[b][d] - D[a][b] - D[c][d]
                    if dl < best - 1e-12: best, bm = dl, (i, j)
            if bm is None: return tuple(t)
            i, j = bm
            t = t[:i+1] + t[i+1:j+1][::-1] + t[j+1:]
    return descend
random.seed(7)
for trial in range(2):
    n = 8
    xy = [(random.random()*1000, random.random()*1000) for _ in range(n)]
    D = [[((xy[i][0]-xy[j][0])**2 + (xy[i][1]-xy[j][1])**2) ** .5 for j in range(n)] for i in range(n)]
    tours = [(0,)+p for p in itertools.permutations(range(1, n))]
    costs = {t: tour_cost(D, t) for t in tours}
    cmin = min(costs.values())
    mass = sum(1 for t in tours if abs(costs[t]-cmin) < 1e-9)/len(tours)
    for cap in (3, 10, 10**9):
        f = capped_opt2(D, cap)
        h = sum(1 for t in tours if abs(costs[f(t)]-cmin) < 1e-9)/len(tours)
        print(trial, cap, "mass %.4f capped %.4f" % (mass, h))
