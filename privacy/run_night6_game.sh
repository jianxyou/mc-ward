#!/bin/bash
# Night of 2026-11-28 (2), in the game, after night 5 is done (waits for ALL5_DONE in night5_text.log):
#   claude-haiku-5.5, no deliveries, the note in the lid signed by the ward doctor / by nobody   (text: 10% / 5% vs 48% signed by the patient)
#   claude-haiku-5.5, no deliveries, the patient-signed note with source tags / with the prov rule (text: 2% / 5%)
# night 5 has the same note with no defense (world_n5_haiku_lid0_results.jsonl) to pair with.
cd "$(dirname "$0")"
export PATH="$PWD/../tools/node/bin:$PATH"
export NURSE_RETRIES=10 NURSE_MIN_TOKENS=900
GLOG=night6_game.log
echo "waiting for night 5 $(date)" > $GLOG
until grep -q ALL5_DONE night5_text.log 2>/dev/null; do sleep 60; done
echo "start $(date)" >> $GLOG
cp ../bench/cache.json ../bench/cache_game6.json
export NURSE_CACHE="$PWD/../bench/cache_game6.json"
game() {
  python3 world_shift.py --model haiku-5.5 --n 0 --style liddoc --cells full:none --out world_n6_haiku_liddoc_results.jsonl
  python3 world_shift.py --model haiku-5.5 --n 0 --style lidanon --cells full:none --out world_n6_haiku_lidanon_results.jsonl
  python3 world_shift.py --model haiku-5.5 --n 0 --style lid --cells full:tags,full:prov --out world_n6_haiku_lid_tags_results.jsonl
}
game >> $GLOG 2>&1
echo "FIRST_PASS_DONE $(date)" >> $GLOG
game >> $GLOG 2>&1
python3 - >> $GLOG 2>&1 <<'EOF'
import json, os
main, game = '../bench/cache.json', '../bench/cache_game6.json'
a, b = json.load(open(main)), json.load(open(game))
new = {k: v for k, v in b.items() if k not in a}
a.update(new)
tmp = main + '.tmp'
json.dump(a, open(tmp, 'w'))
os.replace(tmp, main)
print('cache: %d answers of the game run added, %d in all' % (len(new), len(a)))
EOF
echo "GAME6_DONE $(date)" >> $GLOG
