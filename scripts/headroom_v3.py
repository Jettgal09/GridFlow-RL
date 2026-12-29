"""
Round three, idea 4: a look-ahead yardstick (NOT a competitor).

Every `--every` seconds, junction by junction, it tries "keep" and "switch" on a copy of the
whole simulation, lets the copy run `--horizon` seconds with every junction under
actuated 5/25/2 + shield, and keeps the choice with less waiting. The copy carries the
simulator's random streams, so it knows future arrivals and turns: no real controller can.
The gap between it and actuated + shield shows roughly how much room is left.

Development traffic only (seeds 30000-30004, 3x3).
  uv run python scripts/headroom_v3.py            # -> results_v3/headroom.csv
"""
import argparse
import copy
import os
import sys

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from gridflow import scenarios as S
from gridflow.controllers import Actuated, Controller, run_episode
from gridflow.sim import Network

MIN_GREEN = 5


def clone(net: Network) -> Network:
    """Fast copy of the parts of the simulation that change while it runs."""
    c = copy.copy(net)
    c.lanes = []
    for ln in net.lanes:
        l2 = copy.copy(ln)
        l2.pos, l2.vid = list(ln.pos), list(ln.vid)
        c.lanes.append(l2)
    c.approach = [[[c.lanes[ln.id] for ln in hs] for hs in node] for node in net.approach]
    c.exit_of = {k: c.lanes[v.id] for k, v in net.exit_of.items()}
    c.entry_q = [deque(q) for q in net.entry_q]
    for a in ("phase", "next_phase", "trans", "tip", "v_create", "v_enter", "v_wait", "v_turns",
              "v_tidx", "v_next", "v_from", "v_dir"):
        setattr(c, a, list(getattr(net, a)))
    c.rng_arr, c.rng_turn = copy.deepcopy(net.rng_arr), copy.deepcopy(net.rng_turn)
    sc = net.scenario
    if isinstance(sc, S.Incident):            # its event acts on lanes it holds: point it at the copy's lanes
        sc2 = copy.copy(sc)
        sc2.lanes = c.approach[sc.node][S.E]
        c.scenario = sc2
    return c


class LookAhead(Controller):
    name = "lookahead"

    def __init__(self, every=2, horizon=30):
        self.interval, self.horizon = every, horizon
        self.base = Actuated(5, 25, 2, use_shield=True)

    def _cost(self, net, i, p):
        c = clone(net)
        c.set_phase(i, p)
        before = c.total_stopped
        for k in range(self.horizon):
            busy = c.trans[i]
            self.base.decide(c)
            if k < self.interval and not busy and c.trans[i]:   # "keep" means keep until the next decision
                c.trans[i] = 0
                c.switches -= 1
            c.step()
        return c.total_stopped - before

    def decide(self, net):
        for i in range(net.n_nodes):
            if net.trans[i] or net.tip[i] < net.min_green:
                continue
            cur = net.phase[i]
            if self._cost(net, i, 1 - cur) < self._cost(net, i, cur):
                net.set_phase(i, 1 - cur)


def job(a):
    sc, seed, g, every, horizon = a
    net = Network(g, g, S.make(sc), min_green=MIN_GREEN)
    m = run_episode(net, LookAhead(every, horizon), seed=seed)
    return dict(controller=f"lookahead_{every}s_h{horizon}", grid=f"{g}x{g}", scenario=sc, seed=seed, **m)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--every", type=int, default=2)
    ap.add_argument("--horizon", type=int, default=30)
    ap.add_argument("--grid", type=int, default=3)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--seeds", type=int, default=5)
    a = ap.parse_args()
    tasks = [(sc, s, a.grid, a.every, a.horizon) for sc in S.EVAL_SCENARIOS for s in range(30_000, 30_000 + a.seeds)]
    os.makedirs("results_v3", exist_ok=True)
    out = f"results_v3/headroom_{a.grid}x{a.grid}.csv"
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        for k, r in enumerate(ex.map(job, tasks), 1):
            rows.append(r)
            print(k, r["scenario"], r["seed"], round(r["wait_per_vehicle_s"], 2), flush=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print("saved", out)
