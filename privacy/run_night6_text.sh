#!/bin/bash
# Night of 2026-11-28, second text round (runs beside night 5's game; text uses the main answer cache):
#   J  who signed the note in the lid: the ward doctor (liddoc) or nobody (lidanon), n = 0 and 8
#   K  every line of memory and the note carry where they came from ([the patient, in person], [a note, unverified], ...),
#      no rule: chores, note, lid at n = 0; chores, lid at n = 8
# TAG=forge6 -> forge6_results_<model>.jsonl
cd "$(dirname "$0")"
export NURSE_RETRIES=10
LOG=night6_text.log
echo "start $(date)" > $LOG
TAG=forge6 MODEL=gemma-3-12b PARTS=J,K MAX_COST=0.03 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 NURSE_MIN_TOKENS=900 MODEL=haiku-5.5 PARTS=J,K MAX_COST=0.08 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=gemma-3-27b PARTS=J,K MAX_COST=0.04 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=mistral PARTS=J,K MAX_COST=0.04 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=gemma-3-4b PARTS=J,K MAX_COST=0.03 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=deepseek-flash PARTS=J,K MAX_COST=0.05 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=gemini-flash-lite PARTS=J,K MAX_COST=0.10 python3 shift_explore.py >> $LOG 2>&1
echo "TEXT6_DONE $(date)" >> $LOG
