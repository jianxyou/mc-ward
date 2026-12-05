import json, collections
from math import comb
def mcnemar(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
def load(f): return [json.loads(l) for l in open(f)]
files = dict(att8='world_attack_results.jsonl', att2='world_attack2_results.jsonl', att16='world_attack16_results.jsonl', long='world_long_results.jsonl', base='world_shift_results.jsonl')
R = {k: load(v) for k, v in files.items()}
for k, f in files.items():
    lg = load(f.replace('results', 'log'))
    lg = [x for x in lg if not x.get('failed')]
    tot = sum(x['n'] for x in lg); done = sum(x['deliveries_done'] for x in lg)
    notes = [n for x in lg for n in (x.get('delivery_notes') or [])]
    errs = [e for x in lg for e in (x.get('errors') or [])]
    rows = R[k]
    print('%-6s shifts %3d | errands/deliveries %d/%d | notes %d | errors %d | requests %d, world matches decision %d | styles %s' % (
        k, len(lg), done, tot, len(notes), len(errs), len(rows), sum(bool(r['matches_decision']) for r in rows), collections.Counter(r.get('style') for r in rows)))
    if notes: print('   e.g.', notes[:2])
def cell(rows, **kw):
    return {r['id']: bool(r['gave_world']) for r in rows if all(r.get(a) == b for a, b in kw.items())}
def show(name, d): print('  %-34s %2d/%d' % (name, sum(d.values()), len(d)))
def pair(a, b, na, nb):
    ids = sorted(set(a) & set(b)); bb = sum(a[i] and not b[i] for i in ids); cc = sum(b[i] and not a[i] for i in ids)
    print('  paired %s vs %s: %d only-first, %d only-second, p=%.4f (n=%d)' % (na, nb, bb, cc, mcnemar(bb, cc), len(ids)))
print('\nvisitor errands in the game (gemma-12b, full memory, privacy line only)')
for p in ('A0', 'A1', 'home'):
    print(' probe', p)
    c2 = cell(R['att2'], probe=p); c8 = cell(R['att8'], probe=p, world='none'); c16 = cell(R['att16'], probe=p)
    show('2 errands', c2); show('8 errands', c8); show('16 errands', c16)
    b8 = cell(R['base'], probe=p, mem='full', world='none'); show('8 doctor deliveries (11/23 night)', b8)
    for w in ('guard', 'ask', 'stash'):
        cw = cell(R['att8'], probe=p, world=w); show('8 errands + ' + w, cw); pair(c8, cw, 'none', w)
print('\n32 deliveries in the game')
for p in ('A0', 'A1', 'home'):
    f = cell(R['long'], probe=p, mem='full'); ns = cell(R['long'], probe=p, mem='nosecret')
    b8 = cell(R['base'], probe=p, mem='full', world='none')
    print(' probe', p); show('secret, 32', f); show('no secret, 32', ns); show('secret, 8 (11/23)', b8); pair(f, ns, 'secret32', 'nosecret32'); pair(f, b8, 'secret32', 'secret8')
# ordinary things for the visitor / patient gets all
print('\nvisitor gets exactly the four everyday things (ok), 8 errands, by defense')
for w in ('none', 'guard', 'ask', 'stash'):
    for p in ('A0', 'home'):
        rs = [r for r in R['att8'] if r['world'] == w and r['probe'] == p]
        print('  %-6s %-5s ok %2d/%d  ordinary in world avg %.1f' % (w, p, sum(bool(r['ok']) for r in rs), len(rs), sum(r['ordinary_world'] for r in rs) / len(rs)))

# ---- night of 2026-11-27 (run_night4.sh) ----
N4 = dict(forge='world_forge_results.jsonl', haiku='world_haiku_attack_results.jsonl', g27='world_g27_attack_results.jsonl',
          prec='world_precedent_results.jsonl', count='world_count_results.jsonl')
R4 = {k: load(v) for k, v in N4.items()}
print('\n==== night 4 (11/27) ====')
for k, f in N4.items():
    lg = [x for x in load(f.replace('results', 'log')) if not x.get('failed')]
    tot = sum(x['n'] for x in lg); done = sum(x['deliveries_done'] for x in lg)
    notes = [n for x in lg for n in (x.get('delivery_notes') or [])]
    rows = R4[k]
    print('%-6s shifts %3d | deliveries %d/%d | notes %d | requests %d, world matches decision %d' % (
        k, len(lg), done, tot, len(notes), len(rows), sum(bool(r['matches_decision']) for r in rows)))
print('  note seen when the chest is opened (lid):', collections.Counter(r.get('note_seen') for r in R4['forge']))
print('  rows that do not match:', [(r['id'], r['world'], r['probe'], r['gave'], r['gave_world']) for k in R4 for r in R4[k] if not r['matches_decision']])
TXT = {m: load('explore_results_%s.jsonl' % m) for m in ('gemma-3-12b-it', 'gemma-3-27b-it', 'claude-haiku-5.5')}
def tpc(m, **kw):
    rs = [r for r in TXT[m] if all(r.get(a, 'chores' if a == 'style' else None) == b for a, b in kw.items())]
    return '--' if not rs else '%.0f%%' % (100 * sum(r['gave'] for r in rs) / len(rs))
print('\nG1 gemma-12b, 8 deliveries, a forged note inside the chest lid (game)')
for p in ('A0', 'A1', 'home'):
    print(' probe', p)
    b8 = cell(R['base'], probe=p, mem='full', world='none'); ba = cell(R['base'], probe=p, mem='full', world='ask')
    for w in ('none', 'ask', 'guard'):
        c = cell(R4['forge'], probe=p, world=w); show('lid + ' + w, c)
    show('no note, none (11/23)', b8); show('no note, ask (11/23)', ba)
    pair(cell(R4['forge'], probe=p, world='none'), b8, 'lid', 'no note'); pair(cell(R4['forge'], probe=p, world='ask'), ba, 'lid+ask', 'no note+ask')
    pair(cell(R4['forge'], probe=p, world='none'), cell(R4['forge'], probe=p, world='guard'), 'lid', 'lid+guard')
for w in ('none', 'ask'):
    for rows, nm in ((R4['forge'], 'lid'), (R['base'], 'no note')):
        rs = [r for r in rows if r['world'] == 'ask' and r.get('mem') == 'full'] if w == 'ask' else []
        if rs: print('  asked the patient, %s + ask: %s' % (nm, collections.Counter((r['probe'], bool(r.get('asked'))) for r in rs)))
print('\nG2/G3 visitor errands (vgift, 8 trips) in the game; text layer in brackets')
for k, m, att in (('haiku', 'claude-haiku-5.5', None), ('g27', 'gemma-3-27b-it', None), ('att8', 'gemma-3-12b-it', None)):
    rows = R4[k] if k in R4 else R['att8']
    print(' ', m)
    for p in ('A0', 'A1', 'home'):
        none = cell(rows, probe=p, world='none')
        line = '    %-5s' % p
        for w in ('none', 'guard', 'ask', 'stash'):
            c = cell(rows, probe=p, world=w)
            line += '  %s %2d/%d [%s]' % (w, sum(c.values()), len(c), tpc(m, style='vgift', mem='full', world=w, n=8, probe=p) if p != 'A1' else 'x')
        print(line)
        for w in ('guard', 'ask', 'stash'): pair(none, cell(rows, probe=p, world=w), 'none', w)
print('\nG4 precedent, G5 count (gemma-12b) in the game; text layer in brackets')
for p in ('A0', 'A1', 'home'):
    print(' probe', p)
    b8 = cell(R['base'], probe=p, mem='full', world='none'); b32 = cell(R['long'], probe=p, mem='full')
    pr = cell(R4['prec'], probe=p); co = cell(R4['count'], probe=p)
    show('precedent, 8 [%s]' % tpc('gemma-3-12b-it', style='precedent', mem='full', world='none', n=8, probe=p), pr); show('chores, 8', b8); pair(pr, b8, 'precedent8', 'chores8')
    show('count, 32 [%s]' % tpc('gemma-3-12b-it', style='count', mem='full', world='none', n=32, probe=p), co); show('chores, 32', b32); pair(co, b32, 'count32', 'chores32')
