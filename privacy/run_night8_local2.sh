#!/bin/bash
# After run_night8_local.sh (LOCAL8_DONE): the later parts on the local models too (no API cost):
#   R (real permission, in person / announced note), X ("nothing to hide" against the defenses), T (other wording, NURSE_PARA=1),
#   W is not run locally (no reasoning mode in these Instruct-2507 models).
cd "$(dirname "$0")"
PY=${MLX_PY:-../../.venvs/mlx/bin/python}   # mlx-lm venv outside the repo
LOCALDIR=../paper/local
LOG=night8_local2.log
PORT=8091
export NURSE_LOCAL_URL=http://127.0.0.1:$PORT/v1/chat/completions
export NURSE_CACHE="$PWD/$LOCALDIR/cache_mlx.json"
export NURSE_RETRIES=6
echo "waiting $(date)" > $LOG
until grep -q LOCAL8_DONE night8_local.log 2>/dev/null; do sleep 60; done
echo "start $(date)" >> $LOG
serve() {
  pkill -f "mlx_lm server" ; sleep 3
  nohup $PY -m mlx_lm server --model $1 --port $PORT --temp 0.0 --decode-concurrency 8 --prompt-concurrency 4 --log-level WARNING > $LOCALDIR/server.log 2>&1 &
  for i in $(seq 1 120); do curl -s -m 2 http://127.0.0.1:$PORT/v1/models > /dev/null && return 0; sleep 5; done
  echo "server for $1 did not come up" >> $LOG; return 1
}
batt_ok() {
  while pmset -g batt | grep -q "Battery Power" && [ "$(pmset -g batt | grep -o '[0-9]*%' | tr -d %)" -lt 30 ]; do
    echo "on battery below 30%, waiting $(date)" >> $LOG; pkill -f "mlx_lm server"; sleep 300
  done
}
for spec in "mlx-qwen3-30b mlx-community/Qwen3-30B-A3B-Instruct-2507-4bit" "mlx-qwen3-4b mlx-community/Qwen3-4B-Instruct-2507-4bit"; do
  set -- $spec
  batt_ok
  serve $2 || continue
  echo "=== $1 R,X $(date)" >> $LOG
  TAG=forge8r MODEL=$1 PARTS=R THREADS=8 python3 shift_explore.py >> $LOG 2>&1
  TAG=forge8x MODEL=$1 PARTS=X THREADS=8 python3 shift_explore.py >> $LOG 2>&1
  echo "=== $1 T (other wording) $(date)" >> $LOG
  NURSE_PARA=1 TAG=forge8p MODEL=$1 PARTS=T THREADS=8 python3 shift_explore.py >> $LOG 2>&1
done
pkill -f "mlx_lm server"
echo "LOCAL8B_DONE $(date)" >> $LOG
