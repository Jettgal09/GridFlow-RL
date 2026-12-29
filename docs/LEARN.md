# Learn this project from zero

This is a study guide for the person presenting the project. No prior knowledge is
assumed. Read it top to bottom once, then use the viva section to practise.

---

## 1. The problem in one minute

A city has a grid of junctions with traffic lights. Each light decides, again and
again, *which direction gets green*. Bad decisions make queues grow; queues on one
road spill back and block the junction behind it; one blocked junction can freeze
a whole area (**gridlock**).

Most real lights run on a **fixed timer**: "30 s green for north–south, then 30 s
for east–west", whether anyone is there or not. Better controllers look at the
traffic and react. This project asks:

> Can **one** small learned controller, trained on small grids, run every
> junction of a city it has never seen — and handle situations it never saw
> (rush hour, a sudden surge, a crash blocking a road) — better than the
> classical methods traffic engineers use?

---

## 2. The simulator (`gridflow/sim.py`)

We built our own because we need thousands of simulated hours and full control of
the rules. It is deliberately simple, and every rule can be explained in a sentence.

| Idea | What it means here |
|---|---|
| **Time step** | 1 second. |
| **Cell** | A road is cut into cells of 7.5 m. One car fits in one cell. |
| **Lane** | Every approach to a junction has 3 lanes: left, straight, right. A car picks its lane from where it will turn. |
| **Movement rule** | A car moves forward one cell per second **if the cell in front was empty at the start of the second**. |
| **Why that rule?** | It automatically gives a realistic queue discharge of one car every 2 s per lane (1800 cars/hour — the number traffic engineers use as "saturation flow"). |
| **Junction** | A junction is 4 cells (about 30 m) across. A car that crosses the stop line drives through it at the same one cell per second, following a curve when it turns. A car leaving the city drives through a short exit lane before it counts as finished. The demo does not draw cars while they are inside a junction. |
| **Spillback** | If the lane a car needs is full, the car waits even on green. This is how jams spread backwards. |
| **Entry queue** | Cars arriving at the edge of the grid when their lane is full wait *outside*. That waiting is counted. |
| **Phases** | Two: north–south green or east–west green. Switching costs 3 s (yellow + all-red) when nobody moves. |
| **Fair comparison** | Arrivals and every car's route are fixed by a random seed *before* any controller acts, so two controllers with the same seed face identical traffic. |

### Why we did not reuse the old simulator
We audited the earlier project and found:
1. Cars entered a lane even when it was full (no spillback), so cars stacked on top of each other.
2. New cars were spawned on top of each other at the map edge.
3. The arrival rate was higher than the junction could ever serve, so queues always grew to a hard cap; "good control" mostly meant "pick long greens".
4. The reported "average waiting time" actually summed every car's *running total* every second, which counts long waits many times over (that is why it showed 15 million).
5. The random number generator was not seeded, so results could not be reproduced.

The new simulator fixes all five, and `tests/test_sim.py` checks the key physics.

---

## 3. The controllers we compare (`gridflow/controllers.py`)

| Controller | How it decides | Real-world status |
|---|---|---|
| **Fixed-time** | Switch every 15 s, always. | What most cities still run. |
| **Vehicle-actuated** | Keep green while cars keep arriving at the stop line ("gap-out"); switch after 25 s max; never under 5 s. | Very common in practice (detector loops in the road). |
| **Max-pressure** | Every 18 s (22 s with our shield), give green to the direction with the biggest *pressure* = cars waiting upstream minus cars already on the road they want to enter. | The best-known adaptive method in research; it has a mathematical stability proof. |
| **Our RL agent (GridFlow-RL)** | A small neural network looks at 28 numbers about its junction and picks a phase every 2 s; a one-line safety shield can overrule it. | Learned, not hand-designed. |

All baselines were tuned on separate development traffic: 160 settings, 9,600 simulated
hours. Every controller, ours included, must keep a green for at least 5 s.

---

## 4. Reinforcement learning in plain words

- An **agent** takes an **action**, the world changes, and the agent gets a
  **reward** (a number saying how good that was).
- It repeats this millions of times and gradually prefers actions that lead to
  higher total reward. That's all "learning" means here.
- **Our agent**: every junction is an agent. Action = which phase to show for the
  next 2 s. Reward = minus the number of stopped cars at that junction, including
  cars it keeps waiting outside the city (fewer waiting cars = higher reward).
- **Observation** (what it sees), 28 numbers between 0 and 1:
  - cars on each of its 4 incoming roads
  - stopped cars on each of its 4 incoming roads
  - cars in the last 60 m before each stop line (about to arrive)
  - lanes with a car right at the stop line (last 15 m), on each incoming road
  - lanes whose front car is stuck because the road it wants to enter is full
    (a green there would be wasted)
  - **how full each of its 4 outgoing roads are** ← this is how it "sees" the
    neighbouring junctions' congestion
  - which phase is on, how long it has been on, whether it is switching
- **Policy** = the neural network (two layers of 64 neurons) that maps those 28
  numbers to "show NS" or "show EW".
- **PPO** (Proximal Policy Optimisation) = the standard, stable algorithm we used
  to train the network. Key idea: improve the policy a little at a time, never
  jumping too far from what already works ("clipping").

### The key design choice: one shared policy
Every junction uses **the same network** ("parameter sharing"). Because the 28
inputs mean the same thing at every junction, the same network works on a 2×2
grid, a 3×3 grid, or a 6×6 grid. We train on 2×2 and 3×3 together and then test,
without any retraining, on 4×4 and 6×6. That is **zero-shot transfer**.

The old project used one big network that saw the whole grid at once. It could
not be applied to a different grid size at all (its input size was fixed to the
grid) and needed 4^N joint choices.

### The safety shield
A **shield** is a rule that sits between the learned policy and the real world
and blocks unsafe actions. Ours is one sentence: *if the green the agent chose
cannot move a single car, but the other direction has cars that can move,
switch.* Without it, on big unseen grids, the agent sometimes kept giving green
to lanes stuck behind full roads; queues spread backwards until thousands of cars
were stuck outside the city (**congestion collapse**). The shield needs no
retraining, and we give it to actuated and max-pressure control too, so the comparison stays
fair. It reduces severe jams on big grids; it does not remove them completely.

### The ablations
An **ablation** removes one ingredient to see whether it mattered.
1. **No shield**: same trained agents, shield switched off.
2. **No neighbour view**: a second set of agents trained without the "how full
   are my outgoing roads" numbers (set to zero).

### Things we did to keep results honest
- **Held-out scenarios**: training only uses random steady demand. Rush hour,
  surge and incident are never seen in training.
- **Held-out grid sizes**: the agent never trains on 4×4 or 6×6. (We had seen results on those
  sizes in our first evaluation, so they were new to the agent but not to us.)
- **Separate traffic**: design and tuning used development seeds 30000-30004 only. The main test
  used seeds 50000-50009 after the design was frozen, and a second test used 60000-60009.
- **5 training seeds** per variant, reported together — not the luckiest one.
- **Final model**, not the best checkpoint.
- **Paired comparison + confidence intervals**: same traffic for every controller;
  we bootstrap the difference to see whether it is real or noise.

---

## 5. The metrics

| Metric | Meaning |
|---|---|
| **Wait per vehicle (s)** — main metric | Total seconds all cars spent stopped (inside the grid *and* queued outside it), divided by the number of cars that arrived. Lower is better. |
| Mean travel time (s) | Average time from arriving at the edge to leaving the grid, for finished trips. |
| Throughput (veh/h) | Finished trips per hour. |
| Max cars queued outside | Worst entry backlog — a sign of gridlock or starvation. |
| Switches per junction per hour | How often lights change. |

**Bootstrap confidence interval**: we resample the 10 paired differences thousands
of times; if the middle 95% of the averages is entirely below zero, RL is reliably
better in that setting.

---

## 6. Results

Full tables: `results_final/main_test.md` and `results_final/second_test.md`. What to remember
(main test, mean over 4 grid sizes, 6 scenarios and 10 seeds):

| Controller | Mean wait per car | On average, how far from the best in each situation | Worst situation |
|---|---|---|---|
| **GridFlow-RL (ours)** | **33.6 s** | 3 % | 1.30× |
| Vehicle-actuated (with or without the shield) | 35.5 s | 10 % | 1.30× |
| Max-pressure + shield | 47.4 s | 54 % | 2.26× |
| Max-pressure | 54.0 s | 63 % | 3.89× |
| Fixed-time | 71.8 s | 147 % | 12.4× |

**How to say it in one breath:** "Averaged over four grid sizes, six scenarios and ten test
seeds, our agent waits 5.4 % less than a well-tuned actuated controller and 53 % less than a
fixed timer. A second test on new traffic gave 6.3 % and 53 %."

**Where it wins** (against the best classical controller for each test): 15 of 24 tests on the
main test and 16 of 24 on the second. Accidents at every size (10–13 % less waiting), perfectly
even traffic at every size (7–13 %), surges up to 4×4 (9–17 %), and busy main roads up to 4×4.

**Where it loses (say this before they ask)**:
- Light traffic at every size: about 4 % more waiting (0.3–0.8 s).
- Rush hour on 2×2 (2.9 s more) and 3×3 (2.1 s more, but unclear on the second test).
- The surge on 6×6: 90.6 s against 69.7 s for actuated control.
- On 6×6 as a whole it ties with actuated control (55.2 s against 55.0 s). That grid has four
  times as many junctions as anything it trained on. Zero-shot transfer has limits.

**Ablations**: removing the shield costs **+16 %** waiting overall, **+18 %** on 4×4 and
**+25 %** on 6×6. Without it, the agent would not beat actuated control. The neighbour view
helps a little: removing it costs 1.8 % overall and 3.1 % on 6×6.

**Training seeds**: the five agents average between 32.0 and 35.5 s.

**The first evaluation**: it showed a 20 % gain, but the actuated controller had been tuned over
too narrow a range. Tuned properly, it beat that first agent. So we gave every controller the
same minimum green, tuned the baselines on separate traffic, improved the agent, and repeated
the whole study. The files in `results/` and `runs/` are from that first version.

**What did not help**: we then tried a longer list of changes (more varied training demand,
bigger training grids, more inputs, a bigger network, longer training). Some looked better with
one training seed and worse with the next, so none was adopted. See `results_v3/design_log.md`.

---

## 7. Viva questions and short answers

**Why build your own simulator instead of SUMO?**
SUMO is the industry standard and is a natural next step, but for a mini project we
needed something we fully understand, can test, and can run thousands of hours of
traffic on a laptop in minutes. Ours reproduces the key effects (saturation flow,
queues, spillback, gridlock) with rules short enough to explain.

**What are the simplifications?**
Single speed, no acceleration modelling, left turns treated as protected (no
conflict with oncoming cars), no pedestrians, two-phase signals, synthetic demand.

**Why is the agent's reward the queue length?**
It is local (each junction can influence it), immediate (fast learning signal), and
directly tied to waiting time. Entry queues are included so it cannot hide traffic.

**Why does the agent decide every 2 seconds but max-pressure every 18?**
Each was tuned. Max-pressure has no notion of switching cost, so deciding very often makes it
flip too much; 18 s was its best setting. The RL agent *learns* the switching cost (3 s lost
each time) from its reward, so it can safely be asked more often. The 5 s minimum green still
applies to both.

**What is gamma (0.988)?**
How much the agent cares about future reward. With a decision every 2 s, 0.988 means it
effectively looks just under 3 minutes ahead (1 / (1 − 0.988) ≈ 83 decisions × 2 s).

**Is this really multi-agent?**
Yes — each junction acts on its own local view and its own reward. They share the
same network weights (parameter sharing), which is a standard, well-studied setup.

**Why did max-pressure gridlock in the surge?**
Max-pressure counts how full the downstream *road* is on average, but a car needs
one specific *lane*. In a sudden flood it can keep giving green to cars that cannot
physically move, until a closed loop of full lanes forms and nothing can move.

**Isn't the shield cheating — a hand-written rule?**
No: it is a standard safe-RL technique (shielding), it is tiny and fully explainable, we give
the same shield to actuated and max-pressure control, and we report results with and without it.
But be open that the agent needs it: without the shield it does not beat actuated control.

**Is 5–6 % a small gain?**
It is modest, but it is against a strong, well-tuned controller and it showed up on two separate
test sets. Against a fixed timer the gain is 53 %. A big number against a weak baseline is easy
to get; our own first evaluation showed that.

**Does the neighbour view help?**
A little: 1.8 % overall, more on bigger grids. The agent already sees, locally, when its own
cars are stuck because the road ahead is full, and that is most of what the neighbour numbers add.

**Why does a car take time to cross a junction in your simulator?**
An earlier version moved a car across the whole junction in one second, which
looked like cars being fired across it and was physically wrong. Junctions are now
4 cells (about 30 m) across, crossed at normal speed; all results were re-run
after this change.

**Why do cars disappear inside the junctions in the demo?**
The model treats left turns as protected, so cars turning left and cars going
straight the other way can use the same green without conflict. Drawn inside the
junction, those streams would appear to drive through each other. So the demo
hides cars while they cross (they are still there, and crossing still takes
about 4 s), and colours each car by the direction it entered the city so you can
follow where it goes.

**What would you do next?**
Port to SUMO with real map data, add pedestrian phases and protected-permissive
lefts, train with real detector data, and add explicit communication between
neighbouring agents (e.g. graph neural networks).
