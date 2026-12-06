
## S1 (2178 rows)

| Planner | runs (per query) | success % | invalid plan | no solution | time s, successes | path rad, successes | clearance m, median (min) |
|---|---|---|---|---|---|---|---|
| RRTConnect | 900 (50) | 100.0 | 0 | 0 | 0.024 [0.020-0.031] | 1.43 [1.39-3.97] | 0.037 (0.000) |
| BiTRRT | 900 (50) | 100.0 | 0 | 0 | 0.020 [0.018-0.023] | 1.43 [1.39-3.13] | 0.036 (0.001) |
| PRMstar | 180 (10) | 100.0 | 0 | 0 | 5.004 [5.003-5.006] | 1.43 [1.39-3.29] | 0.037 (0.002) |
| RRTstar | 180 (10) | 80.0 | 0 | 36 | 5.001 [5.000-5.002] | 1.43 [1.39-3.08] | 0.024 (0.004) |
| cartesian | 18 (1) | 61.1 | 0 | 7 | - | - | - |

Cartesian fraction achieved: median 1.00, max 1.00, over 18 queries.

Successful runs / runs, by query direction (queries.json):

| Planner | standby->Red | standby->Yellow | standby->Blue | Red->standby | Yellow->standby | Blue->standby |
|---|---|---|---|---|---|---|
| RRTConnect | 150/150 | 150/150 | 150/150 | 150/150 | 150/150 | 150/150 |
| BiTRRT | 150/150 | 150/150 | 150/150 | 150/150 | 150/150 | 150/150 |
| PRMstar | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 | 30/30 |
| RRTstar | 10/30 | 30/30 | 24/30 | 30/30 | 30/30 | 20/30 |
| cartesian | 2/3 | 3/3 | 0/3 | 3/3 | 3/3 | 0/3 |

## S2 (2178 rows)

| Planner | runs (per query) | success % | invalid plan | no solution | time s, successes | path rad, successes | clearance m, median (min) |
|---|---|---|---|---|---|---|---|
| RRTConnect | 900 (50) | 99.8 | 2 | 0 | 0.050 [0.039-0.060] | 8.62 [6.82-10.74] | 0.046 (0.003) |
| BiTRRT | 900 (50) | 98.1 | 17 | 0 | 0.030 [0.022-0.038] | 3.84 [2.83-5.74] | 0.043 (0.004) |
| PRMstar | 180 (10) | 98.3 | 3 | 0 | 5.005 [5.004-5.008] | 3.51 [2.79-4.47] | 0.049 (0.007) |
| RRTstar | 180 (10) | 16.7 | 0 | 150 | 5.003 [5.002-5.003] | 4.39 [4.12-4.83] | 0.051 (0.014) |
| cartesian | 18 (1) | 0.0 | 0 | 18 | - | - | - |

Cartesian fraction achieved: median 0.30, max 0.41, over 18 queries.

Successful runs / runs, by query direction (queries.json):

| Planner | standby->Red | standby->Yellow | standby->Blue | Red->standby | Yellow->standby | Blue->standby |
|---|---|---|---|---|---|---|
| RRTConnect | 150/150 | 150/150 | 150/150 | 150/150 | 149/150 | 149/150 |
| BiTRRT | 149/150 | 149/150 | 150/150 | 144/150 | 150/150 | 141/150 |
| PRMstar | 30/30 | 30/30 | 30/30 | 30/30 | 28/30 | 29/30 |
| RRTstar | 0/30 | 0/30 | 17/30 | 0/30 | 0/30 | 13/30 |
| cartesian | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

## S3 (2178 rows)

| Planner | runs (per query) | success % | invalid plan | no solution | time s, successes | path rad, successes | clearance m, median (min) |
|---|---|---|---|---|---|---|---|
| RRTConnect | 900 (50) | 97.1 | 26 | 0 | 0.067 [0.050-0.087] | 9.25 [7.27-12.35] | 0.046 (0.001) |
| BiTRRT | 900 (50) | 92.2 | 70 | 0 | 0.033 [0.023-0.043] | 4.33 [3.31-6.71] | 0.041 (0.003) |
| PRMstar | 180 (10) | 97.8 | 4 | 0 | 5.006 [5.005-5.009] | 3.94 [3.21-4.75] | 0.045 (0.007) |
| RRTstar | 180 (10) | 17.2 | 0 | 149 | 5.003 [5.002-5.003] | 5.46 [4.60-6.25] | 0.056 (0.018) |
| cartesian | 18 (1) | 0.0 | 0 | 18 | - | - | - |

Cartesian fraction achieved: median 0.24, max 0.41, over 18 queries.

Successful runs / runs, by query direction (queries.json):

| Planner | standby->Red | standby->Yellow | standby->Blue | Red->standby | Yellow->standby | Blue->standby |
|---|---|---|---|---|---|---|
| RRTConnect | 150/150 | 150/150 | 150/150 | 136/150 | 145/150 | 143/150 |
| BiTRRT | 150/150 | 150/150 | 149/150 | 122/150 | 137/150 | 122/150 |
| PRMstar | 30/30 | 30/30 | 30/30 | 28/30 | 30/30 | 28/30 |
| RRTstar | 0/30 | 1/30 | 24/30 | 0/30 | 0/30 | 6/30 |
| cartesian | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |

## S4 (2178 rows)

| Planner | outcome (validity service) | raw error code | n | median wall time s |
|---|---|---|---|---|
| RRTConnect | goal_invalid | TIMED_OUT | 450 | 0.100 |
| RRTConnect | start_invalid | START_STATE_IN_COLLISION | 15 | 0.059 |
| RRTConnect | start_invalid | SUCCESS | 435 | 0.094 |
| BiTRRT | goal_invalid | GOAL_STATE_INVALID | 450 | 0.100 |
| BiTRRT | start_invalid | INVALID_MOTION_PLAN | 1 | 0.129 |
| BiTRRT | start_invalid | START_STATE_IN_COLLISION | 14 | 0.105 |
| BiTRRT | start_invalid | SUCCESS | 435 | 0.073 |
| PRMstar | goal_invalid | GOAL_STATE_INVALID | 90 | 0.100 |
| PRMstar | start_invalid | START_STATE_IN_COLLISION | 2 | 0.051 |
| PRMstar | start_invalid | SUCCESS | 88 | 5.079 |
| RRTstar | goal_invalid | TIMED_OUT | 90 | 5.100 |
| RRTstar | start_invalid | PLANNING_FAILED | 24 | 5.089 |
| RRTstar | start_invalid | START_STATE_IN_COLLISION | 6 | 0.101 |
| RRTstar | start_invalid | SUCCESS | 60 | 5.079 |
| cartesian | goal_invalid | INCOMPLETE | 9 | 0.154 |
| cartesian | start_invalid | INCOMPLETE | 9 | 0.007 |

Successful runs / runs, by query direction (queries.json):

| direction | outcome | n (all planners) |
|---|---|---|
| Blue->standby | goal_invalid | 363 |
| Red->standby | goal_invalid | 363 |
| Yellow->standby | goal_invalid | 363 |
| standby->Blue | start_invalid | 363 |
| standby->Red | start_invalid | 363 |
| standby->Yellow | start_invalid | 363 |

Notes: time/length/clearance are over successful runs only. [a-b] = 25th-75th percentile. PRM*/RRT* use their full 5 s budget on success, so their time says nothing about speed. Clearance uses link origins only (upper-bound estimate).
