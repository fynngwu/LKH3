#!/usr/bin/env python3
"""M-F causal wait-time hazard with the mandatory time-decay control (EXT1-06 i+ii).

OBJECTS (D-MF-001 restated causally, D-MF-004 extensible limit)
---------------------------------------------------------------
A run is the trial sequence t = 1..T decoded from an LKH log with
`decode_lkh_trace.py` (E-MF-002).  I_t = 1 iff trial t improved the best-so-far.
At the start of trial t the *causal* age is

    w_t = t - tau_last(t),   tau_last(t) = last improvement index < t  (0 if none)

i.e. the number of consecutive non-improving trials immediately preceding trial
t.  Every (run, t) is one Bernoulli observ at risk; its outcome is I_t.
There is NO extrapolation past T (right-censoring = we simply never score
trials that the run did not produce).

MODELS (all fitted on train runs only, evaluated on held-out seeds)
--------------------------------------------------------------------
  const      p = mean(I)                                   (no time information)
  t          logit p = b * exp2_bin(t)      (10 dyadic bins)  [categorical]
  w          logit p = b * exp2_bin(w)      (10 dyadic bins)  [categorical]
  t,w        logit p = b_t + b_w (additive, 10 + 10 bins)
  plaw-P     p = A t^(-alpha)                                 MANDATORY control 1
  plaw-W     p = A w^(-alpha)                                 (same law, age clock)
  exp-P      p = A exp(-t/tau)                                MANDATORY control 2
  plaw-P,W   p = A t^(-alpha) w^(-gamma)
All non-categorical models are fitted by weighted least squares on log p over
dyadic bins with at least NMIN observats (a pre-registered, monotone-safe fit
for log-loss model selection; p is clipped to [1e-5, 0.5]).
The 2x-log bin index is exp2_bin(x) = min(floor(log2 x), K-1) for x >= 1.

DECISION RULE (pre-registered before looking at held-out data)
-------------------------------------------------------------
  Delta(X) = mean over trials of [logloss(X) - logloss(const)], nats
  (negative = better than the constant-hazard model).
  "age is a state variable"  <=>  Delta(w) and/or Delta(t,w) are significantly
  better than BOTH plain time-decay models (plaw-P, t):  the paired bootstrap CI
  of  Delta(w) - Delta(t)  must lie strictly below 0.
  If a plain time-decay model matches the age model (CI of Delta(w)-Delta(t)
  contains 0, or w is worse), the "age is a state variable" claim is NOT
  supported and is reported as not supported.
Uncertainty: bootstrap over HELD-OUT runs (paired: the same resampled set of
runs is used for all models), B = 4000.
Trial index, not wall clock, is the time variable: LKH's printed per-trial
`Time` is an entry-time stamp with a preprocessing offset, and trials/second
varies with the machine load (R1 notebook DURABLE FACTS).

Usage:
  .venv/bin/python hazard_causal2.py --selftest
  .venv/bin/python hazard_causal2.py --cells pr2392:c1k:u1k [--out x.json]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
from decode_lkh_trace import decode  # noqa: E402

DATA = ROOT / "tsp" / "routes" / "mf_info" / "data"
K_BIN = 10
NMIN = 20
CLIP = (2e-6, 0.4)      # p-floor ~ 1/2 of the smallest defensible rate
PNULL = (2e-6, 0.4)
MODELS = ("const", "t", "w", "t,w", "plaw-P", "plaw-W", "exp-P", "plaw-P,W")
# (cell tag, instance) search order for a given instance name
CELLS = {
    "pr2392": [("haz3_pr2392", "pr2392")],
    "c1k": [("haz3_c1k", "c1k")],
    "u1k": [("haz_u1k", "u1k")],
}


# ----------------------------------------------------------------- data ------
def load_runs(tag: str, inst: str) -> list[dict]:
    base = DATA / "logs" / tag / inst
    runs = []
    for log in sorted(base.glob("seed*/solver.log")):
        r = decode(log)
        if not r["ok"]:
            print(f"[skip] {log}: T={r['T']} != summary {r['T_summary']} (censored/incomplete)")
            continue
        T = r["T"]
        imp = np.asarray(r["impr"], dtype=int)
        t = np.arange(1, T + 1)
        w = np.empty(T, dtype=int)
        last = 0
        for i in range(T):
            w[i] = (i + 1) - last
            if imp[i]:
                last = i + 1
        runs.append({"seed": int(log.parent.name[4:]), "T": T, "t": t, "w": w,
                     "y": imp, "cost": np.asarray(r["cost"], dtype=float),
                     "time": np.asarray(r["time"], dtype=float), "path": str(log)})
    return runs


def exp2_bin(x, K: int = K_BIN) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return np.minimum(np.floor(np.log2(np.maximum(x, 1.0))), K - 1).astype(int)


def stack(runs: list[dict]) -> dict:
    return {"t": np.concatenate([r["t"] for r in runs]),
            "w": np.concatenate([r["w"] for r in runs]),
            "y": np.concatenate([r["y"] for r in runs])}


# --------------------------------------------------------------- models ------
def _cat_rates(bt: np.ndarray, y: np.ndarray, K: int) -> np.ndarray:
    m = np.bincount(bt, minlength=K).astype(float)
    s = np.bincount(bt, weights=y, minlength=K)
    p = (s + 0.5) / (m + 1.0)               # Jeffreys smoothing (no empty bins)
    return np.clip(p, *CLIP)


def _mle_poisson(x: np.ndarray, y: np.ndarray, model: str) -> dict:
    """Binomial (= Poisson) likelihood MLE for a smooth hazard law, with the
    classical-logit influence covariance for the SEs.

        plaw : log p = b0 + alpha * (-log u),  u = t / T   => p = A t^-alpha
        exp  : log p = b0 - (t / tau) = b0 - kappa * u,     kappa = T / tau

    Newton on (b0, slope) with a line search on the log-likelihood; y is the
    per-trial improvement indicator (iid Bernoulli given the covariates).
    """
    t = np.asarray(x, dtype=float)
    N = float(len(t))
    T = max(2.0, float(t.max()))
    u = t / T
    yv = np.asarray(y, dtype=float)
    base = -np.log(u + 1e-12) if model == "plaw" else u
    sign = 1.0 if model == "plaw" else -1.0
    th = np.array([math.log(max(yv.sum(), 0.5) / N), 0.1])

    def eta(thv):
        return thv[0] + sign * thv[1] * base

    def nll(thv):
        e = eta(thv)
        return -(yv * e - np.logaddexp(0.0, e)).sum()

    cur = nll(th)
    for _ in range(100):
        P = 1.0 / (1.0 + np.exp(-eta(th)))
        wts = np.maximum(P * (1 - P), 1e-12)
        grad = np.array([(yv - P).sum(), sign * ((yv - P) * base).sum()])
        Hb = np.array([[wts.sum(), sign * (wts * base).sum()],
                       [sign * (wts * base).sum(), (wts * base * base).sum()]])
        try:
            step = np.linalg.solve(Hb + 1e-12 * np.eye(2), grad)
        except np.linalg.LinAlgError:
            break
        lam, moved = 1.0, False
        for _ in range(40):
            cand = th + lam * step
            v = nll(cand)
            if np.isfinite(v) and v <= cur + 1e-12:
                th, cur, moved = cand, v, True
                break
            lam *= 0.5
        if not moved or np.max(np.abs(lam * step)) < 1e-10:
            break
    b0, sl = float(th[0]), float(max(th[1], 0.0))
    out = {"b0": b0, "slope": sl, "eta": "plaw" if model == "plaw" else "exp"}
    if model == "plaw":
        out["alpha"] = sl
    else:
        out["tau"] = float(T / max(sl, 1e-6))
    return out


def _fit_plaw(x, y):
    """p(x) = A x^-alpha (A = rate at x = 1); WLS fallback retained for
    reference in the JSON (the MLE above is what predict() uses)."""
    b = exp2_bin(x)
    xs, ys, ws_ = [], [], []
    for k in range(K_BIN):
        m = b == k
        n = m.sum()
        if n < NMIN:
            continue
        xs.append(max(2.0 ** k, 1))
        ys.append(math.log(max(y[m].sum() / n, 1e-6)))
        ws_.append(n)
    if len(xs) < 2:
        return 0.0, 0.0
    X = np.column_stack([np.ones(len(xs)), -np.asarray(xs, float)])
    W = np.asarray(ws_, dtype=float)
    beta, *_ = np.linalg.lstsq(X * np.sqrt(W)[:, None], np.asarray(ys) * np.sqrt(W), rcond=None)
    return float(beta[0]), float(max(beta[1], 0.0))


def fit_model(model: str, tr: dict) -> dict:
    t, w, y = tr["t"], tr["w"], tr["y"]
    if model == "const":
        return {"const": float(np.clip((y.sum() + 0.5) / (len(y) + 1.0), *CLIP))}
    if model == "t":
        return {"pt": _cat_rates(exp2_bin(t), y, K_BIN)}
    if model == "w":
        return {"pw": _cat_rates(exp2_bin(w), y, K_BIN)}
    if model == "t,w":
        return {"pt": _cat_rates(exp2_bin(t), y, K_BIN),
                "pw": _cat_rates(exp2_bin(w), y, K_BIN),
                "const": float(np.clip((y.sum() + 0.5) / (len(y) + 1.0), *CLIP))}
    if model == "plaw-P":
        f = _mle_poisson(t, y, "plaw")
        return {"A0": f["b0"], "alpha": f["alpha"]}
    if model == "plaw-W":
        f = _mle_poisson(w, y, "plaw")
        return {"A0": f["b0"], "alpha": f["alpha"]}
    if model == "exp-P":
        f = _mle_poisson(t, y, "exp")
        return {"A0": f["b0"], "tau": f["tau"]}
    if model == "plaw-P,W":
        ft = _mle_poisson(t, y, "plaw")
        fw = _mle_poisson(w, y, "plaw")
        return {"A0": ft["b0"], "alpha": ft["alpha"], "G0": fw["b0"], "gamma": fw["alpha"]}
    raise ValueError(model)


def _powx(x: np.ndarray, alpha) -> np.ndarray:
    """x^{-alpha}, written so that alpha == 0 returns exactly 1 (no signed-zero
    branch in the power kernel)."""
    x = np.asarray(x, dtype=float)
    a = float(alpha)
    if a == 0.0:
        return np.ones_like(x)
    return np.exp(-a * np.log(x))


def predict(par: dict, t: np.ndarray, w: np.ndarray, model: str) -> np.ndarray:
    bt, bw = exp2_bin(t), exp2_bin(w)
    if model == "const":
        p = np.full(len(t), par["const"])
    elif model == "t":
        p = par["pt"][bt]
    elif model == "w":
        p = par["pw"][bw]
    elif model == "t,w":
        p = np.clip(par["pt"][bt] * par["pw"][bw] / par["const"], *CLIP)
    elif model == "plaw-P":
        p = np.exp(par["A0"]) * _powx(np.maximum(t, 1.0), par["alpha"])
    elif model == "plaw-W":
        p = np.exp(par["A0"]) * _powx(np.maximum(w, 1.0), par["alpha"])
    elif model == "exp-P":
        p = np.exp(par["A0"]) * np.exp(-np.asarray(t, dtype=float) / par["tau"])
    elif model == "plaw-P,W":
        p = np.exp(par["A0"] - par["G0"]) * _powx(np.maximum(t, 1.0), par["alpha"]) \
            * _powx(np.maximum(w, 1.0), par["gamma"]) / np.exp(par["G0"])
    else:
        raise ValueError(model)
    return np.clip(p, *CLIP)


# ----------------------------------------------------- evaluation/boot -------
def _logloss(runs: list[dict], p_all: np.ndarray, ref: np.ndarray | None,
             eps: float = 0.05) -> np.ndarray:
    """Per-run total log-loss.  With `ref` the trial-wise defensive mixture
    q = (1-eps) p + eps p_ref is used (pre-registered, eps = 0.05), so an
    over-confident wrong tail cannot dominate and a correct model is barely
    affected."""
    if ref is not None:
        p_all = (1 - eps) * p_all + eps * ref
    p_all = np.clip(p_all, *PNULL)
    y = np.concatenate([r["y"] for r in runs])
    ll = np.where(y > 0, np.log(p_all), np.log1p(-p_all))
    cuts = np.cumsum([0] + [r["T"] for r in runs])
    return np.array([ll[cuts[i]:cuts[i + 1]].sum() for i in range(len(runs))])


def compare(train: list[dict], test: list[dict], B: int = 4000, seed: int = 7) -> dict:
    tr = stack(train)
    te = {"t": np.concatenate([r["t"] for r in test]),
          "w": np.concatenate([r["w"] for r in test])}
    fitted = {m: fit_model(m, tr) for m in MODELS}
    pconst = predict(fitted["const"], te["t"], te["w"], "const")
    tot = {m: _logloss(test, predict(fitted[m], te["t"], te["w"], m),
                       None if m == "const" else pconst) for m in MODELS}
    N = float(sum(r["T"] for r in test))
    n = len(test)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(B, n))
    Ns = np.array([r["T"] for r in test], float)[idx].sum(axis=1)
    out = {"n_test_trials": int(N), "n_test_events": int(sum(r["y"].sum() for r in test)),
           "n_train_trials": int(sum(r["T"] for r in train)),
           "n_train_events": int(sum(r["y"].sum() for r in train)),
           "train_seeds": [r["seed"] for r in train], "test_seeds": [r["seed"] for r in test],
           "models": {}, "contrasts": {},
           "pars": {m: {k: (v.tolist() if isinstance(v, np.ndarray) else v)
                        for k, v in fitted[m].items()} for m in MODELS}}
    base = tot["const"]
    for m in MODELS:
        d = tot[m] - base
        bs = d[idx].sum(axis=1) / Ns
        out["models"][m] = {"logloss": float(tot[m].sum() / N),
                            "delta": float(d.sum() / N),
                            "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                            "runs_better": float(np.mean(d < 0))}
    pairs = [("w", "t"), ("w", "plaw-P"), ("w", "exp-P"), ("t,w", "t"),
             ("t,w", "plaw-P"), ("plaw-P", "t"), ("plaw-W", "w"), ("t", "const"),
             ("plaw-P", "const"), ("exp-P", "const"), ("plaw-P,W", "plaw-P")]
    for a, b in pairs:
        d = tot[a] - tot[b]
        bs = d[idx].sum(axis=1) / Ns
        out["contrasts"][f"{a} - {b}"] = {
            "delta": float(d.sum() / N),
            "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
            "runs_better": float(np.mean(d < 0))}
    return out


def hazard_table(runs: list[dict], var: str, K: int = K_BIN) -> dict:
    st = stack(runs)
    b = exp2_bin(st[var], K)
    m = np.bincount(b, minlength=K).astype(int)
    s = np.bincount(b, weights=st["y"], minlength=K).astype(int)
    rate = np.where(m > 0, s / np.maximum(m, 1), np.nan)
    boot = np.empty((2000, K))
    rng = np.random.default_rng(11)
    n = len(runs)
    for i in range(2000):
        sub = stack([runs[j] for j in rng.integers(0, n, n)])
        bb = exp2_bin(sub[var], K)
        mm = np.bincount(bb, minlength=K).astype(float)
        ss = np.bincount(bb, weights=sub["y"], minlength=K)
        boot[i] = np.where(mm > 0, ss / np.maximum(mm, 1), np.nan)
    return {"at_risk": m.tolist(), "events": s.tolist(),
            "rate": [None if np.isnan(x) else float(x) for x in rate],
            "ci_lo": [None if np.isnan(x) else float(x) for x in np.nanpercentile(boot, 2.5, axis=0)],
            "ci_hi": [None if np.isnan(x) else float(x) for x in np.nanpercentile(boot, 97.5, axis=0)]}


# --------------------------------------------------------------- selftest ---
def _sim(kind: str, n_runs: int, T: int, rng: np.random.Generator) -> list[dict]:
    """Simulated runs with known causal structure.

    iid    : wait after each improvement ~ Geometric(1/300) (memoryless)
    aging  : P(wait = L) ∝ prod_{j=1..L-1}(1 - 1/(30+j)) * 1/(30+L), i.e. the
             per-trial hazard at causal age w is 1/(30+w) (decreasing hazard:
             age IS a state variable); the age-counter resets after an event.
    """
    runs = []
    for s in range(n_runs):
        imp = np.zeros(T, dtype=int)
        row = np.random.default_rng(10_000 + s)
        t = 1
        while t <= T:
            u = row.random()
            if kind == "iid":
                wait = 1 + int(-math.log(u) / (1 / 300.0))
            elif kind == "aging":
                wait, acc = 1, 0.0
                while True:
                    acc += -math.log1p(-1.0 / (30.0 + wait))
                    if acc >= -math.log(u) or t + wait > T:
                        break
                    wait += 1
            else:
                raise ValueError(kind)
            nxt = t + wait
            if nxt <= T:
                imp[nxt - 1] = 1
            t = nxt
        tt = np.arange(1, T + 1)
        w = np.empty(T, dtype=int)
        last = 0
        for i in range(T):
            w[i] = (i + 1) - last
            if imp[i]:
                last = i + 1
        runs.append({"seed": s, "T": T, "t": tt, "w": w, "y": imp,
                     "cost": -np.cumsum(imp).astype(float), "time": tt.astype(float)})
    return runs


def selftest() -> int:
    ok = True
    rng = np.random.default_rng(3)
    for kind, expect_age in (("aging", True), ("iid", False)):
        runs = _sim(kind, 40, 2000, rng)
        res = compare(runs[:20], runs[20:], B=500)
        c = res["contrasts"]["w - plaw-P"]
        c2 = res["contrasts"]["w - t"]
        print(f"[sim {kind}] LL const={res['models']['const']['logloss']:.5f} "
              f"t {res['models']['t']['logloss']:.5f} w {res['models']['w']['logloss']:.5f} "
              f"plaw-P {res['models']['plaw-P']['logloss']:.5f} exp-P {res['models']['exp-P']['logloss']:.5f}")
        print(f"          w-t {c2['delta']:+.5f} [{c2['ci'][0]:+.5f},{c2['ci'][1]:+.5f}]   "
              f"w-plawP {c['delta']:+.5f} [{c['ci'][0]:+.5f},{c['ci'][1]:+.5f}]")
        if expect_age:
            good = c["ci"][1] < 0 and c2["ci"][1] < 0
            print(f"          aging truth -> age model must beat both controls: {'PASS' if good else 'FAIL'}")
        else:
            good = c["ci"][0] <= 0 <= c["ci"][1]
            print(f"          memoryless truth -> no significant age gain over plaw-P: "
                  f"{'PASS' if good else 'FAIL'}")
        ok &= good
    print("selftest", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", nargs="*", default=["pr2392", "c1k", "u1k"])
    ap.add_argument("--out", default=str(DATA / "hazard_causal2.json"))
    ap.add_argument("--boot", type=int, default=4000)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    res = {"models": MODELS, "boot": a.boot, "cells": {}}
    for inst in a.cells:
        runs = None
        for tag, i2 in CELLS[inst]:
            rr = load_runs(tag, i2)
            if rr:
                runs, used = rr, tag
                break
        if not runs:
            print(f"[skip] {inst}: no valid logs")
            continue
        seeds = sorted(r["seed"] for r in runs)
        half = len(seeds) // 2
        train = [r for r in runs if r["seed"] <= seeds[half - 1]]
        test = [r for r in runs if r["seed"] > seeds[half - 1]]
        c = compare(train, test, B=a.boot)
        c["tag"] = used
        c["n_runs"] = len(runs)
        c["T"] = sorted({r["T"] for r in runs})[0]
        c["events_per_run"] = [int(r["y"].sum()) for r in runs]
        c["hazard_t"] = hazard_table(runs, "t")
        c["hazard_w"] = hazard_table(runs, "w")
        res["cells"][inst] = c
        print(f"\n=== {inst} [{used}]  runs={len(runs)} T={c['T']} "
              f"train seeds {c['train_seeds']} -> held-out {c['test_seeds']} "
              f"({c['n_test_trials']} trials, {c['n_test_events']} events)")
        print(f"  {'model':9s} {'logloss':>9s} {'Δ vs const':>11s} {'CI95':>22s}")
        for m in MODELS:
            e = c["models"][m]
            print(f"  {m:9s} {e['logloss']:9.5f} {e['delta']:+11.5f} "
                  f"[{e['ci'][0]:+.5f},{e['ci'][1]:+.5f}]")
        for k, e in c["contrasts"].items():
            print(f"    {k:16s} {e['delta']:+.5f} [{e['ci'][0]:+.5f},{e['ci'][1]:+.5f}]")
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(f"\nwrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
