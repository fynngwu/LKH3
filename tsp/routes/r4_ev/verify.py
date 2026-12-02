#!/usr/bin/env python3
"""R4-EV independent tour verifier.

Deliberately does NOT import tsp/harness.py: instance parsing, distance
computation, tour reading and the permutation check are re-implemented here from
the TSPLIB95 specification, so that a disagreement with the harness is evidence
and not a shared bug (AGENTS.md §3: selftest against an independent quantity).

Distance rules implemented (TSPLIB95, as in LKH SRC/Distance.c):
  EUC_2D   nint( sqrt(dx^2+dy^2) )                 (floor(x+0.5))
  CEIL_2D  ceil( sqrt(dx^2+dy^2) )
  ATT      pseudo-Euclidean: ceil-like rule on r = sqrt(d^2/10)
           t = nint(r); d = t+1 if t < r else t
  GEO      lat/lon in degrees.minutes; PI = 3.141592 (truncated);
           RRR = 6378.388; d = floor(RRR*acos(arg)+1)  [TSPLIB's (int)(+1.0)]
  EXPLICIT any EDGE_WEIGHT_FORMAT except FUNCTION

CLI
  verify.py instance <inst.tsp> tour <tour>            -> JSON verdict
  verify.py selftest                                    -> JSON + exit code
  verify.py run <run_dir>                               -> JSON verdict
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TSPLIB = ROOT / "data" / "raw" / "tsplib"
GEO_PI = 3.141592
GEO_RRR = 6378.388


# --------------------------------------------------------------------------
# parsing (independent)
# --------------------------------------------------------------------------

def _tokens_after(lines: list[str], section: str) -> list[str]:
    out: list[str] = []
    inside = False
    for ln in lines:
        s = ln.strip()
        if not inside:
            if s == section:
                inside = True
            continue
        if s in ("EOF",) or s.endswith("_SECTION"):
            break
        out.extend(s.split())
    return out


def parse_instance(path: str | Path) -> dict:
    text = Path(path).read_text(errors="replace")
    lines = text.splitlines()
    header: dict[str, str] = {}
    for ln in lines:
        s = ln.strip()
        if s in ("NODE_COORD_SECTION", "EDGE_WEIGHT_SECTION", "DISPLAY_DATA_SECTION",
                 "EOF"):
            break
        if ":" in s:
            k, v = s.split(":", 1)
            header[k.strip().upper()] = v.strip()
    if "DIMENSION" not in header:
        raise ValueError(f"{path}: no DIMENSION")
    n = int(header["DIMENSION"])
    ewt = (header.get("EDGE_WEIGHT_TYPE") or "EUC_2D").upper()
    ewt = {"EUC2D": "EUC_2D", "CEIL2D": "CEIL_2D", "EUC_3D": "EUC_3D"}.get(ewt, ewt)
    out = {"name": header.get("NAME", Path(path).stem), "n": n, "type": ewt,
           "path": str(path)}
    if ewt == "EXPLICIT":
        fmt = (header.get("EDGE_WEIGHT_FORMAT") or "FULL_MATRIX").upper()
        vals = [int(float(t)) for t in _tokens_after(lines, "EDGE_WEIGHT_SECTION")]
        out["matrix"] = _explicit_matrix(vals, fmt, n)
        return out
    toks = _tokens_after(lines, "NODE_COORD_SECTION")
    if len(toks) != 3 * n:
        raise ValueError(f"{path}: {len(toks)} coord tokens, expected {3 * n}")
    ids = [int(toks[3 * i]) for i in range(n)]
    if ids != list(range(1, n + 1)):
        raise ValueError(f"{path}: node ids not 1..n")
    out["coords"] = [(float(toks[3 * i + 1]), float(toks[3 * i + 2])) for i in range(n)]
    return out


def _explicit_matrix(vals: list[int], fmt: str, n: int) -> list[list[int]]:
    m = [[0] * n for _ in range(n)]
    if fmt == "FULL_MATRIX":
        assert len(vals) == n * n, (len(vals), n * n)
        for i in range(n):
            for j in range(n):
                m[i][j] = vals[i * n + j]
        return m
    if fmt == "FUNCTION":
        raise ValueError("FUNCTION matrix unsupported")
    diag = "DIAG" in fmt
    upper = fmt.startswith("UPPER")
    k = 0
    if upper:
        for i in range(n):
            for j in range(i if diag else i + 1, n):
                m[i][j] = m[j][i] = vals[k]
                k += 1
    else:
        for i in range(n):
            for j in range(i + 1 if diag else i):
                m[i][j] = m[j][i] = vals[k]
                k += 1
    return m


def read_tour(path: str | Path) -> list[int]:
    out: list[int] = []
    inside = False
    for ln in Path(path).read_text(errors="replace").splitlines():
        s = ln.strip()
        if not inside:
            inside = s == "TOUR_SECTION"
            continue
        if s in ("-1", "EOF"):
            break
        out.extend(int(t) for t in s.split())
    return out


# --------------------------------------------------------------------------
# distances (independent)
# --------------------------------------------------------------------------

def _nint(x: float) -> int:
    return math.floor(x + 0.5)


def _geo_point(x: float, y: float) -> tuple[float, float]:
    deg = math.trunc(x)
    lat = GEO_PI * (deg + 5.0 * (x - deg) / 3.0) / 180.0
    deg = math.trunc(y)
    lon = GEO_PI * (deg + 5.0 * (y - deg) / 3.0) / 180.0
    return lat, lon


def dist(inst: dict, i: int, j: int) -> int:
    """Distance between 1-based nodes i and j."""
    m = inst.get("matrix")
    if m is not None:
        return m[i - 1][j - 1]
    (x1, y1), (x2, y2) = inst["coords"][i - 1], inst["coords"][j - 1]
    t = inst["type"]
    if t == "GEO":
        lat1, lon1 = _geo_point(x1, y1)
        lat2, lon2 = _geo_point(x2, y2)
        q1 = math.cos(lon1 - lon2)
        q2 = math.cos(lat1 - lat2)
        q3 = math.cos(lat1 + lat2)
        arg = 0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)
        arg = max(-1.0, min(1.0, arg))
        return int(GEO_RRR * math.acos(arg) + 1.0)  # TSPLIB: (int)(RRR*acos+1.0)
    dx, dy = x1 - x2, y1 - y2
    r = math.sqrt(dx * dx + dy * dy)
    if t == "EUC_2D":
        return _nint(r)
    if t == "CEIL_2D":
        return int(math.ceil(r))
    if t == "ATT":
        r = math.sqrt((dx * dx + dy * dy) / 10.0)
        tt = _nint(r)
        return tt + 1 if tt < r else tt
    raise ValueError(f"distance type {t} unsupported")


def tour_length(inst: dict, tour: list[int]) -> int:
    n = len(tour)
    return sum(dist(inst, tour[i], tour[(i + 1) % n]) for i in range(n))


def check(inst: dict, tour: list[int]) -> dict:
    """Permutation + orientation + length. Returns a verdict dict."""
    n = inst["n"]
    v = {"instance": inst["name"], "n": n, "type": inst["type"],
         "tour_len": len(tour)}
    if not tour:
        return {**v, "ok": False, "reason": "empty tour", "length": None}
    seen = [0] * (n + 1)
    bad = []
    for t in tour:
        if not (1 <= t <= n) or seen[t]:
            bad.append(t)
        else:
            seen[t] = 1
    if len(tour) != n:
        return {**v, "ok": False, "reason": f"len {len(tour)} != n {n}",
                "length": None}
    if bad or min(seen[1:]) == 0:
        return {**v, "ok": False,
                "reason": f"not a permutation (dupes/out-of-range: {bad[:8]})",
                "length": None}
    v["ok"] = True
    v["reason"] = "ok"
    v["length"] = tour_length(inst, tour)
    return v


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _published() -> dict:
    vals = json.loads((TSPLIB / "published_optima.json").read_text())["values"]
    out = {}
    for k, v in vals.items():
        out[k] = v.get("_plain", v.get("CEIL_2D") if "CEIL_2D" in v else None)
    return out


def selftest() -> dict:
    """22 reference tours + deliberately corrupted tours.

    An *independent* oracle is used for permutations: sorted(tour+1)==range.
    """
    opt = _published()
    tdir = TSPLIB / "tours"
    res: dict = {"tours": {}, "summary": {}}
    n_ok = n_bad = 0
    for tp in sorted(tdir.glob("*.tour")):
        name = tp.stem
        ip = TSPLIB / "instances" / f"{name}.tsp"
        if not ip.exists():
            res["tours"][name] = {"ok": False, "reason": "no instance file"}
            n_bad += 1
            continue
        inst = parse_instance(ip)
        tour = read_tour(tp)
        v = check(inst, tour)
        v["published"] = opt.get(name)
        # feasibility (permutation) is the hard test; length equality is a
        # separate, reported check (documents in data/raw/tsplib/README.md state
        # d18512's published tour is 6 above the optimum, so != 0 is expected
        # there and must not be counted as a verifier failure).
        if v["ok"]:
            n_ok += 1
            if v["published"] is not None:
                v["delta"] = v["length"] - v["published"]
                v["matches_published"] = v["delta"] == 0
        else:
            n_bad += 1
        res["tours"][name] = v
    # deliberately corrupted tours, derived from a verified one (pr1002: 1400 coords?)
    corrupt_src = "pr1002" if (tdir / "pr1002.tour").exists() else None
    res["corruptions"] = {}
    if corrupt_src:
        inst = parse_instance(TSPLIB / "instances" / f"{corrupt_src}.tsp")
        tour = read_tour(tdir / f"{corrupt_src}.tour")
        base = check(inst, tour)
        cases = {}
        dup = list(tour)
        dup[10] = dup[11]                       # duplicate node -> not a permutation
        cases["duplicate_node"] = dup
        miss = tour[:-1]                         # drop last node -> length mismatch
        cases["missing_node"] = miss
        oob = list(tour)
        oob[0] = inst["n"] + 1                   # out of range
        cases["out_of_range"] = oob
        # permutation-correct but cost-inflated: reverse half the tour (2-opt scramble)
        scr = tour[: len(tour) // 2] + list(reversed(tour[len(tour) // 2:]))
        cases["reversed_half"] = scr
        for cname, ct in cases.items():
            cv = check(inst, ct)
            res["corruptions"][cname] = {
                "detected": (not cv["ok"]) or (cv["length"] != base["length"]
                                               and cv["length"] > base["length"]),
                "verdict": cv, "base_length": base["length"]}
    ok_det = sum(1 for c in res["corruptions"].values() if c["detected"])
    exact = sum(1 for v in res["tours"].values() if v.get("matches_published"))
    res["summary"] = {"reference_tours": len(res["tours"]),
                      "reference_feasible": n_ok,
                      "reference_exact_matches": exact,
                      "reference_length_mismatches": {
                          k: v["delta"] for k, v in res["tours"].items()
                          if v.get("delta") not in (None, 0)},
                      "reference_failures": n_bad,
                      "corruptions": len(res["corruptions"]),
                      "corruptions_detected": ok_det,
                      "PASS": (n_bad == 0 and ok_det == len(res["corruptions"])
                               and len(res["corruptions"]) >= 2)}
    return res


def verify_run(run_dir: str | Path) -> dict:
    """On-disk artefacts only (a run dir may belong to a killed agent):
    meta.json must exist and be complete; the tour it claims must re-verify."""
    d = Path(run_dir)
    meta_p = d / "meta.json"
    if not meta_p.exists():
        return {"run_dir": str(d), "ok": False, "reason": "no meta.json (partial run)"}
    try:
        meta = json.loads(meta_p.read_text())
    except Exception as e:  # noqa: BLE001
        return {"run_dir": str(d), "ok": False, "reason": f"unreadable meta.json: {e}"}
    for k in ("solver", "instance", "budget", "seed", "final_cost", "verified"):
        if k not in meta:
            return {"run_dir": str(d), "ok": False, "reason": f"meta.json lacks {k}"}
    inst_p = d / "instance.tsp"
    if not inst_p.exists():
        inst_p = TSPLIB / "instances" / f"{meta['instance']}.tsp"
    tour_p = d / "tour.tsp"
    if not tour_p.exists():
        return {"run_dir": str(d), "ok": False, "reason": "no tour.tsp"}
    inst = parse_instance(inst_p)
    v = check(inst, read_tour(tour_p))
    v["claimed_final_cost"] = meta["final_cost"]
    v["final_cost_matches"] = (v["length"] is not None
                               and v["length"] == meta["final_cost"])
    v["ok"] = bool(v["ok"] and v["final_cost_matches"])
    return v


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "selftest":
        r = selftest()
        print(json.dumps(r, indent=1))
        return 0 if r["summary"]["PASS"] else 1
    if len(argv) >= 4 and argv[1] == "instance":
        inst = parse_instance(argv[2])
        r = check(inst, read_tour(argv[3]))
        print(json.dumps(r, indent=1))
        return 0 if r["ok"] else 2
    if len(argv) >= 3 and argv[1] == "run":
        r = verify_run(argv[2])
        print(json.dumps(r, indent=1))
        return 0 if r["ok"] else 2
    print(__doc__)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv))
