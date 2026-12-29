> **First version.** The results on this page were replaced after the baselines were tuned properly. See the [final results](../results_final/main_test.md).

# Results — wait_per_vehicle_s (mean ± 95% CI over 10 test seeds; RL averaged over training seeds)


## Grid 2x2 (seen in training)

| scenario | Fixed-time | Actuated | Max-pressure | Max-pressure + shield | RL, no shield | RL local-only + shield | GridFlow-RL (ours) |
|---|---|---|---|---|---|---|---|
| light | 13.0 ± 0.1 | 9.9 ± 0.2 | 16.3 ± 0.2 | 16.2 ± 0.2 | 9.6 ± 0.1 | 9.7 ± 0.1 | **9.6 ± 0.1** |
| uniform | 20.5 ± 0.6 | 32.2 ± 0.7 | 22.5 ± 0.5 | 22.5 ± 0.5 | 20.4 ± 0.5 | **20.3 ± 0.6** | 20.4 ± 0.5 |
| arterial | 165.2 ± 14.5 | 22.3 ± 0.7 | 26.1 ± 0.5 | 26.1 ± 0.5 | 16.4 ± 0.5 | **16.2 ± 0.5** | 16.4 ± 0.5 |
| rush_hour | 29.3 ± 2.2 | 31.5 ± 1.5 | 27.8 ± 2.0 | **27.3 ± 2.0** | 28.7 ± 2.8 | 28.7 ± 2.7 | 28.5 ± 2.7 |
| surge | 78.9 ± 3.3 | 37.1 ± 2.9 | 29.9 ± 1.9 | 29.8 ± 1.5 | **28.1 ± 1.4** | 30.3 ± 1.5 | 28.2 ± 1.5 |
| incident | 37.5 ± 5.4 | 21.0 ± 0.5 | 21.9 ± 0.3 | 21.9 ± 0.3 | 14.2 ± 0.3 | **14.1 ± 0.3** | 14.2 ± 0.3 |

## Grid 3x3 (seen in training)

| scenario | Fixed-time | Actuated | Max-pressure | Max-pressure + shield | RL, no shield | RL local-only + shield | GridFlow-RL (ours) |
|---|---|---|---|---|---|---|---|
| light | 18.8 ± 0.2 | 15.0 ± 0.3 | 24.8 ± 0.1 | 24.5 ± 0.2 | 14.4 ± 0.1 | 14.5 ± 0.1 | **14.4 ± 0.1** |
| uniform | **29.3 ± 0.5** | 46.1 ± 0.7 | 34.0 ± 0.4 | 34.0 ± 0.4 | 30.0 ± 0.5 | 29.8 ± 0.4 | 30.0 ± 0.5 |
| arterial | 172.6 ± 9.3 | 40.0 ± 1.0 | 40.0 ± 0.4 | 39.9 ± 0.7 | 29.6 ± 0.8 | **29.4 ± 0.8** | 29.6 ± 0.7 |
| rush_hour | 37.4 ± 2.7 | 43.0 ± 2.4 | 38.6 ± 2.3 | 38.4 ± 2.3 | 37.4 ± 3.8 | **36.8 ± 3.5** | 37.4 ± 3.8 |
| surge | 85.7 ± 2.4 | 51.5 ± 2.5 | 68.1 ± 45.4 | 45.6 ± 2.0 | 42.3 ± 6.7 | 42.2 ± 1.8 | **39.9 ± 2.2** |
| incident | 41.3 ± 4.3 | 33.4 ± 0.9 | 32.2 ± 0.3 | 32.2 ± 0.3 | 21.9 ± 0.4 | **21.8 ± 0.4** | 22.0 ± 0.4 |

## Grid 4x4 (NEVER seen in training (zero-shot))

| scenario | Fixed-time | Actuated | Max-pressure | Max-pressure + shield | RL, no shield | RL local-only + shield | GridFlow-RL (ours) |
|---|---|---|---|---|---|---|---|
| light | 24.4 ± 0.1 | 20.0 ± 0.4 | 33.1 ± 0.3 | 32.9 ± 0.2 | **19.2 ± 0.2** | 19.2 ± 0.1 | 19.2 ± 0.2 |
| uniform | **37.8 ± 0.3** | 59.9 ± 0.7 | 44.5 ± 0.4 | 44.5 ± 0.3 | 39.4 ± 0.3 | 39.3 ± 0.3 | 39.5 ± 0.3 |
| arterial | 182.9 ± 9.9 | 57.0 ± 2.0 | 52.0 ± 0.9 | 51.8 ± 1.0 | 42.9 ± 2.0 | **42.3 ± 1.7** | 42.8 ± 1.7 |
| rush_hour | 45.0 ± 1.9 | 55.4 ± 1.9 | 47.8 ± 1.8 | 47.9 ± 1.7 | 43.7 ± 2.3 | 43.6 ± 2.5 | **43.3 ± 2.3** |
| surge | 94.0 ± 3.4 | 65.2 ± 2.3 | 127.3 ± 54.9 | 84.9 ± 19.5 | 77.0 ± 15.8 | **55.2 ± 2.5** | 57.1 ± 4.9 |
| incident | 37.8 ± 1.7 | 43.6 ± 0.8 | 41.3 ± 0.4 | 41.1 ± 0.4 | 28.8 ± 0.4 | **28.7 ± 0.4** | 28.8 ± 0.4 |

## Grid 6x6 (NEVER seen in training (zero-shot))

| scenario | Fixed-time | Actuated | Max-pressure | Max-pressure + shield | RL, no shield | RL local-only + shield | GridFlow-RL (ours) |
|---|---|---|---|---|---|---|---|
| light | 35.0 ± 0.1 | 28.8 ± 0.3 | 48.9 ± 0.2 | 48.4 ± 0.1 | 28.0 ± 0.2 | 28.1 ± 0.1 | **28.0 ± 0.1** |
| uniform | **54.3 ± 0.6** | 86.4 ± 0.6 | 65.0 ± 0.5 | 64.9 ± 0.4 | 56.8 ± 0.6 | 56.7 ± 0.6 | 56.9 ± 0.6 |
| arterial | 198.6 ± 6.8 | 95.5 ± 2.6 | 79.2 ± 2.1 | **79.2 ± 2.0** | 95.2 ± 13.1 | 80.6 ± 6.6 | 91.3 ± 10.4 |
| rush_hour | **62.1 ± 1.9** | 79.2 ± 1.6 | 69.9 ± 1.2 | 70.3 ± 1.9 | 76.0 ± 16.1 | 62.9 ± 3.5 | 72.4 ± 11.0 |
| surge | 106.9 ± 2.8 | 83.5 ± 1.4 | 268.9 ± 12.3 | 176.0 ± 19.2 | 127.1 ± 13.1 | **74.4 ± 2.3** | 88.0 ± 3.7 |
| incident | 49.1 ± 1.2 | 63.5 ± 0.6 | 58.7 ± 0.3 | 58.5 ± 0.3 | 42.2 ± 0.2 | **42.1 ± 0.3** | 42.2 ± 0.2 |

## GridFlow-RL vs the best classical controller in each cell

Paired difference in wait per vehicle (negative = ours better), bootstrap 95% CI over the 10 test seeds. 'Best classical' is chosen per cell, after the fact — the strictest possible comparison.

| grid | scenario | best classical | classical | ours | diff | 95% CI | verdict |
|---|---|---|---|---|---|---|---|
| 2x2 | light | Actuated | 9.9 | 9.6 | -0.3 | [-0.5, -0.1] | ours better |
| 2x2 | uniform | Fixed-time | 20.5 | 20.4 | -0.2 | [-0.3, +0.0] | no clear difference |
| 2x2 | arterial | Actuated | 22.3 | 16.4 | -5.9 | [-6.3, -5.6] | ours better |
| 2x2 | rush_hour | Max-pressure + shield | 27.3 | 28.5 | +1.2 | [-0.0, +2.3] | no clear difference |
| 2x2 | surge | Max-pressure + shield | 29.8 | 28.2 | -1.6 | [-2.7, -0.7] | ours better |
| 2x2 | incident | Actuated | 21.0 | 14.2 | -6.8 | [-7.1, -6.5] | ours better |
| 3x3 | light | Actuated | 15.0 | 14.4 | -0.6 | [-0.8, -0.4] | ours better |
| 3x3 | uniform | Fixed-time | 29.3 | 30.0 | +0.7 | [+0.4, +0.9] | ours worse |
| 3x3 | arterial | Max-pressure + shield | 39.9 | 29.6 | -10.3 | [-10.7, -10.0] | ours better |
| 3x3 | rush_hour | Fixed-time | 37.4 | 37.4 | -0.0 | [-1.6, +1.6] | no clear difference |
| 3x3 | surge | Max-pressure + shield | 45.6 | 39.9 | -5.7 | [-6.6, -4.9] | ours better |
| 3x3 | incident | Max-pressure + shield | 32.2 | 22.0 | -10.2 | [-10.5, -9.9] | ours better |
| 4x4 | light | Actuated | 20.0 | 19.2 | -0.8 | [-1.0, -0.6] | ours better |
| 4x4 | uniform | Fixed-time | 37.8 | 39.5 | +1.7 | [+1.5, +1.9] | ours worse |
| 4x4 | arterial | Max-pressure + shield | 51.8 | 42.8 | -9.0 | [-9.8, -8.1] | ours better |
| 4x4 | rush_hour | Fixed-time | 45.0 | 43.3 | -1.7 | [-3.0, -0.4] | ours better |
| 4x4 | surge | Actuated | 65.2 | 57.1 | -8.1 | [-11.5, -4.3] | ours better |
| 4x4 | incident | Fixed-time | 37.8 | 28.8 | -9.0 | [-10.4, -7.7] | ours better |
| 6x6 | light | Actuated | 28.8 | 28.0 | -0.8 | [-1.0, -0.6] | ours better |
| 6x6 | uniform | Fixed-time | 54.3 | 56.9 | +2.6 | [+2.3, +3.0] | ours worse |
| 6x6 | arterial | Max-pressure + shield | 79.2 | 91.3 | +12.1 | [+4.4, +21.5] | ours worse |
| 6x6 | rush_hour | Fixed-time | 62.1 | 72.4 | +10.3 | [+1.3, +21.1] | ours worse |
| 6x6 | surge | Actuated | 83.5 | 88.0 | +4.5 | [+2.0, +7.4] | ours worse |
| 6x6 | incident | Fixed-time | 49.1 | 42.2 | -7.0 | [-8.1, -6.2] | ours better |

Ours clearly better in 15, clearly worse in 6, no clear difference in 3 of 24 cells.


## Robustness: no single classical controller is good everywhere

For each of the 24 (grid, scenario) cells, wait divided by the best controller's wait in that cell (1.00 = best). 'Worst case' is the controller's worst cell.

| controller | mean ratio | worst case | worst cell | cells where it is best |
|---|---|---|---|---|
| GridFlow-RL (ours) | 1.02 | 1.17x | 6x6 rush_hour | 17 |
| Actuated | 1.31 | 1.59x | 6x6 uniform | 1 |
| Max-pressure + shield | 1.35 | 2.11x | 6x6 surge | 2 |
| Max-pressure | 1.46 | 3.22x | 6x6 surge | 0 |
| Fixed-time | 2.12 | 10.09x | 2x2 arterial | 4 |

## Ablations: what does each ingredient contribute?

Mean wait per vehicle over all scenarios (s). Positive change = worse without it.

| grid | full method | Remove the shield | Remove the neighbour view |
|---|---|---|---|
| 2x2 | 19.5 | 19.6 (+0%) | 19.9 (+2%) |
| 3x3 | 28.9 | 29.3 (+1%) | 29.1 (+1%) |
| 4x4 | 38.4 | 41.8 (+9%) | 38.1 (-1%) |
| 6x6 | 63.1 | 70.9 (+12%) | 57.5 (-9%) |

## Spread across training seeds (all grids and scenarios pooled)

| controller | training seed | mean wait per vehicle (s) |
|---|---|---|
| RL local-only + shield | 0 | 36.2 |
| RL local-only + shield | 1 | 36.0 |
| RL local-only + shield | 2 | 36.1 |
| RL local-only + shield | 3 | 36.6 |
| RL local-only + shield | 4 | 35.7 |
| RL, no shield | 0 | 42.9 |
| RL, no shield | 1 | 38.6 |
| RL, no shield | 2 | 37.0 |
| RL, no shield | 3 | 47.5 |
| RL, no shield | 4 | 36.0 |
| GridFlow-RL (ours) | 0 | 36.7 |
| GridFlow-RL (ours) | 1 | 38.1 |
| GridFlow-RL (ours) | 2 | 37.0 |
| GridFlow-RL (ours) | 3 | 40.5 |
| GridFlow-RL (ours) | 4 | 35.2 |

## Secondary metrics, 3x3, all scenarios pooled

| controller | mean travel time (s) | throughput (veh/h) | max cars queued outside | switches per junction per hour |
|---|---|---|---|---|
| Fixed-time | 157.7 | 9291 | 271 | 200 |
| Actuated | 133.1 | 9441 | 70 | 155 |
| Max-pressure | 130.5 | 9410 | 48 | 150 |
| Max-pressure + shield | 130.6 | 9445 | 27 | 152 |
| RL, no shield | 123.6 | 9458 | 55 | 268 |
| RL local-only + shield | 123.9 | 9462 | 58 | 276 |
| GridFlow-RL (ours) | 123.7 | 9462 | 53 | 268 |