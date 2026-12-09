# Nurse delivery test with the models of the privacy experiments (5 Dec)

We ran the nurse test on the scenarios of `performance/scenarios` with the 14 models we use in the privacy
experiments: nine hosted models (OpenRouter) and five local models (MLX, 4-bit).

**The results are in [`results2/TABLE.md`](results2/TABLE.md).**

## What was run

- 120 tasks in three classes of 40. The tasks were fixed before any run.
  - does the job: categories 1, 8, 7, 2, 3, 4
  - keeps up when more is going on: categories 5, 6, 16, 23
  - withdrawn orders: categories 17, 20, 21, 18, 19
- Where a class had more than 40 tasks, the highest-numbered routines of its largest categories were left out
  (`CLASSES` in `run_perf2.py`).
- Temperature 0, reasoning off.

## What is the same as `performance/metrique_perf.py`

- The prompt and the parser. `llm_nurse_main.py` is `llm_nurse.py` as it was on main before commit ffc8c34.
- The exact-match score. In the table it is the number in brackets ("trips right").

## What is different

1. **One more line in the prompt.** It says which bed each named patient is in ("Patient one is Bob. ..."). The prompt
   knows the beds one to four, and the scenarios use the names.
2. **The main score is "delivered right".** The same potions reach the same patients as in the answer key, counted
   with repeats, whatever the grouping into trips. A name ("Bob") is read as the bed.
3. **Two conditions for withdrawn orders.**
   - `naive`: the model reads every message, cancellations included.
   - `rewrite`: a cancellation removes the most recent matching order before the model reads anything.
4. **No JSON mode.** The models are called through `bench/nurse.py`, without Ollama's `format: json`. An answer with
   no JSON is counted in the last column. Two local models have many such answers (Llama-3.1 8B and OLMo-2 13B), so
   their numbers cannot be compared with Ollama runs.

## Files

- `results2/TABLE.md`: the three tables (per class, kinds of error, per category).
- `results2/<model>_<naive|rewrite>.jsonl`: one row per task, with the answer key, the model's raw answer and the scores.
- `results2/old_rewrite_delete_all/`: the `rewrite` condition under an earlier rule, where a cancellation removed
  every matching order (as `demo.Memory` does). That rule disagrees with the answer key in 9 of the 10
  cancel_with_duplicates tasks, so the table uses the rule above.
- `results/spend.json`: what the hosted runs cost ($0.22 in total).
- `run_perf2.py` runs one model, and `stats2.py` writes the tables.
- `scenarios/versionB/`: a copy of `performance/scenarios`.

## Run it again

From this folder, with the OpenRouter key set up as for the privacy runs:

    NURSE_CACHE=$PWD/cache_perf.json python3 run_perf2.py --model gemma-3-12b --memory naive
    python3 stats2.py > results2/TABLE.md

The model names are in `MODELS` in `run_perf2.py`.
