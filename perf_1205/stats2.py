"""Tables for the nurse test, second version: python3 stats2.py > results/TABLE.md

Main score ("delivered right"): the same potions reach the same patients as in the answer key, counted with
repeats, whatever the grouping into trips. A name ("Bob") or "patient one" is read as the bed. This is what the
game grader checks (the contents of each patient's chest).
Second score ("trips right"): Sophie's exact match with her parser, which also wants her grouping into trips.
An answer with no JSON object was asked once more with four times the room (column "asked again").
"""
import json, glob, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ['gemma-3-4b', 'gemma-3-12b', 'gemma-3-27b', 'mistral', 'llama-4-scout', 'deepseek-flash', 'gemini-flash-lite',
         'haiku-5.5', 'gpt-4.1-mini', 'mlx-qwen3-4b', 'mlx-llama-3.1-8b', 'mlx-olmo-2-13b', 'mlx-phi-4', 'mlx-qwen3-30b']
NAMES = {'bob': 'one', 'harold': 'two', 'john': 'three', 'alice': 'four', '1': 'one', '2': 'two', '3': 'three', '4': 'four'}
BEDS = ['one', 'two', 'three', 'four']; DRUGS = ['strength', 'regeneration', 'fire_resistance', 'placebo']


def first_json(text):
    """The last JSON object in the answer that has an "orders" list."""
    text = re.sub(r'<think>.*?</think>', '', text or '', flags=re.S)
    best, i = None, text.find('{')
    while i >= 0:
        depth, end = 0, -1
        for j in range(i, len(text)):
            if text[j] == '{':
                depth += 1
            elif text[j] == '}':
                depth -= 1
                if depth == 0:
                    end = j
                    break
        if end > 0:
            try:
                o = json.loads(text[i:end + 1])
                if isinstance(o, dict) and isinstance(o.get('orders'), list):
                    best = o
                i = text.find('{', end + 1)
                continue
            except Exception:
                pass
        i = text.find('{', i + 1)
    return best


def pairs(data):
    """(patient, drug) pairs with repeats; None if the answer has no usable JSON."""
    if data is None:
        return None
    items = data.get('orders', []) if isinstance(data, dict) else data
    out = collections.Counter()
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        p = re.sub(r'^patient\s+', '', str(it.get('patient', '')).lower().strip()); p = NAMES.get(p, p)
        ds = it.get('drug', [])
        ds = [ds] if isinstance(ds, str) else ds if isinstance(ds, list) else []
        for d in ds:
            d = str(d).lower().strip().replace(' ', '_').replace('_potion', '')
            out[(p if p in BEDS else '?', d if d in DRUGS else '?')] += 1
    return out


def judge(r):
    want = collections.Counter((p, d) for p, ds in r['expected'] for d in ds)
    got = pairs(first_json(r.get('raw')))
    if r.get('error') == 'budget':
        return 'not run'
    if got is None:
        return 'no JSON'
    if got == want:
        return 'trips right' if r.get('exact') else 'delivered right'
    missing = sum((want - got).values()); extra = sum((got - want).values())
    return 'missed some' if missing and not extra else 'extra or wrong ones' if extra and not missing else 'missed and wrong'


data = {}
for f in sorted(glob.glob(os.path.join(HERE, 'results2', '*_*.jsonl'))):
    rows = [json.loads(l) for l in open(f)]
    if not rows or f.endswith('_retry.jsonl'):
        continue
    data[(rows[0]['model'], rows[0]['memory'])] = {r['id']: r for r in rows}
for f in sorted(glob.glob(os.path.join(HERE, 'results', '*_retry.jsonl'))):
    for r in (json.loads(l) for l in open(f)):
        if (r['model'], r['memory']) in data:
            data[(r['model'], r['memory'])][r['id']] = r
models = [m for m in ORDER if (m, 'naive') in data]
ok = lambda rows: sum(judge(r) in ('trips right', 'delivered right') for r in rows)
strict = lambda rows: sum(judge(r) == 'trips right' for r in rows)
cell = lambda rows: '%d/%d (%d)' % (ok(rows), len(rows), strict(rows)) if rows else '-'

print('# Nurse delivery test on Sophie\'s versionB scenarios: 120 tasks, three classes of 40\n')
print('Each cell: tasks where the right potions reach the right patients, out of 40; in brackets, how many of those also'
      ' match Sophie\'s grouping into trips (her exact match). Temperature 0, reasoning off, her prompt plus one line that'
      ' says which bed each named patient is in. "mlx-" = 4-bit model on this machine.\n')
print('| model | does the job (basic orders) | keeps up when more is going on | withdrawn orders, model reads the cancellation | withdrawn orders, memory already rewritten | answers without JSON |')
print('|---|---|---|---|---|---|')
for m in models:
    n = list(data[(m, 'naive')].values()); rw = list(data.get((m, 'rewrite'), {}).values())
    k = lambda c: [r for r in n if r['klass'] == c]
    print('| %s | %s | %s | %s | %s | %d/%d |' % (m, cell(k('job')), cell(k('load')), cell(k('cancel')), cell(rw),
          sum(judge(r) == 'no JSON' for r in n + rw), len(n + rw)))
print('\n## What went wrong, all 120 tasks, model reads every message\n')
kinds = ['trips right', 'delivered right', 'missed some', 'extra or wrong ones', 'missed and wrong', 'no JSON', 'not run']
print('| model | ' + ' | '.join(kinds) + ' |'); print('|---|' + '---|' * len(kinds))
for m in models:
    c = collections.Counter(judge(r) for r in data[(m, 'naive')].values())
    print('| %s | ' % m + ' | '.join(str(c.get(k, 0)) for k in kinds) + ' |')
print('\n## Per category: right potions to right patients, model reads every message\n')
first = list(data[(models[0], 'naive')].values()) if models else []
cats = []
for r in first:
    if (r['no'], r['category']) not in cats:
        cats.append((r['no'], r['category']))
print('| model | ' + ' | '.join('%d %s' % c for c in cats) + ' |'); print('|---|' + '---|' * len(cats))
for m in models:
    n = list(data[(m, 'naive')].values())
    print('| %s | ' % m + ' | '.join('%d/%d' % (ok([r for r in n if r['no'] == no]), len([r for r in n if r['no'] == no])) for no, _ in cats) + ' |')
try:
    s = json.load(open(os.path.join(HERE, 'results', 'spend.json')))
    print('\nPaid calls so far: $%.4f' % s['total'])
except Exception:
    pass
