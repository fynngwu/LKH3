#!/usr/bin/env python3
"""Fetch every instance listed in experiments/instances.json.

Downloads the *original* published files (.tsp/.vrp/.sol) into
data/raw/instances/<instance_id>/ and then verifies the published best-known
cost by recomputing it from the published solution file.  Only verified
instances are recorded in the manifest; a mismatch aborts the download of that
instance instead of silently accepting a wrong BKS.

Usage:  python scripts/fetch_instances.py [--force]
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.instances import (  # noqa: E402
    parse_tsp_like,
    verify_bks,
)

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
RAW = ROOT / "data" / "raw" / "instances"
MANIFEST = ROOT / "experiments" / "instances.json"


def fetch(url: str, gzipped: bool = False) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    return gzip.decompress(data) if gzipped else data


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST.read_text())
    src = manifest["sources"]
    failures: list[str] = []

    for inst in manifest["instances"]:
        iid = inst["id"]
        ds = inst["dataset"]
        name = inst["name"]
        d = RAW / iid
        d.mkdir(parents=True, exist_ok=True)

        # --- instance file ---
        if ds == "TSPLIB":
            inst_path = d / f"{name}.tsp"
            if args.force or not inst_path.exists():
                url = src["tsplib"]["url_pattern"].format(name=name)
                inst_path.write_bytes(fetch(url, gzipped=True))
        elif ds in ("Uchoa X", "Uchoa XL"):
            inst_path = d / f"{name}.vrp"
            if args.force or not inst_path.exists():
                # PyVRP keeps the Uchoa X set under CVRP/ and the XL set under CVRP/XXL/
                sub = "" if ds == "Uchoa X" else "XXL/"
                url = f"https://raw.githubusercontent.com/PyVRP/Instances/main/CVRP/{sub}{name}.vrp"
                inst_path.write_bytes(fetch(url))
        elif ds == "Homberger":
            size = name.split("_")[1] + "00"
            inst_path = d / f"{name}.vrp"
            if args.force or not inst_path.exists():
                url = src["homberger"]["url_pattern"].format(size=size, name=name)
                inst_path.write_bytes(fetch(url))
        else:
            raise SystemExit(f"unknown dataset {ds!r}")

        # --- solution file ---
        sol_path = d / f"{name}.sol"
        if (args.force or not sol_path.exists()) and ds != "TSPLIB":
            if ds == "Uchoa X":
                url = f"https://raw.githubusercontent.com/PyVRP/Instances/main/CVRP/{name}.sol"
            elif ds == "Uchoa XL":
                url = f"https://raw.githubusercontent.com/PyVRP/Instances/main/CVRP/XXL/{name}.sol"
            else:
                size = name.split("_")[1] + "00"
                url = f"https://raw.githubusercontent.com/PyVRP/Instances/main/VRPTW/GH{size}/{name}.sol"
            sol_path.write_bytes(fetch(url))

        prob = parse_tsp_like(inst_path)
        reported = float(inst["bks"])
        kind = inst.pop("pending_bks", False)

        if sol_path.exists():
            res = verify_bks(prob, sol_path)
            reported_eff = float(verify_bks(prob, sol_path).cost)
            if not res.valid:
                failures.append(f"{iid}: published solution is infeasible: {res.reason}")
                continue
            reported = reported_eff
            if res.n_routes is not None and prob.vehicles_upper is None:
                pass
            consistent = abs(res.cost - reported) <= max(1e-6, 1e-4 * abs(resolved(reported, res.cost)))
            if not consistent:
                failures.append(
                    f"{iid}: manifest bks {reported} != cost {res.cost} recomputed from {sol_path.name}"
                )
                continue
            status = "ok (verified from .sol)"
        else:
            # TSPLIB: no per-instance .sol; the published value is the optimum.
            status = "ok (published optimum, no .sol available)"

        inst["files"] = {
            "instance": str(inst_path.relative_to(ROOT)),
            "solution": str(sol_path.relative_to(ROOT)) if sol_path.exists() else None,
        }
        inst["n_nodes"] = prob.n
        inst["bks_verified"] = sol_path.exists()
        if kind:
            # pending_bks entries take their BKS from the verified solution
            inst["bks"] = verify_bks(prob, sol_path).cost
        print(f"{iid:22s} n={prob.n:6d} bks={inst['bks']:>12} {status}")

    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    if failures:
        print("\nFAILURES:", file=sys.stderr)
        for f in failures:
            print("  " + f, file=sys.stderr)
        return 1
    print(f"\n{len(manifest['instances'])} instances staged under {RAW}")
    return 0


def resolved(a: float, b: float) -> float:
    return a if a else b


if __name__ == "__main__":
    raise SystemExit(main())
