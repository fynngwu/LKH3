#!/usr/bin/env python3
"""Independent verifier for GA-EAX-restart output (TSPLIB TSP instances).

What it does
------------
1. Parses a TSPLIB TSP instance (EUC_2D / CEIL_2D / ATT) exactly the way the
   vendored EAX source does (see ``tsp/baselines/eax/src/evaluator.cpp``).
2. Extracts the final tour from an EAX stdout log: EAX ends with a line
   ``<n> <bestval>`` followed by a line of ``n`` city ids; we take the *last*
   such pair and require the following line to be a permutation of 1..n.
3. Recomputes the tour length from the coordinates with the TSPLIB
   ``nint`` convention and compares it to the claimed ``bestval``.

This is intentionally independent of the C++ code: the cost is recomputed in
Python from the raw coordinates, so a match proves the binary's internal
accounting is consistent with the instance data.

Usage
-----
    python3 verify_eax.py INSTANCE.tsp LOG.txt [--json OUT.json]
    python3 verify_eax.py --run-dir RUN_DIR --instance INSTANCE.tsp [...]
    python3 verify_eax.py --self-test

Exit codes: 0 = VERIFIED (tour valid and recomputed cost == claimed),
            1 = MISMATCH / invalid tour, 2 = parse error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

_TWO_INT_RE = re.compile(r"^\s*(\d+)\s+(\d+)\s*$")
_INT_RE = re.compile(r"-?\d+")


# ----------------------------------------------------------------------------
# TSPLIB instance parsing
# ----------------------------------------------------------------------------
def parse_tsplib(path: str | Path) -> dict:
    """Parse the subset of TSPLIB used by EAX.  Mirrors evaluator.cpp."""
    text = Path(path).read_text()
    lines = text.splitlines()
    n = None
    ewt = None
    coord_section = False
    coords: list[tuple[float, float]] = []
    for line in lines:
        s = line.strip()
        if not coord_section:
            if s.startswith("DIMENSION"):
                n = int(s.split(":")[1].strip())
            elif s.startswith("EDGE_WEIGHT_TYPE"):
                ewt = s.split(":")[1].strip()
            elif s.upper().startswith("NODE_COORD_SECTION"):
                coord_section = True
            continue
        if not s or s.upper() == "EOF":
            continue
        # EAX uses fscanf("%s") for the id and coordinates -> whitespace tokens
        tok = s.split()
        if len(tok) < 3:
            raise ValueError(f"bad coordinate line: {line!r}")
        coords.append((float(tok[1]), float(tok[2])))
    if n is None or ewt is None:
        raise ValueError("instance is missing DIMENSION or EDGE_WEIGHT_TYPE")
    if len(coords) != n:
        raise ValueError(f"DIMENSION={n} but parsed {len(coords)} coordinates")
    return {"n": n, "edge_weight_type": ewt, "coords": coords, "path": str(path)}


def edge_dist(coords: list[tuple[float, float]], i: int, j: int, ewt: str) -> int:
    """Integer distance between 0-based cities i,j, exactly as evaluator.cpp.

    EUC_2D: (int)(sqrt(dx^2+dy^2) + 0.5)   (TSPLIB nint convention)
    CEIL_2D: (int)ceil(sqrt(...))
    ATT: pseudo-Euclidean, ceil(sqrt((dx^2+dy^2)/10))
    """
    xi, yi = coords[i]
    xj, yj = coords[j]
    dx = xi - xj
    dy = yi - yj
    r = math.sqrt(dx * dx + dy * dy)
    if ewt == "EUC_2D":
        return int(r + 0.5)
    if ewt == "CEIL_2D":
        return int(math.ceil(r))
    if ewt == "ATT":
        rr = math.sqrt((dx * dx + dy * dy) / 10.0)
        t = int(rr)
        return t + 1 if t < rr else t
    raise ValueError(f"unsupported EDGE_WEIGHT_TYPE {ewt!r}")


def tour_cost(tour: list[int], inst: dict) -> int:
    """Cost of a 1-based tour; computed edge by edge (O(n), no n^2 matrix)."""
    inst_ewt = inst["edge_weight_type"]
    coords = inst["coords"]
    n = len(tour)
    return sum(
        edge_dist(coords, tour[i] - 1, tour[(i + 1) % n] - 1, inst_ewt)
        for i in range(n)
    )


# ----------------------------------------------------------------------------
# EAX stdout parsing
# ----------------------------------------------------------------------------
def parse_eax_log(text: str) -> dict:
    """Extract final tour/claimed cost plus run metadata from an EAX stdout log."""
    lines = text.splitlines()
    out: dict = {
        "n_claimed": None,
        "bestval_claimed": None,
        "tour": None,
        "total_time_printed": None,
        "optimum_printed": None,
        "successful": None,
        "num_restarts": 0,
        "num_gen_lines": 0,
        "found_optimal_msg": None,
        "generation_trace": [],
    }
    gen_re = re.compile(r"^(\d+):\s+(-?\d+)\s+(-?\d+(?:\.\d+)?)\s*$")
    for idx, line in enumerate(lines):
        if line.startswith("Run "):
            out["num_restarts"] += 1
            continue
        if line.startswith("Total time:"):
            out["total_time_printed"] = int(line.split(":", 1)[1].strip())
            continue
        if line.startswith("bestval ="):
            # "bestval = 123, optimum = 456 "
            m = re.search(r"bestval = (-?\d+), optimum = (-?\d+)", line)
            if m:
                out["bestval_printed"] = int(m.group(1))
                out["optimum_printed"] = int(m.group(2))
            continue
        if line.strip() == "Successful":
            out["successful"] = True
            continue
        if line.strip() == "Unsuccessful":
            out["successful"] = False
            continue
        if line.startswith("Find optimal solution"):
            out["found_optimal_msg"] = line.strip()
            continue
        m = gen_re.match(line)
        if m:
            out["num_gen_lines"] += 1
            out["generation_trace"].append(
                (int(m.group(1)), int(m.group(2)), float(m.group(3)))
            )
            continue
        if line.startswith("Individual is invalid") or line.strip() == "Invalid":
            out.setdefault("warnings", []).append(line.strip())
            continue
        m = _TWO_INT_RE.match(line)
        if m:
            # Candidate final-output line: next non-empty line must be a
            # permutation of 1..n with exactly n entries.
            n = int(m.group(1))
            for nxt in lines[idx + 1 :]:
                if not nxt.strip():
                    continue
                toks = nxt.split()
                if len(toks) == n and all(_INT_RE.fullmatch(t) for t in toks):
                    tour = [int(t) for t in toks]
                    if sorted(tour) == list(range(1, n + 1)):
                        out["n_claimed"] = n
                        out["bestval_claimed"] = int(m.group(2))
                        out["tour"] = tour
                break
    if out["bestval_claimed"] is None and "bestval_printed" in out:
        out["bestval_claimed"] = out["bestval_printed"]
    return out


def parse_bestsolution_file(path: str | Path) -> dict:
    """Parse a ``bestSolution.txt``-style tour file: '<n> <cost>' + tour line."""
    return parse_eax_log(Path(path).read_text())


# ----------------------------------------------------------------------------
# Verification
# ----------------------------------------------------------------------------
def verify(instance_path: str | Path, log_text: str, claimed: int | None = None) -> dict:
    inst = parse_tsplib(instance_path)
    meta = parse_eax_log(log_text)
    res: dict = {
        "instance": str(instance_path),
        "instance_n": inst["n"],
        "edge_weight_type": inst["edge_weight_type"],
        "claimed_n": meta["n_claimed"],
        "claimed_cost": claimed if claimed is not None else meta["bestval_claimed"],
        "tour_found": meta["tour"] is not None,
        "tour_is_permutation": None,
        "verified_cost": None,
        "matches": False,
        "valid": False,
        "error": None,
        "eax_meta": {
            "num_restarts": meta["num_restarts"],
            "num_gen_lines": meta["num_gen_lines"],
            "total_time_printed": meta["total_time_printed"],
            "optimum_printed": meta["optimum_printed"],
            "successful_flag": meta["successful"],
            "found_optimal_msg": meta["found_optimal_msg"],
        },
    }
    if meta["tour"] is None:
        res["error"] = "no valid final tour found in log"
        return res
    tour = meta["tour"]
    res["tour_is_permutation"] = sorted(tour) == list(range(1, inst["n"] + 1))
    res["tour_sha256"] = hashlib.sha256(
        " ".join(str(t) for t in tour).encode()
    ).hexdigest()
    if res["claimed_n"] != inst["n"]:
        res["error"] = f"claimed n={res['claimed_n']} != instance n={inst['n']}"
        return res
    if not res["tour_is_permutation"]:
        res["error"] = "tour is not a permutation of 1..n"
        return res
    res["verified_cost"] = tour_cost(tour, inst)
    res["matches"] = res["claimed_cost"] == res["verified_cost"]
    res["valid"] = res["matches"]
    if not res["matches"]:
        res["error"] = (
            f"claimed cost {res['claimed_cost']} != recomputed {res['verified_cost']}"
        )
    if meta.get("generation_trace"):
        res["eax_meta"]["last_gen_line"] = meta["generation_trace"][-1]
        res["eax_meta"]["first_gen_best"] = meta["generation_trace"][0][1]
        res["eax_meta"]["last_gen_best"] = meta["generation_trace"][-1][1]
    return res


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def _self_test() -> int:
    """Round-trip test on a tiny synthetic TSPLIB instance and log."""
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        tsp = Path(td) / "sq4.tsp"
        tsp.write_text(
            "NAME : sq4\nTYPE : TSP\nDIMENSION : 4\nEDGE_WEIGHT_TYPE : EUC_2D\n"
            "NODE_COORD_SECTION\n1 0 0\n2 10 0\n3 10 10\n4 0 10\n"
        )
        log = (
            "Initialization ...\nRun 0\n0:\t40\t40.0\n50:\t40\t40.0\n"
            "Total time: 5\nbestval = 40, optimum = 40 \n"
            "4 40\n1 2 3 4 \nSuccessful\n"
        )
        r = verify(tsp, log)
        assert r["valid"] and r["verified_cost"] == 40, r
        # reverse tour must also be 40
        log2 = log.replace("1 2 3 4 ", "1 4 3 2 ")
        r2 = verify(tsp, log2)
        assert r2["valid"] and r2["verified_cost"] == 40, r2
        # corrupt: swap two cities in a non-symmetric way is caught by cost
        log3 = log.replace("1 2 3 4 ", "1 2 4 3 ")
        r3 = verify(tsp, log3)
        assert not r3["valid"], r3
    print("self-test OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("instance", nargs="?", help="TSPLIB .tsp instance")
    ap.add_argument("log", nargs="?", help="EAX stdout log (or bestSolution.txt)")
    ap.add_argument("--run-dir", help="EAX run dir (expects stdout.log inside)")
    ap.add_argument("--json", help="write verification result JSON here")
    ap.add_argument("--claimed", type=int, default=None, help="override claimed cost")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return _self_test()
    if args.run_dir:
        if not args.instance:
            ap.error("--run-dir requires INSTANCE.tsp")
        log_path = Path(args.run_dir) / "stdout.log"
        if not log_path.exists():
            print(f"ERROR: {log_path} not found", file=sys.stderr)
            return 2
        text = log_path.read_text()
    else:
        if not args.instance or not args.log:
            ap.error("need INSTANCE.tsp and LOG (or --run-dir)")
        text = Path(args.log).read_text()
    try:
        res = verify(args.instance, text, args.claimed)
    except (ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        Path(args.json).write_text(json.dumps(res, indent=2) + "\n")
    print(
        f"{'VERIFIED' if res['valid'] else 'MISMATCH'}: n={res['instance_n']} "
        f"claimed={res['claimed_cost']} recomputed={res['verified_cost']} "
        f"permutation={res['tour_is_permutation']}"
        + (f" error={res['error']}" if res["error"] else "")
    )
    return 0 if res["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
