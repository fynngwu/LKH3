"""One dev parser/structure smoke fixture; never a solver benchmark."""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BINARY = "vendor/lkh3-official/LKH"
INSTANCE = "data/raw/tsplib/instances/eil101.tsp"
REFERENCE = "data/raw/tsplib/tours/eil101.tour"
PARAMETERS = {
    "RUNS": 1, "MAX_TRIALS": 1, "SEED": 1, "TIME_LIMIT": 1,
    "STOP_AT_OPTIMUM": "NO", "TRACE_LEVEL": 0,
}


def main():
    with tempfile.TemporaryDirectory(prefix="tool-refdiff-") as tmp:
        tmp = Path(tmp)
        config, output = tmp / "fixture.par", tmp / "fixture.tour"
        # Reference path/value is not opened or passed to the solver. No
        # harness defaults that could insert a known optimum are involved.
        options = {"PROBLEM_FILE": ROOT / INSTANCE, "OUTPUT_TOUR_FILE": output, **PARAMETERS}
        config.write_text("".join(f"{k} = {v}\n" for k, v in options.items()))
        subprocess.run([str(ROOT / BINARY), str(config)], cwd=tmp, check=True,
                       capture_output=True, timeout=5)
        offline = subprocess.run(
            [sys.executable, "-m", "tsp.mathtools.refdiff", INSTANCE,
             "--solver-tour", str(output), "--ref-tour", REFERENCE, "--paths", "all"],
            cwd=ROOT, check=True, text=True, capture_output=True, timeout=10,
        )
    rep = json.loads(offline.stdout)
    result = {
        "purpose": "one offline paired structural smoke fixture; not a benchmark",
        "binary": BINARY, "binary_sha256": hashlib.sha256((ROOT / BINARY).read_bytes()).hexdigest(),
        "parameters": PARAMETERS, "instance": INSTANCE, "reference": REFERENCE,
        "reference_check": rep["reference"], "n": len(rep["tour_solver"]), "move_k": rep["move_k"],
        "paths": {scope: {**{k: v for k, v in path.items() if k != "profile"},
                          "cost_profile": None if path["profile"] is None else path["profile"]["costs"]}
                  for scope, path in rep["paths"].items()},
    }
    for key in ("cost_solver", "cost_ref", "gap", "k", "n_transition_systems", "transition_status",
                "n_decompositions", "n_decompositions_observed", "n_trails", "trail_gains", "consistent"):
        result[key] = rep[key]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
