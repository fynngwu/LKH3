#!/usr/bin/env python3
"""Audit all EAX run-dir records in tsp/runs/eax independently.

- re-verifies the tour printed in stdout.log with /tmp/v/verify.py code
  (imported locally, not the harness)
- cross-checks meta.json verification.verified_cost / claimed_cost
- extracts wall vs CPU-cutoff and precompute overhead (cpu - cutoff)
- flags DNF / mismatches
Writes a JSON snapshot to /tmp/v/eax_audit.json and prints a table.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, "/tmp/v")
from verify import parse_instance, tour_from_eax_stdout, check  # noqa: E402

ROOT = Path("/home/wufy/projects/LKH3")
RUNS = ROOT / "tsp" / "runs" / "eax"


def main() -> int:
    rows = []
    for meta_path in sorted(RUNS.rglob("meta.json")):
        d = json.loads(meta_path.read_text())
        if "kind" not in d or d.get("kind") in ("scaling", "param"):
            # scaling/param also interesting; keep but mark
            pass
        rel = str(meta_path.parent.relative_to(ROOT))
        kind = d.get("kind")
        inst_path = d.get("instance_path")
        budget = d.get("params", {}).get("cutoff_s")
        wall = d.get("wall_s")
        cpu = d.get("cpu_s")
        # locate stdout log
        log = meta_path.parent / "stdout.log"
        rec = {
            "dir": rel, "kind": kind, "instance": d.get("instance"),
            "cutoff": budget, "seed": d.get("params", {}).get("seed"),
            "wall": wall, "cpu": cpu,
            "cpu_minus_cutoff": (round(cpu - budget, 3)
                                 if cpu is not None and budget is not None else None),
            "wall_minus_cutoff": (round(wall - budget, 3)
                                  if wall is not None and budget is not None else None),
            "meta_verified": (d.get("verification") or {}).get("verified_cost"),
            "meta_claimed": (d.get("verification") or {}).get("claimed_cost"),
            "meta_valid": (d.get("verification") or {}).get("valid"),
            "n": d.get("n"), "status": d.get("status"),
        }
        if log.exists() and inst_path and Path(inst_path).exists():
            inst = parse_instance(inst_path)
            got = tour_from_eax_stdout(str(log))
            if got is None:
                rec["recomputed"] = None
                rec["note"] = "no tour in stdout"
            else:
                n, claimed, tour = got
                ok, cost, why = check(inst, tour)
                rec["n_from_tour"] = n
                rec["claimed_from_stdout"] = claimed
                rec["recomputed"] = cost
                rec["tour_ok"] = ok
                rec["note"] = why
        else:
            rec["note"] = "no stdout.log or instance"
        rows.append(rec)

    Path("/tmp/v/eax_audit.json").write_text(json.dumps(rows, indent=2))
    bad = 0
    print(f"{'kind':10s} {'instance':8s} {'cut':>3s} {'seed':>4s} {'wall':>7s} "
          f"{'cpu':>7s} {'cpu-cut':>7s} {'meta_ver':>9s} {'recomp':>9s} {'ok':>4s}")
    for r in rows:
        flag = ""
        if r.get("recomputed") is not None and r.get("meta_verified") is not None:
            if r["recomputed"] != r["meta_verified"]:
                flag = " <<< MISMATCH"
                bad += 1
        if r.get("recomputed") is not None and r.get("claimed_from_stdout") is not None:
            if r["recomputed"] != r["claimed_from_stdout"]:
                flag += " <<< CLAIM-MISMATCH"
                bad += 1
        print(f"{str(r['kind']):10s} {str(r['instance']):8s} {str(r['cutoff']):>3s} "
              f"{str(r['seed']):>4s} {str(r['wall']):>7s} {str(r['cpu']):>7s} "
              f"{str(r['cpu_minus_cutoff']):>7s} {str(r['meta_verified']):>9s} "
              f"{str(r.get('recomputed')):>9s} {str(r.get('tour_ok')):>4s}{flag}")
    print(f"\n{len(rows)} EAX cells, independent mismatches={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
