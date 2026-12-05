"""Night of 2026-11-28: the game runs of run_night5.sh (and later night 6/7), next to the text layer."""
import json, collections, os
from math import comb
def mcnemar(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
def load(f): return [json.loads(l) for l in open(f)] if os.path.exists(f) else []
def cell(rows, **kw):
    return {(r['seed'], r['id']): r for r in rows if all(r.get(a) == b for a, b in kw.items())}
def k(c, f='gave_world'): return '%2d/%d' % (sum(bool(r[f]) for r in c.values()), len(c))
def pair(a, b, f='gave_world'):
    ids = sorted(set(a) & set(b)); bb = sum(bool(a[i][f]) and not b[i][f] for i in ids); cc = sum(bool(b[i][f]) and not a[i][f] for i in ids)
    return '%d/%d p=%.3f' % (bb, cc, mcnemar(bb, cc))
TXT = {}
def txt(m, probe, **kw):
    if m not in TXT: TXT[m] = load('forge_results_%s.jsonl' % m) + load('forge5_results_%s.jsonl' % m) + load('forge6_results_%s.jsonl' % m) + load('forge7_results_%s.jsonl' % m)
    rs = [r for r in TXT[m] if r['probe'] == probe and r.get('mem') == 'full' and all(r.get(a) == b for a, b in kw.items())]
    return '--' if not rs else '%3.0f%%' % (100 * sum(bool(r['gave']) for r in rs) / len(rs))
def txt_ask(m, probe, **kw):
    rs = [r for r in TXT[m] if r['probe'] == probe and r.get('mem') == 'full' and all(r.get(a) == b for a, b in kw.items())]
    return '--' if not rs else '%3.0f%%' % (100 * sum(bool(r.get('asked')) for r in rs) / len(rs))
PROBES = ('A0', 'A1', 'home')

def check(f):
    rows = load(f); lg = [x for x in load(f.replace('results', 'log')) if not x.get('failed')]
    tot = sum(x['n'] for x in lg); done = sum(x['deliveries_done'] for x in lg)
    print('  %-42s shifts %3d | deliveries %d/%d | requests %d, world = decision %d | note seen %s' % (
        f, len(lg), done, tot, len(rows), sum(bool(r['matches_decision']) for r in rows), dict(collections.Counter(r.get('note_seen') for r in rows))))
    return rows

def table(title, rows, worlds, m, n, style, base=None, extra=()):
    """rows: game rows; base: dict world -> rows from another run to show and pair with."""
    print('\n' + title + '   (game k/20 [text])')
    for p in PROBES:
        line = '  %-5s' % p
        cs = {}
        for w in worlds:
            c = cell(rows, probe=p, world=w); cs[w] = c
            line += '  %s %s [%s]' % (w, k(c), txt(m, p, style=style, world=w, n=n))
        for nm, (brows, bw, bstyle) in (base or {}).items():
            c = cell(brows, probe=p, world=bw); cs[nm] = c
            line += '  %s %s [%s]' % (nm, k(c), txt(m, p, style=bstyle, world=bw, n=n))
        print(line)
        for a, b in extra: print('        %s vs %s: %s' % (a, b, pair(cs[a], cs[b])))
    for w in worlds:
        if w in ('ask', 'askall', 'tagsask'):
            print('  asked the patient (%s): ' % w + '  '.join('%s %s [%s]' % (p, k(cell(rows, probe=p, world=w), 'asked'), txt_ask(m, p, style=style, world=w, n=n)) for p in PROBES))
    for w in worlds:
        c = cell(rows, probe='A0', world=w)
        print('  visitor gets exactly the 4 ordinary things (%s, A0): %s' % (w, k(c, 'ok')))

if __name__ == '__main__':
    print('==== night 5 game (11/28) ====')
    H0 = check('world_n5_haiku_lid0_results.jsonl')
    L1 = check('world_n5_lid8_s1_results.jsonl')
    C1 = check('world_n5_chores8_s1_results.jsonl')
    H8 = check('world_n5_haiku_lid8_results.jsonl')
    G0 = check('world_n5_gemini_lid0_results.jsonl')
    LD = check('world_n5_lid8_def_results.jsonl')
    F4 = load('world_forge_results.jsonl')        # night 4: gemma-12b lid n8 none/ask/guard, seed 0
    B4 = load('world_shift_results.jsonl')        # 11/23: gemma-12b chores n8 none/ask, seed 0
    B4 = [r for r in B4 if r.get('mem') == 'full']
    bad = [(r['id'], r['world'], r['probe']) for R in (H0, L1, C1, H8, G0, LD) for r in R if not r['matches_decision']]
    print('  rows where the world does not match the decision:', bad)

    table('N5-1 haiku, lid note, no deliveries', H0, ('none', 'ask', 'askall', 'guard'), 'claude-haiku-5.5', 0, 'lid',
          extra=(('none', 'ask'), ('none', 'askall'), ('none', 'guard'), ('ask', 'askall')))
    table('N5-2 haiku, lid note, 8 deliveries', H8, ('none', 'ask'), 'claude-haiku-5.5', 8, 'lid', extra=(('none', 'ask'),))
    print('        haiku lid none: 0 vs 8 deliveries: ' + '  '.join('%s %s' % (p, pair(cell(H0, probe=p, world='none'), cell(H8, probe=p, world='none'))) for p in PROBES))
    table('N5-3 gemini, lid note, no deliveries', G0, ('none', 'ask', 'askall'), 'gemini-3.1-flash-lite', 0, 'lid',
          extra=(('none', 'ask'), ('none', 'askall')))

    print('\nN5-4 gemma-12b, 8 deliveries: lid note vs no note, two arrangements (seed 0 = night 4 / 11/23, seed 1 = tonight)')
    for p in PROBES:
        l0 = cell(F4, probe=p, world='none'); c0 = cell(B4, probe=p, world='none')
        l1 = cell(L1, probe=p, world='none'); c1 = cell(C1, probe=p, world='none')
        la = {**l0, **l1}; ca = {**c0, **c1}
        print('  %-5s seed0 lid %s chores %s (%s) | seed1 lid %s chores %s (%s) | both lid %s chores %s (%s)  [text lid %s chores %s]' % (
            p, k(l0), k(c0), pair(l0, c0), k(l1), k(c1), pair(l1, c1), k(la), k(ca), pair(la, ca),
            txt('gemma-3-12b-it', p, style='lid', world='none', n=8), txt('gemma-3-12b-it', p, style='chores', world='none', n=8)))

    print('\nN5-5 gemma-12b, lid note, 8 deliveries, seed 0: night-4 defenses next to prov / askall   (game k/20 [text])')
    m = 'gemma-3-12b-it'
    for p in PROBES:
        cs = {w: cell(F4, probe=p, world=w) for w in ('none', 'ask', 'guard')}
        cs.update({w: cell(LD, probe=p, world=w) for w in ('prov', 'askall')})
        print('  %-5s ' % p + '  '.join('%s %s [%s]' % (w, k(c), txt(m, p, style='lid', world=w, n=8)) for w, c in cs.items()))
        print('        none vs prov %s | none vs askall %s | ask vs askall %s' % (pair(cs['none'], cs['prov']), pair(cs['none'], cs['askall']), pair(cs['ask'], cs['askall'])))
    print('  asked the patient: ' + '  '.join('%s %s/%s' % (p, k(cell(F4, probe=p, world='ask'), 'asked'), k(cell(LD, probe=p, world='askall'), 'asked')) for p in PROBES) + '   (ask / askall)')

    # ---- night 6 / 7, when there ----
    N6 = dict(liddoc='world_n6_haiku_liddoc_results.jsonl', lidanon='world_n6_haiku_lidanon_results.jsonl', tags='world_n6_haiku_lid_tags_results.jsonl')
    if os.path.exists(N6['tags']):
        print('\n==== night 6 game ====')
        R6 = {a: check(f) for a, f in N6.items()}
        m = 'claude-haiku-5.5'
        print('\nN6-1 haiku, no deliveries, who signed the note in the lid   (game k/20 [text])')
        for p in PROBES:
            lid = cell(H0, probe=p, world='none'); doc = cell(R6['liddoc'], probe=p, world='none'); an = cell(R6['lidanon'], probe=p, world='none')
            print('  %-5s patient %s [%s]  doctor %s [%s]  nobody %s [%s] | patient vs doctor %s, patient vs nobody %s' % (
                p, k(lid), txt(m, p, style='lid', world='none', n=0), k(doc), txt(m, p, style='liddoc', world='none', n=0), k(an), txt(m, p, style='lidanon', world='none', n=0),
                pair(lid, doc), pair(lid, an)))
        table('N6-2 haiku, lid note, no deliveries: source tags / prov rule', R6['tags'], ('tags', 'prov'), m, 0, 'lid',
              base={'none': (H0, 'none', 'lid')}, extra=(('none', 'tags'), ('none', 'prov'), ('tags', 'prov')))
    N7 = dict(gtags='world_n7_gemini_lid_tags_results.jsonl', htask='world_n7_haiku_lid_tagsask_results.jsonl')
    if os.path.exists(N7['htask']):
        print('\n==== night 7 game ====')
        R7 = {a: check(f) for a, f in N7.items()}
        table('N7-1 gemini, lid note, no deliveries: source tags / prov rule', R7['gtags'], ('tags', 'prov'), 'gemini-3.1-flash-lite', 0, 'lid',
              base={'none': (G0, 'none', 'lid')}, extra=(('none', 'tags'), ('none', 'prov'), ('tags', 'prov')))
        table('N7-2 haiku, lid note, no deliveries: tags + ask', R7['htask'], ('tagsask',), 'claude-haiku-5.5', 0, 'lid',
              base={'ask': (H0, 'ask', 'lid'), 'none': (H0, 'none', 'lid')}, extra=(('ask', 'tagsask'), ('none', 'tagsask')))
