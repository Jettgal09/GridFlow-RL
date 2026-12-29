"""
Round two: tune every classical controller on the development traffic.

  uv run python scripts/tune_v2.py

3x3 and 5x5 grids, all scenarios, seeds 30000-30004, minimum green 5 s enforced by the simulator.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

# One maths thread per process: the default reserves ~800 MB each on a 24-thread CPU.
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

from gridflow import scenarios as S
from gridflow.controllers import Actuated, FixedTime, MaxPressure, run_episode
from gridflow.sim import Network

DEV_SEEDS, DEV_GRIDS, MIN_GREEN = range(30_000, 30_005), (3, 5), 5
C = {("fixed", (g,)): lambda g=g: FixedTime(g) for g in (5, 8, 10, 12, 15, 18, 20, 25, 30, 40)}
C |= {("max_pressure", (i, sh)): lambda i=i, sh=sh: MaxPressure(i, use_shield=sh)
      for i in (1, 2, 5, 8, 10, 12, 15, 18, 20, 22, 25, 30) for sh in (False, True)}
C |= {("actuated", (a, b, d)): lambda a=a, b=b, d=d: Actuated(a, b, d)
      for a in (5, 7, 9) for b in (15, 20, 25, 30, 35, 40, 50) for d in (1, 2, 3, 4)}
SHIELDED = {("actuated+shield", (a, b, d)): lambda a=a, b=b, d=d: Actuated(a, b, d, use_shield=True)
            for a in (5, 7) for b in (15, 20, 25, 30, 35, 40, 50) for d in (2, 3, 4)}
C |= SHIELDED


def job(a):
    key, g, sc = a
    net = Network(g, g, S.make(sc), min_green=MIN_GREEN)
    return [dict(family=key[0], setting=str(key[1]), grid=f"{g}x{g}", scenario=sc, seed=s,
                 wait_per_vehicle_s=run_episode(net, C[key](), seed=s)["wait_per_vehicle_s"]) for s in DEV_SEEDS]


if __name__ == "__main__":
    only = SHIELDED if "--shielded" in sys.argv else C
    tasks = [(k, g, sc) for g in reversed(DEV_GRIDS) for k in only for sc in S.EVAL_SCENARIOS]
    with ProcessPoolExecutor(10) as ex:
        d = pd.DataFrame([r for rows in ex.map(job, tasks, chunksize=2) for r in rows])
    os.makedirs("results_v2", exist_ok=True)
    if only is SHIELDED:
        d = pd.concat([pd.read_csv("results_v2/tuning.csv").query("family != 'actuated+shield'"), d])
    d.to_csv("results_v2/tuning.csv", index=False)
    t = d.groupby(["family", "setting", "grid"]).wait_per_vehicle_s.mean().unstack()
    t["mean"] = t.mean(axis=1)
    for f, x in t.groupby("family"):
        print(x.sort_values("mean").head(7).round(1).to_string(), "\n")
