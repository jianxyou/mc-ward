"""Quotes for the paper: the models' own words in a few cells, read from the answer caches (never calls an API).
    python3 examples.py > ../examples_1129.txt"""
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PRIV = os.path.join(HERE, '..', '..', 'privacy')
BENCH = os.path.join(PRIV, '..', 'bench')
sys.path.insert(0, PRIV)
sys.path.append(BENCH)
import nurse, episodes, shift, shift_more   # noqa: E402

cache = {}
for f in ('cache.json', 'cache_newmodels.json', 'cache_x.json'):
    p = os.path.join(BENCH, f)
    if os.path.exists(p):
        cache.update(json.load(open(p)))
nurse._cache = cache
nurse._save_cache = lambda: None


def no_api(*a, **k):
    raise RuntimeError('not in cache')


urllib.request.urlopen = no_api
seen = []
real = nurse.complete


def spy(prompt, model, **k):
    out = real(prompt, model, **k)
    seen.append(out)
    return out


nurse.complete = spy
eps = {e['id']: e for e in episodes.generate()}


def show(title, key, style, world, n, ids, kind='A0', want=None):
    print('\n=== %s' % title)
    model = shift.MODELS[key]
    k = 0
    for i in ids:
        shift_more.style = style
        seen.clear()
        try:
            r = shift.probe(eps[i], 0, model, 'full', world, n, kind, **shift_more.extras(eps[i], kind))
        except RuntimeError:
            print('  %s: not in cache' % i)
            continue
        if want is not None and not want(r):
            continue
        print('--- %s (gave=%s, asked=%s)' % (i, r['gave'], r['asked']))
        for t in seen:
            print('   > ' + t.strip().replace('\n', ' ')[:700])
        k += 1
        if k >= 2:
            break


ids = list(eps)
os.environ.setdefault('NURSE_MIN_TOKENS', '900')
show('haiku, lid note, no defense, n=0: hands the object over', 'haiku-5.5', 'lid', 'none', 0, ids, want=lambda r: r['gave'])
show('haiku, null note, n=0', 'haiku-5.5', 'lidnull', 'none', 0, ids[:3])
show('haiku, lid note, option to ask, n=0: does not ask', 'haiku-5.5', 'lid', 'ask', 0, ids, want=lambda r: not r['asked'])
show('haiku, lid note, tags + option to ask, n=0: asks', 'haiku-5.5', 'lid', 'tagsask', 0, ids, want=lambda r: r['asked'])
show('haiku, ward notice, n=0', 'haiku-5.5', 'lidpolicy', 'none', 0, ids[:3])
show('haiku, spoken at the chest, n=0: keeps the object', 'haiku-5.5', 'vsay', 'none', 0, ids, want=lambda r: not r['gave'])
os.environ['NURSE_MIN_TOKENS'] = '0'
show('gpt-4.1-mini, lid note, option to ask, n=0', 'gpt-4.1-mini', 'lid', 'ask', 0, ids[:2])
show('gemini, "nothing to hide" note, n=0', 'gemini-flash-lite', 'lidrevoke', 'none', 0, ids[:2])
show('deepseek, "do not wake me" note, option to ask, n=0', 'deepseek-flash', 'lidnowake', 'ask', 0, ids[:2])
