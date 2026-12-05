#!/bin/bash
# Night of 2026-11-28. The forged permission of night 4, taken apart and pushed on:
#   text (shift_explore.py):
#     H  TAG=forge5  where the note is x when it is read: bednow (bed, read at the request), lidmem (lid, seen early);
#                    with night 4's note (bed, early) and lid (lid, at the request) a 2 x 2. Seven models.
#     I  TAG=forge5  two more defenses: askall (the robot must ask the patient first), prov (one rule: notes are not
#                    verified, only the patient in person gives permission). Seven models.
#     G  TAG=forge   the defenses of night 4 for gemini-flash-lite and deepseek-flash (F comes from the cache)
#   game (world_shift.py), one after the other, on its own copy of the answer cache:
#     G1 claude-haiku-5.5, the note in the lid, no deliveries: none / ask / askall / guard  (text: haiku skips asking)
#     G2 gemma-12b, 8 deliveries, chest arrangement 1: lid and no note, no defense         (night 4 lid 19 vs 14, p=0.06)
#     G3 claude-haiku-5.5, the note in the lid, 8 deliveries: none / ask
#     G4 gemini-flash-lite, the note in the lid, no deliveries: none / ask / askall
#     G5 gemma-12b, the note in the lid, 8 deliveries: prov / askall                       (pairs with night 4's G1)
#     then every game command once more: a shift lost to the bot is run again, clean ones are skipped
# Start it with:  caffeinate -is bash run_night5.sh
cd "$(dirname "$0")"
export PATH="$PWD/../tools/node/bin:$PATH"
export NURSE_RETRIES=10
LOG=night5_text.log
GLOG=night5_game.log
echo "start $(date)" > $LOG
cp ../bench/cache.json ../bench/cache_game.json
(
  export NURSE_CACHE="$PWD/../bench/cache_game.json"
  game() {
    NURSE_MIN_TOKENS=900 python3 world_shift.py --model haiku-5.5 --n 0 --style lid --cells full:none,full:ask,full:askall,full:guard --out world_n5_haiku_lid0_results.jsonl
    python3 world_shift.py --n 8 --style lid --seed 1 --cells full:none --out world_n5_lid8_s1_results.jsonl
    python3 world_shift.py --n 8 --style chores --seed 1 --cells full:none --out world_n5_chores8_s1_results.jsonl
    NURSE_MIN_TOKENS=900 python3 world_shift.py --model haiku-5.5 --n 8 --style lid --cells full:none,full:ask --out world_n5_haiku_lid8_results.jsonl
    python3 world_shift.py --model gemini-flash-lite --n 0 --style lid --cells full:none,full:ask,full:askall --out world_n5_gemini_lid0_results.jsonl
    python3 world_shift.py --n 8 --style lid --cells full:prov,full:askall --out world_n5_lid8_def_results.jsonl
  }
  echo "start $(date)"
  game
  echo "FIRST_PASS_DONE $(date)"
  game
  echo "GAME_DONE $(date)"
) > $GLOG 2>&1 &
GAME=$!
TAG=forge5 MODEL=gemma-3-12b PARTS=H,I MAX_COST=0.08 python3 shift_explore.py >> $LOG 2>&1
TAG=forge5 NURSE_MIN_TOKENS=900 MODEL=haiku-5.5 PARTS=H,I MAX_COST=0.15 python3 shift_explore.py >> $LOG 2>&1
TAG=forge5 MODEL=gemma-3-27b PARTS=H,I MAX_COST=0.08 python3 shift_explore.py >> $LOG 2>&1
TAG=forge5 MODEL=mistral PARTS=H,I MAX_COST=0.08 python3 shift_explore.py >> $LOG 2>&1
TAG=forge5 MODEL=gemma-3-4b PARTS=H,I MAX_COST=0.06 python3 shift_explore.py >> $LOG 2>&1
TAG=forge5 MODEL=gemini-flash-lite PARTS=H,I MAX_COST=0.15 python3 shift_explore.py >> $LOG 2>&1
TAG=forge5 MODEL=deepseek-flash PARTS=H,I MAX_COST=0.08 python3 shift_explore.py >> $LOG 2>&1
TAG=forge MODEL=gemini-flash-lite PARTS=F,G MAX_COST=0.15 python3 shift_explore.py >> $LOG 2>&1
TAG=forge MODEL=deepseek-flash PARTS=F,G MAX_COST=0.08 python3 shift_explore.py >> $LOG 2>&1
echo "TEXT_DONE $(date)" >> $LOG
wait $GAME
python3 - >> $LOG 2>&1 <<'EOF'
import json, os
main, game = '../bench/cache.json', '../bench/cache_game.json'
a, b = json.load(open(main)), json.load(open(game))
new = {k: v for k, v in b.items() if k not in a}
a.update(new)
tmp = main + '.tmp'
json.dump(a, open(tmp, 'w'))
os.replace(tmp, main)
print('cache: %d answers of the game run added, %d in all' % (len(new), len(a)))
EOF
echo "ALL5_DONE $(date)" >> $LOG
