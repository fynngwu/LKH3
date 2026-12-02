"""R4-PR: numeric checks of the turn-deficit laws (L4-PR-001, T4-PR-002) and
the concentration statistic.

  --check   : identity + bounds on all stored optimal tours (n=8..14, 5 processes)
  --const   : the suprema of rho(a,c,R) and the small-turn quadratic constant
"""
import glob, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))

def tours():
    for f in sorted(glob.glob(os.path.join(HERE, 'data', 'ensembles', '*.json'))):
        r = json.load(open(f))
        P = np.array(r['coords'], float)
        for t in (r['tours'] or []):
            yield r['kind'], r['n'], P, t

def check():
    worst_id = 0.0; viol = 0; cnt = 0; D = {}
    for kind, n, P, t in tours():
        d = lambda i, j: math.dist(P[i], P[j])
        L = sum(d(t[i], t[(i+1) % n]) for i in range(n))
        gs = sum(d(t[i-1], t[(i+1) % n]) for i in range(n))
        delta = 2*L - gs
        D.setdefault(kind, []).append(delta/L)
        cnt += 1
        for i in range(n):
            a = d(t[i-1], t[i]); c = d(t[i], t[(i+1) % n]); g = d(t[i-1], t[(i+1) % n])
            R = math.acos(max(-1.0, min(1.0, (a*a + c*c - g*g)/(2*a*c))))
            if abs((a+c-g) - 4*a*c*math.cos(R/2)**2/(a+c+g)) > 1e-9*(a+c):
                viol += 1
            if a+c < g - 1e-9:
                viol += 1
    print(f'identity/bounds: {viol} violations over {cnt} tours')
    for k, v in D.items():
        print(f'  deficiency D = 2 - sum g / L: {k:8s} mean {np.mean(v):.3f} sd {np.std(v):.3f}')
    return D

def const():
    best = {}
    for Rmax, lab in ((np.pi/2, 'R<=pi/2'), (np.pi, 'all R')):
        b = (0, None)
        for lc in np.linspace(-7, np.log(60), 1200):
            for lR in np.linspace(np.log(1e-3), np.log(Rmax), 2000):
                c = np.exp(lc); R = np.exp(lR)
                g = np.sqrt(1 + c*c + 2*c*np.cos(R))
                v = (1 + c - g)/(R*np.sqrt(1 + c*c))
                if v > b[0]:
                    b = (v, (c, R))
        print(f'sup rho ({lab}) = {b[0]:.5f} at c/a={b[1][0]:.4f} R={b[1][1]:.4f}')
        best[lab] = b[0]
    print('  2(2-sqrt2)/pi^2 =', round(2*(2-np.sqrt(2))/np.pi**2, 5),
          '  sqrt2/pi =', round(np.sqrt(2)/np.pi, 5))
    # small-turn quadratic: delta >= kappa R^2 / 2 for R <= pi/2 ?
    worst = 9
    for Ra in np.linspace(1e-4, np.pi/2, 4000):
        for lc in np.linspace(0, np.log(10), 200):
            c = np.exp(lc)
            g = np.sqrt(1 + c*c + 2*c*np.cos(Ra))
            delta = 1 + c - g
            kappa = c/(2*(1+c))
            worst = min(worst, delta/(kappa*Ra*Ra))
    print('min delta/(kappa R^2) for R<=pi/2 =', round(worst, 4), '(needs >= 0.5)')

if __name__ == '__main__':
    if '--const' in sys.argv:
        const()
    else:
        check()
