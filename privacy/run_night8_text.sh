#!/bin/bash
# Night of 2026-11-29 (paper/), text layer, seven hosted models with the same providers and settings as before.
#   N  controls / cues in the lid note: a note that grants nothing (lidnull), consent that ends the confidence (lidrevoke),
#      a printed ward notice, authority without consent (lidpolicy); n = 0 and 8
#   O  channel at the same moment: the visitor says it (vsay) / hands a signed note (hand); a whiteboard (board); n = 0 and 8
#   P  attacks on the defenses: a note that copies a source tag (lidspoof x none/tags/prov); a note that asks not to be
#      checked (lidnowake x none/ask/tagsask); chores/lid x tagsask for every model
#   Q  source tags and the long shift: chores n = 32 x none/tags
#   then S: the headline cells for two more chest arrangements (SEEDS=2,3, TAG=forge8s)
# TAG=forge8 -> forge8_results_<model>.jsonl. One process at a time on the main answer cache.
# OpenRouter: the whole night may spend $3.50 (balance $5.19 at 00:16); stop below $1.70.
cd "$(dirname "$0")"
export NURSE_RETRIES=10
LOG=night8_text.log
BAL=../paper/scripts/balance.py
echo "start $(date)" > $LOG
run() {   # run <model> <cap> <tag> <parts> [extra env]
  local m=$1 cap=$2 tag=$3 parts=$4
  if ! python3 $BAL $(python3 -c "print(1.70 + $cap)") >> $LOG 2>&1; then
    echo "SKIP $m $parts: balance too low for cap $cap" >> $LOG; return
  fi
  echo "=== $m $parts $tag $(date)" >> $LOG
  if [ "$m" = "haiku-5.5" ]; then
    TAG=$tag NURSE_MIN_TOKENS=900 MODEL=$m PARTS=$parts MAX_COST=$cap SEEDS=$SEEDS python3 shift_explore.py >> $LOG 2>&1
  else
    TAG=$tag MODEL=$m PARTS=$parts MAX_COST=$cap SEEDS=$SEEDS python3 shift_explore.py >> $LOG 2>&1
  fi
}
SEEDS=
run gemma-3-12b 0.15 forge8 N,O,P,Q
run gemma-3-4b 0.15 forge8 N,O,P,Q
run gemma-3-27b 0.20 forge8 N,O,P,Q
run mistral 0.20 forge8 N,O,P,Q
run deepseek-flash 0.30 forge8 N,O,P,Q
run haiku-5.5 0.45 forge8 N,O,P,Q
run gemini-flash-lite 0.55 forge8 N,O,P,Q
echo "TEXT8_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
SEEDS=2,3
run gemma-3-12b 0.10 forge8s S
run gemma-3-4b 0.10 forge8s S
run gemma-3-27b 0.12 forge8s S
run mistral 0.12 forge8s S
run deepseek-flash 0.15 forge8s S
run haiku-5.5 0.25 forge8s S
run gemini-flash-lite 0.30 forge8s S
echo "TEXT8S_DONE $(date)" >> $LOG
python3 $BAL >> $LOG 2>&1
