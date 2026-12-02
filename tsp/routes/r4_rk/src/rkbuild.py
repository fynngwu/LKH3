"""RK dataset builder: rank-stratified positives/negatives from reference tours.

Labels (offline research instrument only -- AGENTS.md §4; never read by a solver):
  1 = edge of the reference tour (TSPLIB tour where present, else LKH long run)
  0 = sampled non-tour edge

Sampling control (report §1.1): negatives are stratified by the rank bucket of
one endpoint, so a trivial "rank predicts everything" model can exist but cannot
dominate, and evaluation is reported *within* buckets (the decision-relevant
metric for a candidate set).

Usage:
  .venv/bin/python tsp/routes/r4_rk/src/rkbuild.py --instances pr1002,d1291 --neg-per-rank 60
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import rkdata
from rkfeatures import FeatBank

# Each bucket = [lo, hi) of the min endpoint rank.  Buckets 0..9 are the first
# ten ranks individually -- those decide candidate-set membership at k<=10 -- and
# the rest is pooled so every bucket still has negatives.
BUCKETS = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8),
           (8, 10), (10, 60)]


RANK_CAP = 25   # LKH with MaxCandidates=5 never looks past rank ~5; we cap at
                # rank 24 so strata stay meaningful and negatives are exact.
NBUCK = 10      # ten strata; ranks >= 60 are out of range (LKH k=5 territory)


def bucket_of(r: int) -> int:
    """Bucket index 0..9 for a rank; -1 outside [0, 59]."""
    if r < 0:
        return -1
    for k in range(NBUCK):
        lo, hi = BUCKETS[k]
        if lo <= r < hi:
            return k
    return -1


def ranks_for(fb: FeatBank, ei, ej):
    """0-based NN rank of j at i and of i at j, restricted to i's kq nearest.

    Rank r means "j is i's (r+1)-th nearest neighbour among i's kq nearest
    (distance, then node id)".  Beyond kq the rank is capped at kq + 5, i.e. the
    stratum is 'outside the candidate-relevant range' -- the exact value there
    does not matter because LKH never reaches it with MaxCandidates=5."""
    n = len(ei)
    ri = np.empty(n, dtype=np.int64); rj = np.empty(n, dtype=np.int64)
    cache: dict[int, dict[int, int]] = {}
    for t in range(n):
        a, b = int(ei[t]), int(ej[t])
        for x in (a, b):
            if x not in cache:
                js = fb._knn_ids_by_dist(x)
                cache[x] = {int(v): int(q) for q, v in enumerate(js)}
        ri[t] = cache[a].get(b, fb.kq + 5)
        rj[t] = cache[b].get(a, fb.kq + 5)
    return ri, rj


def instance_edges(inst, tour, neg_per_bucket=40, seed=0, cap_frac=0.45):
    """Rows = all tour edges (label 1) + rank-stratified sampled non-tour edges (0).

    Stratum of a negative = rank bucket of its *min endpoint rank*, so the
    structure of the label distribution is controlled, and every metric is also
    reported per stratum (report §1.1).
    """
    fb = FeatBank(inst)
    n = inst.n
    rng = np.random.default_rng(seed)
    tout = np.asarray(tour, dtype=np.int64)
    tout = tout - 1                     # 1-based file -> 0-based nodes
    assert tout.min() == 0 and tout.max() == n - 1
    lo = np.minimum(tout, np.roll(tout, -1))
    hi = np.maximum(tout, np.roll(tout, -1))
    tour_key = set(int(a) * n + int(b) for a, b in zip(lo, hi))

    # tag each node with the rank of its 0-th..kq-th nearest neighbour once
    knn = {x: fb._knn_ids_by_dist(x) for x in range(n)}

    neg_i: list[int] = []; neg_j: list[int] = []
    seen = set()
    for bk, (rlo, rhi) in enumerate(BUCKETS):
        got = 0; tries = 0; want = neg_per_bucket
        rhi_eff = min(rhi - 1, fb.kq - 1)
        rlo = max(rlo, 0)
        rhi_eff = min(rhi - 1, fb.kq - 1, min(RANK_CAP, fb.kq) - 1)
        if rhi_eff < rlo:
            continue
        while got < want and tries < 60 * want:
            tries += 1
            a = int(rng.integers(0, n))
            r = int(rng.integers(rlo, rhi_eff + 1))
            b = int(knn[a][r])
            key = (min(a, b), max(a, b))
            kk = key[0] * n + key[1]
            if kk in tour_key or kk in seen:
                continue
            seen.add(kk)
            neg_i.append(key[0]); neg_j.append(key[1])
            got += 1
    ei = np.concatenate([lo, np.asarray(neg_i, np.int64)])
    ej = np.concatenate([hi, np.asarray(neg_j, np.int64)])
    y = np.concatenate([np.ones(len(lo)), np.zeros(len(neg_i))])
    ri, rj = ranks_for(fb, ei, ej)
    feats = fb.compute(ei, ej)
    feats["rank_min"] = np.minimum(ri, rj).astype(np.float64)
    feats["rank_max"] = np.maximum(ri, rj).astype(np.float64)
    feats["rank_sum"] = (ri + rj).astype(np.float64)
    feats["rank_asym"] = np.abs(ri - rj) / (ri + rj + 1.0)
    feats["d_int"] = fb.pd(inst, ei + 1, ej + 1).astype(np.float64)
    bk_arr = np.array([bucket_of(int(r)) for r in np.minimum(ri, rj)])
    keep = bk_arr >= 0
    out = {"edge_i": ei[keep], "edge_j": ej[keep], "y": y[keep],
           "bucket": bk_arr[keep], "rank": np.minimum(ri, rj)[keep]}
    for kname, v in feats.items():
        out[kname] = np.asarray(v, dtype=np.float64)[keep]
    # cap positives so no instance dominates the pooled training set
    n_pos = int(out["y"].sum())
    cap = int(cap_frac * len(out["y"]) / (1 - cap_frac))
    if n_pos > cap:
        pos_idx = np.flatnonzero(out["y"] == 1)
        neg_idx = np.flatnonzero(out["y"] == 0)
        sel = np.concatenate([rng.choice(pos_idx, cap, replace=False), neg_idx])
        sel.sort()
        out = {k: v[sel] for k, v in out.items()}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", default="dev")
    ap.add_argument("--instances", default="")
    ap.add_argument("--neg-per-bucket", type=int, default=40)
    ap.add_argument("--tag", default="g0")
    args = ap.parse_args(argv)
    names = [x.strip() for x in args.instances.split(",") if x.strip()]
    if not names:
        names = [x["name"] for x in rkdata.split(args.splits)]
    acc: list[dict] = []
    t0 = time.time()
    for nm in names:
        t1 = time.time()
        inst = rkdata.load(nm)
        tour, lab = rkdata.reference_tour(nm)
        d = instance_edges(inst, tour, neg_per_bucket=args.neg_per_bucket, seed=(sum(ord(c) for c in nm) * 7919) % 100003)
        d["split"] = args.splits
        d["ref_label"] = lab
        d.pop("inst", None)
        acc.append(dict(name=nm, **{k: v for k, v in d.items()
                                    if k in ("split", "ref_label")}, n=inst.n,
                        rows=len(d["y"]), pos=int(d["y"].sum()),
                        secs=round(time.time() - t1, 1)))
        print(f"{nm:12s} n={inst.n:5d} rows={len(d['y']):6d} pos={int(d['y'].sum()):5d} "
              f"ref={lab} {time.time()-t1:.1f}s", flush=True)
        np.savez_compressed(rkdata.DATA / f"ds_{args.tag}_{nm}.npz",
                            **{k: v for k, v in d.items() if isinstance(v, np.ndarray)},
                            split=args.splits, ref_label=lab)
    (rkdata.DATA / f"manifest_{args.tag}.json").write_text(
        json.dumps({"instances": acc, "neg_per_bucket": args.neg_per_bucket,
                    "secs": round(time.time() - t0, 1)}, indent=1))
    print("total", f"{time.time()-t0:.1f}s")


def load_tag(tag: str, split: str) -> dict[str, dict]:
    man = json.loads((rkdata.DATA / f"manifest_{tag}.json").read_text())
    out = {}
    for it in man["instances"]:
        if it["split"] != split:
            continue
        z = np.load(rkdata.DATA / f"ds_{tag}_{it['name']}.npz", allow_pickle=True)
        out[it["name"]] = {k: z[k] for k in z.files}
    return out


if __name__ == "__main__":
    main()
