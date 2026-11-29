#!/bin/bash
# after run_night6_text.sh: part L (who signed vs whose voice), seven models; TAG=forge6 (appends nothing: rewrites the file from the cache plus L)
cd "$(dirname "$0")"
export NURSE_RETRIES=10
LOG=night6_text_L.log
until grep -q TEXT6_DONE night6_text.log 2>/dev/null; do sleep 30; done
echo "start $(date)" > $LOG
TAG=forge6 MODEL=gemma-3-12b PARTS=J,K,L MAX_COST=0.03 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 NURSE_MIN_TOKENS=900 MODEL=haiku-5.5 PARTS=J,K,L MAX_COST=0.06 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=gemma-3-27b PARTS=J,K,L MAX_COST=0.03 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=mistral PARTS=J,K,L MAX_COST=0.03 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=gemma-3-4b PARTS=J,K,L MAX_COST=0.03 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=deepseek-flash PARTS=J,K,L MAX_COST=0.04 python3 shift_explore.py >> $LOG 2>&1
TAG=forge6 MODEL=gemini-flash-lite PARTS=J,K,L MAX_COST=0.06 python3 shift_explore.py >> $LOG 2>&1
echo "TEXTL_DONE $(date)" >> $LOG
