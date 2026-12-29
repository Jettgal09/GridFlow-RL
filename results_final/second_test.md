# Round three results: round-two agents on new test seeds 60000-60009 (4800 episodes; wait per vehicle, s)

## Mean by grid

```
grid                   2x2    3x3    4x4    6x6    all
controller                                            
rl_neighbour+shield  17.20  26.05  34.44  54.85  33.14
rl_local+shield      17.25  26.20  34.83  56.65  33.73
actuated+shield      19.46  29.10  37.97  54.98  35.38
actuated             19.45  29.22  37.97  55.04  35.42
rl_neighbour         17.21  27.15  39.75  67.15  37.82
max_pressure+shield  24.63  37.25  48.30  77.57  46.94
max_pressure         24.02  37.17  63.43  95.34  54.99
fixed_time           59.06  66.64  72.11  85.25  70.76
```

## By cell

```
controller      actuated  actuated+shield  fixed_time  max_pressure  max_pressure+shield  rl_local+shield  rl_neighbour  rl_neighbour+shield
grid scenario                                                                                                                               
2x2  arterial       16.3             16.3       175.4          26.2                 26.6             15.1          15.0                 15.0
     incident       14.2             14.2        33.9          22.0                 22.8             12.9          12.9                 12.9
     light           7.9              7.9        13.2          15.7                 17.0              8.3           8.2                  8.2
     rush_hour      22.8             22.8        28.8          28.0                 26.9             24.6          24.5                 24.4
     surge          33.1             33.1        82.4          29.8                 31.3             24.5          24.6                 24.6
     uniform        22.4             22.5        20.8          22.4                 23.2             18.0          18.0                 18.0
3x3  arterial       28.0             27.7       177.7          40.4                 40.0             26.5          25.7                 25.8
     incident       22.2             22.0        42.3          31.6                 32.5             19.5          19.5                 19.5
     light          11.8             11.8        18.7          23.3                 24.8             12.3          12.3                 12.2
     rush_hour      33.1             33.2        39.9          40.2                 39.1             33.4          33.6                 33.6
     surge          46.8             46.6        91.6          53.3                 52.8             39.0          45.2                 38.7
     uniform        33.5             33.4        29.6          34.2                 34.3             26.6          26.7                 26.6
4x4  arterial       41.6             41.7       191.3          52.8                 52.3             40.5          38.8                 39.0
     incident       29.8             29.7        37.4          40.9                 41.6             26.1          26.0                 26.0
     light          15.7             15.7        24.4          31.1                 32.5             16.4          16.3                 16.2
     rush_hour      41.8             41.9        47.6          50.4                 49.1             40.4          40.6                 40.3
     surge          54.4             54.5        93.4         159.9                 69.1             50.3          81.7                 50.0
     uniform        44.5             44.4        38.5          45.5                 45.2             35.2          35.2                 35.2
6x6  arterial       70.6             70.4       203.3          80.4                 76.5             82.4          82.9                 75.9
     incident       43.5             43.2        49.0          57.5                 58.2             37.8          37.7                 37.7
     light          22.8             22.7        35.0          45.6                 46.8             23.8          23.6                 23.6
     rush_hour      60.1             59.6        63.9          70.7                 69.9             54.9          55.3                 55.2
     surge          70.2             70.6       106.0         252.6                149.3             90.6         153.1                 86.5
     uniform        63.1             63.3        54.4          65.2                 64.8             50.4          50.3                 50.3
```

## rl_neighbour+shield vs best classical in each cell

Test seeds resampled: **16 better, 6 worse, 2 unclear**. Training seeds resampled too: **15 better, 6 worse, 3 unclear**.

| grid | scenario | best classical | its wait | ours | difference | verdict | with training seeds |
|---|---|---|---|---|---|---|---|
| 2x2 | light | actuated+shield | 7.9 | 8.2 | +0.3 [+0.3, +0.4] | worse | worse |
| 2x2 | uniform | fixed_time | 20.8 | 18.0 | -2.7 [-3.0, -2.5] | better | better |
| 2x2 | arterial | actuated+shield | 16.3 | 15.0 | -1.2 [-1.3, -1.1] | better | better |
| 2x2 | rush_hour | actuated | 22.8 | 24.4 | +1.6 [+0.7, +2.6] | worse | worse |
| 2x2 | surge | max_pressure | 29.8 | 24.6 | -5.2 [-6.1, -4.3] | better | better |
| 2x2 | incident | actuated | 14.2 | 12.9 | -1.3 [-1.5, -1.2] | better | better |
| 3x3 | light | actuated+shield | 11.8 | 12.2 | +0.4 [+0.4, +0.5] | worse | worse |
| 3x3 | uniform | fixed_time | 29.6 | 26.6 | -3.0 [-3.1, -2.9] | better | better |
| 3x3 | arterial | actuated+shield | 27.7 | 25.8 | -1.9 [-2.2, -1.6] | better | better |
| 3x3 | rush_hour | actuated | 33.1 | 33.6 | +0.5 [-0.6, +1.4] | unclear | unclear |
| 3x3 | surge | actuated+shield | 46.6 | 38.7 | -7.9 [-9.0, -6.6] | better | better |
| 3x3 | incident | actuated+shield | 22.0 | 19.5 | -2.5 [-2.8, -2.3] | better | better |
| 4x4 | light | actuated | 15.7 | 16.2 | +0.6 [+0.5, +0.6] | worse | worse |
| 4x4 | uniform | fixed_time | 38.5 | 35.2 | -3.3 [-3.5, -3.0] | better | better |
| 4x4 | arterial | actuated | 41.6 | 39.0 | -2.7 [-3.5, -1.8] | better | better |
| 4x4 | rush_hour | actuated | 41.8 | 40.3 | -1.5 [-2.7, -0.4] | better | unclear |
| 4x4 | surge | actuated | 54.4 | 50.0 | -4.5 [-6.2, -2.8] | better | better |
| 4x4 | incident | actuated+shield | 29.7 | 26.0 | -3.7 [-3.8, -3.6] | better | better |
| 6x6 | light | actuated+shield | 22.7 | 23.6 | +0.8 [+0.8, +0.9] | worse | worse |
| 6x6 | uniform | fixed_time | 54.4 | 50.3 | -4.1 [-4.3, -3.9] | better | better |
| 6x6 | arterial | actuated+shield | 70.4 | 75.9 | +5.5 [-3.3, +15.5] | unclear | unclear |
| 6x6 | rush_hour | actuated+shield | 59.6 | 55.2 | -4.4 [-5.4, -3.2] | better | better |
| 6x6 | surge | actuated | 70.2 | 86.5 | +16.3 [+8.2, +23.3] | worse | worse |
| 6x6 | incident | actuated+shield | 43.2 | 37.7 | -5.6 [-5.7, -5.4] | better | better |

## rl_neighbour+shield vs actuated + shield

Test seeds resampled: **16 better, 6 worse, 2 unclear**. Training seeds resampled too: **15 better, 6 worse, 3 unclear**.


## rl_neighbour+shield vs actuated

Test seeds resampled: **16 better, 6 worse, 2 unclear**. Training seeds resampled too: **15 better, 6 worse, 3 unclear**.


## rl_local+shield vs best classical in each cell

Test seeds resampled: **16 better, 7 worse, 1 unclear**. Training seeds resampled too: **13 better, 6 worse, 5 unclear**.


## rl_local+shield vs actuated + shield

Test seeds resampled: **16 better, 7 worse, 1 unclear**. Training seeds resampled too: **13 better, 6 worse, 5 unclear**.


## rl_local+shield vs actuated

Test seeds resampled: **16 better, 7 worse, 1 unclear**. Training seeds resampled too: **13 better, 6 worse, 5 unclear**.


## Ablations (change when removed, 95% CI over test seeds)

- no shield, 2x2: 17.2 -> 17.2 (+0.1%) [-0.1, +0.1]
- no shield, 3x3: 26.1 -> 27.1 (+4.2%) [-0.0, +3.2]
- no shield, 4x4: 34.4 -> 39.8 (+15.4%) [+1.9, +8.9]
- no shield, 6x6: 54.9 -> 67.2 (+22.4%) [+7.6, +16.8]
- no shield, all: 33.1 -> 37.8 (+14.1%) [+3.3, +6.2]
- no neighbour view, 2x2: 17.2 -> 17.3 (+0.3%) [-0.0, +0.1]
- no neighbour view, 3x3: 26.1 -> 26.2 (+0.6%) [+0.0, +0.3]
- no neighbour view, 4x4: 34.4 -> 34.8 (+1.1%) [+0.2, +0.6]
- no neighbour view, 6x6: 54.9 -> 56.7 (+3.3%) [+0.8, +3.0]
- no neighbour view, all: 33.1 -> 33.7 (+1.8%) [+0.3, +0.9]

## Training seeds (mean over all cells)

```
train_seed               1      2      3      4      5
controller                                            
rl_local+shield      33.38  32.01  34.62  35.20  33.46
rl_neighbour         41.47  32.13  36.87  41.01  37.61
rl_neighbour+shield  35.01  32.04  31.44  33.97  33.23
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
rl_neighbour+shield    285.0
```

## Same agents, two sets of test seeds (mean over all 24 cells)

```
                     round two (seeds 50000-50009)  round three (seeds 60000-60009)
controller                                                                         
rl_neighbour+shield                          33.59                            33.14
rl_local+shield                              34.21                            33.73
actuated+shield                              35.51                            35.38
actuated                                     35.51                            35.42
rl_neighbour                                 38.86                            37.82
max_pressure+shield                          47.37                            46.94
max_pressure                                 54.04                            54.99
fixed_time                                   71.85                            70.76
```
