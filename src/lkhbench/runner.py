"""Experiment definitions and the resumable run loop.

Design goals (in priority order):
  1. **Reproducible** — a run directory holds every input needed to re-execute
     it (parameter file, instance copy, environment snapshot) and every output
     (log, solution, decoded metrics).  Nothing depends on shell history.
  2. **Resumable / interruptible** — each (config, instance, seed) cell is one
     JSON record written atomically as soon as it finishes; re-running the same
     experiment skips completed cells.  Ctrl-C loses at most one cell.
  3. **Bounded resources** — `--max-workers` caps parallelism; LKH-3 is
     single-threaded, so workers map to cores.

Deliberately *not* here: any notion of a "best algorithm", online tuning, or
RL.  This is a measuring instrument.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Iterable

from .instances import Instance, parse_tsp_like
from .lkh import RunSpec, objective_of, run_lkh

ROOT = Path(__file__).resolve().parents[2]
INSTANCES = ROOT / "experiments" / "instances.json"
DEFAULT_RUNS_DIR = ROOT / "data" / "runs"


# --------------------------------------------------------------------------- #
# configuration
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Config:
    """One solver configuration under test."""

    name: str
    binary: Path
    runs: int = 1
    max_trials: int | None = None
    extra_params: dict[str, str] = field(default_factory=dict)
    note: str = ""

    def spec(self, time_limit_s: float, seed: int) -> RunSpec:
        return RunSpec(
            lkh_binary=Path(self.binary),
            time_limit_s=time_limit_s,
            runs=self.runs,
            max_trials=self.max_trials,
            seed=seed,
            extra_params=dict(self.extra_params),
        )


@dataclass(frozen=True)
class Experiment:
    name: str
    configs: list[Config]
    instance_ids: list[str]
    seeds: list[int]
    time_limit_s: float
    split: str = "dev"
    hypothesis: str = ""
    note: str = ""

    def cells(self) -> Iterable[tuple[Config, str, int]]:
        for cfg in self.configs:
            for iid in self.instance_ids:
                for seed in self.seeds:
                    yield cfg, iid, seed


# --------------------------------------------------------------------------- #
# instance access
# --------------------------------------------------------------------------- #
def load_manifest() -> dict:
    return json.loads(INSTANCES.read_text())


def manifest_entries() -> dict[str, dict]:
    return {e["id"]: e for e in load_manifest()["instances"]}


def load_instance(instance_id: str) -> tuple[Instance, dict]:
    entry = manifest_entries()[instance_id]
    inst = parse_tsp_like(ROOT / entry["files"]["instance"])
    return inst, entry


# --------------------------------------------------------------------------- #
# environment capture
# --------------------------------------------------------------------------- #
def environment_snapshot(binary: Path) -> dict:
    def out(cmd: list[str]) -> str:
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
        except Exception as exc:  # pragma: no cover - environment dependent
            return f"<unavailable: {exc}>"

    import hashlib

    md5 = None
    if Path(binary).exists():
        md5 = hashlib.md5(Path(binary).read_bytes()).hexdigest()
    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "hostname": socket.gethostname(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "python": sys.version.split()[0],
        "gcc": out(["gcc", "--version"]).splitlines()[0] if out(["gcc", "--version"]) else None,
        "lkh_binary": _rel(binary) if Path(binary).exists() else str(binary),
        "lkh_binary_md5": md5,
        "cpu_model": next(
            (l.split(":", 1)[1].strip() for l in Path("/proc/cpuinfo").read_text().splitlines() if "model name" in l),
            None,
        ),
        "kernel": platform.release(),
    }


# --------------------------------------------------------------------------- #
# run loop
# --------------------------------------------------------------------------- #
def _rel(path: Path) -> str:
    """Path relative to the repo when possible, absolute otherwise.

    Run directories are normally under `data/runs`, but tests and ad-hoc
    experiments may live in a temporary directory; both must be recorded.
    """
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(Path(path).resolve())


def cell_path(exp_dir: Path, cfg: Config, iid: str, seed: int) -> Path:
    return exp_dir / "cells" / f"{cfg.name}__{iid}__s{seed}.json"


def fleet_params(inst: Instance, cfg: Config, slack: float | None = None) -> dict:
    """Vehicle count to pin in the parameter file (Gate 0, see lkhbench.problems).

    LKH fixes the CVRP fleet for the whole search and defaults to the *minimum*
    fleet, which leaves zero capacity slack on instances generated to be tight.
    Every routing cell therefore states its fleet explicitly: the config may
    pin its own ``VEHICLES`` (an experimental variable), otherwise the harness
    rule ``K_min + slack`` applies.
    """
    from .problems import fleet_for

    if inst.problem_type == "TSP" or "VEHICLES" in cfg.extra_params:
        return {}
    k = fleet_for(inst, slack)
    return {"VEHICLES": str(k)} if k else {}


def run_cell(inst: Instance, entry: dict, cfg: Config, seed: int, time_limit_s: float,
             workdir: Path, slack: float | None = None) -> dict:
    """Execute one (config, instance, seed) cell and return its record."""
    from .problems import describe

    fleet = fleet_params(inst, cfg, slack)
    if fleet:
        cfg = Config(**{**asdict(cfg), "extra_params": dict(cfg.extra_params) | fleet})
    res = run_lkh(inst, cfg.spec(time_limit_s, seed), workdir)
    obj, reason = objective_of(inst, res.routes)
    feasible = reason == ""
    bks = float(entry["bks"])
    gap = None
    if feasible and obj is not None:
        gap = (obj - bks) / bks * 100.0
    record = {
        "config": cfg.name,
        "instance": entry["id"],
        "family": entry["family"],
        "level": entry["level"],
        "split": entry["split"],
        "n": inst.n,
        "seed": seed,
        "time_limit_s": time_limit_s,
        "lkh_gain": res.gain,
        "lkh_cost": res.cost,
        "lkh_penalty": res.penalty,
        "objective": obj,
        "feasible": feasible,
        "infeasibility_reason": reason,
        "bks": bks,
        "gap_pct": gap,
        "wall_s": res.elapsed_s,
        "timed_out": res.timed_out,
        "returncode": res.returncode,
        "n_routes": len([r for r in res.routes if r]),
        "fleet": describe(inst, int(fleet["VEHICLES"]) if fleet else None),
        "config_definition": asdict(cfg) | {"binary": _rel(cfg.binary)},
        "run_dir": _rel(workdir),
        "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    # cross-check: when LKH reports a feasible solution our evaluator must agree
    if res.penalty == 0 and obj is not None:
        record["verifier_agrees"] = abs(obj - (res.cost or 0)) <= max(1e-6, 1e-6 * obj)
    else:
        record["verifier_agrees"] = None
    return record


def run_experiment(exp: Experiment, max_workers: int = 1, resume: bool = True,
                   runs_dir: Path | None = None, only: list[str] | None = None,
                   progress: Callable[[dict], None] | None = None,
                   vehicle_slack: float | None = None) -> Path:
    """Run every pending cell of ``exp``; returns the experiment directory."""
    exp_dir = (runs_dir or DEFAULT_RUNS_DIR) / exp.name
    (exp_dir / "cells").mkdir(parents=True, exist_ok=True)
    manifest = manifest_entries()

    # frozen-test guard: refuse to touch the test split unless explicitly asked
    forbidden = [i for i in exp.instance_ids if manifest[i]["split"] == "test"]
    if forbidden and exp.split != "test":
        raise SystemExit(
            f"experiment {exp.name!r} targets frozen test instances {forbidden}; "
            "set split='test' explicitly"
        )

    plan_path = exp_dir / "experiment.json"
    if not plan_path.exists():
        plan_path.write_text(json.dumps(asdict(exp) | {
            "configs": [asdict(c) | {"binary": str(c.binary)} for c in exp.configs],
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }, indent=2) + "\n")
        (exp_dir / "environment.json").write_text(json.dumps({
            "per_config": {c.name: environment_snapshot(c.binary) for c in exp.configs}
        }, indent=2) + "\n")

    cells = list(exp.cells())
    if only:
        cells = [c for c in cells if c[1] in only]
    pending = [c for c in cells if not (resume and cell_path(exp_dir, *c).exists())]
    print(f"[{exp.name}] {len(cells)} cells, {len(cells) - len(pending)} done, "
          f"{len(pending)} to run, workers={max_workers}", flush=True)

    if max_workers <= 1:
        for cfg, iid, seed in pending:
            _execute(exp, exp_dir, cfg, iid, seed, manifest, progress, vehicle_slack)
    else:
        from concurrent.futures import ThreadPoolExecutor, as_completed
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = {
                pool.submit(_execute, exp, exp_dir, cfg, iid, seed, manifest, progress,
                            vehicle_slack): (cfg, iid, seed)
                for cfg, iid, seed in pending
            }
            for fut in as_completed(futures):
                fut.result()
    return exp_dir


def _execute(exp: Experiment, exp_dir: Path, cfg: Config, iid: str, seed: int,
             manifest: dict, progress, vehicle_slack: float | None = None) -> None:
    inst, entry = load_instance(iid)
    workdir = exp_dir / "runs" / cfg.name / iid / f"s{seed}"
    record = run_cell(inst, entry, cfg, seed, exp.time_limit_s, workdir, vehicle_slack)
    target = cell_path(exp_dir, cfg, iid, seed)
    tmp = target.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(record, indent=2) + "\n")
    tmp.replace(target)  # atomic: a crash never leaves a half-written cell
    if progress:
        progress(record)


# --------------------------------------------------------------------------- #
# aggregation
# --------------------------------------------------------------------------- #
CSV_FIELDS = [
    "experiment", "config", "instance", "family", "level", "split", "n", "seed",
    "time_limit_s", "objective", "feasible", "gap_pct", "lkh_penalty", "wall_s",
    "timed_out", "n_routes", "verifier_agrees",
]


def collect(exp_dir: Path) -> list[dict]:
    rows = []
    for f in sorted((exp_dir / "cells").glob("*.json")):
        r = json.loads(f.read_text())
        r["experiment"] = exp_dir.name
        rows.append(r)
    return rows


def write_csv(rows: list[dict], path: Path) -> None:
    import csv

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def summarize(rows: list[dict]) -> list[dict]:
    """Per (config, instance) summary: mean gap among feasible runs, feasibility rate."""
    groups: dict[tuple[str, str], list[dict]] = {}
    for r in rows:
        groups.setdefault((r["config"], r["instance"]), []).append(r)
    out = []
    for (cfg, iid), rs in sorted(groups.items()):
        feas = [r for r in rs if r["feasible"]]
        gaps = [r["gap_pct"] for r in feas if r["gap_pct"] is not None]
        out.append({
            "config": cfg,
            "instance": iid,
            "family": rs[0]["family"],
            "level": rs[0]["level"],
            "n": rs[0]["n"],
            "n_runs": len(rs),
            "feasibility_rate": len(feas) / len(rs),
            "mean_gap_pct": (sum(gaps) / len(gaps)) if gaps else None,
            "best_gap_pct": min(gaps) if gaps else None,
            "mean_wall_s": sum(r["wall_s"] for r in rs) / len(rs),
            "median_penalty": sorted(r["lkh_penalty"] or 0 for r in rs)[len(rs) // 2],
        })
    return out
