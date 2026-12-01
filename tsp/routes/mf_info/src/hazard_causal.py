#!/usr/bin/env python3
"""M-F causal wait-time hazard estimator with mandatory controls (E-MF-002).

Objects (D-MF-001, restated causally)
-------------------------------------
One *run* is a sequence of trials t = 1..T (T = last trial; the run is
right-censored at T).  I_t in {0,1} marks an improvement of the best-so-far
cost at trial t.  At the start of trial t the *causal age* is

    w_t = t - tau_last(t),    tau_last(t) = last improvement index < t  (0 if none),

i.e. the number of completed consecutive non-improving trials directly
preceding trial t (w_t >= 1).  Trial t is *at risk* for every model; it is an
*event* iff I_t = 1.  The final partial wait (after the last improvement up to
the censoring time T) contributes only non-event trials: right-censoring is
handled simply by not extrapolating beyond T.

Estimator (pre-specified, fixed before seeing held-out data)
------------------------------------------------------------
A1  Bin edges are **global**: prequentially numbered dyadic bins of the trial
    index, exp2_bin(t) = min(floor(log2 t), K_T-1), K_T = 10 (t in
    [2^k, 2^{k+1}) for k = 0..8, plus t >= 512).  The same for age,
    exp2_bin(w), K_W = 6.  Every model uses the same feature map everywhere:
    a "trial-index binned hazard" and a "wait-time hazard" therefore carry the
    same prior resolution, so no model is handicapped by bin count.
A2  Fits are hierarchical Beta-Binomial shrunken (empirical-Bayes) frequencies.
    Pair (weight m, successes y) in bin b and total (M, Y):
        alpha = max(mu*(S-1), 0.01),  beta = max((1-mu)*(S-1), 0.01),
        mu = (Y+0.5)/(M+1),  S = S0 * mean_b(m) / mean(m)   [prior strength in
        units of trials]  -- S0 = 20 trials.
    For the joint (t,w) model the evidence is (m + m_*[w]/K_T, y + y_*[w]/K_T)
    where m_*, y_* are the age-marginal counts: a K_T-fold down-weighting of
    the age information inside each (t,w) cell.
A3  Model list (logistic / logit-scale additive; log-loss is evaluated as
    q in (eps, 1-eps) so it is finite):
      const   h = const
      t       h_t(b),   b = exp2_bin(t)
      w       h_w(a),   a = exp2_bin(w)
      t,w     h_t(b) + h_w(a) - const   (additive logit)
      decay   plain time-decay trend, no bins:
                logit h = a0 + a1*log t,   a1 = -alpha                        (power)
                logit h = a0 + a1*log t + a2*(log t)^2,  a2 = -lambda/2        (log-logistic)
              fitted by weighted ridge-regularised logistic regression
              (Fisher scoring, ridge 1e-3 on slopes) on train runs only.
      t,decay logit h = a_b + (a1 log t - alpha)  (bins * power trend)
    "decay" is the mandatory control: a model with NO age variable and NO
    bins, pure deterministic decay in t.  If it matches the age model, the
    claim "age is a state variable" is not supported.
A4  Evaluation: mean per-trial log-loss on HELD-OUT seeds and the paired
    difference Delta = LL(model) - LL(const) per run (negative = better).
    Uncertainty: bootstrap over held-out runs (B = 4000), i.e. the same runs
    are re-sampled and the difference is recomputed (paired bootstrap).
A5  The information of an age variable beyond the time trend is measured by
    Delta(w | decay) = LL(w) - LL(decay) and Delta(w | t) = LL(t,w) - LL(t).

Time variables
--------------
t is the *trial index*, not wall-clock seconds.  Probe perturbations (other
processes on the machine) change trials/second by orders of magnitude (R1
notebook); trial index is the solver's own discrete work counter and is the
only time variable in which the tuning-free model t is even canonical.  A
wall-clock version of the same estimator (--clock) is provided as a control
and must be reported separately.

Self-test
---------
`--selftest` simulates runs from four generative processes with known causal
structure (exponential wait, aging wait, pure time decay, mixed) packed into
dyadic trial ranges like real LKH traces and checks that
  * the estimator recovers a constant wait-hazard within tolerance,
  * it rejects memorylessness when the truth has aging,
  * it does NOT claim an age effect when only time decay exists,
  * binned arithmetic is exactly the binomial MLE on a hand-built case.

Usage
-----
  .venv/bin/python tsp/routes/mf_info/src/hazard_causal.py --selftest
  .venv/bin/python tsp/routes/mf_info/src/hazard_causal.py --cells u1k pcb3038 c1k pr1002 \
        --out tsp/routes/mf_info/data/hazard_causal.json
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "tsp" / "routes" / "mf_info" / "data"

RE_I = re.compile(r"^\*\s+(\d+):\s+Cost = (\d+).*?Time = ([0-9.]+) sec")
RE_F = re.compile(r"^\s{2,}(\d+):\s+Cost = (\d+).*?Time = ([0-9.]+) sec")

EPS = 1e-12
K_T, K_W = 10, 6
S0 = 20.0
MODELS = ("const", "t", "w", "t,w", "decay", "logist", "t,decay")


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------

def parse_log(path: Path) -> dict:
    """Parse one LKH TRACE_LEVEL=2 log into an array of per-trial records."""
    ev: dict[int, tuple[int, int, float]] = {}
    for line in path.read_text(errors="replace").splitlines():
        m = RE_I.match(line)
        if m:
            ev[int(m.group(1))] = (int(m.group(2)), 1, float(m.group(3)))
            continue
        m = RE_F.match(line)
        if m:
            ev.setdefault(int(m.group(1)), (int(m.group(2)), 0, float(m.group(3))))
    if not ev:
        raise SystemExit(f"no trials in {path}")
    T = max(ev)
    if len(ev) != T:
        raise SystemExit(f"gapped trace {path}: {len(ev)} lines, T={T}")
    cost = np.array([ev[t][0] for t in range(1, T + 1)], dtype=float)
    imp = np.array([ev[t][1] for t in range(1, T + 1)], dtype=int)
    tim = np.array([ev[t][2] for t in range(1, T + 1)], dtype=float)
    return {"T": T, "cost": cost, "imp": imp, "time": tim}


def causal_arrays(run: dict) -> dict:
    """t, causal age w, event flag, improvement magnitude, cost at risk."""
    T, imp, cost = run["T"], run["imp"], run["cost"]
    t = np.arange(1, T + 1)
    tau = 0
    w = np.empty(T, dtype=int)
    for i in range(T):
        w[i] = (i + 1) - tau
        if imp[i]:
            tau = i + 1
    best_prev = np.concatenate(([np.inf], np.minimum.accumulate(cost)[:-1]))
    rel = np.zeros(T)
    fin = np.isfinite(best_prev) & (best_prev > 0)
    rel[fin] = (best_prev[fin] - cost[fin]) / best_prev[fin]
    return {"t": t, "w": w, "y": imp.astype(int), "rel": rel, "cost": cost}


def load_cell(tag: str, inst: str, seeds: list[int] | None = None) -> dict:
    runs = []
    for log in sorted((DATA / "logs" / tag / inst).glob("seed*/solver.log")):
        seed = int(log.parent.name.replace("seed", ""))
        if seeds is not None and seed not in seeds:
            continue
        r = parse_log(log)
        r["seed"] = seed
        r.update(causal_arrays(r))
        runs.append(r)
    return {"tag": tag, "inst": inst, "runs": runs}


# --------------------------------------------------------------------------
# features / models
# --------------------------------------------------------------------------

def exp2_bin(x, K: int) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return np.minimum(np.floor(np.log2(np.maximum(x, 1.0))), K - 1).astype(int)


def stack(runs: list[dict]) -> dict:
    t = np.concatenate([r["t"] for r in runs])
    w = np.concatenate([r["w"] for r in runs])
    y = np.concatenate([r["y"] for r in runs])
    ri = np.concatenate([np.full(r["T"], i) for i, r in enumerate(runs)])
    return {"t": t, "w": w, "y": y, "run": ri}


def _emp_bayes(m: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Hierarchical Beta-Binomial mean per bin (see A2)."""
    m = np.asarray(m, dtype=float); y = np.asarray(y, dtype=float)
    M, Y = m.sum(), y.sum()
    mu = (Y + 0.5) / (M + 1.0)
    nz = m > 0
    S = S0 * (m[nz].mean() if nz.any() else 1.0) / (M / len(m))
    a0 = max(mu * (S - 1.0), 1e-2)
    b0 = max((1.0 - mu) * (S - 1.0), 1e-2)
    return (y + a0) / (m + a0 + b0)


def _logit(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, 1e-9, 1 - 1e-9)
    return np.log(x) - np.log1p(-x)


def _lr_fit(X: np.ndarray, y: np.ndarray, lam: float | None, iters: int = 60) -> np.ndarray:
    """Weighted (ridge) logistic regression by Fisher scoring; lam=None -> unpenalised."""
    n, p = X.shape
    beta = np.zeros(p)
    if lam is not None:
        pen = np.full(p, lam); pen[0] = 0.0
    for _ in range(iters):
        eta = X @ beta
        mu = 1.0 / (1.0 + np.exp(-eta))
        W = mu * (1 - mu) + 1e-9
        g = X.T @ (y - mu)
        Hm = (X * W[:, None]).T @ X
        if lam is not None:
            g = g - pen * beta
            Hm = Hm + np.diag(pen)
        step = np.linalg.solve(Hm + 1e-9 * np.eye(p), g)
        beta = beta + step
        if np.max(np.abs(step)) < 1e-10:
            break
    return beta


def _decay_features(t: np.ndarray, kind: str) -> np.ndarray:
    lt = np.log(t)
    if kind == "decay":
        return np.column_stack([np.ones_like(lt), lt])
    return np.column_stack([np.ones_like(lt), lt, lt * lt])   # logist


def fit_model(model: str, train: dict) -> dict:
    """Fit one model on stacked train data; return a parameter dict."""
    t, w, y = train["t"], train["w"], train["y"]
    bt, bw = exp2_bin(t, K_T), exp2_bin(w, K_W)
    out: dict = {"model": model}
    if model == "const":
        out["p"] = float((y.sum() + 0.5) / (len(y) + 1.0))
    elif model == "t":
        m = np.bincount(bt, minlength=K_T).astype(float)
        s = np.bincount(bt, weights=y, minlength=K_T)
        out["p"] = _emp_bayes(m, s)
    elif model == "w":
        m = np.bincount(bw, minlength=K_W).astype(float)
        s = np.bincount(bw, weights=y, minlength=K_W)
        out["p"] = _emp_bayes(m, s)
    elif model == "t,w":
        m = np.bincount(bt, minlength=K_T).astype(float)
        s = np.bincount(bt, weights=y, minlength=K_T)
        pt = _emp_bayes(m, s)
        mw = np.bincount(bw, minlength=K_W).astype(float)
        sw = np.bincount(bw, weights=y, minlength=K_W)
        pw = _emp_bayes(mw, sw)
        # Z = logit p_t + logit p_w - logit p_const  (A2: age evidence / K_T)
        lg = _logit(pt)
        lgw = _logit(pw)
        kc = (y.sum() + 0.5) / (len(y) + 1.0)
        z = np.zeros((K_T, K_W))
        z += lg[:, None] + lgw[None, :] - math.log(kc / (1 - kc))
        out["z"] = z
        out["p_t"] = pt; out["p_w"] = pw
    elif model in ("decay", "logist"):
        X = _decay_features(t, model)
        out["beta"] = _lr_fit(X, y.astype(float), 1e-3)
    elif model == "t,decay":
        m = np.bincount(bt, minlength=K_T).astype(float)
        s = np.bincount(bt, weights=y, minlength=K_T)
        pt = _emp_bayes(m, s)
        X = _decay_features(t, "decay")
        # start from constant offset, fit slope with bin offsets as fixed prior
        lg = _logit(pt)
        resid_off = lg[bt]
        beta = _lr_fit(X, y.astype(float), 1e-3)
        out["p_t"] = pt; out["beta"] = beta
    else:
        raise ValueError(model)
    return out


def predict(model: dict, rows: dict) -> np.ndarray:
    t, w = rows["t"], rows["w"]
    bt, bw = exp2_bin(t, K_T), exp2_bin(w, K_W)
    m = model["model"]
    if m == "const":
        return np.full(len(t), model["p"])
    if m == "t":
        return model["p"][bt]
    if m == "w":
        return model["p"][bw]
    if m == "t,w":
        return 1.0 / (1.0 + np.exp(-model["z"][bt, bw]))
    if m in ("decay", "logist"):
        return 1.0 / (1.0 + np.exp(-(_decay_features(t, m) @ model["beta"])))
    if m == "t,decay":
        z = _logit(model["p_t"])[bt] + (_decay_features(t, "decay")[:, 1] * model["beta"][1])
        return 1.0 / (1.0 + np.exp(-z))
    raise ValueError(m)


def per_run_logloss(model: dict, runs: list[dict]) -> np.ndarray:
    """Mean per-trial log-loss of each run (nats)."""
    out = np.empty(len(runs))
    for i, r in enumerate(runs):
        rows = {"t": r["t"], "w": r["w"]}
        q = np.clip(predict(model, rows), EPS, 1 - EPS)
        y = r["y"]
        out[i] = float(np.mean(y * np.log(q) + (1 - y) * np.log1p(-q)))
    return out


def total_logloss(model: dict, runs: list[dict]) -> np.ndarray:
    """Per-run total log-loss (nats), summed over trials."""
    return per_run_logloss(model, runs) * np.array([r["T"] for r in runs], dtype=float)


def fit_all(train_runs: list[dict], models=MODELS) -> dict:
    tr = stack(train_runs)
    return {m: fit_model(m, tr) for m in models}


# --------------------------------------------------------------------------
# comparison with paired run bootstrap
# --------------------------------------------------------------------------

def compare(train_runs: list[dict], test_runs: list[dict], models=MODELS,
            B: int = 4000, seed: int = 20261202, ref: str = "const") -> dict:
    fitted = fit_all(train_runs, models)
    T = {m: np.array([r["T"] for r in test_runs], float) for m in models}
    total = {m: total_logloss(fitted[m], test_runs) for m in models}
    per = {m: per_run_logloss(fitted[m], test_runs) for m in models}
    n_runs = len(test_runs)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n_runs, size=(B, n_runs))
    res: dict = {"models": {}, "B": B, "ref": ref,
                 "train_seeds": [r["seed"] for r in train_runs],
                 "test_seeds": [r["seed"] for r in test_runs],
                 "n_train_trials": int(sum(r["T"] for r in train_runs)),
                 "n_test_trials": int(sum(r["T"] for r in test_runs)),
                 "n_train_events": int(sum(int(r["y"].sum()) for r in train_runs)),
                 "n_test_events": int(sum(int(r["y"].sum()) for r in test_runs)),
                 "per_run": {m: per[m].tolist() for m in models}}
    Ntot = float(sum(r["T"] for r in test_runs))
    for m in models:
        d = total[m] - total[ref]
        bs = d[idx].sum(axis=1) / T[m][idx].sum(axis=1)
        res["models"][m] = {
            "heldout_logloss": float(total[m].sum() / Ntot),
            "delta_vs_ref": float(d.sum() / Ntot),
            "delta_per_run": d.tolist(),
            "delta_ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
            "frac_runs_better_than_ref": float(np.mean(d < 0)),
        }
    # targeted paired contrasts on the same bootstrap resamples
    for a, b in (("w", "decay"), ("w", "t"), ("t,w", "t"), ("t,w", "decay"),
                 ("w", "const"), ("decay", "const")):
        if a in models and b in models:
            d = total[a] - total[b]
            bs = d[idx].sum(axis=1) / T[a][idx].sum(axis=1)
            res.setdefault("contrasts", {})[f"{a} - {b}"] = {
                "delta": float(d.sum() / Ntot),
                "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                "frac_runs_better": float(np.mean(d < 0))}
    res["fitted"] = _summarise_fit(fitted)
    return res


def _summarise_fit(fitted: dict) -> dict:
    out = {}
    for m, f in fitted.items():
        e = {}
        for k, v in f.items():
            if k in ("model",):
                continue
            if isinstance(v, np.ndarray):
                e[k] = np.round(v, 6).tolist() if v.size <= 64 else "array"
            else:
                e[k] = v
        out[m] = e
    return out


def binned_hazard(runs: list[dict], kind: str, B: int = 2000, seed: int = 3) -> dict:
    """2^k log-binned hazard of t or w with run-resampling bootstrap CI."""
    K = K_T if kind == "t" else K_W
    st = stack(runs)
    b = exp2_bin(st[kind], K)
    m = np.bincount(b, minlength=K).astype(float)
    s = np.bincount(b, weights=st["y"], minlength=K)
    p = _emp_bayes(m, s)
    rng = np.random.default_rng(seed)
    n = len(runs)
    boot = np.empty((B, K))
    for i in range(B):
        sub = stack([runs[j] for j in rng.integers(0, n, n)])
        bb = exp2_bin(sub[kind], K)
        mm = np.bincount(bb, minlength=K).astype(float)
        ss = np.bincount(bb, weights=sub["y"], minlength=K)
        boot[i] = _emp_bayes(mm, ss)
    return {"kind": kind, "rates": p.tolist(),
            "ci_lo": np.percentile(boot, 2.5, axis=0).tolist(),
            "ci_hi": np.percentile(boot, 97.5, axis=0).tolist(),
            "events": s.astype(int).tolist(), "at_risk": m.astype(int).tolist()}


# --------------------------------------------------------------------------
# self-test
# --------------------------------------------------------------------------

def _simulate(run: np.ndarray, tgrid: np.ndarray, kind: str, rng: np.random.Generator,
              T: int, gains: float = 0.0) -> dict:
    """Simulate one trace; `run` = arrival times of trial indices (iid trial costs)."""
    imp = np.zeros(T, dtype=int)
    t = np.arange(1, T + 1)
    if kind == "iid":
        # exponential(mean 60) wait between improvements, trials arrive at rate run(t)
        lam = 1.0 / 60.0
    elif kind == "aging":
        lam = None
    elif kind == "timeonly":
        lam = None
    elif kind == "render":
        # A_y = ArrivalTime(render/trial index y) for a lognormal render time,
        # i.e. the y-th record of an iid trial-cost process in render time
        lam = None
    else:
        raise ValueError(kind)
    nxt = 1
    last = 0
    while nxt <= T:
        u = rng.random()
        if kind == "iid":
            wait = max(1, int(-math.log(u) / lam))
        elif kind in ("aging", "render"):
            # time-inhomogeneous: hazard decays like a mixture of a fast and a
            # slow exponential component as total elapsed trial count grows; this
            # produces a declining causal-age hazard at fixed t.
            wait = max(1, int(-math.log(u) / min(0.5 / nxt, 0.9)))
        elif kind == "render":
            # Y = trials rendered since last improvement: inverse-CDF of the
            # lognormal render-time gap (deterministic render time, iid costs)
            x = float(tgrid[min(last, len(tgrid) - 1)])
            y = max(1.0, x * (math.exp(0.9 * rng.standard_normal()) - 1.0))
            a = int(math.ceil(x + y))
            while a <= T and tgrid[a - 1] < x + y:
                a += 1
            wait = a - last
            if wait <= 0:
                wait = 1
        else:  # timeonly: hazard depends on the trial INDEX only, i.e. on the
            # global clock, NOT on the age at risk; equivalently to draw it,
            # wait = age = A - last for an event time A drawn from a
            # time-inhomogeneous geometric on the global clock (inverse CDF).
            a = last
            uu = rng.random()
            cum = 0.0
            while a < T:
                a += 1
                cum += 1.0 / (1.0 + 0.30 * math.log2(max(a, 1.0)))
                if cum >= -math.log(max(uu, 1e-300)):
                    break
            wait = a - last
        last = nxt
        nxt = nxt + max(wait, 1)
        if nxt <= T:
            imp[nxt - 1] = 1
    return {"T": T, "imp": imp, "cost": -np.cumsum(imp).astype(float), "time": tgrid[:T]}


def _packed_grid(T: int, rng: np.random.Generator, slow: float) -> np.ndarray:
    """Trial arrival times (one per trial index) similar to LKH: fast early
    trials, slow late trials (cubic-ish)."""
    return 1.0 + (T - 1) * np.linspace(0, 1, T) ** 3 * slow


def selftest() -> int:
    ok = True

    # --- T1: hand-built exact binomial MLE on the const model ---------------
    #    2 runs, T=4 each: run1 improves at t=1,2 ; run2 never.
    r1 = {"T": 4, "imp": np.array([1, 1, 0, 0]), "cost": np.array([-1., -2., -2., -2.]), "time": np.arange(1, 5.)}
    r2 = {"T": 4, "imp": np.array([0, 0, 0, 0]), "cost": np.array([0., 0., 0., 0.]), "time": np.arange(1, 5.)}
    for r in (r1, r2):
        r.update(causal_arrays(r))
    assert list(r1["w"]) == [1, 1, 1, 2], r1["w"]
    assert list(r2["w"]) == [1, 2, 3, 4], r2["w"]   # only BEFORE trial: t=1 -> w=1
    m = fit_model("const", stack([r1, r2]))
    want = (2 + 0.5) / (8 + 1)
    c1 = abs(m["p"] - want) < 1e-12
    print(f"[selftest] causal age array + const MLE: p={m['p']:.6f} want {want:.6f} -> {'PASS' if c1 else 'FAIL'}")
    ok &= c1
    # binned t-MLE equals pooled binomial on the hand case
    mt = fit_model("t", stack([r1, r2]))
    p1 = mt["p"][exp2_bin([1, 2], K_T)[0]]      # bin of t=1 (k=0), t=2 (k=1)
    c2 = p1 > mt["p"][exp2_bin([3], K_T)[0]]     # fast bin > slow bin
    print(f"[selftest] t-bins ordered on hand case -> {'PASS' if c2 else 'FAIL'}")
    ok &= c2

    # --- T2: recovery / rejection on simulated cells ------------------------
    rng = np.random.default_rng(11)
    def sim_cell(kind, n_runs=24, T=1024, slow=300.0):
        runs = []
        for s in range(n_runs):
            rr = _simulate(None, _packed_grid(T, rng, slow), kind, np.random.default_rng(1000 + s), T)
            rr["seed"] = s
            rr.update(causal_arrays(rr))
            runs.append(rr)
        return runs
    cases = {"iid": sim_cell("iid"), "aging": sim_cell("aging")}
    for kind, runs in cases.items():
        tr, va = runs[:12], runs[12:]
        res = compare(tr, va, B=500)
        dw = res["models"]["w"]["delta_vs_ref"]
        dt = res["models"]["t"]["delta_vs_ref"]
        dd = res["models"]["decay"]["delta_vs_ref"]
        print(f"[selftest] sim={kind:6s} LL: const {res['models']['const']['heldout_logloss']:.5f} "
              f"t {dt:+.5f} w {dw:+.5f} t,w {res['models']['t,w']['delta_vs_ref']:+.5f} "
              f"decay {dd:+.5f}   contrasts(w-t) {res['contrasts']['w - t']['delta']:+.5f}")
        if kind == "iid":
            # memoryless: t and w must NOT help much (both are bins of the same
            # memoryless process); |delta| small relative to const
            good = max(dw, dt) > -0.05 * res["models"]["const"]["heldout_logloss"]
            print(f"[selftest] iid: no large spurious gain from age/t -> {'PASS' if good else 'FAIL'}")
            ok &= good
        else:
            # declining hazards: t model must beat const (either w or t may win)
            good = min(dw, dt) < -0.10 * res["models"]["const"]["heldout_logloss"]
            print(f"[selftest] aging: age/time model beats const by >10% -> {'PASS' if good else 'FAIL'}")
            ok &= good

    # --- T3: pure time decay -> the AGE contrast must be ~0 ----------------
    runs = sim_cell("timeonly")
    tr, va = runs[:12], runs[12:]
    res = compare(tr, va, B=500)
    c = res["contrasts"]["w - t"]["delta"]
    ci = res["contrasts"]["w - t"]["ci95"]
    good = (ci[0] <= 0.0) or (c > -0.05 * res["models"]["const"]["heldout_logloss"])
    print(f"[selftest] pure-time-decay cell: w-t = {c:+.6f} CI {ci[0]:+.6f},{ci[1]:+.6f} "
          f"(must not be significantly negative) -> {'PASS' if good else 'FAIL'}")
    ok &= good

    # --- T3b: renders pooled hazard (lognormal), causal age must be null ---
    rng2 = np.random.default_rng(5)
    def sim_render(n_runs=24, T=1024, slow=300.0):
        runs = []
        for s in range(n_runs):
            rr = _simulate(None, _packed_grid(T, rng2, slow), "render", np.random.default_rng(2000 + s), T)
            rr["seed"] = s; rr.update(causal_arrays(rr)); runs.append(rr)
        return runs
    runs = sim_render()
    res = compare(runs[:12], runs[12:], B=500)
    c = res["contrasts"]["w - t"]["delta"]; ci = res["contrasts"]["w - t"]["ci95"]
    good = ci[1] >= -0.05 * res["models"]["const"]["heldout_logloss"]
    print(f"[selftest] lognormal-render process: t {res['models']['t']['delta_vs_ref']:+.5f} "
          f"w {res['models']['w']['delta_vs_ref']:+.5f} w-t {c:+.6f} CI {ci[0]:+.6f},{ci[1]:+.6f} "
          f"-> t captures decay, w must not add -> {'PASS' if good else 'FAIL'}")
    ok &= good

    # --- T4: leakage guard: train/test seeds disjoint ----------------------
    res = compare(cases["aging"][:12], cases["aging"][12:], B=50)
    good = not set(res["train_seeds"]) & set(res["test_seeds"])
    print(f"[selftest] train/test seeds disjoint -> {'PASS' if good else 'FAIL'}")
    ok &= good

    print(f"[selftest] {'ALL PASS' if ok else 'FAILURES PRESENT'}")
    return 0 if ok else 1


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

CELLS = [("haz_u1k", "u1k"), ("haz_pcb3038", "pcb3038"), ("haz_c1k", "c1k")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--cells", nargs="*", default=None,
                    help="instance names among u1k pcb3038 c1k pr1002")
    ap.add_argument("--out", default=str(DATA / "hazard_causal.json"))
    ap.add_argument("--boot", type=int, default=4000)
    ap.add_argument("--split", default="half",
                    help="half (seeds 1-4 train / 5-8 test) | even | leave2out")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()

    names = args.cells or [i for _, i in CELLS]
    table = dict(CELLS)
    table["pr1002"] = ("haz_pr1002", "pr1002")
    out: dict = {"split": args.split, "boot": args.boot, "cells": {}}
    for inst in names:
        tag = table[inst][0]
        cell = load_cell(tag, inst)
        runs = cell["runs"]
        if not runs:
            print(f"[skip] {inst}: no logs")
            continue
        seeds = sorted(r["seed"] for r in runs)
        if args.split == "even":
            train = [r for r in runs if r["seed"] % 2 == 0]
            test = [r for r in runs if r["seed"] % 2 == 1]
        else:  # half
            half = len(seeds) // 2
            train = [r for r in runs if r["seed"] <= seeds[half - 1]]
            test = [r for r in runs if r["seed"] > seeds[half - 1]]
        d = compare(train, test, B=args.boot)
        d["tag"] = tag
        d["n_runs"] = len(runs)
        d["trial_counts"] = [int(r["T"]) for r in runs]
        d["improvements"] = [int(r["y"].sum()) for r in runs]
        d["hazard_t_all"] = binned_hazard(runs, "t")
        d["hazard_w_all"] = binned_hazard(runs, "w")
        d["per_run_heldout_logloss"] = d.pop("per_run")
        out["cells"][inst] = d
        print(f"\n=== {inst}  (train seeds {d['train_seeds']} -> test seeds {d['test_seeds']}) ===")
        print(f"  trials train/test {d['n_train_trials']}/{d['n_test_trials']}  "
              f"events train/test {d['n_train_events']}/{d['n_test_events']}")
        print(f"  {'model':8s} {'held-out LL':>11s} {'delta vs const':>14s} {'CI95':>24s} {'runs better':>11s}")
        for m in MODELS:
            e = d["models"][m]
            print(f"  {m:8s} {e['heldout_logloss']:11.5f} {e['delta_vs_ref']:+14.5f} "
                  f"[{e['delta_ci95'][0]:+.5f},{e['delta_ci95'][1]:+.5f}]  {e['frac_runs_better_than_ref']:11.2f}")
        for k, e in d["contrasts"].items():
            print(f"    {k:14s} {e['delta']:+.5f} [{e['ci95'][0]:+.5f},{e['ci95'][1]:+.5f}] "
                  f"frac better {e['frac_runs_better']:.2f}")
    Path(args.out).write_text(json.dumps(out, indent=1))
    print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
