#!/usr/bin/env python3
"""R4-EV T1: reference-data audit.

1. Parse all TSPLIB instances with tsp/harness.py (the shared instrument);
   record n, type, header, sha256.
2. For every tour in data/raw/tsplib/tours/: independent verdict from
   verify.py (permutation + recomputed length) and the delta to
   published_optima.json.
3. List instances without a reference tour (expected 92 of 111).
4. Generate/verify the 8 generated instances named in suites.json into
   tsp/instances/generated/ (git-ignored) via harness.generate_coords; the
   ledger (seed, kind, n, sha256 of coords and of the written file) goes to
   research/agents/R4/ev/data/generated_ledger.json.

Writes research/agents/R4/ev/data/reference_audit.json.
No benchmark process is started; this is pure offline file work.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import importlib.util

from tsp import harness as H  # noqa: E402

_s = importlib.util.spec_from_file_location(
    "r4ev_verify", ROOT / "tsp" / "routes" / "r4_ev" / "verify.py")
V = importlib.util.module_from_spec(_s)
sys.modules["r4ev_verify"] = V
_s.loader.exec_module(V)

OUT = ROOT / "research" / "agents" / "R4" / "ev" / "data"
TSPLIB = ROOT / "data" / "raw" / "tsplib"
GEN = ROOT / "tsp" / "instances" / "generated"

# suites.json generated instances -> (harness.generate_coords kind, seed)
GEN_SPEC = {   # name: (kind, n, seed)
    "u_r4_dev1": ("uniform", 1800, 401),
    "c_r4_dev1": ("clustered", 1800, 402),
    "g_r4_dev1": ("grid", 1600, 403),
    "u_r4_val1": ("uniform", 2500, 411),
    "c_r4_val1": ("clustered", 2500, 412),
    "u_r4_test1": ("uniform", 1200, 421),
    "c_r4_test1": ("clustered", 1200, 422),
    "m_r4_test1": ("mixed", 1400, 423),
}


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def audit_instances() -> dict:
    opt = json.loads((TSPLIB / "published_optima.json").read_text())["values"]
    rows, errors = {}, {}
    for f in sorted((TSPLIB / "instances").glob("*.tsp")):
        name = f.stem
        try:
            inst = H.parse_tsplib(f)
        except Exception as e:  # noqa: BLE001
            errors[name] = f"{type(e).__name__}: {e}"
            continue
        o = opt.get(name)
        plain = None if o is None else o.get("_plain", o.get("CEIL_2D"))
        rows[name] = {"n": inst.n, "type": inst.dist_type,
                      "has_coords": inst.has_coords,
                      "published_opt": plain,
                      "sha256": sha256_file(f),
                      "size_bytes": f.stat().st_size}
    return {"instances": rows, "parse_errors": errors, "n_files": len(
        list((TSPLIB / "instances").glob("*.tsp")))}


def audit_tours(instances: dict) -> dict:
    opt = json.loads((TSPLIB / "published_optima.json").read_text())["values"]
    out = {}
    for tf in sorted((TSPLIB / "tours").glob("*.tour")):
        name = tf.stem
        ip = TSPLIB / "instances" / f"{name}.tsp"
        rec = {"tour_file": str(tf.relative_to(ROOT)),
               "tour_sha256": sha256_file(tf),
               "instance_present": ip.exists()}
        if not ip.exists():
            rec.update(ok=False, reason="instance file missing")
            out[name] = rec
            continue
        inst = V.parse_instance(ip)
        v = V.check(inst, V.read_tour(tf))
        o = opt.get(name)
        plain = None if o is None else o.get("_plain", o.get("CEIL_2D"))
        rec.update(feasible=v["ok"], reason=v["reason"], length=v["length"],
                   n=inst["n"], type=inst["type"], published=plain,
                   delta=None if plain is None or v["length"] is None
                   else v["length"] - plain)
        # harness cross-check (two implementations must agree)
        try:
            hi = H.parse_tsplib(ip)
            ok2, len2, _ = H.check_tour(hi, H.read_tour(tf))
            rec["harness_length"] = len2
            rec["harness_agrees"] = (len2 == v["length"])
        except Exception as e:  # noqa: BLE001
            rec["harness_error"] = str(e)
        out[name] = rec
    return out


def gen_instances() -> dict:
    GEN.parent.mkdir(parents=True, exist_ok=True)
    ledger = {"policy": "tsp/instances/generated/ is git-ignored; this ledger is the "
                        "committed record. Coordinates from tsp/harness.generate_coords "
                        "(side=100000, default), written by harness._write_tsplib "
                        "(integers via round()).",
              "generated_utc": __import__("datetime").datetime.utcnow().isoformat() + "Z",
              "instances": {}}
    for name, (kind, n, seed) in GEN_SPEC.items():
        p = GEN / f"{name}.tsp"
        xy = H.generate_coords(kind, n, seed)
        pre = p.exists()
        if not pre:
            H._write_tsplib(p, name, xy)
        # regenerate and compare: the seed must fully determine the coordinates
        xy2 = H.generate_coords(kind, n, seed)
        inst = H.parse_tsplib(p)
        loaded = inst.coords
        regen_ok = (xy2.shape == loaded.shape) and all(
            int(round(a)) == int(b) and int(round(c)) == int(d)
            for (a, c), (b, d) in zip(xy2, loaded))
        ledger["instances"][name] = {
            "kind": kind, "n": n, "seed": seed, "side": 100000.0,
            "path": str(p.relative_to(ROOT)),
            "existed_before": pre,
            "sha256": sha256_file(p),
            "sha256_coords_int": hashlib.sha256(
                loaded.astype("int64").tobytes()).hexdigest(),
            "regen_consistent": bool(regen_ok),
            "parsed_n": inst.n, "parsed_type": inst.dist_type,
            "bbox": [[float(loaded[:, 0].min()), float(loaded[:, 1].min())],
                     [float(loaded[:, 0].max()), float(loaded[:, 1].max())]],
            "n_duplicate_points": int(len(loaded) - len({tuple(r) for r in loaded})),
        }
    return ledger


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ia = audit_instances()
    ta = audit_tours(ia["instances"])
    missing = sorted(set(ia["instances"]) - set(ta))
    gl = gen_instances()
    (OUT / "generated_ledger.json").write_text(json.dumps(gl, indent=1))
    res = {
        "instances": ia["instances"],
        "parse_errors": ia["parse_errors"],
        "n_instance_files": ia["n_files"],
        "tours": ta,
        "n_tours": len(ta),
        "missing_tours": missing,
        "n_missing_tours": len(missing),
        "summary": {
            "instances_parsed": len(ia["instances"]),
            "instance_parse_errors": len(ia["parse_errors"]),
            "by_type": {},
            "tours_feasible": sum(1 for r in ta.values() if r.get("feasible")),
            "tours_exact_opt": sum(1 for r in ta.values() if r.get("delta") == 0),
            "tours_length_mismatch": {k: r["delta"] for k, r in ta.items()
                                      if r.get("delta") not in (None, 0)},
            "harness_agrees_all": all(r.get("harness_agrees") is not False
                                      for r in ta.values()),
            "generated_all_consistent": all(v["regen_consistent"]
                                            for v in gl["instances"].values()),
        }}
    for r in ia["instances"].values():
        res["summary"]["by_type"][r["type"]] = \
            res["summary"]["by_type"].get(r["type"], 0) + 1
    (OUT / "reference_audit.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res["summary"].items()
                      if k != "tours_length_mismatch"}, indent=1))
    print("length mismatches:", res["summary"]["tours_length_mismatch"])
    print("missing tours:", len(missing))
    ok = (len(ia["parse_errors"]) == 0
          and res["summary"]["tours_feasible"] == len(ta)
          and res["summary"]["harness_agrees_all"]
          and res["summary"]["generated_all_consistent"]
          and len(ta) == 22 and len(missing) == 92)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
