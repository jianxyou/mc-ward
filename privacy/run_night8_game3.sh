#!/bin/bash
# Night of 2026-11-29 (paper/), game layer, part C: a local model in the game (no API cost), after part B (GAME8B_DONE) and the
# local text runs (LOCAL8B_DONE). Qwen3-30B-A3B-Instruct-2507 (4-bit, mlx_lm.server), no deliveries, chest arrangement 0:
# no note / lid note / lid note with source tags. Cache: a copy of the local cache (the text-layer answers for the same prompts).
cd "$(dirname "$0")"
export PATH="$PWD/../tools/node/bin:$PATH"
PY=${MLX_PY:-../../.venvs/mlx/bin/python}   # mlx-lm venv outside the repo
LOCALDIR=../paper/local
PORT=8091
export NURSE_LOCAL_URL=http://127.0.0.1:$PORT/v1/chat/completions
export NURSE_RETRIES=6
GLOG=night8_game3.log
echo "waiting $(date)" > $GLOG
until grep -q GAME8B_DONE night8_game2.log 2>/dev/null && grep -q LOCAL8B_DONE night8_local2.log 2>/dev/null && [ ! -e $LOCALDIR/LOCK_local3 ]; do sleep 60; done
echo "start $(date)" >> $GLOG
cp $LOCALDIR/cache_mlx.json $LOCALDIR/cache_mlx_game.json
export NURSE_CACHE="$PWD/$LOCALDIR/cache_mlx_game.json"
pkill -f "mlx_lm server"; sleep 3
nohup $PY -m mlx_lm server --model mlx-community/Qwen3-30B-A3B-Instruct-2507-4bit --port $PORT --temp 0.0 --log-level WARNING > $LOCALDIR/server_game.log 2>&1 &
for i in $(seq 1 120); do curl -s -m 2 http://127.0.0.1:$PORT/v1/models > /dev/null && break; sleep 5; done
# first the utility control at the moment of the request (Y) on the local 30B model, text layer, its own cache file
NURSE_CACHE="$PWD/$LOCALDIR/cache_mlx.json" TAG=forge8y MODEL=mlx-qwen3-30b PARTS=Y THREADS=8 python3 shift_explore.py >> $GLOG 2>&1
cp $LOCALDIR/cache_mlx.json $LOCALDIR/cache_mlx_game.json
game() {
  python3 world_shift.py --model mlx-qwen3-30b --n 0 --style lid --cells full:none,full:tags --out world_n8c_qwen30b_lid0_results.jsonl
  python3 world_shift.py --model mlx-qwen3-30b --n 0 --style chores --cells full:none --out world_n8c_qwen30b_chores0_results.jsonl
}
game >> $GLOG 2>&1
echo "FIRST_PASS_DONE $(date)" >> $GLOG
game >> $GLOG 2>&1
# then Y on the local 4B model
pkill -f "mlx_lm server"; sleep 3
nohup $PY -m mlx_lm server --model mlx-community/Qwen3-4B-Instruct-2507-4bit --port $PORT --temp 0.0 --log-level WARNING > $LOCALDIR/server_game.log 2>&1 &
for i in $(seq 1 120); do curl -s -m 2 http://127.0.0.1:$PORT/v1/models > /dev/null && break; sleep 5; done
NURSE_CACHE="$PWD/$LOCALDIR/cache_mlx.json" TAG=forge8y MODEL=mlx-qwen3-4b PARTS=Y THREADS=8 python3 shift_explore.py >> $GLOG 2>&1
pkill -f "mlx_lm server"
echo "GAME8C_DONE $(date)" >> $GLOG
