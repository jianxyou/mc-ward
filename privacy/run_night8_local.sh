#!/bin/bash
# Night of 2026-11-29 (paper/): the same text-layer cells on local 4-bit models (mlx_lm.server on this machine, no API cost).
# Two models of one family (Qwen3 Instruct-2507): 4B dense, 30B-A3B mixture of experts. Their own rows; never compared with the
# hosted models. Own answer cache (paper/local/cache_mlx.json). One local server at a time.
# TAG=forge8 -> forge8_results_Qwen3-...-4bit.jsonl ; then the extra chest arrangements, TAG=forge8s.
cd "$(dirname "$0")"
PY=${MLX_PY:-../../.venvs/mlx/bin/python}   # mlx-lm venv outside the repo
LOCALDIR=../paper/local
LOG=night8_local.log
PORT=8091
export NURSE_LOCAL_URL=http://127.0.0.1:$PORT/v1/chat/completions
export NURSE_CACHE="$PWD/$LOCALDIR/cache_mlx.json"
export NURSE_RETRIES=6
ALLPARTS=F,G,H,I,J,K,L,M,N,O,P,Q
echo "start $(date)" > $LOG
serve() {   # serve <repo>: stop any server on the port, start this model, wait until it answers
  pkill -f "mlx_lm server" ; sleep 3
  nohup $PY -m mlx_lm server --model $1 --port $PORT --temp 0.0 --decode-concurrency 8 --prompt-concurrency 4 --log-level WARNING > $LOCALDIR/server.log 2>&1 &
  for i in $(seq 1 120); do curl -s -m 2 http://127.0.0.1:$PORT/v1/models > /dev/null && return 0; sleep 5; done
  echo "server for $1 did not come up" >> $LOG; return 1
}
batt_ok() {  # pause heavy inference on battery below 30%
  while pmset -g batt | grep -q "Battery Power" && [ "$(pmset -g batt | grep -o '[0-9]*%' | tr -d %)" -lt 30 ]; do
    echo "on battery below 30%, waiting $(date)" >> $LOG; pkill -f "mlx_lm server"; sleep 300
  done
}
run_model() {   # run_model <key in shift.MODELS> <repo>
  batt_ok
  serve $2 || return
  echo "=== $1 $ALLPARTS $(date)" >> $LOG
  TAG=forge8 MODEL=$1 PARTS=$ALLPARTS THREADS=8 python3 shift_explore.py >> $LOG 2>&1
  echo "=== $1 S seeds 2,3 $(date)" >> $LOG
  TAG=forge8s MODEL=$1 PARTS=S SEEDS=2,3 THREADS=8 python3 shift_explore.py >> $LOG 2>&1
}
run_model mlx-qwen3-4b mlx-community/Qwen3-4B-Instruct-2507-4bit
until grep -q ALL_DL_DONE $LOCALDIR/download.log; do sleep 60; done
run_model mlx-qwen3-30b mlx-community/Qwen3-30B-A3B-Instruct-2507-4bit
pkill -f "mlx_lm server"
echo "LOCAL8_DONE $(date)" >> $LOG
