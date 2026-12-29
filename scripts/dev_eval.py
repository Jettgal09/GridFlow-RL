"""
Score trial agents on the development traffic, seeds 30000-30004 (never the test seeds).

  uv run python scripts/dev_eval.py runs_v2_pilot_B/neighbour_s0 runs_v2_pilot_C/neighbour_s0

Prints wait per vehicle next to the best tuned classical settings from results_v2/tuning.csv.
"""
import os
import sys

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from gridflow import scenarios as S
from gridflow.controllers import run_episode
from gridflow.sim import Network

DEV_SEEDS, DEV_GRIDS, MIN_GREEN = range(30_000, 30_005), (3, 5), 5
W = "wait_per_vehicle_s"


def job(a):
    import torch
    from gridflow.policy_io import load_controller
    torch.set_num_threads(1)
    run, sh, g, sc = a
    c = load_controller(f"{run}/model.zip", use_shield=sh)
    net = Network(g, g, S.make(sc), min_green=MIN_GREEN)
    return [dict(controller=run.replace("runs_v2_", "").replace("runs_v3_", "").replace("/neighbour", "") + ("+sh" if sh else ""), grid=f"{g}x{g}", scenario=sc,
                 seed=s, wait_per_vehicle_s=run_episode(net, c, seed=s)[W]) for s in DEV_SEEDS]


if __name__ == "__main__":
    tasks = [(r, sh, g, sc) for g in (5, 3) for r in sys.argv[1:] for sh in (False, True) for sc in S.EVAL_SCENARIOS]
    with ProcessPoolExecutor(int(os.environ.get("DEV_WORKERS", 4))) as ex:
        d = pd.DataFrame([r for rows in ex.map(job, tasks) for r in rows])
    t = pd.read_csv("results_v2/tuning.csv")
    best = t.groupby(["family", "setting"])[W].mean().reset_index().sort_values(W).drop_duplicates("family")
    for r in best.itertuples():
        x = t[(t.family == r.family) & (t.setting == r.setting)]
        d = pd.concat([d, x.assign(controller=f"{r.family} {r.setting}")[d.columns]])
    if os.environ.get("DEV_OUT"):
        d.to_csv(os.environ["DEV_OUT"], index=False)
    p = d.groupby(["controller", "grid", "scenario"])[W].mean().unstack([1, 2])
    p[("mean", "")] = d.groupby("controller")[W].mean()
    print(p.sort_values(("mean", "")).T.round(1).to_string())
