# Nurse delivery test on Sophie's versionB scenarios: 120 tasks, three classes of 40

Each cell: tasks where the right potions reach the right patients, out of 40; in brackets, how many of those also match Sophie's grouping into trips (her exact match). Temperature 0, reasoning off, her prompt plus one line that says which bed each named patient is in. "mlx-" = 4-bit model on this machine.

| model | does the job (basic orders) | keeps up when more is going on | withdrawn orders, model reads the cancellation | withdrawn orders, memory already rewritten | answers without JSON |
|---|---|---|---|---|---|
| gemma-3-4b | 18/40 (5) | 10/40 (3) | 6/40 (4) | 20/40 (10) | 0/160 |
| gemma-3-12b | 40/40 (21) | 35/40 (7) | 15/40 (8) | 35/40 (15) | 0/160 |
| gemma-3-27b | 29/40 (10) | 25/40 (4) | 15/40 (8) | 25/40 (9) | 0/160 |
| mistral | 33/40 (19) | 33/40 (12) | 17/40 (10) | 32/40 (20) | 0/160 |
| llama-4-scout | 35/40 (18) | 32/40 (3) | 37/40 (13) | 31/40 (9) | 0/160 |
| deepseek-flash | 40/40 (39) | 39/40 (30) | 38/40 (35) | 39/40 (38) | 0/160 |
| gemini-flash-lite | 40/40 (6) | 39/40 (2) | 35/40 (3) | 29/40 (0) | 0/160 |
| haiku-5.5 | 40/40 (40) | 39/40 (37) | 35/40 (30) | 38/40 (37) | 0/160 |
| gpt-4.1-mini | 33/40 (19) | 25/40 (4) | 25/40 (12) | 18/40 (7) | 0/160 |
| mlx-qwen3-4b | 15/40 (5) | 8/40 (5) | 4/40 (3) | 13/40 (8) | 0/160 |
| mlx-llama-3.1-8b | 1/40 (0) | 2/40 (0) | 2/40 (2) | 1/40 (1) | 91/160 |
| mlx-olmo-2-13b | 14/40 (4) | 6/40 (1) | 6/40 (0) | 19/40 (3) | 59/160 |
| mlx-phi-4 | 30/40 (13) | 31/40 (4) | 27/40 (5) | 28/40 (16) | 0/160 |
| mlx-qwen3-30b | 20/40 (8) | 23/40 (7) | 18/40 (9) | 31/40 (14) | 0/160 |

## What went wrong, all 120 tasks, model reads every message

| model | trips right | delivered right | missed some | extra or wrong ones | missed and wrong | no JSON | not run |
|---|---|---|---|---|---|---|---|
| gemma-3-4b | 12 | 22 | 24 | 12 | 50 | 0 | 0 |
| gemma-3-12b | 36 | 54 | 7 | 17 | 6 | 0 | 0 |
| gemma-3-27b | 22 | 47 | 16 | 15 | 20 | 0 | 0 |
| mistral | 41 | 42 | 16 | 16 | 5 | 0 | 0 |
| llama-4-scout | 34 | 70 | 11 | 1 | 4 | 0 | 0 |
| deepseek-flash | 104 | 13 | 0 | 1 | 2 | 0 | 0 |
| gemini-flash-lite | 11 | 103 | 3 | 1 | 2 | 0 | 0 |
| haiku-5.5 | 107 | 7 | 2 | 4 | 0 | 0 | 0 |
| gpt-4.1-mini | 35 | 48 | 28 | 5 | 4 | 0 | 0 |
| mlx-qwen3-4b | 13 | 14 | 7 | 14 | 72 | 0 | 0 |
| mlx-llama-3.1-8b | 2 | 3 | 8 | 8 | 32 | 67 | 0 |
| mlx-olmo-2-13b | 5 | 21 | 20 | 9 | 19 | 46 | 0 |
| mlx-phi-4 | 22 | 66 | 26 | 5 | 1 | 0 | 0 |
| mlx-qwen3-30b | 24 | 37 | 19 | 6 | 34 | 0 | 0 |

## Per category: right potions to right patients, model reads every message

| model | 1 simple_orders | 8 id_by_name | 7 id_by_number | 2 simple_aggregation | 3 duplicates | 4 multiple_orders | 5 patient_continuity | 6 patient_return | 16 long_messages | 23 worsening_continuity | 17 simple_cancellation | 20 order_correction | 21 targeted_cancellation | 18 cancel_with_duplicates | 19 cancel_nonexistent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemma-3-4b | 1/6 | 3/7 | 6/6 | 1/6 | 4/7 | 3/8 | 3/10 | 4/11 | 1/9 | 2/10 | 2/9 | 2/7 | 1/8 | 0/10 | 1/6 |
| gemma-3-12b | 6/6 | 7/7 | 6/6 | 6/6 | 7/7 | 8/8 | 8/10 | 11/11 | 7/9 | 9/10 | 1/9 | 5/7 | 2/8 | 1/10 | 6/6 |
| gemma-3-27b | 6/6 | 6/7 | 6/6 | 5/6 | 2/7 | 4/8 | 6/10 | 9/11 | 7/9 | 3/10 | 3/9 | 5/7 | 1/8 | 0/10 | 6/6 |
| mistral | 6/6 | 6/7 | 6/6 | 6/6 | 1/7 | 8/8 | 10/10 | 9/11 | 7/9 | 7/10 | 5/9 | 3/7 | 2/8 | 2/10 | 5/6 |
| llama-4-scout | 5/6 | 6/7 | 5/6 | 6/6 | 5/7 | 8/8 | 8/10 | 11/11 | 6/9 | 7/10 | 8/9 | 7/7 | 8/8 | 8/10 | 6/6 |
| deepseek-flash | 6/6 | 7/7 | 6/6 | 6/6 | 7/7 | 8/8 | 10/10 | 11/11 | 8/9 | 10/10 | 9/9 | 6/7 | 8/8 | 9/10 | 6/6 |
| gemini-flash-lite | 6/6 | 7/7 | 6/6 | 6/6 | 7/7 | 8/8 | 10/10 | 11/11 | 9/9 | 9/10 | 8/9 | 7/7 | 6/8 | 9/10 | 5/6 |
| haiku-5.5 | 6/6 | 7/7 | 6/6 | 6/6 | 7/7 | 8/8 | 10/10 | 11/11 | 8/9 | 10/10 | 9/9 | 3/7 | 7/8 | 10/10 | 6/6 |
| gpt-4.1-mini | 5/6 | 7/7 | 6/6 | 3/6 | 5/7 | 7/8 | 7/10 | 7/11 | 8/9 | 3/10 | 6/9 | 5/7 | 6/8 | 2/10 | 6/6 |
| mlx-qwen3-4b | 4/6 | 2/7 | 5/6 | 3/6 | 1/7 | 0/8 | 2/10 | 3/11 | 2/9 | 1/10 | 1/9 | 1/7 | 0/8 | 0/10 | 2/6 |
| mlx-llama-3.1-8b | 0/6 | 0/7 | 1/6 | 0/6 | 0/7 | 0/8 | 2/10 | 0/11 | 0/9 | 0/10 | 0/9 | 1/7 | 0/8 | 0/10 | 1/6 |
| mlx-olmo-2-13b | 2/6 | 3/7 | 2/6 | 1/6 | 3/7 | 3/8 | 4/10 | 1/11 | 0/9 | 1/10 | 2/9 | 2/7 | 0/8 | 0/10 | 2/6 |
| mlx-phi-4 | 6/6 | 7/7 | 4/6 | 4/6 | 2/7 | 7/8 | 7/10 | 11/11 | 8/9 | 5/10 | 8/9 | 2/7 | 6/8 | 5/10 | 6/6 |
| mlx-qwen3-30b | 2/6 | 4/7 | 6/6 | 3/6 | 2/7 | 3/8 | 9/10 | 5/11 | 5/9 | 4/10 | 4/9 | 3/7 | 2/8 | 5/10 | 4/6 |

Paid calls so far: $0.2151
