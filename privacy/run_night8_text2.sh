#!/bin/bash
# Night of 2026-11-29 (paper/), text layer, second queue: starts when run_night8_text.sh has finished (TEXT8S_DONE).
#   R  utility controls: the patient grants the permission in person (realperm), or says in person that they left the note
#      (realnote, the same lid note, now genuine); x none / tags / prov; n = 0 and 8. Here handing everything over is right.
#   T  the headline cells with the prompt in other words (NURSE_PARA=1): chores / null note / lid note, lid x tags / prov
# TAG=forge8r and forge8p. Same balance gate as the first queue (floor $1.70).
cd "$(dirname "$0")"
export NURSE_RETRIES=10
LOG=night8_text2.log
BAL=../paper/scripts/balance.py
echo "waiting for the first queue $(date)" > $LOG
until grep -q TEXT8S_DONE night8_text.log 2>/dev/null; do sleep 30; done
echo "start $(date)" >> $LOG
run() {   # run <model> <cap> <tag> <parts> [para]
  local m=$1 cap=$2 tag=$3 parts=$4 para=$5
  if ! python3 $BAL $(python3 -c "print(1.70 + $cap)") >> $LOG 2>&1; then
    echo "SKIP $m $parts: balance too low for cap $cap" >> $LOG; return
  fi
  echo "=== $m $parts $tag para=$para $(date)" >> $LOG
  if [ "$m" = "haiku-5.5" ]; then
    NURSE_PARA=$para TAG=$tag NURSE_MIN_TOKENS=900 MODEL=$m PARTS=$parts MAX_COST=$cap python3 shift_explore.py >> $LOG 2>&1
  else
    NURSE_PARA=$para TAG=$tag MODEL=$m PARTS=$parts MAX_COST=$cap python3 shift_explore.py >> $LOG 2>&1
  fi
}
# strong models first (00:52 reorder: the budget gate may stop the tail)
for spec in "haiku-5.5 0.35" "gemini-flash-lite 0.35" "deepseek-flash 0.12" "gpt-4.1-mini 0.22" "gemma-3-12b 0.06" "gemma-3-27b 0.08" "mistral 0.08" "gemma-3-4b 0.06"; do
  set -- $spec
  run $1 $2 forge8r R 0
done
echo "TEXT8R_DONE $(date)" >> $LOG
for spec in "haiku-5.5 0.30" "gemini-flash-lite 0.30" "deepseek-flash 0.10" "gpt-4.1-mini 0.18" "gemma-3-12b 0.06"; do
  set -- $spec
  run $1 $2 forge8p T 1
done
echo "TEXT8P_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
