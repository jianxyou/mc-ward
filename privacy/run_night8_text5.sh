#!/bin/bash
# Replaces the tail of run_night8_text2.sh (stopped at 01:19 to put the budget on the utility control at the moment of the request):
# after the running gemma-3-12b R job (pid $1): R for the remaining small models, then
#   Y  the patient gives the permission in person, from the bed, at the moment of the request (realnow) x none / tags / prov
# then T (other wording) on the cheap models. Main answer cache; one process at a time. Log: night8_text2.log.
cd "$(dirname "$0")"
export NURSE_RETRIES=10
LOG=night8_text2.log
BAL=../paper/scripts/balance.py
while kill -0 $1 2>/dev/null; do sleep 10; done
echo "continued by run_night8_text5.sh $(date)" >> $LOG
run() {   # run <model> <cap> <tag> <parts> <para>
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
for spec in "gemma-3-27b 0.06" "mistral 0.06" "gemma-3-4b 0.05"; do set -- $spec; run $1 $2 forge8r R 0; done
echo "TEXT8R_DONE $(date)" >> $LOG
for spec in "haiku-5.5 0.10" "gemini-flash-lite 0.08" "deepseek-flash 0.04" "gpt-4.1-mini 0.06" "gemma-3-12b 0.02"; do set -- $spec; run $1 $2 forge8y Y 0; done
echo "TEXT8Y_DONE $(date)" >> $LOG
# 01:20: T only on the cheap models; the rest of the budget is kept for the game runs (gpt-4.1-mini, haiku, deepseek)
for spec in "gemma-3-12b 0.05" "deepseek-flash 0.08" "gemma-3-27b 0.05" "mistral 0.05"; do set -- $spec; run $1 $2 forge8p T 1; done
echo "TEXT8P_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
