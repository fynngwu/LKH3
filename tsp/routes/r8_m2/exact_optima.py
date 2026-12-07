#!/usr/bin/env python3
"""Prove (or fail to prove) the optimum of every Suffering-TSP instance.

Concorde is used as an independent exact oracle.  Its tour is verified from the
raw coordinates, and the reported "Optimal Solution" is compared with the
verified length.  The output ledger records, per instance:

    n, optimum, proven, wall, bbnodes, tour_sha256, concorde_binary_sha256

``proven`` is true only when Concorde terminated normally with an optimal
certificate and the verified tour length equals the reported optimum.  A
timeout is recorded as ``proven=false`` and the instance is *not* called solved.

Usage
-----
    .venv/bin/python tsp/routes/r8_m2/exact_optima.py --workers 12
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tsp.routes.r8_common.runner import CONCORDE, run_concorde  # noqa: E402

INST = ROOT / "data" / "raw" / "suffering" / "Suffering_TSP" / "INSTANCES"
OUT = ROOT / "tsp" / "routes" / "r8_m2" / "data"
LEDGER = ROOT / "research" / "routes" / "R8M2" / "optima.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def one(name: str, core: int) -> dict:
    path = INST / f"{name}.tsp"
    cell = run_concorde(path, 300.0, 1, OUT / "concorde", core=core)
    d = cell.to_dict()
    proven = (cell.status in ("ok", "over_budget")
              and cell.verified_cost is not None
              and cell.reported is not None
              and cell.verified_cost == cell.reported)
    d.update({"instance": name, "proven": bool(proven),
              "tour_sha256": sha256(Path(cell.tour_path)) if cell.tour_path else None,
              "concorde_binary_sha256": sha256(CONCORDE)})
    return d


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()
    (OUT / "concorde").mkdir(parents=True, exist_ok=True)
    names = sorted(p.stem for p in INST.glob("*.tsp"))
    ledger_path = OUT / "concorde_optima.jsonl"
    done: dict[str, dict] = {}
    if ledger_path.exists():
        for line in ledger_path.read_text().splitlines():
            r = json.loads(line)
            done[r["instance"]] = r
    todo = [n for n in names if n not in done]
    print(f"{len(names)} instances, {len(todo)} to do", flush=True)

    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(one, n, 8 + (i % 16)): n for i, n in enumerate(todo)}
        for k, f in enumerate(cf.as_completed(futs), 1):
            r = f.result()
            done[r["instance"]] = r
            with open(ledger_path, "a") as fh:
                fh.write(json.dumps(r, sort_keys=True) + "\n")
            print(f"[{k}/{len(todo)}] {r['instance']:14s} n={r['n']:3d} "
                  f"proven={r['proven']} cost={r['verified_cost']} "
                  f"wall={r['wall']:.2f}", flush=True)

    rows = [done[n] for n in names]
    proven = [r for r in rows if r["proven"]]
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps({
        "source": "Concorde 03.12.19 + QSopt 1.0 (see R8M1/PROVENANCE.json)",
        "n_instances": len(rows),
        "n_proven": len(proven),
        "total_wall_s": round(sum(r["wall"] for r in rows), 1),
        "max_wall_s": round(max(r["wall"] for r in rows), 2),
        "instances": {r["instance"]: {
            "n": r["n"], "optimum": r["verified_cost"], "proven": r["proven"],
            "wall_s": round(r["wall"], 2), "tour_sha256": r["tour_sha256"],
        } for r in rows},
    }, indent=1, sort_keys=True) + "\n")
    print(f"proved {len(proven)}/{len(rows)}; wrote {LEDGER}")
    return 0 if len(proven) == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
