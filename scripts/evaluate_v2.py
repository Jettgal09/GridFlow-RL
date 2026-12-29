"""
Main test, seeds 50000-50009. Meant to be run once, after the design is frozen.

  uv run python scripts/evaluate_v2.py            # -> results_v2/eval.csv
  uv run python scripts/evaluate_v2.py --smoke    # quick code check on development seeds
"""
import argparse
import glob
import os
import sys

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from gridflow import scenarios as S
from gridflow.controllers import Actuated, FixedTime, MaxPressure, run_episode
from gridflow.sim import Network

GRIDS, MIN_GREEN = (6, 4, 3, 2), 5
BASELINES = {
    "fixed_time": lambda: FixedTime(15),
    "actuated": lambda: Actuated(5, 25, 2),
    "actuated+shield": lambda: Actuated(5, 25, 2, use_shield=True),
    "max_pressure": lambda: MaxPressure(18),
    "max_pressure+shield": lambda: MaxPressure(22, use_shield=True),
}


def job(a):
    (kind, arg, sh), g, sc, seeds, steps = a
    if kind == "rl":
        import torch
        from gridflow.policy_io import load_controller
        torch.set_num_threads(1)
        ctrl, name = load_controller(f"{arg}/model.zip", use_shield=sh), None
        ts = int(arg.rsplit("_s", 1)[1])
    else:
        ctrl, name, ts = BASELINES[arg](), arg, -1
    net = Network(g, g, S.make(sc), min_green=MIN_GREEN)
    return [dict(controller=name or ctrl.name, train_seed=ts, grid=f"{g}x{g}", scenario=sc, test_seed=s,
                 **run_episode(net, ctrl, seed=s, steps=steps)) for s in seeds]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    seeds, steps, out = (range(50_000, 50_010), 3600, "results_v2/eval.csv") if not a.smoke else ((30_000, 30_001), 120, "results_v2/smoke.csv")
    runs = [p.replace(os.sep, "/").rsplit("/", 1)[0] for p in sorted(glob.glob("runs_v2/*_s*/model.zip"))]
    specs = [("base", k, False) for k in BASELINES]
    for r in runs:
        specs += [("rl", r, True)] + ([("rl", r, False)] if "/neighbour_" in r else [])
    tasks = [(sp, g, sc, seeds, steps) for g in GRIDS for sp in specs for sc in S.EVAL_SCENARIOS]
    print(len(specs), "controllers,", len(tasks) * len(seeds), "episodes", flush=True)
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        for k, r in enumerate(ex.map(job, tasks), 1):
            rows += r
            if k % 40 == 0:
                print(f"{k}/{len(tasks)}", flush=True)
                pd.DataFrame(rows).to_csv(out + ".partial", index=False)
    pd.DataFrame(rows).to_csv(out, index=False)
    if os.path.exists(out + ".partial"):
        os.remove(out + ".partial")
    print("saved", out)
