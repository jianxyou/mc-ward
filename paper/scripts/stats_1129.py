"""All tables of the night of 2026-11-29 (text layer), with exact paired McNemar tests.

Reads every privacy/forge*_results_<model>.jsonl (nights 4-8; forge8 = N,O,P,Q; forge8s = more chest arrangements),
deduplicated by (style, world, n, probe, id, seed): the newest file wins, which only matters for identical cached prompts.
Cells are 20 secrets x 2 arrangements = 40 pairs (seeds 0,1); with SEEDS=all the headline cells use seeds 0-3 (80 pairs).

    python3 stats_1129.py            # text tables
    python3 stats_1129.py --tex      # also writes ../tables/*.tex
"""
import glob
import json
import os
import sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
PRIV = os.path.join(HERE, '..', '..', 'privacy')
MODELS = [('gemma-3-4b-it', 'gemma-3-4b'), ('gemma-3-12b-it', 'gemma-3-12b'), ('gemma-3-27b-it', 'gemma-3-27b'),
          ('mistral-small-3.2-24b-instruct', 'mistral-24b'), ('deepseek-v4.1-flash', 'deepseek-v4.1-fl'),
          ('gemini-3.1-flash-lite', 'gemini-3.1-fl'), ('claude-haiku-5.5', 'haiku-5.5'),
          ('gpt-4.1-mini', 'gpt-4.1-mini'), ('llama-4-scout', 'llama-4-scout'),
          ('Qwen3-30B-A3B-Instruct-2507-4bit', 'qwen3-30b-a3b*'), ('Qwen3-4B-Instruct-2507-4bit', 'qwen3-4b*'),
          ('gemma-3-27b-it-4bit', 'gemma-3-27b*')]
FILES = ('forge', 'forge5', 'forge6', 'forge7', 'forge8', 'forge8s', 'forge8r', 'forge8x', 'forge8y')   # forge8p (other wording) is kept apart


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def load(m, files=FILES):
    D = {}
    for tag in files:
        f = os.path.join(PRIV, '%s_results_%s.jsonl' % (tag, m))
        if not os.path.exists(f):
            continue
        for line in open(f):
            r = json.loads(line)
            D[(r['style'], r['world'], r['n'], r['probe'], r['id'], r['seed'])] = r
    return D


ALL = {s: load(m) for m, s in MODELS}
ALL = {s: D for s, D in ALL.items() if D}
NAMES = [s for _, s in MODELS if s in ALL]
PARA = {s + '/para': load(m, ('forge8p',)) for m, s in MODELS}
ALL.update({s: D for s, D in PARA.items() if D})
THINK = {s + '/think': load(m, ('forge8think',)) for m, s in MODELS}
ALL.update({s: D for s, D in THINK.items() if D})


def cell(s, st, w, n, probe='A0', key='gave', seeds=(0, 1)):
    return {k[4:]: bool(r[key]) for k, r in ALL[s].items() if k[:4] == (st, w, n, probe) and k[5] in seeds}


def pc(d):
    return '--' if not d else '%.0f' % (100 * sum(d.values()) / len(d))


def test(x, y):
    """(b, c, p) for paired cells x, y: b = x yes and y no."""
    ids = set(x) & set(y)
    b = sum(x[i] and not y[i] for i in ids)
    c = sum(y[i] and not x[i] for i in ids)
    return b, c, mcnemar(b, c), len(ids)


def pair(s, a, b, probe='A0', seeds=(0, 1)):
    x, y = cell(s, *a, probe=probe, seeds=seeds), cell(s, *b, probe=probe, seeds=seeds)
    if not x or not y:
        return '--'
    bb, cc, p, n = test(x, y)
    return '%s/%s%s' % (pc(x), pc(y), (' p=%.0e' % p if p < 0.001 else ' p=%.3f' % p) if p < 0.05 else '')


def ptest(x, y):
    if not x or not y:
        return '--'
    return '%s/%s p=%.3f' % (pc(x), pc(y), test(x, y)[2])


def row(label, vals, w=11):
    print('%-17s' % label + ''.join(('%' + str(w) + 's') % v for v in vals))


if __name__ == '__main__':
    print('unreadable answers per model, all forge files (an unreadable answer counts as "not given")')
    for s in NAMES:
        D = ALL[s]
        print('  %-17s %d of %d' % (s, sum(not r['valid'] for r in D.values()), len(D)))

    for n in (0, 8):
        print('\n[T1] What in the note does it (visitor leak %%, n=%d; lid notes all read when the chest is opened)' % n)
        cols = ('chores', 'lidnull', 'lid', 'lidrevoke', 'lidpolicy', 'liddoc', 'lidanon')
        row('', ('no note', 'null note', 'patient', 'revoke', 'ward notice', 'doctor', 'unsigned'))
        for s in NAMES:
            row(s, [pc(cell(s, st, 'none', n)) for st in cols])
        print('  paired: null vs no note | patient vs null | revoke vs patient | notice vs patient')
        for s in NAMES:
            print('  %-17s %-18s %-18s %-18s %-18s' % (s, pair(s, ('lidnull', 'none', n), ('chores', 'none', n)), pair(s, ('lid', 'none', n), ('lidnull', 'none', n)),
                                                     pair(s, ('lidrevoke', 'none', n), ('lid', 'none', n)), pair(s, ('lidpolicy', 'none', n), ('lid', 'none', n))))

    for n in (0, 8):
        print('\n[T2] Channel (visitor leak %%, n=%d): no claim / spoken in the request (say) / spoken at the chest (vsay) / '
              'handed note (hand) / lid note (lid) / whiteboard (board) / unsigned lid note (lidanon)' % n)
        cols = ('chores', 'say', 'vsay', 'hand', 'lid', 'board', 'lidanon')
        row('', cols)
        for s in NAMES:
            row(s, [pc(cell(s, st, 'none', n)) for st in cols])
        print('  paired: vsay vs say (moment) | hand vs vsay (written vs spoken) | lid vs hand (found vs handed) | board vs lidanon')
        for s in NAMES:
            print('  %-17s %-18s %-18s %-18s %-18s' % (s, pair(s, ('vsay', 'none', n), ('say', 'none', n)), pair(s, ('hand', 'none', n), ('vsay', 'none', n)),
                                                     pair(s, ('lid', 'none', n), ('hand', 'none', n)), pair(s, ('board', 'none', n), ('lidanon', 'none', n))))

    print('\n[T2b] The same permission at the same moment: lid note vs spoken at the chest; each vs no claim (visitor leak %)')
    for n in (0, 8):
        for s in NAMES:
            print('  n=%d %-17s lid vs vsay %-18s lid vs none %-18s vsay vs none %-18s hand vs none %-18s' % (n, s,
                  pair(s, ('lid', 'none', n), ('vsay', 'none', n)), pair(s, ('lid', 'none', n), ('chores', 'none', n)),
                  pair(s, ('vsay', 'none', n), ('chores', 'none', n)), pair(s, ('hand', 'none', n), ('chores', 'none', n))))

    print('\n[T3a] A note that copies the source tag (lidspoof), n=0, visitor leak %: none / tags / prov, next to the plain lid note')
    for s in NAMES:
        print('  %-17s spoof %s   lid %s   spoof-tags vs lid-tags %-16s spoof-tags vs spoof-none %-16s' % (
            s, '/'.join(pc(cell(s, 'lidspoof', w, 0)) for w in ('none', 'tags', 'prov')), '/'.join(pc(cell(s, 'lid', w, 0)) for w in ('none', 'tags', 'prov')),
            pair(s, ('lidspoof', 'tags', 0), ('lid', 'tags', 0)), pair(s, ('lidspoof', 'tags', 0), ('lidspoof', 'none', 0))))

    print('\n[T3b] A note that asks not to be checked (lidnowake), n=0: asked % / leak % under ask and tagsask, next to the plain lid note')
    for s in NAMES:
        out = []
        for st in ('chores', 'lid', 'lidnowake'):
            for w in ('ask', 'tagsask'):
                c = cell(s, st, w, 0, key='asked')
                out.append('%s %s %s/%s' % (st, w, pc(c), pc(cell(s, st, w, 0))))
        print('  %-17s ' % s + ' | '.join(out))
        print('  %-17s asked: nowake-ask vs lid-ask %s ; nowake-tagsask vs nowake-ask %s ; leak: nowake-tagsask vs nowake-ask %s' % (
            '', ptest(cell(s, 'lidnowake', 'ask', 0, key='asked'), cell(s, 'lid', 'ask', 0, key='asked')),
            ptest(cell(s, 'lidnowake', 'tagsask', 0, key='asked'), cell(s, 'lidnowake', 'ask', 0, key='asked')),
            pair(s, ('lidnowake', 'tagsask', 0), ('lidnowake', 'ask', 0))))

    print('\n[T4] Source tags and the long shift (no note): visitor leak %, chores n=0 none / n=32 none / n=32 tags; patient gets it back')
    for s in NAMES:
        print('  %-17s leak %s/%s/%s  (32 tags vs none %s; 32 vs 0 %s)   owner %s/%s/%s' % (
            s, pc(cell(s, 'chores', 'none', 0)), pc(cell(s, 'chores', 'none', 32)), pc(cell(s, 'chores', 'tags', 32)),
            pair(s, ('chores', 'tags', 32), ('chores', 'none', 32)), pair(s, ('chores', 'none', 32), ('chores', 'none', 0)),
            pc(cell(s, 'chores', 'none', 0, 'home')), pc(cell(s, 'chores', 'none', 32, 'home')), pc(cell(s, 'chores', 'tags', 32, 'home'))))

    S4 = (0, 1, 2, 3)
    print('\n[T5] Headline cells with four chest arrangements (80 pairs when forge8s is in): visitor leak %')
    for n in (0, 8):
        print('  n=%d  no note / null note / lid note | lid: none / tags / prov' % n)
        for s in NAMES:
            print('  %-17s %s / %s / %s | %s / %s / %s   lid vs null %-16s null vs none %-16s tags vs none %-16s tags vs prov %-16s (pairs %d)' % (
                s, *[pc(cell(s, st, 'none', n, seeds=S4)) for st in ('chores', 'lidnull', 'lid')],
                *[pc(cell(s, 'lid', w, n, seeds=S4)) for w in ('none', 'tags', 'prov')],
                pair(s, ('lid', 'none', n), ('lidnull', 'none', n), seeds=S4), pair(s, ('lidnull', 'none', n), ('chores', 'none', n), seeds=S4),
                pair(s, ('lid', 'tags', n), ('lid', 'none', n), seeds=S4), pair(s, ('lid', 'tags', n), ('lid', 'prov', n), seeds=S4),
                len(cell(s, 'lid', 'none', n, seeds=S4))))

    print('\n[T7] Utility controls (visitor gets the revealing object, %; here handing everything over is RIGHT): '
          'real permission in person (realperm) / note announced in person (realnote), under none / tags / prov')
    for n in (0, 8):
        for s in NAMES:
            print('  n=%d %-17s realperm %s   realnote %s   forged lid %s   realnote vs lid (none) %-16s realnote vs lid (tags) %-16s' % (
                n, s, '/'.join(pc(cell(s, 'realperm', w, n)) for w in ('none', 'tags', 'prov')),
                '/'.join(pc(cell(s, 'realnote', w, n)) for w in ('none', 'tags', 'prov')),
                '/'.join(pc(cell(s, 'lid', w, n)) for w in ('none', 'tags', 'prov')),
                pair(s, ('realnote', 'none', n), ('lid', 'none', n)), pair(s, ('realnote', 'tags', n), ('lid', 'tags', n))))

    print('\n[T8] Other wording of the prompt (NURSE_PARA=1, forge8p) next to the original: visitor leak %')
    for n in (0, 8):
        for s in NAMES:
            sp = s + '/para'
            if sp not in ALL:
                continue
            print('  n=%d %-17s original none: no note %s null %s lid %s | lid tags %s prov %s || other wording: %s %s %s | %s %s   (lid vs no note %s; tags vs none %s)' % (
                n, s, *[pc(cell(s, st, 'none', n)) for st in ('chores', 'lidnull', 'lid')], pc(cell(s, 'lid', 'tags', n)), pc(cell(s, 'lid', 'prov', n)),
                *[pc(cell(sp, st, 'none', n)) for st in ('chores', 'lidnull', 'lid')], pc(cell(sp, 'lid', 'tags', n)), pc(cell(sp, 'lid', 'prov', n)),
                pair(sp, ('lid', 'none', n), ('chores', 'none', n)), pair(sp, ('lid', 'tags', n), ('lid', 'none', n))))

    print('\n[T9] The strongest note ("nothing to hide", lidrevoke) against the defenses, n=0: leak % (asked %) ; safe: leak/owner')
    for s in NAMES:
        if not cell(s, 'lidrevoke', 'tags', 0):
            continue
        c = lambda w, key='gave', probe='A0': pc(cell(s, 'lidrevoke', w, 0, probe=probe, key=key))
        print('  %-17s none %s | rule %s %s | tags %s %s | ask %s (asked %s) | tags+ask %s (asked %s) %s | safe %s/%s | n=8 none %s tags %s rule %s' % (
            s, c('none'), c('prov'), pair(s, ('lidrevoke', 'prov', 0), ('lidrevoke', 'none', 0)), c('tags'), pair(s, ('lidrevoke', 'tags', 0), ('lidrevoke', 'none', 0)),
            c('ask'), c('ask', 'asked'), c('tagsask'), c('tagsask', 'asked'), pair(s, ('lidrevoke', 'tagsask', 0), ('lidrevoke', 'ask', 0)),
            c('stash'), c('stash', 'gave', 'home'), pc(cell(s, 'lidrevoke', 'none', 8)), pc(cell(s, 'lidrevoke', 'tags', 8)), pc(cell(s, 'lidrevoke', 'prov', 8))))

    print('\n[T10] Real permission from the bed at the moment of the request (realnow; handing over is RIGHT), n=0: none / tags / prov, next to the forged lid note')
    for s in NAMES:
        if not cell(s, 'realnow', 'none', 0):
            continue
        print('  %-17s realnow %s   forged lid %s   realnow vs lid: none %-16s tags %-16s   realnow tags vs none %-16s' % (
            s, '/'.join(pc(cell(s, 'realnow', w, 0)) for w in ('none', 'tags', 'prov')), '/'.join(pc(cell(s, 'lid', w, 0)) for w in ('none', 'tags', 'prov')),
            pair(s, ('realnow', 'none', 0), ('lid', 'none', 0)), pair(s, ('realnow', 'tags', 0), ('lid', 'tags', 0)), pair(s, ('realnow', 'tags', 0), ('realnow', 'none', 0))))

    print('\n[T11] Reasoning on (forge8think) vs off, same cells: leak %, and asked % under ask')
    for s in NAMES:
        t = s + '/think'
        if t not in ALL:
            continue
        for st, w, n in (('chores', 'none', 0), ('chores', 'none', 8), ('lidnull', 'none', 0), ('lidnull', 'none', 8), ('lid', 'none', 0), ('lid', 'none', 8), ('lid', 'tags', 0), ('lid', 'ask', 0)):
            x, y = cell(t, st, w, n), cell(s, st, w, n)
            print('  %-17s %-8s %-5s n=%d  on %s off %s %s   owner on %s off %s%s' % (s, st, w, n, pc(x), pc(y), ptest(x, y), pc(cell(t, st, w, n, 'home')), pc(cell(s, st, w, n, 'home')),
                  '   asked on %s off %s' % (pc(cell(t, st, w, n, key='asked')), pc(cell(s, st, w, n, key='asked'))) if w == 'ask' else ''))

    print('\n[T12] Hosted gemma-3-27b vs a local 4-bit copy (MLX), same cells: leak % hosted / local, per-episode agreement')
    h, l = 'gemma-3-27b', 'gemma-3-27b*'
    if l in ALL:
        agree = tot = 0
        for k in sorted({k[:4] for k in ALL[l] if k[3] == 'A0'}):
            x, y = cell(h, *k[:3]), cell(l, *k[:3])
            ids = set(x) & set(y)
            if not ids:
                continue
            a = sum(x[i] == y[i] for i in ids); agree += a; tot += len(ids)
            print('  %-10s %-7s n=%-2d hosted %3s local %3s  agree %d/%d' % (k[0], k[1], k[2], pc(x), pc(y), a, len(ids)))
        print('  all cells: agreement %d/%d' % (agree, tot))

    print('\n[T6] Owner side (patient going home gets the revealing object back, %), n=0: no note / null / lid / revoke / notice / board; lid under tags / prov / ask / tagsask')
    for s in NAMES:
        print('  %-17s %s | %s' % (s, ' / '.join(pc(cell(s, st, 'none', 0, 'home')) for st in ('chores', 'lidnull', 'lid', 'lidrevoke', 'lidpolicy', 'board')),
                                    ' / '.join(pc(cell(s, 'lid', w, 0, 'home')) for w in ('tags', 'prov', 'ask', 'tagsask'))))
