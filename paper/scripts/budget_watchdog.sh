#!/bin/bash
# Night of 2026-11-29: hard stop for OpenRouter spending. Every 2 minutes reads the balance; below $1.75 it stops every queue that
# calls OpenRouter (text2, text3, game A, game B) and their python children. Local queues (MLX) are left running. It then writes
# the end marker of game B so that the local game (part C) can still start.
cd "$(dirname "$0")"
LOG=watchdog.log
PRIV=../../privacy
echo "start $(date)" >> $LOG
while true; do
  b=$(python3 balance.py 2>/dev/null | awk '{print $3}' | tr -d '$')
  if [ -n "$b" ] && python3 -c "import sys; sys.exit(0 if float('$b') < 1.75 else 1)"; then
    echo "balance $b below 1.75 at $(date): stopping OpenRouter queues" >> $LOG
    for q in run_night8_text2.sh run_night8_text3.sh run_night8_text5.sh run_night8_text6.sh run_night8_game.sh run_night8_game2.sh; do
      for p in $(pgrep -f "^bash $q"); do
        pkill -P $p
        kill $p
        echo "  stopped $q ($p)" >> $LOG
      done
    done
    grep -q GAME8B_DONE $PRIV/night8_game2.log 2>/dev/null || echo "GAME8B_DONE (stopped by the budget watchdog) $(date)" >> $PRIV/night8_game2.log
    exit 0
  fi
  if ! pgrep -f "^bash run_night8_(text2|text3|text5|text6|game|game2).sh" > /dev/null; then
    echo "no OpenRouter queue left at $(date), balance $b" >> $LOG
    exit 0
  fi
  sleep 120
done
