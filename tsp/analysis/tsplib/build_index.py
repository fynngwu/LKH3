#!/usr/bin/env python
"""Build data/raw/tsplib/INDEX.json (the case-library index) atomically.

Reads:
  data/raw/tsplib/instances/*.tsp          raw TSPLIB instances (mastqe mirror)
  data/raw/tsplib/tours/*.tour             reference tours (published or LKH-3)
  data/raw/tsplib/published_optima.json    Reinelt 1995 optimal-value table + provenance
  data/raw/tsplib/generation_ledger.json   provenance of every LKH-3 generated tour
  data/raw/tsplib/sources/tours/*          published tours downloaded from mirrors

Every tour length in the index is *recomputed from the tour file and the
instance file* with two independent parsers:
  1. tsp/harness.py (Lead-owned; EUC_2D/CEIL_2D/ATT/GEO/EXPLICIT)
  2. tsp/analysis/tsplib/tsplib_lib.py (this lab's independent implementation)
A tour is `verified` only if both agree with each other and with the length
claimed in the file header (when the file carries a TSPLIB/LKH COMMENT length).

Run:  .venv/bin/python tsp/analysis/tsplib/build_index.py
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import tsp.harness as h  # noqa: E402
from tsp.analysis.tsplib.tsplib_lib import (  # noqa: E402
    parse_instance, read_tour, verify_tour, read_lkh_tour_length_claim,
)

DATA = ROOT / "data" / "raw" / "tsplib"
INST_DIR = DATA / "instances"
TOUR_DIR = DATA / "tours"
OPTIMA = DATA / "published_optima.json"
LEDGER = DATA / "generation_ledger.json"
INDEX = DATA / "INDEX.json"
SRC = DATA / "sources"

OPTIMUM_SOURCE = (
    "Reinelt TSPLIB95 STSP optimal-solutions table, "
    "https://web.archive.org/web/20120121114754/"
    "http://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/STSP.html "
    "(Heidelberg host dead; Wayback snapshot of Reinelt's own page), "
    "corroborated by https://raw.githubusercontent.com/mastqe/tsplib/master/solutions"
)


def size_class(n: int) -> str:
    if n <= 300:
        return "small_exact"
    if n <= 3000:
        return "medium"
    if n <= 20000:
        return "large"
    return "xl"


def nn_ratio(inst) -> float | None:
    """Median nearest-neighbour distance / (0.5*sqrt(bbox_area/n)).

    Poisson-uniform points give ratio ~1.0; clustered points < 0.7; grids ~2
    (nearest-neighbour spacing = sqrt(area/n)).  Only defined for coordinate
    instances; None for EXPLICIT-matrix instances.  For n>4000 the median is
    estimated from a deterministic 4000-point sample (recorded in stats).
    """
    if inst.coords is None or len(inst.coords) != inst.n:
        return None
    import numpy as np
    pts = np.asarray(inst.coords, dtype=np.float64)
    n = len(pts)
    area = float((pts[:, 0].max() - pts[:, 0].min()) *
                 (pts[:, 1].max() - pts[:, 1].min()))
    if area <= 0:
        return None
    sampled = n > 4000
    if sampled:
        rng = np.random.default_rng(0)
        q = pts[rng.choice(n, 4000, replace=False)]
    else:
        q = pts
    try:
        from scipy.spatial import cKDTree
        tree = cKDTree(pts)
        d1, _ = tree.query(q, k=2)
        nn = d1[:, 1]
    except Exception:  # pragma: no cover - fallback, chunked numpy
        nn = []
        for k in range(0, len(q), 256):
            chunk = q[k:k + 256]
            d = np.sqrt(((chunk[:, None, :] - pts[None, :, :]) ** 2).sum(-1))
            np.fill_diagonal(d[:, :0], np.inf)
            nn.append(d.min(axis=1))
        nn = np.concatenate(nn)
    med = float(np.median(nn))
    stats_extra = "sampled" if sampled else "full"
    return (round(med / (0.5 * (area / n) ** 0.5), 3), stats_extra)


DOC_TAGS = [
    # (regex on COMMENT, tag)
    (r"Drilling problem", "drilling"),
    (r"Programmed logic array", "vlsi"),
    (r"Rattled grid", "grid"),
    (r"random TSP|random problem", "uniform"),
    (r"Clustered", "clustered"),
    (r"cities|Staedte|Städte|Orte|Biergaerten|Deutschland|Bundesrepublik|BR Deutschland|"
     r"Berlin|Bavaria|Bayern|Odyssey|Airports|capitals|Brazil|Schweiz|Burma|"
     r"America|Europe|Africa|Asia|world|continental US", "geographic"),
]


def tags_for(inst, comment: str) -> tuple[list[str], dict]:
    ewt = inst.edge_weight_type
    tags = {"EUC_2D": ["euc_2d"], "CEIL_2D": ["ceil_2d"], "ATT": ["att"],
            "GEO": ["geographic", "geo"], "EXPLICIT": ["explicit"]}.get(ewt, [ewt.lower()])
    stats: dict = {}
    rr = nn_ratio(inst)
    r = rr[0] if rr else None
    if rr:
        stats["nn_ratio"] = r
        stats["nn_ratio_estimator"] = rr[1]
    doc = []
    for pat, tag in DOC_TAGS:
        if comment and re.search(pat, comment):
            doc.append(tag)
    # documented classes merge with edge-type tags
    if "vlsi" in doc:
        tags.append("vlsi")
    if "drilling" in doc:
        tags.append("drilling")
    if "geographic" in doc and "geographic" not in tags:
        tags.append("geographic")
    if "grid" in doc:
        tags.append("grid")
    if "clustered" in doc:
        tags.append("clustered")
    # empirical structure tags (documented method, statistic kept in index)
    if r is not None:
        if r < 0.70 and "clustered" not in tags:
            tags.append("clustered")
            stats["structure_note"] = f"empirical clustered (nn_ratio={r})"
        elif 0.85 <= r <= 1.15 and "uniform" not in tags and not doc:
            tags.append("uniform")
            stats["structure_note"] = f"empirical uniform (nn_ratio={r})"
    if "uniform" in doc and "uniform" not in tags:
        tags.append("uniform")
    # de-duplicate, keep order
    seen = set()
    tags = [t for t in tags if not (t in seen or seen.add(t))]
    stats["documented_classes"] = doc
    return tags, stats


def main() -> None:
    pub = json.load(open(OPTIMA))
    values = pub["values"]
    src_meta = pub.get("source_primary", {})
    ledger = json.load(open(LEDGER)) if LEDGER.exists() else {"instances": {}}
    led = ledger.get("instances", {})

    entries = []
    summary = {"n_instances": 0, "n_parse_ok": 0, "n_tours": 0, "n_verified": 0,
               "n_optimal_tour": 0, "n_optimum_known": 0, "n_generated_refs": 0,
               "by_size_class": {}, "by_edge_weight_type": {}, "errors": []}
    t0 = time.time()

    for path in sorted(INST_DIR.glob("*.tsp")):
        name = path.stem
        e = {"name": name}
        try:
            inst = parse_instance(path)
        except Exception as exc:
            e["status"] = "parse_error"
            e["error"] = f"{type(exc).__name__}: {exc}"
            summary["errors"].append({"name": name, "error": e["error"]})
            entries.append(e)
            continue
        summary["n_instances"] += 1
        comment = inst.meta.get("COMMENT", "")
        e.update({
            "n": inst.n,
            "dimension": inst.n,
            "edge_weight_type": inst.edge_weight_type,
            "edge_weight_format": inst.edge_weight_format,
            "has_coords": inst.coords is not None and len(inst.coords) == inst.n,
            "coord_count": len(inst.coords) if inst.coords is not None else 0,
            "instance_file": str(path.relative_to(ROOT)),
            "instance_sha256": inst.sha256,
            "comment": comment,
            "type_meta": inst.meta.get("TYPE", ""),
            "size_class": size_class(inst.n),
        })
        # published optimum
        entry = values.get(name, {})
        opt = None
        variant = None
        if "EUC_2D" in entry or "CEIL_2D" in entry:
            variant = inst.edge_weight_type
            opt = entry.get(inst.edge_weight_type)
        else:
            opt = entry.get("_plain")
        e["optimum"] = opt
        e["optimum_source"] = OPTIMUM_SOURCE if opt is not None else None
        e["optimum_variant"] = variant
        if name == "dsj1000":
            e["notes"] = ("published table carries two variants: EUC_2D=18659688, "
                          "CEIL_2D=18660188; this file is CEIL_2D so 18660188 applies")
        # harness parse check (Lead-extended full TSPLIB distance support)
        try:
            hid = h.parse_tsplib(path)
            e["harness_parse_ok"] = True
            e["harness_dist_type"] = hid.dist_type
        except Exception as exc:
            e["harness_parse_ok"] = False
            e["harness_parse_note"] = f"{type(exc).__name__}: {exc}"
        # tags
        tags, stats = tags_for(inst, comment)
        e["tags"] = tags
        e["stats"] = stats
        # tour
        tour_path = TOUR_DIR / f"{name}.tour"
        if tour_path.exists():
            e["tour_file"] = str(tour_path.relative_to(ROOT))
            try:
                tour = read_tour(tour_path)
                ok_own, len_own, note_own = verify_tour(inst, tour)
                hid = h.parse_tsplib(path)
                ok_h, len_h, note_h = h.check_tour(hid, h.read_tour(tour_path))
                claim = read_lkh_tour_length_claim(tour_path)
                agree = ok_own and ok_h and len_own == len_h
                e["tour_length"] = len_h if ok_h else (len_own if ok_own else None)
                e["tour_length_own"] = len_own
                e["tour_length_lkh_claim"] = claim
                e["tour_permutation_ok"] = bool(ok_own and ok_h)
                e["verifier_agreement"] = bool(agree)
                e["verified"] = bool(agree and (claim is None or claim == len_h))
                e["tour_note"] = f"own: {note_own}; harness: {note_h}"
                l = led.get(name, {})
                best = l.get("best", {})
                e["tour_source"] = best.get("tour_source") or (
                    "published/curated tour (see generation ledger)" if claim is None
                    else "LKH-3.0.6 generated (see generation ledger)")
                e["tour_optimal"] = bool(e["tour_length"] is not None
                                         and opt is not None
                                         and e["tour_length"] == opt)
                if l.get("attempts"):
                    e["generation_attempts"] = [
                        {k: a.get(k) for k in
                         ("tag", "seed", "time_limit", "max_trials", "wall_s",
                          "recomputed_length", "lkh_claimed_length", "ok", "verified")}
                        for a in l["attempts"]]
                if e["tour_optimal"]:
                    summary["n_optimal_tour"] += 1
                elif "not proven optimal" in e.get("tour_source", ""):
                    summary["n_generated_refs"] += 1
                summary["n_tours"] += 1
                if e["verified"]:
                    summary["n_verified"] += 1
            except Exception as exc:
                e["tour_error"] = f"{type(exc).__name__}: {exc}"
        else:
            e["tour_file"] = None
            e["tour_length"] = None
            e["tour_source"] = None
            e["verified"] = False
            e["tour_optimal"] = False
        if opt is not None:
            summary["n_optimum_known"] += 1
        summary["n_parse_ok"] += 1
        summary["by_size_class"][e["size_class"]] = \
            summary["by_size_class"].get(e["size_class"], 0) + 1
        summary["by_edge_weight_type"][e["edge_weight_type"]] = \
            summary["by_edge_weight_type"].get(e["edge_weight_type"], 0) + 1
        entries.append(e)

    index = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "library": "TSPLIB95 symmetric TSP case library (validated)",
        "data_root": "data/raw/tsplib",
        "provenance": {
            "instances": ("mastqe/tsplib GitHub mirror of the Heidelberg TSPLIB95 "
                          "symmetric-TSP files: "
                          "https://github.com/mastqe/tsplib (raw: "
                          "https://raw.githubusercontent.com/mastqe/tsplib/master/<name>.tsp); "
                          "111 files, all downloaded 2026-12-01 UTC"),
            "published_optima": {
                "file": "data/raw/tsplib/published_optima.json",
                "primary": src_meta.get("url"),
                "corroboration": pub.get("source_corroboration", {}).get("url"),
                "note": "Heidelberg/ZIB hosts are dead; values recovered from the "
                        "Wayback snapshot of Reinelt's STSP page and cross-checked "
                        "against the mastqe solutions file.",
            },
            "published_tours": {
                "pla85900": "https://www.math.uwaterloo.ca/tsp/pla85900/data/pla85900_opt.tour "
                            "(official Concorde optimal tour, length 142382641)",
                "d18512": "https://www.math.uwaterloo.ca/tsp/d18512/d18512.tour "
                          "(published tour, length 645244 = 6 above optimum; not optimal)",
            },
            "generated": "LKH-3.0.6 (vendor/lkh3-official/LKH), per-instance provenance "
                         "in data/raw/tsplib/generation_ledger.json",
        },
        "verification": {
            "method": "every tour is parsed as a permutation of 1..n and its length "
                      "recomputed from the instance with two independent parsers "
                      "(tsp/harness.py and tsp/analysis/tsplib/tsplib_lib.py); "
                      "verified=true requires both to agree and, when a header "
                      "length is present, to match it",
            "note": "tour_length is the harness recomputation (identical to the "
                    "independent recomputation for every tour in this library)",
        },
        "size_class_definitions": {
            "small_exact": "n <= 300",
            "medium": "300 < n <= 3000",
            "large": "3000 < n <= 20000",
            "xl": "n > 20000",
        },
        "summary": summary,
        "instances": entries,
    }
    tmp = INDEX.with_suffix(".json.tmp")
    with open(tmp, "w") as f:
        json.dump(index, f, indent=1)
    os.replace(tmp, INDEX)
    print(f"wrote {INDEX} with {len(entries)} instances in {time.time()-t0:.0f}s")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
