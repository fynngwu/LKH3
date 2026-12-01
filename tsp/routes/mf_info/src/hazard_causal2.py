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
        w = causal_age(imp)
        runs.append({"seed": int(log.parent.name[4:]), "T": T, "t": t, "w": w,
                     "y": imp, "cost": np.asarray(r["cost"], dtype=float),
                     "time": np.asarray(r["time"], dtype=float), "path": str(log)})
    return runs


def causal_age(imp: np.ndarray) -> np.ndarray:
    """w_t = number of completed consecutive non-improving trials immediately
    BEFORE trial t; w_t = 0 when trial t improves (the event happens at age 0).

    Discrete-time hazard convention: h(w) = P(I_t = 1 | w_t = w), so the
    at-risk set of age w is {t : w_t = w} and the event at w is I_t = 1 with
    w_t = w.  A 1-based age (w = t - tau_last) counts the age of an event as
    one MORE than the age at which it became due, and is not the hazard clock.
    """
    imp = np.asarray(imp, dtype=int)
    T = len(imp)
    w = np.empty(T, dtype=int)
    age = 0
    for i in range(T):
        w[i] = age
        age = 0 if imp[i] else age + 1
    return w


def exp2_bin(x, K: int = K_BIN) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return np.minimum(np.floor(np.log2(np.maximum(x, 1.0))), K - 1).astype(int)


def age_bin(w, K: int = K_BIN) -> np.ndarray:
    """Dyadic age bin: ages 0 and 1 -> 0, [2,4) -> 1, [4,8) -> 2, ..."""
    return exp2_bin(np.asarray(w, dtype=float) + 1.0, K)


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


def _profile_nll(t, u, yv, base, sign, slope):
    """Min over b0 of the binomial NLL at a fixed slope (1-D Newton on b0)."""
    b = math.log(max(yv.sum(), 0.5) / len(yv))
    for _ in range(80):
        e = b + sign * slope * base
        P = 0.5 * (1.0 + np.tanh(0.5 * e))
        g = (yv - P).sum()
        h = max((P * (1 - P)).sum(), 1e-12)
        st = max(min(g / h, 5.0), -5.0)
        b += st
        if abs(st) < 1e-11:
            break
    e = b + sign * slope * base
    return -(yv * e - np.logaddexp(0.0, e)).sum(), b


def _mle_poisson(x: np.ndarray, y: np.ndarray, model: str) -> dict:
    """Binomial (= Poisson) MLE of a smooth hazard law on a clock x >= 0.

        plaw : p(u) = A0 * (u / (T/2))^-alpha,        u = x / T
        exp  : p(u) = A0 * exp(-x / tau),            tau = T / kappa

    Profile likelihood: a global grid over the slope (11 points over
    [0, 2] for a power law; a log grid for 1/tau), then golden refinement,
    with b0 profiled out by 1-D Newton at each slope.  A one-start Newton is
    NOT used: on real traces the likelihood is multimodal and 1-start Newton
    converges to a boundary (slope -> 2) optimum.
    """
    t = np.asarray(x, dtype=float)
    yv = np.asarray(y, dtype=float)
    # clock is shifted so that the FIRST trial carries u = 1 (log u = 0):
    # a power law in u is the same law in u - c for any c, and P(iid event at
    # the first trial) ~ 1 must stay inside the curve's range (it is ~ 0.26-1
    # in real cells), while u -> 0 would put it below p(u_min) by an unbounded
    # amount.  T is the count of clock values.
    t = t - float(t.min()) + 1.0
    T = float(len(t))
    u = t / T
    if model == "plaw":
        base = -np.log(np.maximum(u, 1e-12))
        sign = 1.0
        grid = np.linspace(0.0, 2.0, 11)
    else:
        # exp: p = A0 exp(-x / tau).  A grid in x/tau (0.1 .. 50) is equivalent
        # and keeps the fit scale-free (a grid in 1/tau at T ~ 1e3 cannot
        # resolve tau above ~ T/10).
        base = u
        sign = -1.0
        grid = np.logspace(math.log10(0.1), math.log10(50.0), 21)

    vals = [(_profile_nll(t, u, yv, base, sign, g)[0], g) for g in grid]
    k = int(np.argmin([v[0] for v in vals]))
    lo = grid[max(k - 1, 0)]
    hi = grid[min(k + 1, len(grid) - 1)]
    phi = (math.sqrt(5.0) - 1.0) / 2.0
    a, b_ = lo, hi
    c, d = b_ - phi * (b_ - a), a + phi * (b_ - a)
    fc, fd = _profile_nll(t, u, yv, base, sign, c)[0], _profile_nll(t, u, yv, base, sign, d)[0]
    for _ in range(60):
        if fc < fd:
            b_, d, fd = d, c, fc
            c = b_ - phi * (b_ - a)
            fc = _profile_nll(t, u, yv, base, sign, c)[0]
        else:
            a, c, fc = c, d, fd
            d = a + phi * (b_ - a)
            fd = _profile_nll(t, u, yv, base, sign, d)[0]
    sl = 0.5 * (a + b_)
    nll, b0 = _profile_nll(t, u, yv, base, sign, sl)
    sl = float(max(sl, 0.0))
    out = {"slope": sl, "nll": float(nll), "eta": model, "X": float(T),
           "x_span": float(t.max())}
    if model == "plaw":
        out["alpha"] = sl
        out["A0"] = float(math.exp(b0 - sl * math.log(2.0)))
    else:
        # slope was refined on the u = x/T scale (grid 0.1..50), so
        # tau = T / slope;  the grid's upper end means "no decay resolved".
        out["A0"] = float(math.exp(b0))
        out["kappac"] = float(sl)
        out["tau"] = float(t.max() / max(sl, 1e-9))
        out["tau_at_grid_end"] = bool(sl > 45.0)
    out["b0"] = float(b0)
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
        return {"pw": _cat_rates(age_bin(w), y, K_BIN)}
    if model == "t,w":
        return {"pt": _cat_rates(exp2_bin(t), y, K_BIN),
                "pw": _cat_rates(age_bin(w), y, K_BIN),
                "const": float(np.clip((y.sum() + 0.5) / (len(y) + 1.0), *CLIP))}
    if model == "plaw-P":
        f = _mle_poisson(t, y, "plaw")
        return {"A0": f["A0"], "alpha": f["alpha"], "Tref": float(t.max()) + 1.0}
    if model == "plaw-W":
        f = _mle_poisson(w, y, "plaw")
        return {"A0": f["A0"], "alpha": f["alpha"], "Tref": float(w.max()) + 1.0}
    if model == "exp-P":
        f = _mle_poisson(t, y, "exp")
        return {"A0": f["A0"], "tau": f["tau"], "kappac": f["kappac"]}
    if model == "plaw-P,W":
        ft = _mle_poisson(t, y, "plaw")
        fw = _mle_poisson(w, y, "plaw")
        return {"A0": ft["A0"], "alpha": ft["alpha"], "G0": fw["A0"], "gamma": fw["alpha"],
                "TrefT": float(t.max()) + 1.0, "TrefW": float(w.max()) + 1.0}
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
    bt, bw = exp2_bin(t), age_bin(w)
    if model == "const":
        p = np.full(len(t), par["const"])
    elif model == "t":
        p = par["pt"][bt]
    elif model == "w":
        p = par["pw"][bw]
    elif model == "t,w":
        p = np.clip(par["pt"][bt] * par["pw"][bw] / par["const"], *CLIP)
    elif model == "plaw-P":
        p = par["A0"] * _powx(np.maximum(t, 1e-9) * 2.0 / par["Tref"], par["alpha"])
    elif model == "plaw-W":
        p = par["A0"] * _powx((np.maximum(w, 0.0) + 1.0) * 2.0 / par["Tref"], par["alpha"])
    elif model == "exp-P":
        # fit was p = A0 exp(-kappa u), u = (x - min x + 1)/len, so on the raw
        # clock p(x) = A0 exp(-kappa (x - min x) / (tau * kappa)) = A0 exp(-dx/tau)
        tt = np.asarray(t, dtype=float)
        p = par["A0"] * np.exp(-(tt - tt.min()) / par["tau"])
    elif model == "plaw-P,W":
        p = par["A0"] * _powx(np.maximum(t, 1e-9) * 2.0 / par["TrefT"], par["alpha"]) \
            * _powx((np.maximum(w, 0.0) + 1.0) * 2.0 / par["TrefW"], par["gamma"])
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
    b = age_bin(st[var], K) if var == "w" else exp2_bin(st[var], K)
    m = np.bincount(b, minlength=K).astype(int)
    s = np.bincount(b, weights=st["y"], minlength=K).astype(int)
    rate = np.where(m > 0, s / np.maximum(m, 1), np.nan)
    boot = np.empty((2000, K))
    rng = np.random.default_rng(11)
    n = len(runs)
    for i in range(2000):
        sub = stack([runs[j] for j in rng.integers(0, n, n)])
        bb = age_bin(sub[var], K) if var == "w" else exp2_bin(sub[var], K)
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
        w = causal_age(imp)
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
        print(f"  {'model':9s} {'logloss':>10s} {'d vs const':>11s} {'CI95':>22s}")
        for m in MODELS:
            e = c["models"][m]
            print(f"  {m:9s} {e['logloss']:10.6f} {e['delta']:+11.6f} "
                  f"[{e['ci'][0]:+.5f},{e['ci'][1]:+.5f}]")
        for k, e in c["contrasts"].items():
            print(f"    {k:16s} {e['delta']:+.5f} [{e['ci'][0]:+.5f},{e['ci'][1]:+.5f}]")
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(f"\nwrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
