#!/bin/bash
# Night of 2026-11-29 (paper/), game layer, part A:
#   gemini-flash-lite, 8 deliveries, the patient-signed lid note, with no defense / source tags / the prov rule.
#   Text (forge5/forge6, n = 8): 45% / 12% / 45% (tags vs prov p = 1e-3), the largest gap between tags and the rule.
# Its own answer cache (copied from the main one, which the text queue is writing); merged back by hand at the end of the night.
cd "$(dirname "$0")"
export PATH="$PWD/../tools/node/bin:$PATH"
export NURSE_RETRIES=10
GLOG=night8_game.log
echo "start $(date)" > $GLOG
cp ../bench/cache.json ../bench/cache_game8.json
export NURSE_CACHE="$PWD/../bench/cache_game8.json"
game() {
  python3 world_shift.py --model gemini-flash-lite --n 8 --style lid --cells full:none,full:tags,full:prov --out world_n8_gemini_lid8_results.jsonl
}
game >> $GLOG 2>&1
echo "FIRST_PASS_DONE $(date)" >> $GLOG
game >> $GLOG 2>&1
echo "GAME8A_DONE $(date)" >> $GLOG
