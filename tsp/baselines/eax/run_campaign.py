#!/usr/bin/env python3
"""Campaign driver for the vendored GA-EAX-restart baseline.

Every measured cell is a *fresh process* run in its own freshly created working
directory (so ``bestSolution.txt`` and any other cwd artefacts stay local).  A
cell directory contains:

    cmd.txt       exact command line, working directory, env overrides
    stdout.log    EAX stdout (generation lines + final tour)
    stderr.log    EAX stderr (normally empty)
    time.txt      /usr/bin/time -f 'key=value' output (wall/user/sys/maxrss)
    meta.json     params + parsed timing + independent verification result

Run directories are resume-safe: a cell with ``meta.json["status"] == "ok"``
is skipped unless ``--force`` is given.

Usage
-----
    python3 run_campaign.py validate [--force] [--jobs 2] [--cores 20,21]
    python3 run_campaign.py grid     [--force] [--jobs 2] [--cores 20,21]
    python3 run_campaign.py param    [--force] [--jobs 2] [--cores 20,21]
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import os
import shlex
import subprocess
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # <repo>/tsp/baselines/eax -> <repo>
EAX = HERE / "bin" / "GA-EAX-restart"  # matches tsp/harness.py EAX_BIN_CANDIDATES
RUNS = ROOT / "tsp" / "runs" / "eax"
INST = RUNS / "instances"
TIME_FMT = "wall_s=%e\nuser_s=%U\nsys_s=%S\nmaxrss_kb=%M\nexit_status=%x"

sys.path.insert(0, str(HERE))
from verify_eax import verify  # noqa: E402

# name -> (path, TSPLIB optimum or None)
INSTANCES = {
    "eil101": (ROOT / "data/raw/instances/TSP-eil101/eil101.tsp", 629),
    "pr1002": (ROOT / "data/raw/instances/TSP-pr1002/pr1002.tsp", 259045),
    "pr2392": (ROOT / "data/raw/instances/TSP-pr2392/pr2392.tsp", 378032),
    "u1000": (INST / "u1000.tsp", None),
    "u5000": (INST / "u5000.tsp", None),
}
GRID_ORDER = ["eil101", "u1000", "pr1002", "pr2392", "u5000"]
BUDGETS = [5, 20, 60]
SEEDS = [1, 2]
DEFAULT_POP, DEFAULT_OFF = 100, 30
PARAM_OFFS = {
    "pop30_off30": (30, 30),
    "pop30_off50": (30, 50),
    "pop100_off30": (100, 30),
    "pop100_off50": (100, 50),
    "pop200_off30": (200, 30),
    "pop200_off50": (200, 50),
}

_print_lock = threading.Lock()


def log(msg: str) -> None:
    with _print_lock:
        print(f"[{dt.datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cell(
    outdir: Path,
    instance_name: str,
    pop: int,
    offspring: int,
    optimum: int,
    cutoff: int,
    seed: int,
    core: int,
    kind: str,
    force: bool = False,
    ulimit_virt_mb: int | None = None,
) -> dict:
    """Run one cell (fresh process, fresh cwd) and verify its final tour."""
    outdir.mkdir(parents=True, exist_ok=True)
    meta_path = outdir / "meta.json"
    if meta_path.exists() and not force:
        try:
            old = json.loads(meta_path.read_text())
            if old.get("status") == "ok":
                log(f"skip (done): {outdir.relative_to(ROOT)}")
                return old
        except json.JSONDecodeError:
            pass

    inst_path, known_opt = INSTANCES[instance_name]
    if not inst_path.exists():
        raise FileNotFoundError(inst_path)
    if not EAX.exists():
        raise FileNotFoundError(f"{EAX} missing; run build.sh")

    cmd = [
        "taskset", "-c", str(core),
        "/usr/bin/time", "-o", "time.txt", "-f", TIME_FMT,
        str(EAX), str(inst_path), str(pop), str(offspring),
        str(optimum), str(cutoff), str(seed),
    ]
    cmd_txt = (
        f"# cwd: {outdir}\n# instance: {instance_name} -> {inst_path}\n"
        f"# instance_sha256: {sha256_file(inst_path)}\n"
        f"# started_utc: {dt.datetime.now(dt.timezone.utc).isoformat()}\n"
        + " ".join(shlex.quote(c) for c in cmd)
        + "\n"
    )
    (outdir / "cmd.txt").write_text(cmd_txt)
    for fname in ("stdout.log", "stderr.log", "time.txt", "meta.json"):
        p = outdir / fname
        if p.exists():
            p.unlink()

    preexec = None
    if ulimit_virt_mb:
        # Belt-and-braces memory ceiling: never exceed the declared RSS budget.
        def preexec():  # noqa: E306  (runs after fork, before exec)
            import resource
            lim = ulimit_virt_mb * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (lim, lim))

    t0 = dt.datetime.now(dt.timezone.utc)
    with open(outdir / "stdout.log", "wb") as fout, open(outdir / "stderr.log", "wb") as ferr:
        proc = subprocess.run(
            cmd, cwd=outdir, stdout=fout, stderr=ferr, preexec_fn=preexec
        )
    t1 = dt.datetime.now(dt.timezone.utc)

    time_info: dict = {}
    tfile = outdir / "time.txt"
    if tfile.exists():
        for line in tfile.read_text().split():
            if "=" in line:
                k, v = line.split("=", 1)
                time_info[k] = float(v) if "." in v else int(v)
    cpu_s = None
    if "user_s" in time_info and "sys_s" in time_info:
        cpu_s = round(float(time_info["user_s"]) + float(time_info["sys_s"]), 3)

    text = (outdir / "stdout.log").read_text(errors="replace")
    try:
        ver = verify(inst_path, text)
    except Exception as exc:  # noqa: BLE001 - record failures, never fabricate
        ver = {"valid": False, "error": f"verifier exception: {exc!r}"}

    status = "ok" if (proc.returncode == 0 and ver.get("valid")) else "error"
    vcost = ver.get("verified_cost") if status == "ok" else None
    meta = {
        # --- fields compatible with tsp/harness.py RunResult (so the shared
        # harness can aggregate these run dirs: load_results()/summarize()).
        "solver": "eax",
        "instance": instance_name,
        "n": ver.get("instance_n"),
        "budget": float(cutoff),
        "seed": seed,
        "status": status,
        "cost_at_budget": vcost,
        "final_cost": vcost,
        "verified": bool(ver.get("valid")),
        "wall_s": time_info.get("wall_s"),
        "cpu_s": cpu_s,
        "extra": {
            "reported_bestval": ver.get("claimed_cost"),
            "returncode": proc.returncode,
            "pop": pop,
            "offspring": offspring,
            "optimum_arg": optimum,
            "core": core,
            "kind": kind,
            "eax": ver.get("eax_meta"),
        },
        # --- detailed protocol record for this baseline lab
        "kind": kind,
        "outdir": str(outdir.relative_to(ROOT)),
        "instance_path": str(inst_path),
        "instance_sha256": sha256_file(inst_path),
        "known_optimum": known_opt,
        "params": {
            "pop": pop,
            "offspring": offspring,
            "optimum_arg": optimum,
            "cutoff_s": cutoff,
            "seed": seed,
            "core": core,
        },
        "command": cmd,
        "exit_code": proc.returncode,
        "started_utc": t0.isoformat(),
        "finished_utc": t1.isoformat(),
        "user_s": time_info.get("user_s"),
        "sys_s": time_info.get("sys_s"),
        "maxrss_kb": time_info.get("maxrss_kb"),
        "rlimit_as_mb": ulimit_virt_mb,
        "wall_clock_elapsed_s": round((t1 - t0).total_seconds(), 3),
        "eax": ver.get("eax_meta"),
        "verification": {
            "valid": ver.get("valid"),
            "claimed_cost": ver.get("claimed_cost"),
            "verified_cost": ver.get("verified_cost"),
            "tour_is_permutation": ver.get("tour_is_permutation"),
            "tour_sha256": ver.get("tour_sha256"),
            "error": ver.get("error"),
        },
    }
    meta_path.write_text(json.dumps(meta, indent=2) + "\n")
    log(
        f"done: {outdir.relative_to(ROOT)} cost={ver.get('verified_cost')} "
        f"cpu={cpu_s}s wall={meta['wall_s']}s rss={meta['maxrss_kb']}KB "
        f"status={status}"
    )
    return meta


def _parse_cores(s: str) -> list[int]:
    cores = [int(x) for x in s.split(",") if x.strip()]
    if not cores:
        raise ValueError("no cores given")
    return cores


def run_cells(cells: list[dict], jobs: int, cores: list[int], force: bool) -> None:
    """Run cells with bounded concurrency, pinning worker i to cores[i % len]."""
    if len(cores) < jobs:
        cores = (cores * jobs)[:jobs]
    n_ok = n_err = 0

    def worker(idx: int, cell: dict) -> dict:
        return run_cell(core=cores[idx % len(cores)], force=force, **cell)

    with cf.ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = [ex.submit(worker, i, c) for i, c in enumerate(cells)]
        for fut in cf.as_completed(futs):
            try:
                m = fut.result()
                if m.get("status") == "ok":
                    n_ok += 1
                else:
                    n_err += 1
            except Exception as exc:  # noqa: BLE001
                n_err += 1
                log(f"CELL FAILED: {exc!r}")
    log(f"campaign finished: {n_ok} ok, {n_err} failed/error")


# ---------------------------------------------------------------------------
# Campaign definitions
# ---------------------------------------------------------------------------
def cells_validate() -> list[dict]:
    # Generous budgets with the known optimum passed in: EAX exits as soon as it
    # reaches the optimum, so this also measures time-to-optimum when it hits.
    plan = {"eil101": 30, "pr1002": 60, "pr2392": 120}
    return [
        dict(
            outdir=RUNS / "validation" / name,
            instance_name=name,
            pop=DEFAULT_POP,
            offspring=DEFAULT_OFF,
            optimum=INSTANCES[name][1],
            cutoff=cutoff,
            seed=1,
            kind="validation",
        )
        for name, cutoff in plan.items()
    ]


def cells_grid() -> list[dict]:
    cells = []
    for name in GRID_ORDER:
        for budget in BUDGETS:
            for seed in SEEDS:
                cells.append(
                    dict(
                        outdir=RUNS / name / f"{budget}s" / f"seed{seed}",
                        instance_name=name,
                        pop=DEFAULT_POP,
                        offspring=DEFAULT_OFF,
                        # optimum=-1 => never early-exit: full CPU budget is
                        # consumed, which keeps the budget axis comparable
                        # across solvers.
                        optimum=-1,
                        cutoff=budget,
                        seed=seed,
                        kind="grid",
                    )
                )
    return cells


def cells_param() -> list[dict]:
    cells = []
    for name in ["u1000", "u5000"]:
        for label, (pop, off) in PARAM_OFFS.items():
            cells.append(
                dict(
                    outdir=RUNS / "param" / name / label / "seed1",
                    instance_name=name,
                    pop=pop,
                    offspring=off,
                    optimum=-1,
                    cutoff=20,
                    seed=1,
                    kind="param",
                )
            )
    return cells


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("campaign", choices=["validate", "grid", "param"])
    ap.add_argument("--jobs", type=int, default=2, help="concurrent EAX processes (<=3)")
    ap.add_argument("--cores", default="20,21,22,23")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    if args.jobs > 3:
        ap.error("protocol forbids more than 3 concurrent EAX processes")
    cores = _parse_cores(args.cores)
    if args.campaign == "validate":
        cells = cells_validate()
    elif args.campaign == "grid":
        cells = cells_grid()
    else:
        cells = cells_param()
    log(f"campaign={args.campaign}: {len(cells)} cells, jobs={args.jobs}, cores={cores}")
    run_cells(cells, args.jobs, cores, args.force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
