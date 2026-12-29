# GridFlow-RL

**One small neural network that runs every traffic light in a city grid. Trained only on 2×2 and 3×3 grids, it runs unchanged on grids up to 6×6, with four times as many junctions as it ever trained on.**

- **5–6% less waiting than a well-tuned actuated controller**, confirmed on two separate test sets
- **53% less waiting than fixed-time signals**
- **10–13% less waiting around accidents**, at every grid size, against the best classical controller for each test
- **One policy, about 6,000 parameters**, shared by every junction and evaluated over 9,600 simulated test episodes alongside the classical controllers

![Side-by-side simulation: actuated control (left) and the RL agent (right) with identical traffic and an accident on a central road](docs/demo_incident.gif)

*Same cars, same routes, same accident. Left: classical vehicle-actuated control. Right: the RL agent, using the median of the five trained agents. The accident road keeps 2/3 of its capacity.*

---

## Results

Four grid sizes × six traffic scenarios × ten test seeds, run twice on separate sets of traffic. Every controller faces identical cars. The metric is the average time each car spends stopped, including cars still waiting to enter the city.

| Controller | Main test | Second test |
|---|---|---|
| **GridFlow-RL** | **33.6 s** | **33.1 s** |
| Vehicle-actuated (tuned) | 35.5 s | 35.4 s |
| Max-pressure + our shield | 47.4 s | 46.9 s |
| Max-pressure | 54.0 s | 55.0 s |
| Fixed-time | 71.8 s | 70.8 s |

![Mean wait by grid size for each controller](docs/results_by_grid.png)

**Highlights, against the best classical controller for each test**

- **Sudden surges:** 9–17% less waiting on grids up to 4×4
- **Accidents:** 10–13% less at every grid size
- **Steady, even traffic:** 7–13% less at every grid size
- **Unseen 4×4 grid:** 8% less waiting than tuned actuated control on average
- **Overall:** better in 15 of 24 tests, worse in 7, unclear in 2. The second test set gave 16, 6 and 2.

![Difference from the best classical controller in each test](docs/results_by_test.png)

**Where it loses:** light traffic (about 4% more waiting), rush hour on the small 2×2 and 3×3 grids, and the surge on the 6×6 grid (90.6 s against 69.7 s). On the 6×6 grid as a whole it ties with actuated control.

Full tables with confidence intervals: [main test](results_final/main_test.md) and [second test](results_final/second_test.md).

---

## How it works

1. **A realistic simulator, built from scratch.** Three-lane approaches, queues that spill back and block the junction behind them, real gridlock, and entry queues whose waiting counts, so a controller can't win by keeping cars out. ([`gridflow/sim.py`](gridflow/sim.py))
2. **One shared policy for any grid.** Every junction uses the same 64×64 network, trained with PPO. Its 28 inputs describe only the junction and its surroundings, so the same network fits any grid size.
3. **A one-rule safety shield.** *If the chosen green cannot move a single car but the other direction can, switch.* Removing it raises waiting by 16% overall and by **25%** on the unseen 6×6 grid. In the 4×4 surge, it cuts the average wait from 87.2 s to 49.2 s.

## How the testing stays fair

- **Strong baselines.** The classical controllers were tuned over 160 settings on separate traffic, and every controller obeys the same minimum green time.
- **Frozen design.** The design was fixed before the test traffic was used, then tested again on a second, untouched set.
- **Every run counts.** Results average five separately trained agents, not the best one.
- **A corrected baseline.** My first evaluation showed a larger gain, but the actuated controller was under-tuned. I tuned it properly and repeated the whole study. These are the corrected results.

---

## Run it

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```powershell
uv sync                                                   # install
uv run python -m pytest                                   # 12 tests
uv run python demo.py                                     # live side-by-side demo (3x3, crash scenario)
uv run python demo.py --grid 4 --scenario incident        # zero-shot on a 4x4 grid
uv run python demo.py --left max_pressure --scenario surge
```

The demo starts just before the scenario's main event and runs at 5× real time with smooth
motion; the average wait per car for each side is shown under it, and a summary appears when
the simulated hour ends. Keys: `SPACE` pause, `↑/↓` speed, `R` restart, `ESC` quit. Scenarios: `light`,
`uniform`, `arterial`, `rush_hour`, `surge`, `incident`.

The trained agents and raw results are included. To rebuild everything (no GPU needed; training all ten
agents in parallel takes about half an hour on a 24-thread laptop, the main test about 20 minutes):

```powershell
$env:OPENBLAS_NUM_THREADS = 1                             # keeps memory use low
uv run python scripts/tune_v2.py                          # tune the classical controllers
foreach ($v in "neighbour","local") { foreach ($s in 1..5) { uv run python scripts/train.py --variant $v --seed $s --dt 2 --gamma 0.988 --stopline --min_green 5 --n_steps 256 --timesteps 10000000 --out runs_v2 } }
uv run python scripts/evaluate_v2.py                      # main test   -> results_v2/eval.csv
uv run python scripts/analyze_v2.py                       #             -> results_v2/results.md
uv run python scripts/evaluate_v3.py                      # second test -> results_v3/eval.csv
uv run python scripts/analyze_v3.py                       #             -> results_v3/results.md
```

## Repository layout

```
gridflow/
  sim.py          cell-based grid traffic simulator
  scenarios.py    demand patterns: light, uniform, arterial, rush hour, surge, incident
  controllers.py  fixed-time, actuated, max-pressure, RL policy, safety shield, features
  marl.py         multi-agent vectorised env for Stable-Baselines3 (one slot per junction)
  policy_io.py    load trained policies
  render.py       Pygame renderer
scripts/          train, tune, evaluate, analyze
runs_v2/          the 10 final agents (config, learning curve, weights)
results_final/    final result tables: main test and second test
results_v2/       raw data: baseline tuning and the main test
results_v3/       raw data: the second test, and a log of ideas that did not help
runs/, results/   first version (superseded)
docs/             study guide, demo media, charts
demo.py           live side-by-side comparison
```

## Background

This project replaces an earlier course project's simulator after an audit found it
could not support valid conclusions (no spillback, overlapping spawns, demand above
capacity at any timing, a mislabelled waiting metric, and unseeded randomness). See
[`docs/LEARN.md`](docs/LEARN.md) for a from-zero explanation of every concept used here.

**Simplifications:** single free speed, protected left turns, two-phase signals,
synthetic demand, no pedestrians. Natural next steps: SUMO with real maps and detector
data, more phases, and learned communication between neighbouring agents.

## References

- Varaiya, P. (2013). *Max pressure control of a network of signalized intersections.* Transportation Research Part C.
- Schulman, J. et al. (2017). *Proximal Policy Optimization Algorithms.* arXiv:1707.06347.
- Wei, H. et al. (2019). *PressLight: Learning Max Pressure Control to Coordinate Traffic Signals in Arterial Network.* KDD.
- Alshiekh, M. et al. (2018). *Safe Reinforcement Learning via Shielding.* AAAI.
- Raffin, A. et al. (2021). *Stable-Baselines3: Reliable Reinforcement Learning Implementations.* JMLR.
