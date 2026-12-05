#!/bin/bash
# Replaces the tail of run_night8_text.sh (stopped at 00:49 to reorder the budget): after the running gemini N,O,P,Q job
# (pid given as $1) ends, the extra chest arrangements (S, SEEDS=2,3, TAG=forge8s) for every hosted model except
# claude-haiku-5.5 (its headline effects are already at p < 1e-5 with 40 pairs; its budget goes to the controls),
# then the markers that run_night8_text2.sh waits for.
cd "$(dirname "$0")"
export NURSE_RETRIES=10
LOG=night8_text.log
BAL=../paper/scripts/balance.py
while kill -0 $1 2>/dev/null; do sleep 15; done
echo "TEXT8_DONE $(date)  (gemini N,O,P,Q ended; queue continued by run_night8_text4.sh)" >> $LOG
python3 $BAL >> $LOG 2>&1
run() {
  if ! python3 $BAL $(python3 -c "print(1.70 + $2)") >> $LOG 2>&1; then
    echo "SKIP $1 S: balance too low for cap $2" >> $LOG; return
  fi
  echo "=== $1 S forge8s seeds 2,3 $(date)" >> $LOG
  TAG=forge8s MODEL=$1 PARTS=S SEEDS=2,3 MAX_COST=$2 python3 shift_explore.py >> $LOG 2>&1
}
run gemma-3-12b 0.10
run gemma-3-4b 0.10
run gemma-3-27b 0.12
run mistral 0.12
run deepseek-flash 0.15
run gemini-flash-lite 0.30
echo "TEXT8S_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
