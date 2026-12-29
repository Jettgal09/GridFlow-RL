"""
Second test, seeds 60000-60009. Meant to be run once.

No round-three design beat round two on development traffic (results_v3/design_log.md), so the
frozen round-two agents (runs_v2/*) meet new test seeds 60000-60009, with the same classical settings.

  uv run python scripts/evaluate_v3.py            # -> results_v3/eval.csv
  uv run python scripts/evaluate_v3.py --smoke    # quick code check on development seeds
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate_v2 import BASELINES, GRIDS, job  # same controllers, same episode code as round two

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    seeds, steps, out = ((range(60_000, 60_010), 3600, "results_v3/eval.csv") if not a.smoke
                         else ((30_000, 30_001), 120, "results_v3/smoke.csv"))
    os.makedirs("results_v3", exist_ok=True)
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
