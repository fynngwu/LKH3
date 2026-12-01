#!/usr/bin/env python
"""Generate verified reference tours for the TSPLIB case library with LKH-3.

Policy (documented in data/raw/tsplib/README.md):
  pass A: one run, SEED=1, default MAX_TRIALS (=n), TIME_LIMIT = T_A(n), with
          OPTIMUM=<published value> so LKH stops as soon as a tour of the
          published optimal length is found (the value is a *stopping
          criterion*, never used to steer the search).
  pass B: for instances that missed, one run, SEED=2, MAX_TRIALS=1e6 (so the
          wall-clock TIME_LIMIT = T_B(n) is the binding constraint), again
          OPTIMUM=<published value>.
  pass C: n<=3000 still missing after B: one run, SEED=3, T_B, same flags.
Every produced tour is re-read and its length recomputed independently with
both tsp/harness.py (Lead-extended: EUC_2D/CEIL_2D/ATT/GEO/EXPLICIT) and
tsp/analysis/tsplib/tsplib_lib.py (independent implementation).  The tour with
the smallest recomputed length across accepted candidates wins.

Generation is pinned to one core (`taskset -c 23 nice -n 10`, one process at a
time) to keep the CPU footprint of this data-curation task light.

Run:  .venv/bin/python tsp/analysis/tsplib/lkh_generate.py [--max-total 2400]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import tsp.harness as h  # noqa: E402  (Lead-owned parser/verifier; read-only use)
from tsp.analysis.tsplib.tsplib_lib import (  # noqa: E402
    parse_instance, read_tour, verify_tour, read_lkh_tour_length_claim,
)

LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
INST_DIR = ROOT / "data" / "raw" / "tsplib" / "instances"
TOUR_DIR = ROOT / "data" / "raw" / "tsplib" / "tours"
SRC_TOUR_DIR = ROOT / "data" / "raw" / "tsplib" / "sources" / "tours"
OPTIMA = ROOT / "data" / "raw" / "tsplib" / "published_optima.json"
LEDGER = ROOT / "data" / "raw" / "tsplib" / "generation_ledger.json"
WORK = Path("/tmp/tsplib_work/lkh_run")
OUTPUT_TOUR_URL = "https://www.math.uwaterloo.ca/tsp/pla85900/data/pla85900_opt.tour"

PIN = ["taskset", "-c", "23", "nice", "-n", "10"]


def atomic_json(path: Path, obj) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)


def published_optimum(entry: dict, ewt: str):
    """Optimum from the Reinelt table; dsj1000 is the only multi-variant case
    (EUC_2D=18659688 and CEIL_2D=18660188; the mastqe file is CEIL_2D)."""
    if "EUC_2D" in entry or "CEIL_2D" in entry:
        return entry.get(ewt)
    return entry.get("_plain")


def budget_a(n: int) -> int:
    if n <= 300:
        return 4
    if n <= 1000:
        return 6
    if n <= 3000:
        return 12
    if n <= 20000:
        return 30
    return 60


def budget_b(n: int) -> int:
    if n <= 300:
        return 6
    if n <= 1000:
        return 10
    if n <= 3000:
        return 20
    if n <= 20000:
        return 40
    return 75


def parse_stdout(text: str) -> dict:
    out = {}
    for key in ("Cost.min", "Trials.min", "Time.total", "Successes/Runs"):
        m = re.search(rf"{re.escape(key)}\s*=\s*([0-9.]+(?:/[0-9]+)?)", text)
        if m:
            out[key] = m.group(1)
    return out


def run_lkh(inst, name: str, tag: str, seed: int, time_limit: int,
            max_trials: int | None, optimum: int | None,
            run_log: list) -> dict:
    """Run one LKH configuration and verify its tour. Returns an attempt dict."""
    WORK.mkdir(parents=True, exist_ok=True)
    par = WORK / f"{name}.{tag}.par"
    out = WORK / f"{name}.{tag}.tour"
    if out.exists():
        out.unlink()
    lines = [
        f"PROBLEM_FILE = {INST_DIR / (name + '.tsp')}",
        f"OUTPUT_TOUR_FILE = {out}",
        "RUNS = 1",
        f"SEED = {seed}",
        f"TIME_LIMIT = {time_limit}",
        "TRACE_LEVEL = 0",
    ]
    if max_trials:
        lines.append(f"MAX_TRIALS = {max_trials}")
    if optimum is not None:
        lines.append(f"OPTIMUM = {optimum}")
    par.write_text("\n".join(lines) + "\n")
    cmd = PIN + [str(LKH), str(par)]
    t0 = time.time()
    err = ""
    timed_out = False
    try:
        p = subprocess.run(cmd, cwd=str(WORK), capture_output=True, text=True,
                           timeout=time_limit + 60)
        stdout, stderr = p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        timed_out = True
        stdout = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        stderr = (e.stderr or b"").decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        err = f"killed at {time_limit + 60}s"
    wall = time.time() - t0
    stats = parse_stdout(stdout)
    rec = {
        "tag": tag, "seed": seed, "time_limit": time_limit,
        "max_trials": max_trials, "optimum_param": optimum,
        "wall_s": round(wall, 2), "timed_out": timed_out,
        "params_file": str(par),
        "command": f"taskset -c 23 nice -n 10 {LKH} {par}",
        "lkh_stdout": stats,
        "ok": False, "verified": False,
    }
    if err:
        rec["error"] = err
    if stderr.strip():
        rec["stderr_tail"] = stderr.strip().splitlines()[-3:]
    if not out.exists():
        rec["error"] = rec.get("error", "") + " no output tour written"
        run_log.append(f"{name:<10} {tag:<6} seed={seed} FAILED no tour")
        return rec
    tour = read_tour(out)
    ok, length, note = verify_tour(inst, tour)
    rec.update({"verified": ok, "recomputed_length": length,
                "lkh_claimed_length": read_lkh_tour_length_claim(out),
                "note": note, "tour_file": str(out)})
    # independent second verifier: Lead-extended harness
    try:
        hid = h.parse_tsplib(INST_DIR / (name + ".tsp"))
        hok, hlen, hnote = h.check_tour(hid, h.read_tour(out))
        rec["harness_verified"] = hok
        rec["harness_length"] = hlen
        rec["harness_note"] = hnote
        if ok and hok and hlen != length:
            rec["verifier_mismatch"] = f"own={length} harness={hlen}"
    except Exception as e:  # pragma: no cover
        rec["harness_error"] = f"{type(e).__name__}: {e}"
    rec["ok"] = bool(ok and rec.get("harness_verified", False))
    msg = (f"{name:<10} {tag:<6} seed={seed} tl={time_limit:>3}s "
           f"wall={wall:6.2f}s len={length} lkh={rec['lkh_claimed_length']} "
           f"opt={optimum} {'OPT' if length == optimum else 'miss' if optimum else '?'}")
    if not rec["ok"]:
        msg += " VERIFY-FAILED"
    print(msg, flush=True)
    run_log.append(msg)
    return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-total", type=float, default=2400.0,
                    help="wall budget for passes B/C after pass A (seconds)")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()

    pub = json.load(open(OPTIMA))["values"]
    names = sorted(p.stem for p in INST_DIR.glob("*.tsp"))
    if args.only:
        names = [n for n in names if n in set(args.only)]

    # published tours we already downloaded from a primary mirror
    preexisting = {}
    if (SRC_TOUR_DIR / "pla85900_opt.tour").exists():
        preexisting["pla85900"] = {
            "path": SRC_TOUR_DIR / "pla85900_opt.tour",
            "source": ("official optimal tour published by the Waterloo TSP site "
                       f"({OUTPUT_TOUR_URL}), found by Concorde branch-and-cut; "
                       "length 142382641 (published optimum)"),
        }
    if (SRC_TOUR_DIR / "d18512_waterloo.tour").exists():
        preexisting["d18512"] = {
            "path": SRC_TOUR_DIR / "d18512_waterloo.tour",
            "source": ("tour published by the Waterloo TSP site "
                       "(https://www.math.uwaterloo.ca/tsp/d18512/d18512.tour), "
                       "header says 'Found by tmerging 40 LKH tours, length 645244'; "
                       "6 above the published optimum 645238 -> NOT optimal"),
        }

    ledger = {"created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "lkh": str(LKH), "policy": {
                  "pass_A": "RUNS=1, SEED=1, default MAX_TRIALS(=n), "
                            "TIME_LIMIT=budget_a(n), OPTIMUM=published",
                  "pass_B": "RUNS=1, SEED=2, MAX_TRIALS=1000000, "
                            "TIME_LIMIT=budget_b(n), OPTIMUM=published",
                  "pass_C": "n<=3000 misses: RUNS=1, SEED=3, same as B",
                  "budget_a": {str(k): budget_a(k) for k in (300, 1000, 3000, 20000)},
                  "budget_b": {str(k): budget_b(k) for k in (300, 1000, 3000, 20000)},
                  "pin": "taskset -c 23, nice -n 10, one process at a time",
              },
              "instances": {}}
    if LEDGER.exists():
        old = json.load(open(LEDGER))
        if old.get("instances"):
            ledger["instances"] = old["instances"]

    run_log: list[str] = []
    t_start = time.time()
    TOUR_DIR.mkdir(parents=True, exist_ok=True)

    # ---- load metadata for every instance -------------------------------
    meta = {}
    for name in names:
        path = INST_DIR / (name + ".tsp")
        inst = parse_instance(path)
        ewt = inst.edge_weight_type
        opt = published_optimum(pub.get(name, {}), ewt) if name in pub else None
        meta[name] = {"n": inst.n, "ewt": ewt, "optimum": opt, "inst": inst}
        st = ledger["instances"].get(name, {})
        st.update({"n": inst.n, "edge_weight_type": ewt, "optimum": opt,
                   "instance_sha256": inst.sha256, "attempts": st.get("attempts", []),
                   "candidates": st.get("candidates", [])})
        ledger["instances"][name] = st
    atomic_json(LEDGER, ledger)

    # candidate tours independent of LKH (published)
    def consider_candidate(name: str, path: Path, source: str) -> None:
        inst = meta[name]["inst"]
        ok, length, note = verify_tour(inst, read_tour(path))
        hid = h.parse_tsplib(INST_DIR / (name + ".tsp"))
        hok, hlen, hnote = h.check_tour(hid, h.read_tour(path))
        cand = {"length": length, "source": source, "path": str(path),
                "own_verified": ok, "harness_verified": hok,
                "harness_length": hlen, "note": f"{note}/{hnote}"}
        st = ledger["instances"][name]
        if ok and hok and hlen == length:
            st.setdefault("candidates", []).append(cand)
        else:
            cand["error"] = "candidate failed verification"
            st.setdefault("rejected_candidates", []).append(cand)
        print(f"  candidate {name}: len={length} verified={ok and hok} ({source[:60]})")

    for name, info in preexisting.items():
        if name in meta:
            consider_candidate(name, info["path"], info["source"])
            ledger["instances"][name]["attempts"].append(
                {"tag": "published", "source": info["source"],
                 "tour_file": str(info["path"]),
                 "recomputed_length": verify_tour(meta[name]["inst"],
                                                  read_tour(info["path"]))[1]})
    atomic_json(LEDGER, ledger)

    # ---- helper: finalise one instance ----------------------------------
    def finalise(name: str) -> bool:
        st = ledger["instances"][name]
        inst = meta[name]["inst"]
        opt = st["optimum"]
        cands = [c for c in st.get("candidates", []) if c.get("own_verified") and c.get("harness_verified")]
        if not cands:
            return False
        best = min(cands, key=lambda c: c["length"])
        src = best["source"]
        # provenance: identify LKH attempts by their tag
        if best["length"] == opt:
            if src.startswith("official optimal tour") or src.startswith("tour published"):
                tour_source = src
            else:
                att = [a for a in st["attempts"] if a.get("tour_file") == best["path"]]
                a = att[-1] if att else {}
                tour_source = (
                    "LKH-3.0.6 generated, not published; recomputed length equals the "
                    f"published optimum {opt} -> certified optimal by length equality "
                    f"(seed={a.get('seed')}, TIME_LIMIT={a.get('time_limit')}s, "
                    f"MAX_TRIALS={a.get('max_trials')}, OPTIMUM={a.get('optimum_param')})")
        else:
            if src.startswith("tour published"):
                tour_source = src
            else:
                att = [a for a in st["attempts"] if a.get("tour_file") == best["path"]]
                a = att[-1] if att else {}
                tour_source = (
                    "LKH-3.0.6 generated, not proven optimal "
                    f"(seed={a.get('seed')}, TIME_LIMIT={a.get('time_limit')}s, "
                    f"MAX_TRIALS={a.get('max_trials')}); gap vs published optimum "
                    f"{opt}: {best['length'] - opt:+d} ({(best['length']-opt)/opt*1e6:.1f} ppm)"
                    if opt else "LKH-3.0.6 generated, not proven optimal")
        dst = TOUR_DIR / f"{name}.tour"
        shutil.copyfile(best["path"], dst)
        st["best"] = {"length": best["length"], "tour_source": tour_source,
                      "tour_file": str(dst.relative_to(ROOT)),
                      "optimal": best["length"] == opt}
        st["final"] = True
        st["elapsed_s"] = round(time.time() - t_start, 1)
        atomic_json(LEDGER, ledger)
        return True

    def already_final(name: str) -> bool:
        st = ledger["instances"][name]
        return bool(st.get("final")) and (TOUR_DIR / f"{name}.tour").exists()

    # ---- pass A ---------------------------------------------------------
    print(f"=== pass A: {len(names)} instances, budget_a", flush=True)
    for name in names:
        if already_final(name):
            continue
        st = ledger["instances"][name]
        if st["attempts"]:
            continue
        inst = meta[name]["inst"]
        opt = st["optimum"]
        a = run_lkh(inst, name, "A", 1, budget_a(inst.n), None, opt, run_log)
        st["attempts"].append(a)
        if a.get("ok"):
            st["candidates"].append({"length": a["recomputed_length"],
                                     "source": f"LKH-3.0.6 generated (pass A, seed 1, "
                                               f"TIME_LIMIT={a['time_limit']}s, default MAX_TRIALS)",
                                     "path": a["tour_file"],
                                     "own_verified": a["verified"],
                                     "harness_verified": a.get("harness_verified"),
                                     "harness_length": a.get("harness_length")})
        finalise(name)
        atomic_json(LEDGER, ledger)

    # ---- pass B (time-limited extra search, only for misses) ------------
    misses = [n for n in names if not (ledger["instances"][n].get("best", {}).get("optimal"))]
    print(f"=== pass B: {len(misses)} misses", flush=True)
    for name in misses:
        if time.time() - t_start > args.max_total:
            print(f"  global budget exhausted before {name}", flush=True)
            break
        st = ledger["instances"][name]
        if any(a.get("tag") == "B" for a in st["attempts"]):
            continue
        inst = meta[name]["inst"]
        b = run_lkh(inst, name, "B", 2, budget_b(inst.n), 1000000, st["optimum"], run_log)
        st["attempts"].append(b)
        if b.get("ok"):
            st["candidates"].append({"length": b["recomputed_length"],
                                     "source": f"LKH-3.0.6 generated (pass B, seed 2, "
                                               f"TIME_LIMIT={b['time_limit']}s, MAX_TRIALS=1e6)",
                                     "path": b["tour_file"],
                                     "own_verified": b["verified"],
                                     "harness_verified": b.get("harness_verified"),
                                     "harness_length": b.get("harness_length")})
            finalise(name)
        atomic_json(LEDGER, ledger)

    # ---- pass C (small/medium stubborn misses) --------------------------
    misses = [n for n in names
              if not ledger["instances"][n].get("best", {}).get("optimal")
              and ledger["instances"][n]["n"] <= 3000]
    print(f"=== pass C: {len(misses)} small/medium misses", flush=True)
    for name in misses:
        if time.time() - t_start > args.max_total:
            print(f"  global budget exhausted before {name}", flush=True)
            break
        st = ledger["instances"][name]
        if any(a.get("tag") == "C" for a in st["attempts"]):
            continue
        inst = meta[name]["inst"]
        c = run_lkh(inst, name, "C", 3, budget_b(inst.n), 1000000, st["optimum"], run_log)
        st["attempts"].append(c)
        if c.get("ok"):
            st["candidates"].append({"length": c["recomputed_length"],
                                     "source": f"LKH-3.0.6 generated (pass C, seed 3, "
                                               f"TIME_LIMIT={c['time_limit']}s, MAX_TRIALS=1e6)",
                                     "path": c["tour_file"],
                                     "own_verified": c["verified"],
                                     "harness_verified": c.get("harness_verified"),
                                     "harness_length": c.get("harness_length")})
            finalise(name)
        atomic_json(LEDGER, ledger)

    # ---- finish: finalise anything still pending from existing candidates
    for name in names:
        if not already_final(name):
            finalise(name)
    atomic_json(LEDGER, ledger)
    n_final = sum(1 for n in names if ledger["instances"][n].get("final"))
    n_opt = sum(1 for n in names
                if ledger["instances"][n].get("best", {}).get("optimal"))
    print(f"DONE: {n_final}/{len(names)} final, {n_opt} at published optimum, "
          f"elapsed {time.time()-t_start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
