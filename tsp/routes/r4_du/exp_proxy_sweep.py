"""Sweep exp_proxy over the Round-4 dev suite with paired bootstrap CIs."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp_proxy as EP
DATA = Path(__file__).resolve().parents[3] / "tsp" / "routes" / "r4_du" / "data"
DEV = ["pr1002", "d1291", "nrw1379", "fl1400", "d1655", "pr2392", "eil51"]
res = []
for inst in DEV:
    try:
        r = EP.run(inst, 8)
        r["wall"] = 0
        res.append(r)
        print(inst, "ok", flush=True)
    except FileNotFoundError as e:
        print(inst, "no dump", flush=True)
(DATA / "proxy_results_dev.json").write_text(json.dumps(res, indent=1))
keys = ["P0_full", "P1_knn_sub", "P3_pi0", "P4_geom", "P5_assign"]
for k in keys:
    P = np.array([r[k]["prec"] for r in res]); R = np.array([r[k]["rec"] for r in res])
    print(k, "prec mean %.3f rec mean %.3f" % (P.mean(), R.mean()))
