"""
gridflow/controllers.py â€” signal controllers and the per-intersection features
used by the learning agent.

Every controller has the same interface:
  interval          how often (seconds) it is asked for a decision
  reset(net)        called at the start of an episode
  decide(net)       sets phases via net.set_phase(node, phase)

Classical baselines
  FixedTime     fixed 50/50 cycle, the way most real signals still run
  Actuated      vehicle-actuated: extend green while cars keep arriving
  MaxPressure   serve the phase with the largest (upstream - downstream) imbalance;
                a well-known adaptive rule with a stability proof (Varaiya 2013)
"""

from __future__ import annotations

import numpy as np

from gridflow.sim import Network, phase_of, turn_heading

OBS_DIM = 24
STOP_CELLS = 2  # "at the stop line" zone used by the version-2 features
NEAR_CELLS = 8  # "about to arrive" zone in front of the stop line (60 m)
BANDS = ((2, 6), (6, 12), (12, 20), (20, 29))  # round three: distance bands (cells from the stop line)


def lane_blocked(net: Network, ln) -> bool:
    """Is the front car at the stop line unable to cross because the lane it needs is full?"""
    if not ln.pos or ln.pos[0] != ln.length - 1:
        return False
    h2 = turn_heading(ln.heading, ln.turn)
    d = net.downstream[ln.node][h2]
    if d is None:
        return False
    tgt = net._target_lane(d, h2, ln.vid[0])
    return bool(tgt.pos) and tgt.pos[-1] == 0


# --------------------------------------------------------------------------- features
def node_features(net: Network, i: int, downstream: bool = True, stopline: bool = False,
                  bands: bool = False, advice: bool = False) -> list:
    """
    The 24 numbers one junction's agent sees. All in [0, 1]. Same layout at
    every junction, whatever the grid size — that is what lets ONE policy
    control ANY grid. Approaches are ordered N, E, S, W.

      [0:4]   cars on each approach (incl. entry queue) / capacity of its 3 lanes
      [4:8]   stopped cars on each approach, same scaling
      [8:12]  cars in the last 60 m before each stop line (about to arrive)
      [12:16] share of each approach's lanes whose front car is stuck because
              the lane it needs downstream is full (a green there is wasted)
      [16:20] how full each OUTGOING road is (= the neighbour's incoming road):
              the agent's view of congestion at its neighbours.
              Zeroed in the 'local-only' ablation.
      [20:22] current phase, one-hot
      [22]    time in current green / 60 s
      [23]    1 while switching (yellow / all-red)
      [24:28] only with stopline=True: share of each approach's lanes with a car in
              the last 2 cells before the stop line (who can use the green right now)
      [+16]   only with bands=True (after the stop-line inputs): cars per approach in
              each distance band of BANDS (15-45 m, 45-90 m, 90-150 m, 150 m+),
              divided by the band's 3-lane capacity
      [+2]    only with advice=True (last): would tuned actuated 5/25/2 end the green now;
              does max-pressure prefer the other phase
    """
    cap = 3.0 * net.lane_cells
    f = [0.0] * OBS_DIM
    for h in range(4):
        n, q = net.approach_counts(i, h)
        f[h] = min(1.0, n / cap)
        f[4 + h] = min(1.0, q / cap)
        near = blocked = 0
        for ln in net.approach[i][h]:
            lim = ln.length - NEAR_CELLS
            for p in ln.pos:
                if p < lim:
                    break
                near += 1
            blocked += lane_blocked(net, ln)
        f[8 + h] = near / (3.0 * NEAR_CELLS)
        f[12 + h] = blocked / 3.0
        if downstream:
            f[16 + h] = net.road_occupancy(i, h)
    f[20 + net.phase[i]] = 1.0
    f[22] = min(1.0, net.tip[i] / 60.0)
    f[23] = 1.0 if net.trans[i] > 0 else 0.0
    if stopline:
        f += [sum(1 for ln in net.approach[i][h] if ln.pos and ln.pos[0] >= ln.length - STOP_CELLS) / 3.0
              for h in range(4)]
    if bands:
        for h in range(4):
            cnt = [0] * len(BANDS)
            for ln in net.approach[i][h]:
                for p in ln.pos:
                    d = ln.length - 1 - p
                    for b, (lo, hi) in enumerate(BANDS):
                        if lo <= d < hi:
                            cnt[b] += 1
                            break
            f += [min(1.0, c / (3.0 * (hi - lo))) for c, (lo, hi) in zip(cnt, BANDS)]
    if advice:
        f += advice_features(net, i)
    return f


def movable_lanes(net: Network, i: int, phase: int) -> int:
    """Lanes served by `phase` at node i that have a car near the stop line which could actually cross."""
    k = 0
    for h in range(4):
        if (h & 1) != phase:
            continue
        for ln in net.approach[i][h]:
            if ln.pos and ln.pos[0] >= ln.length - NEAR_CELLS and not lane_blocked(net, ln):
                k += 1
    return k


def shield(net: Network, i: int, proposed: int) -> int:
    """
    Safety shield: never hold a green that cannot move a single car while the
    other phase could. Returns the phase to actually use.
    """
    if movable_lanes(net, i, proposed) == 0 and movable_lanes(net, i, 1 - proposed) > 0:
        return 1 - proposed
    return proposed


ADVICE_ACTUATED = (5, 25, 2)   # the tuned vehicle-actuated settings (results_v2/tuning.csv)


def actuated_would_switch(net: Network, i: int, min_green=5, max_green=25, detect=2) -> bool:
    """Would the tuned actuated controller end the current green now? Same rule as Actuated.decide."""
    if net.trans[i] > 0 or net.tip[i] < min_green:
        return False
    cur = net.phase[i]
    green_near = red_demand = False
    for h in range(4):
        if (h & 1) == cur:
            green_near |= any(ln.pos and ln.pos[0] >= ln.length - detect for ln in net.approach[i][h])
        else:
            red_demand |= net.approach_counts(i, h)[0] > 0
    return red_demand and (not green_near or net.tip[i] >= max_green)


def advice_features(net: Network, i: int) -> list:
    """Advice from two tuned classical rules: actuated says switch now; max-pressure prefers the other phase."""
    p = phase_pressure(net, i)
    return [1.0 if actuated_would_switch(net, i, *ADVICE_ACTUATED) else 0.0,
            1.0 if p[1 - net.phase[i]] > p[net.phase[i]] else 0.0]


def all_features(net: Network, downstream: bool = True, stopline: bool = False, bands: bool = False,
                 advice: bool = False) -> np.ndarray:
    return np.array([node_features(net, i, downstream, stopline, bands, advice) for i in range(net.n_nodes)],
                    dtype=np.float32)


def node_queue(net: Network, i: int, backlog_cap: int = 50) -> float:
    """Stopped cars on node i's incoming lanes, plus its entry queue (capped)."""
    tot = 0.0
    for h in range(4):
        for ln in net.approach[i][h]:
            tot += ln.n_stopped
        s = net.source_of.get((i, h))
        if s is not None:
            tot += min(len(net.entry_q[s]), backlog_cap)
    return tot


def node_pressure(net: Network, i: int) -> float:
    """Total absolute pressure at a junction (the PressLight reward uses minus this)."""
    p = phase_pressure(net, i)
    return abs(p[0]) + abs(p[1])


def phase_pressure(net: Network, i: int) -> list:
    """
    Max-pressure (Varaiya 2013), per movement:
        pressure(lane) = density of that lane - density of the road it feeds
    Entry-queue cars count toward the boundary lanes they will join, and a
    road leaving the grid has density 0. Phase pressure = sum over its lanes.
    """
    L = net.lane_cells
    p = [0.0, 0.0]
    for h in range(4):
        s = net.source_of.get((i, h))
        extra = len(net.entry_q[s]) / 3.0 if s is not None else 0.0
        ph = h & 1
        for ln in net.approach[i][h]:
            up = (len(ln.pos) + extra) / L
            down = net.road_occupancy(i, turn_heading(h, ln.turn))
            p[ph] += up - down
    return p


# ------------------------------------------------------------------------ controllers
class Controller:
    name = "base"
    interval = 5

    def reset(self, net: Network):
        pass

    def decide(self, net: Network):
        raise NotImplementedError


class FixedTime(Controller):
    """Alternate phases every `green` seconds, regardless of traffic."""

    interval = 1

    def __init__(self, green: int = 30):
        self.green = green
        self.name = f"fixed_{green}s"

    def decide(self, net):
        for i in range(net.n_nodes):
            if net.trans[i] == 0 and net.tip[i] >= self.green:
                net.set_phase(i, 1 - net.phase[i])


class Actuated(Controller):
    """
    Classic vehicle-actuated control. Hold green at least `min_green`. After that,
    switch when (a) nobody is approaching on the green roads within `detect`
    cells of the stop line ("gap-out"), or (b) green has reached `max_green`
    ("max-out") â€” but only if someone is actually waiting on red.
    """

    interval = 1
    name = "actuated"

    def __init__(self, min_green=10, max_green=60, detect=6, use_shield=False):
        self.min_green, self.max_green, self.detect = min_green, max_green, detect
        self.use_shield = use_shield
        self.name = "actuated+shield" if use_shield else "actuated"

    def decide(self, net):
        for i in range(net.n_nodes):
            if net.trans[i] > 0 or net.tip[i] < self.min_green:
                continue
            cur = net.phase[i]
            green_near = False
            red_demand = False
            for h in range(4):
                if (h & 1) == cur:
                    for ln in net.approach[i][h]:
                        if ln.pos and ln.pos[0] >= ln.length - self.detect:
                            green_near = True
                else:
                    n, _ = net.approach_counts(i, h)
                    if n:
                        red_demand = True
            if red_demand and (not green_near or net.tip[i] >= self.max_green):
                net.set_phase(i, 1 - cur)
            elif self.use_shield:
                net.set_phase(i, shield(net, i, cur))


class MaxPressure(Controller):
    """Every `interval` seconds, give green to the phase with the highest pressure."""

    def __init__(self, interval: int = 5, use_shield: bool = False):
        self.interval = interval
        self.use_shield = use_shield
        self.name = "max_pressure+shield" if use_shield else "max_pressure"

    def decide(self, net):
        for i in range(net.n_nodes):
            p = phase_pressure(net, i)
            best = 0 if p[0] >= p[1] else 1
            choice = best if p[best] > p[net.phase[i]] else net.phase[i]
            if self.use_shield:
                choice = shield(net, i, choice)
            net.set_phase(i, choice)


class PolicyController(Controller):
    """Runs a trained shared policy: the same network decides for every intersection."""

    def __init__(self, model, name="rl_shared", downstream=True, interval=5, deterministic=True,
                 use_shield=False, stopline=False, bands=False, advice=False):
        self.model = model
        self.bands = bands
        self.advice = advice
        self.stopline = stopline
        self.use_shield = use_shield
        self.name = name + ("+shield" if use_shield else "")
        self.downstream = downstream
        self.interval = interval
        self.deterministic = deterministic

    def decide(self, net):
        obs = all_features(net, self.downstream, self.stopline, self.bands, self.advice)
        actions, _ = self.model.predict(obs, deterministic=self.deterministic)
        for i, a in enumerate(np.asarray(actions).reshape(-1)):
            a = int(a)
            if self.use_shield:
                a = shield(net, i, a)
            net.set_phase(i, a)


# ----------------------------------------------------------------------------- runner
def run_episode(net: Network, ctrl: Controller, seed: int, steps: int = 3600,
                on_step=None) -> dict:
    """Reset the network with `seed`, run `steps` seconds under `ctrl`, return metrics."""
    net.reset(seed)
    ctrl.reset(net)
    for _ in range(steps):
        if net.t % ctrl.interval == 0:
            ctrl.decide(net)
        net.step()
        if on_step is not None:
            on_step(net)
    return net.metrics()
