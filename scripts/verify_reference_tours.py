#!/usr/bin/env python3
"""Verify every reference tour in data/raw/tsplib/tours against its instance.

Checks: (1) the tour is a permutation of 1..n; (2) its recomputed length equals
the length declared in the file's COMMENT; (3) it equals the published optimum
when one is recorded. Prints one row per tour; exits nonzero on any mismatch.

Usage: .venv/bin/python scripts/verify_reference_tours.py
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tsp.harness import parse_tsplib, read_tour  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "data", "raw", "tsplib")


def main() -> int:
    doc = json.load(open(os.path.join(ROOT, "published_optima.json")))
    opt = doc.get("values", doc)
    bad = 0
    for tp in sorted(glob.glob(os.path.join(ROOT, "tours", "*.tour"))):
        name = os.path.basename(tp)[:-5]
        tsp = os.path.join(ROOT, "instances", name + ".tsp")
        if not os.path.exists(tsp):
            print(f"{name:12s} NO_INSTANCE"); bad += 1; continue
        inst = parse_tsplib(tsp)
        t = read_tour(tp)
        if sorted(t) != list(range(1, inst.n + 1)):
            print(f"{name:12s} BAD_PERMUTATION n={inst.n} len={len(t)}"); bad += 1; continue
        length = inst.tour_length(t)
        m = re.search(r"Length\s*=\s*(\d+)", open(tp).read())
        declared = int(m.group(1)) if m else None
        entry = opt.get(name)
        published = entry.get("_plain") if isinstance(entry, dict) else entry
        ok = (declared is None or length == declared) and (published is None or length == published)
        print(f"{name:12s} {'OK' if ok else 'MISMATCH':9s} computed={length} "
              f"declared={declared} published={published}")
        if not ok:
            bad += 1
    print(f"\n{len(glob.glob(os.path.join(ROOT, 'tours', '*.tour')))} tours checked, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
