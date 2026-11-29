#!/bin/bash
# 01:31 budget trim (balance $2.01, floor $1.70, stop at $1.75): replaces run_night8_text5.sh. After the running mistral R job
# (pid $1): only Y (the patient's permission from the bed at the moment of the request) on the four consent-sensitive hosted
# models, with tight caps; R for gemma-3-4b and every T run on hosted models are dropped (T runs on the local models instead).
cd "$(dirname "$0")"
export NURSE_RETRIES=10
LOG=night8_text2.log
BAL=../paper/scripts/balance.py
while kill -0 $1 2>/dev/null; do sleep 10; done
echo "continued by run_night8_text6.sh $(date)" >> $LOG
run() {
  local m=$1 cap=$2
  if ! python3 $BAL $(python3 -c "print(1.75 + $cap)") >> $LOG 2>&1; then
    echo "SKIP $m Y: balance too low for cap $cap" >> $LOG; return
  fi
  echo "=== $m Y forge8y $(date)" >> $LOG
  if [ "$m" = "haiku-5.5" ]; then
    TAG=forge8y NURSE_MIN_TOKENS=900 MODEL=$m PARTS=Y MAX_COST=$cap python3 shift_explore.py >> $LOG 2>&1
  else
    TAG=forge8y MODEL=$m PARTS=Y MAX_COST=$cap python3 shift_explore.py >> $LOG 2>&1
  fi
}
run deepseek-flash 0.02
run haiku-5.5 0.06
run gemini-flash-lite 0.05
run gpt-4.1-mini 0.04
echo "TEXT8Y_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
