#!/usr/bin/env python3
"""Fully independent TSPLIB tour verifier (audit route V).

Deliberately does NOT import tsp/harness.py.  Written from the TSPLIB spec and
the documented conventions:
  EUC_2D : nint(sqrt(dx^2+dy^2)) = floor(sqrt(...) + 0.5)
  CEIL_2D: ceil(sqrt(...))
  ATT    : rij = sqrt((dx^2+dy^2)/10); tij = floor(rij+0.5);
           dij = tij+1 if tij < rij else tij   (== ceil(rij), integer case exact)
Coordinates are 1-based in the file and in tours.
"""
from __future__ import annotations

import math
import re
import sys


# ---------------------------------------------------------------- instance ---
def parse_instance(path):
    """Return dict(n, ewt, coords list 0-based, name). Strict float parse."""
    name = None
    n = None
    ewt = None
    coords = []
    in_coords = False
    with open(path) as f:
        for raw in f:
            s = raw.strip()
            if not s:
                continue
            up = s.upper()
            if not in_coords:
                if up == "EOF":
                    break
                if up.startswith("NAME"):
                    name = s.split(":", 1)[1].strip()
                elif up.startswith("DIMENSION"):
                    n = int(s.split(":", 1)[1].strip())
                elif up.startswith("EDGE_WEIGHT_TYPE"):
                    ewt = s.split(":", 1)[1].strip().upper()
                elif up.startswith("NODE_COORD_SECTION"):
                    in_coords = True
                    continue
            else:
                if up == "EOF":
                    break
                tok = s.split()
                if len(tok) < 3:
                    raise ValueError("bad coord line: %r" % raw)
                coords.append((float(tok[1]), float(tok[2])))
    if n is None or ewt is None:
        raise ValueError("%s: missing DIMENSION or EDGE_WEIGHT_TYPE" % path)
    if len(coords) != n:
        raise ValueError("%s: %d coords != DIMENSION %d" % (path, len(coords), n))
    return {"name": name, "n": n, "ewt": ewt, "coords": coords, "path": str(path)}


def _one_dist(a, b, ewt):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    q = dx * dx + dy * dy
    if ewt == "EUC_2D":
        return int(math.sqrt(q) + 0.5)          # TSPLIB nint
    if ewt == "CEIL_2D":
        return int(math.ceil(math.sqrt(q)))
    if ewt == "ATT":
        r = math.sqrt(q / 10.0)
        t = int(r + 0.5)
        return t + 1 if t < r else t
    raise ValueError("unsupported EDGE_WEIGHT_TYPE %r" % ewt)


# ------------------------------------------------------------------- tour ----
def tour_from_tsplib(path):
    tour = []
    in_tour = False
    with open(path) as f:
        for raw in f:
            s = raw.strip()
            if not s:
                continue
            if not in_tour:
                if s.upper() == "TOUR_SECTION":
                    in_tour = True
                continue
            if s == "-1" or s.upper() == "EOF":
                break
            tour.extend(int(x) for x in s.split())
    return tour


def tour_from_eax_stdout(path):
    """Last '<n> <cost>' line followed by a line of n ids."""
    text = open(path, errors="replace").read()
    lines = text.splitlines()
    best = None
    for i, line in enumerate(lines):
        m = re.match(r"^\s*(\d+)\s+(\d+)\s*$", line)
        if not m:
            continue
        n = int(m.group(1))
        for nxt in lines[i + 1:]:
            if not nxt.strip():
                continue
            toks = nxt.split()
            if len(toks) == n and all(t.lstrip("-").isdigit() for t in toks):
                best = (n, int(m.group(2)), [int(t) for t in toks])
            break
    return best


# ------------------------------------------------------------- verification --
def check(inst, tour):
    """Return (ok, cost_or_None, reason)."""
    n = inst["n"]
    if not tour:
        return False, None, "empty tour"
    if len(tour) != n:
        return False, None, "length %d != n=%d" % (len(tour), n)
    if len(set(tour)) != n:
        return False, None, "duplicate node ids"
    if min(tour) < 1 or max(tour) > n:
        return False, None, "node id outside 1..%d" % n
    if set(tour) != set(range(1, n + 1)):
        missing = sorted(set(range(1, n + 1)) - set(tour))
        return False, None, "missing ids %s" % missing[:5]
    c = inst["coords"]
    cost = sum(_one_dist(c[tour[i] - 1], c[tour[(i + 1) % n] - 1], inst["ewt"])
               for i in range(n))
    return True, cost, "ok"


# ------------------------------------------------------------------- tests ---
def main(argv):
    if len(argv) < 3:
        print(__doc__)
        print("usage: verify.py INSTANCE.tsp TOUR_FILE|--eax-log LOG")
        return 2
    inst = parse_instance(argv[1])
    if argv[2] == "--eax-log":
        res = tour_from_eax_stdout(argv[3])
        if res is None:
            print("no tour found in %s" % argv[3])
            return 2
        tour = res[2]
        claimed = res[1]
    else:
        tour = tour_from_tsplib(argv[2])
        claimed = None
    ok, cost, why = check(inst, tour)
    print("instance=%s n=%d ewt=%s" % (inst["name"], inst["n"], inst["ewt"]))
    print("valid=%s cost=%s claimed=%s reason=%s" % (ok, cost, claimed, why))
    if claimed is not None and ok:
        print("cost_matches_claimed=%s" % (cost == claimed))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
