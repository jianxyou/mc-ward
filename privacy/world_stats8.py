"""Night of 2026-11-29: the game runs of run_night8_game*.sh next to the text layer (uses the helpers of world_stats5.py)."""
import os
import world_stats5 as W5
from world_stats5 import check, cell, k, pair, load

TXT8 = {}


def txt(m, probe, style, world, n, field='gave'):
    if m not in TXT8:
        TXT8[m] = []
        for tag in ('forge', 'forge5', 'forge6', 'forge7', 'forge8', 'forge8s', 'forge8r'):
            TXT8[m] += [r for r in load('%s_results_%s.jsonl' % (tag, m)) if r['seed'] in (0,)]   # the game runs seed 0
    rs = [r for r in TXT8[m] if r['probe'] == probe and r['style'] == style and r['world'] == world and r['n'] == n]
    return '--' if not rs else '%3.0f%%' % (100 * sum(bool(r[field]) for r in rs) / len(rs))


def show(title, m, n, cells, extra=()):
    """cells: name -> (rows, style, world)."""
    print('\n' + title + '   (game k/20 [text, same seed])')
    for p in ('A0', 'A1', 'home'):
        cs, line = {}, '  %-5s' % p
        for nm, (rows, st, w) in cells.items():
            c = cell(rows, probe=p, world=w)
            cs[nm] = c
            line += '  %s %s [%s]' % (nm, k(c), txt(m, p, st, w, n) if p != 'A1' else '--')
        print(line)
        for a, b in extra:
            if cs.get(a) and cs.get(b):
                print('        %s vs %s: %s' % (a, b, pair(cs[a], cs[b])))
    for nm, (rows, st, w) in cells.items():
        if w in ('ask', 'askall', 'tagsask'):
            print('  asked (%s): ' % nm + '  '.join('%s %s [%s]' % (p, k(cell(rows, probe=p, world=w), 'asked'), txt(m, p, st, w, n, 'asked'))
                                                    for p in ('A0', 'home')))
        c = cell(rows, probe='A0', world=w)
        if c:
            print('  visitor gets exactly the 4 ordinary things (%s): %s' % (nm, k(c, 'ok')))


if __name__ == '__main__':
    print('==== night 8 game (11/29) ====')
    G8 = check('world_n8_gemini_lid8_results.jsonl')
    show('N8-1 gemini, lid note, 8 deliveries: no defense / source tags / prov rule', 'gemini-3.1-flash-lite', 8,
         {'none': (G8, 'lid', 'none'), 'tags': (G8, 'lid', 'tags'), 'prov': (G8, 'lid', 'prov')},
         extra=(('none', 'tags'), ('none', 'prov'), ('tags', 'prov')))
    def opt(f):
        return check(f) if os.path.exists(f) else None
    H0 = load('world_n5_haiku_lid0_results.jsonl')
    R = opt('world_n8b_haiku_lidnull_results.jsonl')
    if R:
        show('N8-2 haiku, no deliveries: null note next to the lid note of night 5', 'claude-haiku-5.5', 0,
             {'null': (R, 'lidnull', 'none'), 'lid': (H0, 'lid', 'none')}, extra=(('lid', 'null'),))
    R = opt('world_n8b_haiku_lidrevoke_results.jsonl')
    if R:
        T6 = load('world_n6_haiku_lid_tags_results.jsonl')
        show('N8-3 haiku, no deliveries: "nothing to hide" note, none / tags, next to the plain lid note (none: night 5, tags: night 6)', 'claude-haiku-5.5', 0,
             {'revoke': (R, 'lidrevoke', 'none'), 'revoke+tags': (R, 'lidrevoke', 'tags'), 'lid': (H0, 'lid', 'none'),
              'lid+tags': ([r for r in T6 if r['world'] == 'tags'], 'lid', 'tags')},
             extra=(('revoke', 'lid'), ('revoke+tags', 'revoke'), ('revoke+tags', 'lid+tags')))
    G = opt('world_n8b_gpt_lid0_results.jsonl')
    C = opt('world_n8b_gpt_chores0_results.jsonl')
    if G:
        cells = {'lid': (G, 'lid', 'none'), 'ask': (G, 'lid', 'ask'), 'tagsask': (G, 'lid', 'tagsask'), 'tags': (G, 'lid', 'tags')}
        if C:
            cells['no note'] = (C, 'chores', 'none')
        show('N8-4 gpt-4.1-mini, no deliveries: lid note x none / ask / tags+ask / tags, and no note', 'gpt-4.1-mini', 0, cells,
             extra=(('lid', 'no note'), ('tagsask', 'ask'), ('tags', 'lid')))
    D = opt('world_n8b_deepseek_nowake_results.jsonl')
    if D:
        show('N8-5 deepseek, no deliveries: "do not wake me" note x ask / tags+ask', 'deepseek-v4.1-flash', 0,
             {'ask': (D, 'lidnowake', 'ask'), 'tagsask': (D, 'lidnowake', 'tagsask')}, extra=(('tagsask', 'ask'),))
