#!/usr/bin/env python3
"""Round 3 audit; never runs a quality benchmark or reads a reference optimum.

Default: audit the tracked score artifact. --archive: also inspect the retained
(ignored) logs and delivered tour files. --probe: two tiny fresh format probes
with the locally built LKH, no output tours, no reference files or optima.
"""
import argparse
import ast
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import random
import re
import subprocess
from tempfile import TemporaryDirectory

from decode_lkh_trace import decode
from round3_exact import late_tail, tour_edges

HERE = Path(__file__).resolve().parent
ROUTE = HERE.parent
DATA = ROUTE / "data"
ROOT = HERE.parents[3]
CELLS = {"pr2392": ("haz3_pr2392", 16, 2392),
         "c1k": ("haz3_c1k", 16, 2000), "u1k": ("haz_u1k", 8, 1000)}
CONTRASTS = ("w - plaw-P", "w - t", "t,w - t", "plaw-P - const", "exp-P - const",
             "t - const", "plaw-P,W - plaw-P")


def regexes(file, names):
    tree = ast.parse((HERE / file).read_text())
    return [re.compile(ast.literal_eval(next(node.value.args[0] for node in tree.body
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == name))) for name in names]


def trace(text):
    # Read the line grammar independently of decode_lkh_trace.py's regex.
    rows = []
    for line in text.splitlines():
        label, _, rest = line.partition(":")
        label = label.strip()
        starred = label.startswith("*")
        i = label.removeprefix("*").strip()
        if i.isascii() and i.isdecimal() and rest.lstrip().startswith("Cost = "):
            cost = int(rest.split("=", 1)[1].split(",", 1)[0])
            rows.append((int(i), cost, starred))
    costs = [c for _, c, _ in rows]
    summary = int(re.search(r"^Trials\.min = (\d+)", text, re.M)[1])
    cut = "*** Time limit exceeded ***" in text
    return rows, costs, summary, cut


def verified_full(path, t):
    text = path.read_text()
    assert re.search(r"^RUNS = 1$", text, re.M)
    assert re.search(r"^TRACE_LEVEL = 2$", text, re.M)
    assert int(re.search(r"^MAX_TRIALS = (\d+)$", text, re.M)[1]) == t
    rows, costs, summary, cut = trace(text)
    assert len(costs) == summary == t and not cut
    assert [i for i, _, _ in rows] == list(range(1, t+1))
    best, rec = math.inf, []
    for i, c, star in rows:
        assert star == (c < best), path
        if star:
            best = c
            rec.append(i)
    run_end = re.findall(r"^Run 1: Cost = (\d+),", text, re.M)
    assert run_end == [str(best)]
    r = decode(path)
    assert r["ok"] and r["cost"] == costs and [i for i, y in enumerate(r["impr"], 1) if y] == rec
    return costs, rec


def counts(text):
    regs = regexes("gen_traces.py", ("RE_FLAT", "RE_IMPROVE")) + regexes("haz2_run.py", ("RE_LINE",))
    flat, star, haz2 = [sum(bool(r.match(line)) for line in text.splitlines()) for r in regs]
    rows, _, summary, cut = trace(text)
    return dict(gen_flat=flat, gen_star=star, haz2_rows=haz2, ordinal_rows=len(rows),
                starred_trials=[i for i, _, s in rows if s], summary=summary, time_limit=cut)


def stored_losses(cell):
    out = {}
    for k in CONTRASTS:
        a, b = k.split(" - ")
        contrast = cell["contrasts"][k]
        nll_delta = cell["models"][b]["logloss"] - cell["models"][a]["logloss"]
        assert math.isclose(nll_delta, -contrast["delta"], abs_tol=1e-12)
        lo, hi = contrast["ci"]
        out[k] = [round(nll_delta, 8), [round(-hi, 8), round(-lo, 8)]]
    return out


def score_saved(cell, runs):
    # Re-score the archived parameter values, not the archived score function.
    par = cell["pars"]
    def clip(p):
        return min(0.4, max(2e-6, p))
    def power(c, x, name="alpha"):
        return (2*x/c["Tref"])**(-c[name])
    totals = {m: [] for m in par}
    p0 = par["const"]["const"]
    for s in cell["test_seeds"]:
        costs, rec = runs[s]
        events, age = set(rec), 0
        ss = Counter()
        for t in range(1, len(costs)+1):
            a = par["t"]["pt"][min(t.bit_length()-1, 9)]
            b = par["w"]["pw"][min((age+1).bit_length()-1, 9)]
            cp, cw, ce, joint = [par[k] for k in ("plaw-P", "plaw-W", "exp-P", "plaw-P,W")]
            ps = {"const": p0, "t": a, "w": b, "t,w": a*b/p0,
                  "plaw-P": cp["A0"]*power(cp, t), "plaw-W": cw["A0"]*power(cw, age+1),
                  "exp-P": ce["A0"]*math.exp(-(t-1)/ce["tau"]),
                  "plaw-P,W": joint["A0"]*(2*t/joint["TrefT"])**(-joint["alpha"])
                  * (2*(age+1)/joint["TrefW"])**(-joint["gamma"])}
            y = t in events
            for k, p in ps.items():
                q = clip(p) if k == "const" else clip(0.95*clip(p)+0.05*p0)
                ss[k] += -math.log(q) if y else -math.log1p(-q)
            age = 0 if y else age+1
        for k in totals:
            totals[k].append(ss[k])
    for k, vals in totals.items():
        nll = math.fsum(vals)/cell["n_test_trials"]
        assert math.isclose(nll, -cell["models"][k]["logloss"], abs_tol=1e-10), (k,nll)
    return sum(w < p for w, p in zip(totals["w"], totals["plaw-P"]))


def early_count_development(runs, a=32):
    """Lower tail of number of first minima by a; independent-run null only."""
    dist = [Fraction(1)]
    observed = 0
    for costs, rec in runs.values():
        observed += rec[-1] <= a
        p = 1 - late_tail(len(costs), costs.count(min(costs)), a+1)
        dist = [v+w for v, w in zip([d*(1-p) for d in dist]+[0], [0]+[d*p for d in dist])]
    return dict(by=a, count=observed, permutation_lower_tail=float(sum(dist[:observed+1])))


def slope(xs, ys):
    x0, y0 = math.fsum(xs)/len(xs), math.fsum(ys)/len(ys)
    return math.fsum((x-x0)*(y-y0) for x,y in zip(xs,ys)) / math.fsum((x-x0)**2 for x in xs)


def stored_tours(inst):
    es, labels = [], Counter()
    for p in sorted((DATA / "tours" / inst).glob("*.tsp")):
        text = p.read_text()
        tokens = text.split("TOUR_SECTION\n", 1)[1].split()
        t = tuple(map(int, tokens[:tokens.index("-1")]))
        assert set(t) == set(range(1,len(t)+1))
        es.append(tour_edges(t))
        labels[int(re.search(r"^COMMENT : Length = (\d+)$", text, re.M)[1])] += 1
    ds = [len(x-y) for x,y in combinations(es,2)]
    return dict(files=len(es), distinct_edge_sets=len(set(es)), mean_defect=str(Fraction(sum(ds),len(ds))),
                max_defect=max(ds), reported_lengths=dict(sorted(labels.items())))


def audit_archive(cells):
    out = {}
    for inst, (tag, n, t) in CELLS.items():
        base = DATA / "logs" / tag / inst
        runs = {s: verified_full(base / f"seed{s}/solver.log", t) for s in range(1,n+1)}
        last = [rec[-1] for _,rec in runs.values()]
        xs, ys = [], []
        for costs, rec in runs.values():
            for j, i in zip(rec, rec[1:]):
                previous = costs[j-1]
                xs.append(math.log(i))
                ys.append(math.log((previous-costs[i-1])/previous))
        out[inst] = dict(seed1=counts((base / "seed1/solver.log").read_text()),
                         all_strict_records=sum(len(rec) for _,rec in runs.values()),
                         fixed_prefix=t, max_last=max(last), mean_last=sum(last)/n,
                         last_in_second_half=sum(i>t//2 for i in last),
                         n_gains=len(xs), causal_gain_vs_trial_ols=slope(xs,ys),
                         heldout_age_beats_plaw_on=score_saved(cells[inst], runs),
                         first_minimum_dev_only=early_count_development(runs), tours=stored_tours(inst))
    pcb = counts((DATA / "logs/haz_pcb3038/pcb3038/seed1/solver.log").read_text())
    assert pcb["ordinal_rows"] == 655 and pcb["summary"] == 656 and pcb["time_limit"]
    out["pcb3038_seed1"] = pcb
    return out


def probe(binary):
    binary = binary.resolve(strict=True)
    rng = random.Random(1729)
    n, t = 64, 12
    xy = [(i+1, rng.randrange(10_000), rng.randrange(10_000)) for i in range(n)]
    assert len({(x,y) for _,x,y in xy}) == n
    with TemporaryDirectory(prefix="mf-r3-probe-", dir=ROUTE) as tmp:
        d = Path(tmp)
        (d / "probe.tsp").write_text(f"NAME : MF64\nTYPE : TSP\nDIMENSION : {n}\n"
            "EDGE_WEIGHT_TYPE : EUC_2D\nNODE_COORD_SECTION\n"
            + "".join(f"{i} {x} {y}\n" for i,x,y in xy) + "EOF\n")
        got = {}
        for level in (1,2):
            (d / "run.par").write_text("PROBLEM_FILE = probe.tsp\nRUNS = 1\nSEED = 1\n"
                f"MAX_TRIALS = {t}\nTRACE_LEVEL = {level}\nSTOP_AT_OPTIMUM = NO\n"
                "CANDIDATE_SET_TYPE = DELAUNAY\nINITIAL_PERIOD = 100\nMAX_CANDIDATES = 5\n")
            text = subprocess.run([str(binary), "run.par"], cwd=d, text=True, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, check=True, timeout=10).stdout
            got[str(level)] = counts(text)
            rows, costs, summary, cut = trace(text)
            assert not cut and summary == t and rows[0][0] == 1 and rows[0][2]
            if level == 2:
                assert [i for i,_,_ in rows] == list(range(1,t+1))
                assert all(star == (c < min(costs[:i-1],default=math.inf)) for i,c,star in rows)
                assert got["1"]["starred_trials"] == got["2"]["starred_trials"]
                assert got["2"]["haz2_rows"] == got["2"]["gen_flat"]
    return dict(n=n, max_trials=t, instance_seed=1729, solver_seed=1,
                binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(), levels=got)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive", action="store_true")
    ap.add_argument("--probe", type=Path, metavar="LKH_BINARY")
    args = ap.parse_args()
    cells = json.loads((DATA / "hazard_causal2.json").read_text())["cells"]
    out = {"legacy_nll": {k: stored_losses(v) for k,v in cells.items()}}
    if args.archive:
        out["archives"] = audit_archive(cells)
    if args.probe:
        out["probe"] = probe(args.probe)
    print(json.dumps(out, indent=2))
