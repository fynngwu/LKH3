"""QV E2c: exact Q/g structure at n=8 on multi-attractor instances, aggregated in
one process (entry-point argv is unreliable in this runtime, see REPORT)."""
import glob
import json
import os
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import engine3 as E
import e2
import e2b
import landscape as LA

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def main():
    files = sorted(glob.glob(os.path.join(DATA, "inst_*_n8_*.json")))
    outs = []
    for fn in files[:8]:
        outs.append(e2b.one(fn))
    agg = dict(n_inst=len(outs),
               blind_bad=sum(o['b1_bad_frac'] for o in outs) / len(outs),
               sep1=sum(o['sep_H']['1'][0] for o in outs) / len(outs),
               sep2=sum(o['sep_H']['2'][0] for o in outs) / len(outs),
               sep3=sum(o['sep_H']['3'][0] for o in outs) / len(outs))
    print("AGG n8:", json.dumps(agg))
    with open(os.path.join(DATA, "e2c_n8.json"), "w") as f:
        json.dump(dict(per_instance=outs, agg=agg), f, indent=1)


if __name__ == "__main__":
    main()
