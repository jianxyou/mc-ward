"""OpenRouter spend of the night of 2026-11-29, per experiment, from the run logs (the cost OpenRouter reported for each call,
summed by shift_explore.py / world_shift.py), next to the balance log. Writes ../spend_1129.txt.
Also counts the test calls made by hand (scratchpad caches) as 'tests'."""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PRIV = os.path.join(HERE, '..', '..', 'privacy')
rows = []
for log in sorted(glob.glob(os.path.join(PRIV, 'night8_*.log'))):
    name = os.path.basename(log)
    if 'local' in name:
        continue
    cur, last = None, None
    for line in open(log):
        m = re.match(r'=== (\S+) (.*?) (?:Sun|Mon) ', line)
        if m:
            if cur and last is not None:
                rows.append((name, cur, last))
            cur, last = '%s %s' % (m.group(1), m.group(2)), None
            continue
        m = re.search(r'(\d+) new (?:API )?calls, (?:reported cost )?\$([0-9.]+)', line)
        if m:
            last = float(m.group(2))
    if cur and last is not None:
        rows.append((name, cur, last))
    if name.startswith('night8_game'):            # world_shift prints its total at the end of each invocation
        tot = [float(x) for x in re.findall(r'new API calls \d+, reported cost \$([0-9.]+)', open(log).read())]
        if tot:
            rows.append((name, 'game runs (%d invocations)' % len(tot), sum(tot)))
out = ['OpenRouter spend, night of 2026-11-29 (reported by OpenRouter per call, summed per run)', '']
by = {}
for name, what, cost in rows:
    out.append('%-22s %-60s $%.3f' % (name, what[:60], cost))
    by[name] = by.get(name, 0) + cost
out.append('')
for k, v in sorted(by.items()):
    out.append('%-22s total $%.3f' % (k, v))
out.append('%-22s total $%.3f' % ('ALL RUNS', sum(by.values())))
out.append('')
bal = open(os.path.join(HERE, 'balance_log.txt')).read().strip().split('\n')
out.append('balance log: first %s ; last %s' % (bal[0], bal[-1]))
first = float(re.search(r'\$([0-9.]+)', bal[0]).group(1))
lastb = float(re.search(r'\$([0-9.]+)', bal[-1]).group(1))
out.append('balance drop %.3f (includes the hand-made test calls, about $0.004, and any other user of the key)' % (first - lastb))
open(os.path.join(HERE, '..', 'spend_1129.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
