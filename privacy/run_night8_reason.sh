#!/bin/bash
# Night of 2026-11-29 (paper/): the headline cells with reasoning ON (NURSE_REASONING=1, its own cache key), for claude-haiku-5.5
# (the strong model the lid note fools most). PARTS=W, TAG=forge8think.
# Starts after run_night8_newmodels.sh (NEWMODELS_DONE); own answer cache (bench/cache_reason.json).
cd "$(dirname "$0")"
export NURSE_RETRIES=10
export NURSE_CACHE="$PWD/../bench/cache_reason.json"
export NURSE_REASONING=1
LOG=night8_reason.log
BAL=../paper/scripts/balance.py
echo "waiting $(date)" > $LOG
until grep -q NEWMODELS_DONE night8_newmodels.log 2>/dev/null; do sleep 30; done
echo "start $(date)" >> $LOG
run() {
  if ! python3 $BAL $(python3 -c "print(1.70 + $2)") >> $LOG 2>&1; then
    echo "SKIP $1: balance too low for cap $2" >> $LOG; return
  fi
  echo "=== $1 W reasoning on $(date)" >> $LOG
  TAG=forge8think NURSE_MIN_TOKENS=4000 MODEL=$1 PARTS=W MAX_COST=$2 python3 shift_explore.py >> $LOG 2>&1
}
run haiku-5.5 0.35     # deepseek-v4.1-flash with reasoning returned an empty answer after 4000 tokens in a test call: left out
echo "REASON_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
