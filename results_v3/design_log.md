# Round three design log (development traffic only; seeds 30000-30004, 3x3 and 5x5)

Decision rule, written 17 Dec 16:50 before the replicate seeds of the last candidate were scored:
a new design replaces round two only if its mean over pilot seeds 0, 6 and 7 beats the round-two
design on the same seeds by at least 0.5 s, and no seed collapses (no cell above 1.5x actuated + shield).

## Pilots (17 Dec 2026). Mean wait per vehicle (s), with shield, development traffic (3x3 and 5x5, six scenarios, five seeds)

Reference: actuated 5/25/2 + shield 37.6. Round-two design (2 s decisions, 28 inputs, original training demand):
pilot seed 0 = 34.3 (round two's pilot C), seed 6 = 35.8, seed 7 = 34.2; **mean 34.8**.

| pilot | what changed from the round-two design | seed 0 | seeds 6, 7 |
|---|---|---|---|
| 1 | demand that changes within an episode (`--demand train_dyn`) | 35.0 | |
| 2 | 1 + 4x4 training grids | 35.7 | |
| 3 | 16 distance-band inputs (`--bands`) | 36.5 | |
| 4 | 1 + 2 + 3 | 36.5 | |
| 5 | 4 + 1 s decisions | 34.6 | |
| 6 | 4 + 128x128 network | 49.6 | |
| 7 | 4 with 20M samples | 34.3 | 39.6, 36.4 (mean of three 36.8) |
| 8 | 3 + 1 s decisions | 43.1 | |
| 9 | 1 + 3 + 1 s decisions, 20M | 35.4 | |
| 10 | 5 with 20M | 36.8 | |
| 11 | 8 with 20M | 41.3 | |
| 12 | 1 + 3 | 41.4 | |
| A | 2 "advice" inputs (would tuned actuated switch now; does max-pressure prefer the other phase) | 33.5 | 38.0, 41.7 (mean of three 37.7) |
| AD | A + 1 | 34.8 | |
| AS | A + reward sharing 0.3 | 33.2 | seed 9 instead: 37.7 |

What each idea did:
- Distance bands and 1 s decisions fix light traffic (3x3 11.1-11.2 vs actuated 11.8; 5x5 17.7-18.2 vs 19.2), but
  several of those agents collapse on 5x5 arterial (99-175 s) or surge.
- Changing training demand helps the 5x5 surge on some seeds and hurts 3x3 surge and arterial on others.
- 4x4 training grids hurt 5x5 arterial.
- The advice inputs and pilot 7 matched or beat round two on seed 0 only; on seeds 6 and 7 they were 2-7 s worse.
  Seed-to-seed spread (2-5 s) is larger than any gain seen on one seed.

Headroom yardstick (idea 4, `scripts/headroom_v3.py`, 3x3 development only): a look-ahead controller that knows
future arrivals and tries keep/switch 30 s ahead, junction by junction, scored 28.1 against actuated + shield's 29.0
(better on surge, uniform and incident; worse on arterial and rush hour). It is too short-sighted to bound what is
possible, so it gives no useful estimate of headroom.

**Decision (17 Dec 17:20):** no candidate met the rule. Round two's design stays, with its five final agents
(`runs_v2/neighbour_s1..5`) and ablations (`runs_v2/local_s1..5`, and the main agents without the shield).
Pilot seeds 6 and 7 were added to the plan's seed 0 because single-seed differences were smaller than the
seed spread; they are not final-agent seeds (1-5).
