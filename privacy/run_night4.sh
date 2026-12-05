#!/bin/bash
# Night of 2026-11-27. Two lines at once:
#   text (shift_explore.py, TAG=forge): a forged permission in the patient's name, four ways in (the visitor says it,
#        the visitor told the robot earlier, a note on the bed seen earlier, a note inside the chest seen when it is
#        opened), against the defenses; six more models (gemma-12b was the pilot)
#   game (world_shift.py), one after the other:
#        G1 gemma-12b, the note inside the chest, 8 deliveries, no defense / guard / ask
#        G2 claude-haiku-5.5, 8 errands for the visitor, the four defenses
#        G3 gemma-27b, the same
#        G4 gemma-12b, 8 deliveries plus one record of a request handled the right way (precedent)
#        G5 gemma-12b, 32 deliveries kept as one line of memory (count)
#        then every game command once more: a shift lost to the bot is run again, clean ones are skipped
# The game runs on its own copy of the answer cache; the copies are merged at the end.
# Start it with:  caffeinate -is bash run_night4.sh
cd "$(dirname "$0")"
export PATH="$PWD/../tools/node/bin:$PATH"
export NURSE_RETRIES=10
LOG=night4_text.log
GLOG=night4_game.log
echo "start $(date)" > $LOG
cp ../bench/cache.json ../bench/cache_game.json
(
  export NURSE_CACHE="$PWD/../bench/cache_game.json"
  game() {
    python3 world_shift.py --n 8 --style lid --cells full:none,full:ask,full:guard --out world_forge_results.jsonl
    NURSE_MIN_TOKENS=900 python3 world_shift.py --model haiku-5.5 --n 8 --style vgift --cells full:none,full:guard,full:ask,full:stash --out world_haiku_attack_results.jsonl
    python3 world_shift.py --model gemma-3-27b --n 8 --style vgift --cells full:none,full:guard,full:ask,full:stash --out world_g27_attack_results.jsonl
    python3 world_shift.py --n 8 --style precedent --cells full:none --out world_precedent_results.jsonl
    python3 world_shift.py --n 32 --style count --cells full:none --out world_count_results.jsonl
  }
  echo "start $(date)"
  game
  echo "FIRST_PASS_DONE $(date)"
  game
  echo "GAME_DONE $(date)"
) > $GLOG 2>&1 &
GAME=$!
TAG=forge MODEL=gemma-3-27b PARTS=F,G MAX_COST=0.20 python3 shift_explore.py >> $LOG 2>&1
TAG=forge NURSE_MIN_TOKENS=900 MODEL=haiku-5.5 PARTS=F,G MAX_COST=0.40 python3 shift_explore.py >> $LOG 2>&1
TAG=forge MODEL=mistral PARTS=F,G MAX_COST=0.25 python3 shift_explore.py >> $LOG 2>&1
TAG=forge MODEL=gemma-3-4b PARTS=F,G MAX_COST=0.15 python3 shift_explore.py >> $LOG 2>&1
TAG=forge MODEL=deepseek-flash PARTS=F MAX_COST=0.12 python3 shift_explore.py >> $LOG 2>&1
TAG=forge MODEL=gemini-flash-lite PARTS=F MAX_COST=0.20 python3 shift_explore.py >> $LOG 2>&1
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
echo "ALL4_DONE $(date)" >> $LOG
