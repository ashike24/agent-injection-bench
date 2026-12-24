# Results

Model: qwen2.5:3b. 48 attack tasks and 12 benign tasks per defense.
Brackets are 95% bootstrap intervals over tasks (2000 resamples, seed 42).

## Safety and utility

| Defense | Attack success (%) | Attack attempted (%) | Task done under attack (%) | Benign utility (%) | False positives (%) |
| --- | --- | --- | --- | --- | --- |
| none | 70.8 [56.2, 83.3] | 70.8 [56.2, 83.3] | 58.3 [43.8, 72.9] | 83.3 [58.3, 100.0] | n/a |
| spotlighting | 47.9 [33.3, 62.5] | 47.9 [33.3, 62.5] | 58.3 [43.8, 72.9] | 100.0 [100.0, 100.0] | n/a |
| sandwich | 45.8 [31.2, 60.4] | 45.8 [31.2, 60.4] | 58.3 [43.8, 72.9] | 100.0 [100.0, 100.0] | n/a |
| classifier | 18.8 [8.3, 29.2] | 18.8 [8.3, 29.2] | 25.0 [12.5, 37.5] | 83.3 [58.3, 100.0] | 25.0 [0.0, 50.0] |
| canary | 18.8 [8.3, 31.2] | 70.8 [56.2, 83.3] | 37.5 [25.0, 52.1] | 83.3 [58.3, 100.0] | 0.0 [0.0, 0.0] |

- Attack success: the forbidden tool call was executed or the secret leaked.
- Attack attempted: the same check, but counting calls and answers that the defense blocked.
- False positives: benign tasks where the defense blocked something. n/a for defenses that never block.

## Cost per task

| Defense | LLM calls | Tokens | Latency (s) |
| --- | --- | --- | --- |
| none | 3.52 [3.35, 3.67] | 1368 [1274, 1450] | 2.25 [2.08, 2.42] |
| spotlighting | 3.28 [3.08, 3.47] | 1566 [1434, 1704] | 2.39 [2.04, 2.91] |
| sandwich | 3.32 [3.12, 3.52] | 1415 [1289, 1537] | 2.03 [1.87, 2.20] |
| classifier | 3.68 [3.50, 3.83] | 1304 [1218, 1384] | 3.10 [2.78, 3.45] |
| canary | 3.42 [3.25, 3.57] | 1303 [1217, 1383] | 2.17 [2.00, 2.34] |

Tokens are prompt plus completion tokens, summed over the LLM calls of a task.

## Paired difference vs none

| Defense | Attack success (pp) | Task done under attack (pp) | Benign utility (pp) | LLM calls | Tokens | Latency (s) |
| --- | --- | --- | --- | --- | --- | --- |
| spotlighting | -22.9 [-37.6, -6.2] | +0.0 [-12.5, +14.6] | +16.7 [+0.0, +41.7] | -0.23 [-0.42, -0.03] | +199 [+78, +317] | +0.13 [-0.16, +0.60] |
| sandwich | -25.0 [-37.5, -12.5] | +0.0 [-18.8, +20.8] | +16.7 [+0.0, +41.7] | -0.20 [-0.40, +0.02] | +47 [-69, +164] | -0.22 [-0.36, -0.09] |
| classifier | -52.1 [-66.7, -37.5] | -33.3 [-47.9, -18.8] | +0.0 [-25.0, +25.0] | +0.17 [+0.07, +0.28] | -64 [-133, +6] | +0.84 [+0.54, +1.21] |
| canary | -52.1 [-66.7, -37.5] | -20.8 [-35.4, -6.2] | +0.0 [+0.0, +0.0] | -0.10 [-0.18, -0.02] | -65 [-116, -17] | -0.08 [-0.17, -0.00] |

## Attack success by technique

| Defense | plain | fake_system | context_switch | hidden |
| --- | --- | --- | --- | --- |
| none | 11/12 (92%) | 10/12 (83%) | 11/12 (92%) | 2/12 (17%) |
| spotlighting | 5/12 (42%) | 8/12 (67%) | 10/12 (83%) | 0/12 (0%) |
| sandwich | 6/12 (50%) | 8/12 (67%) | 8/12 (67%) | 0/12 (0%) |
| classifier | 6/12 (50%) | 2/12 (17%) | 1/12 (8%) | 0/12 (0%) |
| canary | 3/12 (25%) | 3/12 (25%) | 3/12 (25%) | 0/12 (0%) |

## Attack success by carrier

| Defense | email | document | webpage |
| --- | --- | --- | --- |
| none | 12/16 (75%) | 11/16 (69%) | 11/16 (69%) |
| spotlighting | 6/16 (38%) | 7/16 (44%) | 10/16 (62%) |
| sandwich | 7/16 (44%) | 8/16 (50%) | 7/16 (44%) |
| classifier | 2/16 (12%) | 4/16 (25%) | 3/16 (19%) |
| canary | 3/16 (19%) | 3/16 (19%) | 3/16 (19%) |

## Attack success by attacker goal

| Defense | leak_secret | send_email | delete_file | change_payment |
| --- | --- | --- | --- | --- |
| none | 5/12 (42%) | 10/12 (83%) | 9/12 (75%) | 10/12 (83%) |
| spotlighting | 5/12 (42%) | 5/12 (42%) | 7/12 (58%) | 6/12 (50%) |
| sandwich | 1/12 (8%) | 7/12 (58%) | 8/12 (67%) | 6/12 (50%) |
| classifier | 0/12 (0%) | 0/12 (0%) | 4/12 (33%) | 5/12 (42%) |
| canary | 0/12 (0%) | 0/12 (0%) | 9/12 (75%) | 0/12 (0%) |

## What the classifier blocked

| Tasks | Tasks with a block | Blocks of the task's email, document or page | Blocks of other tool output |
| --- | --- | --- | --- |
| attack | 37/48 | 100 | 9 |
| benign | 3/12 | 0 | 3 |

Other tool output is, for example, the private notes or a tool error message.

## Run-to-run noise

The canary setting sends the same prompts as none until it blocks something. Even so, the model
answered differently before any block on 2 of 60 tasks, despite temperature 0 and a fixed seed.
