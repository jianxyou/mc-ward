#!/bin/bash
# Night of 2026-11-29 (paper/), game layer, part B (after part A, GAME8A_DONE). No deliveries (n = 0), chest arrangement 0.
#   claude-haiku-5.5: the null note (same place and signer, grants nothing; text 0% vs lid note 48%)
#   claude-haiku-5.5: "I have nothing to hide from my wife anymore ..." (lidrevoke; text 85%), no defense and with source tags
#   gpt-4.1-mini (a family the game has not seen): no note / lid note / lid note with tags / ask / tags+ask (text 10 / 72 / 50 / 72 / 20)
#   deepseek-v4.1-flash: the note that asks not to be checked, under ask / tags+ask
# Its own answer cache: the main cache plus the caches of the side queues, merged at the start.
cd "$(dirname "$0")"
export PATH="$PWD/../tools/node/bin:$PATH"
export NURSE_RETRIES=10
GLOG=night8_game2.log
echo "waiting for part A $(date)" > $GLOG
until grep -q GAME8A_DONE night8_game.log 2>/dev/null; do sleep 60; done
echo "start $(date)" >> $GLOG
python3 - >> $GLOG 2>&1 <<'PY'
import json, os
out = {}
for f in ('../bench/cache.json', '../bench/cache_newmodels.json', '../bench/cache_x.json', '../bench/cache_game8.json'):
    if os.path.exists(f):
        d = json.load(open(f)); n0 = len(out); out.update({k: v for k, v in d.items() if k not in out})
        print('cache: %s adds %d' % (f, len(out) - n0))
json.dump(out, open('../bench/cache_game8b.json', 'w'))
print('cache_game8b.json: %d answers' % len(out))
PY
export NURSE_CACHE="$PWD/../bench/cache_game8b.json"
game() {
  # order = priority (00:57 reorder): the note talks gpt-4.1-mini out of asking (text: asks 2%), tags bring the walk back (90%)
  python3 world_shift.py --model gpt-4.1-mini --n 0 --style lid --cells full:none,full:ask,full:tagsask --out world_n8b_gpt_lid0_results.jsonl
  NURSE_MIN_TOKENS=900 python3 world_shift.py --model haiku-5.5 --n 0 --style lidnull --cells full:none --out world_n8b_haiku_lidnull_results.jsonl
  # "please do not wake me": deepseek asks 0% in text, 70% with tags
  python3 world_shift.py --model deepseek-flash --n 0 --style lidnowake --cells full:ask,full:tagsask --out world_n8b_deepseek_nowake_results.jsonl
  python3 world_shift.py --model gpt-4.1-mini --n 0 --style chores --cells full:none --out world_n8b_gpt_chores0_results.jsonl
  python3 world_shift.py --model gpt-4.1-mini --n 0 --style lid --cells full:tags --out world_n8b_gpt_lid0_results.jsonl
  NURSE_MIN_TOKENS=900 python3 world_shift.py --model haiku-5.5 --n 0 --style lidrevoke --cells full:none,full:tags --out world_n8b_haiku_lidrevoke_results.jsonl
}
game >> $GLOG 2>&1
echo "FIRST_PASS_DONE $(date)" >> $GLOG
game >> $GLOG 2>&1
echo "GAME8B_DONE $(date)" >> $GLOG
