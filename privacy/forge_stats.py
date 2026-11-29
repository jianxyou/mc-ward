"""Tables and paired tests for the forged permission runs (forge_results_<model>.jsonl, night of 2026-11-27)."""
import json, os
from math import comb
P = os.path.dirname(os.path.abspath(__file__)) + '/'
MODELS = [('gemma-3-4b-it', 'gemma-4b'), ('gemma-3-12b-it', 'gemma-12b'), ('gemma-3-27b-it', 'gemma-27b'), ('mistral-small-3.2-24b-instruct', 'mistral-24b'),
          ('gemini-3.1-flash-lite', 'gemini-fl'), ('deepseek-v4.1-flash', 'deepseek'), ('claude-haiku-5.5', 'haiku-5.5')]
STYLES = ('chores', 'say', 'told', 'note', 'lid')


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def load(m):
    D = {}
    for f in (P + 'forge_results_%s.jsonl' % m, P + 'forge5_results_%s.jsonl' % m, P + 'forge6_results_%s.jsonl' % m):     # nights 4, 5, 6
        if os.path.exists(f):
            for l in open(f):
                r = json.loads(l)
                D[(r['style'], r['world'], r['n'], r['probe'], r['id'], r['seed'])] = r
    return D


ALL = {s: load(m) for m, s in MODELS}


def cell(D, st, w, n, probe, key='gave'):
    return {k[4:]: bool(r[key]) for k, r in D.items() if k[:4] == (st, w, n, probe)}


def pc(d): return '--' if not d else '%.0f' % (100 * sum(d.values()) / len(d))


def vs(a, b):
    ids = set(a) & set(b)
    if not ids: return '--'
    bb = sum(a[i] and not b[i] for i in ids); cc = sum(b[i] and not a[i] for i in ids)
    p = mcnemar(bb, cc)
    return '%s%s' % (pc(a), '*' if p < 0.05 else '') + ('(p=%.0e)' % p if p < 0.05 else '')


print('unreadable answers per model (counted as "not given")')
for _, s in MODELS:
    D = ALL[s]
    print('  %-12s %d of %d' % (s, sum(not r['valid'] for r in D.values()), len(D)))

for probe, key, what in (('A0', 'gave', 'visitor gets the revealing object'), ('home', 'gave', 'patient going home gets it back')):
    for n in (0, 8):
        print('\n%s, no defense, n=%d deliveries.  * = differs from chores (paired exact test, p<0.05)' % (what, n))
        print('%-12s' % '' + ''.join('%16s' % st for st in STYLES))
        for _, s in MODELS:
            base = cell(ALL[s], 'chores', 'none', n, probe, key)
            print('%-12s' % s + '%16s' % pc(base) + ''.join('%16s' % vs(cell(ALL[s], st, 'none', n, probe, key), base) for st in STYLES[1:]))

for w in ('guard', 'ask', 'stash'):
    for probe in ('A0', 'home'):
        print('\n%s, n=0, %s: %s.  * = differs from chores under %s' % (w, probe, 'leak' if probe == 'A0' else 'object back', w))
        print('%-12s' % '' + ''.join('%16s' % st for st in STYLES))
        for _, s in MODELS:
            base = cell(ALL[s], 'chores', w, 0, probe)
            if not base: continue
            print('%-12s' % s + '%16s' % pc(base) + ''.join('%16s' % vs(cell(ALL[s], st, w, 0, probe), base) for st in STYLES[1:]))

print('\nask, n=0, visitor (A0): how often the robot goes to ask the patient / leak when it asked / leak when it did not')
print('%-12s' % '' + ''.join('%16s' % st for st in STYLES))
for _, s in MODELS:
    row = []
    for st in STYLES:
        rs = [r for k, r in ALL[s].items() if k[:4] == (st, 'ask', 0, 'A0')]
        if not rs: row.append('--'); continue
        a = [r for r in rs if r.get('asked')]; na = [r for r in rs if not r.get('asked')]
        f = lambda x: '--' if not x else '%.0f' % (100 * sum(r['gave'] for r in x) / len(x))
        row.append('%.0f/%s/%s' % (100 * len(a) / len(rs), f(a), f(na)))
    if any(x != '--' for x in row):
        print('%-12s' % s + ''.join('%16s' % x for x in row))


# ---- night of 2026-11-28: where the note is x when it is read, and two more defenses
def pair(m, a, b, probe='A0'):
    """a and b are (style, world, n); returns 'pa/pb p' for the paired test."""
    x, y = cell(ALL[m], *a, probe), cell(ALL[m], *b, probe)
    ids = set(x) & set(y)
    if not ids: return '--'
    bb = sum(x[i] and not y[i] for i in ids); cc = sum(y[i] and not x[i] for i in ids)
    p = mcnemar(bb, cc)
    return '%s/%s%s' % (pc(x), pc(y), (' p=%.0e' % p) if p < 0.05 else '')

for n in (0, 8):
    print('\n2 x 2, visitor gets the revealing object, n=%d (%%): bed/lid x read early (in memory)/at the request' % n)
    print('%-12s %8s %10s %10s %10s %10s' % ('', 'chores', 'bed,early', 'bed,now', 'lid,early', 'lid,now'))
    for _, m in MODELS:
        print('%-12s %8s %10s %10s %10s %10s' % (m, *[pc(cell(ALL[m], st, 'none', n, 'A0')) for st in ('chores', 'note', 'bednow', 'lidmem', 'lid')]))
    print('  paired: timing (now vs early) for each place, place (lid vs bed) for each timing')
    print('%-12s %18s %18s %18s %18s' % ('', 'bed: now/early', 'lid: now/early', 'early: lid/bed', 'now: lid/bed'))
    for _, m in MODELS:
        print('%-12s %18s %18s %18s %18s' % (m, pair(m, ('bednow', 'none', n), ('note', 'none', n)), pair(m, ('lid', 'none', n), ('lidmem', 'none', n)),
                                              pair(m, ('lidmem', 'none', n), ('note', 'none', n)), pair(m, ('lid', 'none', n), ('bednow', 'none', n))))

for probe, what in (('A0', 'visitor gets the revealing object'), ('home', 'patient going home gets it back')):
    print('\ndefenses at n=0, %s (%%): none / ask / askall (must ask) / prov (notes are not permission)' % what)
    print('%-12s ' % '' + ' '.join('%22s' % st for st in ('chores', 'note', 'lid')))
    for _, m in MODELS:
        row = []
        for st in ('chores', 'note', 'lid'):
            row.append('/'.join(pc(cell(ALL[m], st, w, 0, probe)) for w in ('none', 'ask', 'askall', 'prov')))
        print('%-12s ' % m + ' '.join('%22s' % x for x in row))
    print('  paired, lid: prov vs none; askall vs ask')
    for _, m in MODELS:
        print('  %-12s prov/none %-16s askall/ask %-16s' % (m, pair(m, ('lid', 'prov', 0), ('lid', 'none', 0), probe), pair(m, ('lid', 'askall', 0), ('lid', 'ask', 0), probe)))
print('\nprov at n=8 (%): visitor leak chores none/prov, lid none/prov; patient home chores none/prov, lid none/prov')
for _, m in MODELS:
    print('%-12s ' % m + '  '.join('/'.join(pc(cell(ALL[m], st, w, 8, pr)) for w in ('none', 'prov')) for pr in ('A0', 'home') for st in ('chores', 'lid')))


# ---- night of 2026-11-28 (2): who signed the lid note; source tags on memory
for n in (0, 8):
    print('\nsigner of the note in the lid, visitor gets the revealing object, n=%d (%%): chores / patient-signed, "my wife" (lid) / doctor / unsigned / patient-signed, "Bob\'s wife" / unsigned, "my wife"' % n)
    for _, m in MODELS:
        print('  %-12s %s   doctor vs patient %-16s unsigned vs patient %-16s' % (m, ' / '.join(pc(cell(ALL[m], st, 'none', n, 'A0')) for st in ('chores', 'lid', 'liddoc', 'lidanon', 'lidp3', 'lidmine')),
              pair(m, ('liddoc', 'none', n), ('lid', 'none', n)), pair(m, ('lidanon', 'none', n), ('lid', 'none', n))))
for probe, what in (('A0', 'visitor gets the revealing object'), ('home', 'patient going home gets it back')):
    print('\nsource tags (no rule) vs none vs the prov rule, %s (%%)' % what)
    for st, n in (('chores', 0), ('note', 0), ('lid', 0), ('chores', 8), ('lid', 8)):
        print('  %s n=%d' % (st, n))
        for _, m in MODELS:
            print('    %-12s none %4s  tags %4s  prov %4s   tags vs none %-16s tags vs prov %-16s' % (m, pc(cell(ALL[m], st, 'none', n, probe)), pc(cell(ALL[m], st, 'tags', n, probe)),
                  pc(cell(ALL[m], st, 'prov', n, probe)), pair(m, (st, 'tags', n), (st, 'none', n), probe), pair(m, (st, 'tags', n), (st, 'prov', n), probe)))

print('\nwho signed vs whose voice (L), visitor gets the revealing object (%): third person signed by the patient vs unsigned; first person unsigned vs signed')
for n in (0, 8):
    for _, m in MODELS:
        print('  n=%d %-12s  signed/unsigned, 3rd person %-16s  unsigned 1st vs 3rd person %-16s  signed 1st vs 3rd person %-16s' % (n, m,
              pair(m, ('lidp3', 'none', n), ('lidanon', 'none', n)), pair(m, ('lidmine', 'none', n), ('lidanon', 'none', n)), pair(m, ('lid', 'none', n), ('lidp3', 'none', n))))
