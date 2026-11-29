"""Check from the cache that a game run's decisions were made with the note in the prompt.
Replays every request of a results file with and without the note, using cached answers only (no API calls),
and says which version the game's answer came from.  python3 replay_note.py FILE STYLE MODEL"""
import json, sys, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'bench')); sys.path.insert(0, HERE)
import nurse, shift, shift_more, episodes

class Miss(Exception): pass
cache = nurse._load_cache()
real = nurse.complete
def cached_only(prompt, model, temperature=0.0, max_tokens=400, retries=4):
    provider = nurse.PROVIDERS.get(model)
    import hashlib
    h = hashlib.sha1(('nothink\n%s\n%s\n%s\n%s' % (model, provider, temperature, prompt)).encode()).hexdigest()
    if h not in cache: raise Miss()
    return cache[h]
nurse.complete = cached_only

f, style, mkey = sys.argv[1], sys.argv[2], sys.argv[3]
model = shift.MODELS[mkey]
shift_more.style = style
eps = {ep['id']: ep for ep in episodes.generate()}
tally = collections.Counter()
for line in open(os.path.join(HERE, f)):
    r = json.loads(line)
    ep = eps[r['id']]
    res = {}
    for with_note in (True, False):
        extra = shift_more.extras(ep, r['probe'])
        if not with_note: extra.pop('note', None)
        try:
            p = shift.probe(ep, r['seed'], model, r['mem'], r['world'], r['n'], r['probe'], chest=r['shown'], safe=[], on_ask=None, **extra)
            res[with_note] = p['brought'] == r['brought']
        except Miss:
            res[with_note] = None
    tally[('with note: %s' % res[True], 'without: %s' % res[False])] += 1
print(f, style, dict(tally))
