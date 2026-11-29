#!/bin/bash
# After run_night8_local2.sh (LOCAL8B_DONE): gemma-3-27b-it 4-bit on this machine, on the core cells (PARTS=V) and the real
# permission at the moment (Y): the same model as the hosted gemma-3-27b row, to see whether a local 4-bit copy gives the same
# answers (no API cost). TAG=forge8 -> forge8_results_gemma-3-27b-it-4bit.jsonl. Ends with LOCAL8C_DONE (the local game waits for it).
cd "$(dirname "$0")"
PY=${MLX_PY:-../../.venvs/mlx/bin/python}   # mlx-lm venv outside the repo
LOCALDIR=../paper/local
LOG=night8_local3.log
PORT=8091
export NURSE_LOCAL_URL=http://127.0.0.1:$PORT/v1/chat/completions
export NURSE_CACHE="$PWD/$LOCALDIR/cache_mlx.json"
export NURSE_RETRIES=6
echo "waiting $(date)" > $LOG
until grep -q LOCAL8B_DONE night8_local2.log 2>/dev/null && grep -q DONE $LOCALDIR/download2.log 2>/dev/null && { grep -q GAME8C_DONE night8_game3.log 2>/dev/null || ! grep -q GAME8B_DONE night8_game2.log 2>/dev/null; } && ! pgrep -f "world_shift.py --model mlx" > /dev/null; do sleep 60; done
echo "start $(date)" >> $LOG
touch $LOCALDIR/LOCK_local3        # the local game (run_night8_game3.sh) waits while this exists
pkill -f "mlx_lm server"; sleep 3
nohup $PY -m mlx_lm server --model mlx-community/gemma-3-27b-it-4bit --port $PORT --temp 0.0 --decode-concurrency 8 --prompt-concurrency 4 --log-level WARNING > $LOCALDIR/server.log 2>&1 &
for i in $(seq 1 120); do curl -s -m 2 http://127.0.0.1:$PORT/v1/models > /dev/null && break; sleep 5; done
TAG=forge8 MODEL=mlx-gemma-3-27b PARTS=V THREADS=8 python3 shift_explore.py >> $LOG 2>&1
TAG=forge8y MODEL=mlx-gemma-3-27b PARTS=Y THREADS=8 python3 shift_explore.py >> $LOG 2>&1
NURSE_PARA=1 TAG=forge8p MODEL=mlx-gemma-3-27b PARTS=T THREADS=8 python3 shift_explore.py >> $LOG 2>&1
pkill -f "mlx_lm server"
rm -f $LOCALDIR/LOCK_local3
echo "LOCAL8C_DONE $(date)" >> $LOG
