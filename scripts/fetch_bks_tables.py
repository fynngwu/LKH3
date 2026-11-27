#!/usr/bin/env python3
"""Fetch published best-known costs for the VRPTW benchmark from CVRPLIB.

CVRPLIB's VRPTW page publishes, per instance, the convention popover and a
4-column table (N customers, max routes K, capacity Q, best-known cost) plus
the instance/solution download ids.  The page validates against pyvrp's
instance files and is the publisher-side table the docs cite.

Regexes are built with re.escape()/chr() so that shell-level backslash
processing can never change a pattern.
"""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL_VRPTW = "https://galgos.inf.puc-rio.br/cvrplib/index.php/en/vrptw/instances"
URL_CVRP = "https://galgos.inf.puc-rio.br/cvrplib/index.php/en/cvrp/instances"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
DOLLAR = chr(36)
OUT_VRPTW = ROOT / "data" / "raw" / "cvrplib_vrptw_bks.json"
OUT_CVRP = ROOT / "data" / "raw" / "cvrplib_cvrp_bks.json"

ANCHOR = re.compile(r'title="Instance File">\s*([A-Za-z0-9_\-]+)\s*</a>')
CELL = re.compile(re.escape(DOLLAR) + '([^' + DOLLAR + ']+)' + re.escape(DOLLAR))


def scrape(url: str) -> dict[str, dict]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    html = urllib.request.urlopen(req, timeout=180).read().decode("utf-8", "replace")
    chunks = re.split(r'(?=title="Instance File")', html)
    out: dict[str, dict] = {}
    for c in chunks[1:]:
        m = ANCHOR.match(c)
        if not m:
            continue
        name = m.group(1)
        vals = []
        for v in CELL.findall(c):
            v = v.replace(",", "").replace("{", "").replace("}", "")
            if v.replace(".", "", 1).isdigit() or v == "—":
                vals.append(v)
        # columns are N, K, Q, BKS; XL sets have no K (em dash)
        nums = [v for v in vals if v != "—"]
        if len(nums) >= 3:
            out.setdefault(name, {"fields": vals[:4], "bks": float(nums[-1])})
    return out


def main() -> int:
    ok = True
    for url, out_path in ((URL_VRPTW, OUT_VRPTW), (URL_CVRP, OUT_CVRP)):
        table = scrape(url)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(table, indent=1, sort_keys=True))
        print(f"{len(table):4d} instances parsed from {url}\n     -> {out_path.relative_to(ROOT)}")
        ok &= bool(table)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
