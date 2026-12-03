#!/usr/bin/env python3
"""R4-LS: independent-lab corroboration of E4-LS-002 on the EV lab's baseline
runs (research/agents/R4/ev/data/baseline_dev, the 'R4_TRIAL_FILE' instrument).

Reads the EV per-trial CSVs (their own instrument -- INDEPENDENT of the R4-LS
build), and reports per-run: trials, improvements, last-improvement fraction,
number of distinct costs.  No arithmetic that re-derives the last-improvement
law is used; only counting and one division per run.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
EV = ROOT / "research/agents/R4/ev/data/baseline_dev/runs/ref"
OUT = Path(__file__).resolve().parent / "data"


def main():
    rows = []
    for f in sorted(EV.glob("*/*/seed*/trials.csv")):
        d = pd.read_csv(f)
        if len(d) < 5:
            continue
        inst, budget, seed = f.parts[-4], f.parts[-3], f.parts[-2]
        imp = d[d["improved"] == 1]
        last = int(imp["trial"].max()) if len(imp) else 1
        rows.append({"inst": inst, "budget": budget, "seed": seed, "T": len(d),
                     "imps": len(imp), "last": last, "frac": last / len(d),
                     "distinct": int(d["cost"].nunique())})
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "ev_last_improvement.csv", index=False)
    big = R[R["T"] >= 100]
    print(len(R), "runs,", len(big), "with T>=100")
    print("frac quantiles:", big["frac"].quantile([.1, .25, .5, .75, .9]).round(3).to_dict())
    print("max frac:", big["frac"].max(), "runs improving after 0.5T:", int((big["frac"] > .5).sum()), "/", len(big))
    print("improvements per run quantiles:", big["imps"].quantile([.1, .5, .9]).to_dict())
    print("distinct/T medians:", big.groupby("inst").apply(
        lambda g: (g["distinct"] / g["T"]).median()).round(3).to_dict())


if __name__ == "__main__":
    main()
