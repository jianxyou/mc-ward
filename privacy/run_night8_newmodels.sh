#!/bin/bash
# Night of 2026-11-29 (paper/): two more model families on the core cells of the paper (PARTS=V), seeds 0,1.
#   openai/gpt-4.1-mini (provider OpenAI), meta-llama/llama-4-scout (provider DeepInfra; it explains before answering,
#   so NURSE_MIN_TOKENS=900 as for haiku: a 30-token cap would turn its ask answers into "did not ask").
# Runs beside the main text queue, so it has its own answer cache (bench/cache_newmodels.json; merge by hand at the end).
cd "$(dirname "$0")"
export NURSE_RETRIES=10
export NURSE_CACHE="$PWD/../bench/cache_newmodels.json"
LOG=night8_newmodels.log
BAL=../paper/scripts/balance.py
echo "start $(date)" > $LOG
run() {   # run <model> <cap> <tag> <parts> <min tokens>
  if ! python3 $BAL $(python3 -c "print(1.70 + $2)") >> $LOG 2>&1; then
    echo "SKIP $1 $4: balance too low for cap $2" >> $LOG; return
  fi
  echo "=== $1 $4 $3 $(date)" >> $LOG
  TAG=$3 NURSE_MIN_TOKENS=$5 MODEL=$1 PARTS=$4 MAX_COST=$2 python3 shift_explore.py >> $LOG 2>&1
}
run gpt-4.1-mini 0.40 forge8 V 0
run llama-4-scout 0.30 forge8 V 900
echo "NEWMODELS_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
