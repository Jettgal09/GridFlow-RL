# Round two results (4800 episodes; wait per vehicle, s)

## Mean by grid

```
grid                   2x2    3x3    4x4    6x6    all
controller                                            
rl_neighbour+shield  18.12  26.18  34.85  55.22  33.59
rl_local+shield      18.11  26.28  35.48  56.95  34.21
actuated+shield      20.14  28.86  38.07  54.97  35.51
actuated             20.14  28.91  38.04  54.96  35.51
rl_neighbour         18.13  27.23  41.17  68.91  38.86
max_pressure+shield  25.56  36.80  48.26  78.84  47.37
max_pressure         24.80  37.18  55.50  98.68  54.04
fixed_time           63.20  67.06  73.22  83.92  71.85
```

## By cell

```
controller      actuated  actuated+shield  fixed_time  max_pressure  max_pressure+shield  rl_local+shield  rl_neighbour  rl_neighbour+shield
grid scenario                                                                                                                               
2x2  arterial       16.3             16.3       188.8          26.2                 26.8             15.3          15.2                 15.2
     incident       14.3             14.3        32.6          21.9                 22.8             12.8          12.8                 12.8
     light           7.9              7.9        13.1          15.7                 17.0              8.3           8.2                  8.2
     rush_hour      24.7             24.7        33.3          29.9                 28.2             27.5          27.8                 27.7
     surge          35.3             35.2        91.0          32.8                 35.4             27.0          27.1                 27.1
     uniform        22.3             22.3        20.4          22.4                 23.1             17.7          17.6                 17.6
3x3  arterial       28.5             28.4       186.3          41.0                 40.3             27.6          26.9                 26.8
     incident       22.0             21.9        38.4          31.5                 32.6             19.3          19.3                 19.3
     light          11.9             11.9        18.8          23.6                 24.8             12.4          12.3                 12.3
     rush_hour      33.6             33.5        39.6          41.9                 40.2             35.1          35.4                 35.6
     surge          44.0             44.0        89.9          51.3                 48.7             36.8          43.1                 36.7
     uniform        33.5             33.5        29.4          33.8                 34.2             26.4          26.4                 26.4
4x4  arterial       41.6             41.6       195.2          53.2                 52.2             41.3          39.5                 39.7
     incident       29.5             29.6        39.0          40.6                 41.5             25.9          25.8                 25.8
     light          15.7             15.6        24.4          31.2                 32.5             16.4          16.3                 16.2
     rush_hour      42.8             42.6        47.1          52.1                 50.4             42.5          43.1                 42.9
     surge          54.3             54.6        94.9         110.5                 67.9             51.6          87.2                 49.2
     uniform        44.4             44.5        38.6          45.3                 45.1             35.2          35.2                 35.2
6x6  arterial       70.3             69.8       196.1          80.5                 75.5             82.5          76.8                 73.4
     incident       43.6             43.5        49.8          57.7                 58.4             37.9          37.8                 37.8
     light          22.9             22.9        35.2          45.8                 46.9             23.9          23.7                 23.7
     rush_hour      59.7             59.4        64.0          71.3                 69.9             54.9          55.1                 55.1
     surge          69.7             70.5       103.7         270.9                157.1             91.6         169.2                 90.6
     uniform        63.7             63.8        54.7          65.9                 65.3             50.8          50.8                 50.8
```

## rl_neighbour+shield vs best classical in each cell

Test seeds resampled: **15 better, 7 worse, 2 unclear**. Training seeds resampled too: **15 better, 6 worse, 3 unclear**.

| grid | scenario | best classical | its wait | ours | difference | verdict | with training seeds |
|---|---|---|---|---|---|---|---|
| 2x2 | light | actuated | 7.9 | 8.2 | +0.3 [+0.2, +0.4] | worse | worse |
| 2x2 | uniform | fixed_time | 20.4 | 17.6 | -2.7 [-3.0, -2.5] | better | better |
| 2x2 | arterial | actuated+shield | 16.3 | 15.2 | -1.1 [-1.2, -1.0] | better | better |
| 2x2 | rush_hour | actuated | 24.7 | 27.7 | +2.9 [+0.9, +4.9] | worse | worse |
| 2x2 | surge | max_pressure | 32.8 | 27.1 | -5.7 [-6.9, -4.6] | better | better |
| 2x2 | incident | actuated | 14.3 | 12.8 | -1.4 [-1.5, -1.3] | better | better |
| 3x3 | light | actuated+shield | 11.9 | 12.3 | +0.4 [+0.4, +0.5] | worse | worse |
| 3x3 | uniform | fixed_time | 29.4 | 26.4 | -3.0 [-3.2, -2.7] | better | better |
| 3x3 | arterial | actuated+shield | 28.4 | 26.8 | -1.6 [-2.2, -1.1] | better | better |
| 3x3 | rush_hour | actuated+shield | 33.5 | 35.6 | +2.1 [+0.1, +4.7] | worse | unclear |
| 3x3 | surge | actuated+shield | 44.0 | 36.7 | -7.3 [-8.5, -6.2] | better | better |
| 3x3 | incident | actuated+shield | 21.9 | 19.3 | -2.6 [-2.8, -2.5] | better | better |
| 4x4 | light | actuated+shield | 15.6 | 16.2 | +0.6 [+0.5, +0.6] | worse | worse |
| 4x4 | uniform | fixed_time | 38.6 | 35.2 | -3.3 [-3.6, -3.1] | better | better |
| 4x4 | arterial | actuated | 41.6 | 39.7 | -1.9 [-2.8, -0.9] | better | better |
| 4x4 | rush_hour | actuated+shield | 42.6 | 42.9 | +0.3 [-1.5, +2.7] | unclear | unclear |
| 4x4 | surge | actuated | 54.3 | 49.2 | -5.1 [-7.3, -2.7] | better | better |
| 4x4 | incident | actuated | 29.5 | 25.8 | -3.7 [-4.0, -3.4] | better | better |
| 6x6 | light | actuated | 22.9 | 23.7 | +0.8 [+0.8, +0.9] | worse | worse |
| 6x6 | uniform | fixed_time | 54.7 | 50.8 | -3.9 [-4.1, -3.7] | better | better |
| 6x6 | arterial | actuated+shield | 69.8 | 73.4 | +3.6 [-1.6, +9.9] | unclear | unclear |
| 6x6 | rush_hour | actuated+shield | 59.4 | 55.1 | -4.3 [-5.2, -3.5] | better | better |
| 6x6 | surge | actuated | 69.7 | 90.6 | +21.0 [+13.4, +30.5] | worse | worse |
| 6x6 | incident | actuated+shield | 43.5 | 37.8 | -5.7 [-5.9, -5.5] | better | better |

## rl_neighbour+shield vs actuated + shield

Test seeds resampled: **15 better, 7 worse, 2 unclear**. Training seeds resampled too: **14 better, 6 worse, 4 unclear**.


## rl_neighbour+shield vs actuated

Test seeds resampled: **15 better, 7 worse, 2 unclear**. Training seeds resampled too: **15 better, 6 worse, 3 unclear**.


## rl_local+shield vs best classical in each cell

Test seeds resampled: **13 better, 7 worse, 4 unclear**. Training seeds resampled too: **13 better, 7 worse, 4 unclear**.


## rl_local+shield vs actuated + shield

Test seeds resampled: **13 better, 7 worse, 4 unclear**. Training seeds resampled too: **13 better, 7 worse, 4 unclear**.


## rl_local+shield vs actuated

Test seeds resampled: **13 better, 7 worse, 4 unclear**. Training seeds resampled too: **13 better, 7 worse, 4 unclear**.


## Ablations (change when removed, 95% CI over test seeds)

- no shield, 2x2: 18.1 -> 18.1 (+0.1%) [-0.0, +0.1]
- no shield, 3x3: 26.2 -> 27.2 (+4.0%) [-0.1, +3.2]
- no shield, 4x4: 34.9 -> 41.2 (+18.1%) [+2.7, +10.1]
- no shield, 6x6: 55.2 -> 68.9 (+24.8%) [+12.1, +15.3]
- no shield, all: 33.6 -> 38.9 (+15.7%) [+4.1, +6.5]
- no neighbour view, 2x2: 18.1 -> 18.1 (-0.1%) [-0.1, +0.0]
- no neighbour view, 3x3: 26.2 -> 26.3 (+0.4%) [+0.0, +0.2]
- no neighbour view, 4x4: 34.9 -> 35.5 (+1.8%) [+0.2, +1.2]
- no neighbour view, 6x6: 55.2 -> 57.0 (+3.1%) [+1.0, +2.6]
- no neighbour view, all: 33.6 -> 34.2 (+1.8%) [+0.3, +1.0]

## Training seeds (mean over all cells)

```
train_seed               1      2      3      4      5
controller                                            
rl_local+shield      34.29  32.54  35.15  35.55  33.51
rl_neighbour         43.42  32.55  36.99  43.48  37.85
rl_neighbour+shield  35.48  32.48  31.99  34.74  33.26
```

## Phase changes per junction-hour

```
controller
actuated               242.0
actuated+shield        242.0
fixed_time             200.0
max_pressure           163.0
max_pressure+shield    141.0
rl_local+shield        294.0
rl_neighbour           283.0
rl_neighbour+shield    284.0
```
