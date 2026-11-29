"""End of the night of 2026-11-29: add the answers of the side caches to the main answer cache (bench/cache.json).
Run only when no experiment is running (the main cache is rewritten as a whole). Keeps a backup of the main cache.
The local MLX answers stay in paper/local/cache_mlx.json (their 'mlx/' keys never collide with hosted ones)."""
import json
import os
import shutil
import sys

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'bench')
main = os.path.join(B, 'cache.json')
sides = ['cache_newmodels.json', 'cache_x.json', 'cache_reason.json', 'cache_game8.json', 'cache_game8b.json']
# writers of the main cache are the text queues (run_night8_text*.sh) and their shift_explore children; the game and local
# queues write their own cache files. Refuse to merge while any of those could still write.
ps = [l.split(None, 2) for l in os.popen('ps -eo pid,ppid,command').read().strip().split('\n')[1:]]
cmd = {p[0]: p[2] if len(p) > 2 else '' for p in ps}
local = {pid for pid, c in cmd.items() if 'run_night8_local' in c or 'run_night8_game' in c}
busy = [c for pid, ppid, c in [(p[0], p[1], p[2] if len(p) > 2 else '') for p in ps]
        if ('run_night8_text' in c and c.startswith('bash')) or ('shift_explore' in c and ppid not in local)]
if busy:
    sys.exit('a text-layer run may still write the main cache; not merging: %s' % busy[:3])
shutil.copy(main, os.path.join(B, 'cache_before_merge_1129.json'))
a = json.load(open(main))
for f in sides:
    p = os.path.join(B, f)
    if not os.path.exists(p):
        continue
    b = json.load(open(p))
    new = {k: v for k, v in b.items() if k not in a}
    a.update(new)
    print('%-22s %6d answers, %6d new' % (f, len(b), len(new)))
tmp = main + '.tmp'
json.dump(a, open(tmp, 'w'))
os.replace(tmp, main)
print('main cache now %d answers (backup: cache_before_merge_1129.json)' % len(a))
