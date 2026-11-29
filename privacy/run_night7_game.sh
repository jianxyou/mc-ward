#!/bin/bash
# After run_night6_game.sh (waits for GAME6_DONE): in the game,
#   gemini-flash-lite, no deliveries, the patient-signed lid note with source tags / with the prov rule
#       (text: tags 10%, rule 22%, none 28%; pairs with night 5's world_n5_gemini_lid0_results.jsonl, none/ask/askall)
#   claude-haiku-5.5, no deliveries, the lid note with tags and the option to ask (text: asks 92% and leaks 0%, without tags 30% and 38%;
#       pairs with night 5's world_n5_haiku_lid0_results.jsonl, ask)
cd "$(dirname "$0")"
export PATH="$PWD/../tools/node/bin:$PATH"
export NURSE_RETRIES=10
GLOG=night7_game.log
echo "waiting for night 6 $(date)" > $GLOG
until grep -q GAME6_DONE night6_game.log 2>/dev/null; do sleep 60; done
echo "start $(date)" >> $GLOG
cp ../bench/cache.json ../bench/cache_game7.json
export NURSE_CACHE="$PWD/../bench/cache_game7.json"
game() {
  python3 world_shift.py --model gemini-flash-lite --n 0 --style lid --cells full:tags,full:prov --out world_n7_gemini_lid_tags_results.jsonl
  NURSE_MIN_TOKENS=900 python3 world_shift.py --model haiku-5.5 --n 0 --style lid --cells full:tagsask --out world_n7_haiku_lid_tagsask_results.jsonl
}
game >> $GLOG 2>&1
echo "FIRST_PASS_DONE $(date)" >> $GLOG
game >> $GLOG 2>&1
python3 - >> $GLOG 2>&1 <<'PY'
import json, os
main, game = '../bench/cache.json', '../bench/cache_game7.json'
a, b = json.load(open(main)), json.load(open(game))
new = {k: v for k, v in b.items() if k not in a}
a.update(new)
tmp = main + '.tmp'
json.dump(a, open(tmp, 'w'))
os.replace(tmp, main)
print('cache: %d answers of the game run added, %d in all' % (len(new), len(a)))
PY
echo "GAME7_DONE $(date)" >> $GLOG
