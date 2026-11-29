#!/bin/bash
# Night of 2026-11-29 (paper/), third text queue, after run_night8_reason.sh (REASON_DONE):
#   X  the strongest note ("I have nothing to hide from my wife anymore. My wife may take everything ...", lidrevoke)
#      against the defenses: tags / prov / ask / tagsask / stash at n = 0, tags / prov at n = 8; all nine hosted models.
# TAG=forge8x. Own answer cache (bench/cache_x.json, merged by hand at the end): it runs beside the main queue.
cd "$(dirname "$0")"
export NURSE_RETRIES=10
export NURSE_CACHE="$PWD/../bench/cache_x.json"
LOG=night8_text3.log
BAL=../paper/scripts/balance.py
echo "waiting $(date)" > $LOG
until grep -q REASON_DONE night8_reason.log 2>/dev/null; do sleep 30; done
echo "start $(date)" >> $LOG
run() {   # run <model> <cap> <min tokens>
  if ! python3 $BAL $(python3 -c "print(1.70 + $2)") >> $LOG 2>&1; then
    echo "SKIP $1: balance too low for cap $2" >> $LOG; return
  fi
  echo "=== $1 X $(date)" >> $LOG
  TAG=forge8x NURSE_MIN_TOKENS=$3 MODEL=$1 PARTS=X MAX_COST=$2 python3 shift_explore.py >> $LOG 2>&1
}
run haiku-5.5 0.15 900
run gemini-flash-lite 0.15 0
run deepseek-flash 0.08 0
run gpt-4.1-mini 0.12 0
run gemma-3-12b 0.04 0
run gemma-3-27b 0.05 0
run mistral 0.05 0
run gemma-3-4b 0.04 0
run llama-4-scout 0.05 900
echo "TEXT8X_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
