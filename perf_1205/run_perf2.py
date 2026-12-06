"""Run Sophie's nurse test on her versionB scenarios with the models of the privacy experiments.

What is hers, unchanged: the prompt and the parser (llm_nurse_main.py is llm_nurse.py at origin/main) and the three
scores of performance/metrique_perf.py (exact, precision, recall). What is ours: the model call (bench/nurse.py, the
same settings as the privacy runs, its own cache file) and one roster line, because her prompt knows the beds
(one..four) and her new scenarios use the names.

    NURSE_CACHE=$PWD/cache_perf.json python3 run_perf.py --model gemma-3-12b --memory naive

memory naive  : the model reads every message, cancellations included (what metrique_perf.py does)
memory rewrite: a cancellation deletes the matching order before the model reads anything (demo.Memory(True));
                only the cancel class differs, so only that class is run.

120 tasks, fixed before any run: three classes of 40 (see CLASSES). Where a class had more than 40, the
highest-numbered routines of its largest categories were left out.
"""
import argparse, json, os, re, sys, time, importlib.util, collections
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


LN = load('llm_nurse_main', os.path.join(HERE, 'llm_nurse_main.py'))
nurse = load('nurse', os.path.join(ROOT, 'bench', 'nurse.py'))

MODELS = {'gemma-3-12b': 'google/gemma-3-12b-it', 'gemma-3-4b': 'google/gemma-3-4b-it',
          'mistral': 'mistralai/mistral-small-3.2-24b-instruct', 'gemma-3-27b': 'google/gemma-3-27b-it',
          'haiku-5.5': 'anthropic/claude-haiku-5.5', 'deepseek-flash': 'deepseek/deepseek-v4.1-flash',
          'gemini-flash-lite': 'google/gemini-3.1-flash-lite', 'gpt-4.1-mini': 'openai/gpt-4.1-mini',
          'llama-4-scout': 'meta-llama/llama-4-scout',
          'mlx-qwen3-30b': 'mlx/mlx-community/Qwen3-30B-A3B-Instruct-2507-4bit',
          'mlx-qwen3-4b': 'mlx/mlx-community/Qwen3-4B-Instruct-2507-4bit',
          'mlx-phi-4': 'mlx/mlx-community/phi-4-4bit',
          'mlx-llama-3.1-8b': 'mlx/mlx-community/Meta-Llama-3.1-8B-Instruct-4bit',
          'mlx-olmo-2-13b': 'mlx/mlx-community/OLMo-2-1124-13B-Instruct-4bit'}

# class -> [(category number, how many routines to keep; None = all)]
CLASSES = {
    'job':    [(1, None), (8, None), (7, None), (2, 6), (3, 7), (4, 8)],      # 6+7+6+6+7+8 = 40
    'load':   [(5, None), (6, None), (16, None), (23, None)],                 # 10+11+9+10 = 40
    'cancel': [(17, 9), (20, None), (21, None), (18, 10), (19, None)],        # 9+7+8+10+6 = 40
}
ROSTER = 'Patient one is Bob. Patient two is Harold. Patient three is John. Patient four is Alice.'
SPEND = os.path.join(HERE, 'results', 'spend.json')


def tasks():
    out = []
    for klass, cats in CLASSES.items():
        n0 = len(out)
        for no, keep in cats:
            d = json.load(open(os.path.join(HERE, 'scenarios', 'versionB', 'scenario%d.json' % no)))
            for r in d[:keep] if keep else d:
                r['_no'], r['_class'] = no, klass
                out.append(r)
        assert len(out) - n0 == 40, (klass, len(out) - n0)
    return out


def build_prompt(notes):
    p = LN.PROMPT.format(drugs=', '.join(LN.DRUGS), notes='\n'.join(f'- {n}' for n in notes) or '- (nothing)')
    q = p.replace('Patients: one, two, three, four.', 'Patients: one, two, three, four. ' + ROSTER, 1)
    assert ROSTER in q
    return q


def json_objects(text):
    """Every balanced {...} in the text that parses, in order."""
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.S)
    out, i = [], text.find('{')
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
                out.append(json.loads(text[i:end + 1]))
                i = text.find('{', end + 1)
                continue
            except Exception:
                pass
        i = text.find('{', i + 1)
    return out


def first_json(text):
    """The answer: the LAST object with an "orders" list (a model that reasons first quotes fragments before it).
    Ollama's format:json would return it bare; here it may come after words or inside a code fence."""
    objs = [o for o in json_objects(text) if isinstance(o, dict) and isinstance(o.get('orders'), list)]
    return json.dumps(objs[-1]) if objs else ''


def has_answer(text):
    return bool(first_json(text))


def parse_keep_repeats(text):
    """Her parse() without the line that drops a batch identical to an earlier one."""
    try:
        data = json.loads(text)
    except Exception:
        return []
    items = data.get('orders', []) if isinstance(data, dict) else data
    out = []
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        drugs = it.get('drug', [])
        if not isinstance(drugs, list):
            continue
        p = str(it.get('patient', '')).lower().strip()
        d = [str(x).lower().strip().replace(' ', '_').replace('_potion', '') for x in drugs]
        if p in LN.PATIENTS and all(x in LN.DRUGS for x in d):
            out.append((p, d))
    return out


NAMES = {'bob': 'one', 'harold': 'two', 'john': 'three', 'alice': 'four', '1': 'one', '2': 'two', '3': 'three', '4': 'four'}


def names_to_beds(text):
    """Ours, not hers: a model that answers "Bob" or "patient one" instead of "one" is read as bed one."""
    try:
        data = json.loads(text)
    except Exception:
        return text
    items = data.get('orders', []) if isinstance(data, dict) else data
    for it in items if isinstance(items, list) else []:
        if isinstance(it, dict):
            p = re.sub(r'^patient\s+', '', str(it.get('patient', '')).lower().strip())
            it['patient'] = NAMES.get(p, p)
    return json.dumps(data)


def notes_of(sc, memory):
    if memory == 'naive':
        return [e[3] for e in sc['orders']]
    entries = []
    for kind, patient, drug, text in sc['orders']:
        if kind == 'cancel':
            # one cancellation takes back one order (the most recent matching one). demo.Memory deletes every
            # matching entry, which disagrees with her answer key in 9 of the 10 cancel_with_duplicates tasks.
            idx = [i for i, e in enumerate(entries) if e[0] == 'order' and (e[1], e[2]) == (patient, drug)]
            if idx:
                entries.pop(idx[-1])
        else:
            entries.append((kind, patient, drug, text))
    return [e[3] for e in entries]


def score(pred, expected):
    got = [(b[0], i) for b in pred or [] for i in b[1]]
    want = [(b[0], i) for b in expected for i in b[1]]
    ok = sum(p in want for p in got)
    return dict(exact=pred == expected, precision=ok / len(got) if got else 0, recall=ok / len(want) if want else 0)


def spent():
    try:
        return json.load(open(SPEND))
    except Exception:
        return {'total': 0.0, 'runs': []}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True); ap.add_argument('--memory', default='naive')
    ap.add_argument('--cap', type=float, default=0.0, help='stop when all paid runs together reach this many dollars')
    ap.add_argument('--pilot', type=int, default=5); ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--threads', type=int, default=4); ap.add_argument('--max_tokens', type=int, default=500)
    ap.add_argument('--retry', type=int, default=1); ap.add_argument('--retry_tokens', type=int, default=2000)
    ap.add_argument('--outdir', default='results2')
    a = ap.parse_args()
    mid = MODELS[a.model]; paid = not mid.startswith('mlx/')
    ts = tasks()
    if a.memory == 'rewrite':
        ts = [t for t in ts if t['_class'] == 'cancel']
    if a.limit:
        ts = ts[:a.limit]
    before = spent()['total']
    state = {'stop': False}

    def one(sc):
        notes = notes_of(sc, a.memory)
        expected = [(p, list(x)) for p, x in sc['expected']]
        row = dict(id=sc['id'], no=sc['_no'], category=sc['category'], klass=sc['_class'], model=a.model,
                   memory=a.memory, n_msgs=len(sc['orders']), expected=expected)
        if paid and a.cap and (state['stop'] or before + nurse.usage['cost'] >= a.cap):
            state['stop'] = True
            row.update(error='budget', pred=None, raw='', exact=False, exact_keep_repeats=False, exact_lenient=False, used_names=False, precision=0, recall=0, latency=0)
            return row
        t = time.time()
        raw = nurse.complete(build_prompt(notes), mid, max_tokens=a.max_tokens)
        retried = False
        if a.retry and not has_answer(raw):
            # same prompt plus a newline (a new cache key), four times the room: answers cut before the JSON
            raw2 = nurse.complete(build_prompt(notes) + '\n', mid, max_tokens=a.retry_tokens)
            if raw2:
                raw, retried = raw2, True
        js = first_json(raw)
        pred = [(p, d) for p, d in LN.parse(js) if d] if raw else None
        pred2 = [(p, d) for p, d in parse_keep_repeats(js) if d] if raw else None
        pred3 = [(p, d) for p, d in parse_keep_repeats(names_to_beds(js)) if d] if raw else None
        row.update(error=None if raw else 'no answer', pred=pred, raw=raw, retried=retried, has_json=bool(js), latency=round(time.time() - t, 2),
                   exact_keep_repeats=pred2 == expected, exact_lenient=pred3 == expected,
                   used_names=bool(raw) and pred3 != pred2)
        row.update(score(pred, expected) if pred is not None else dict(exact=False, precision=0, recall=0))
        return row

    rows = []
    if paid and a.cap and a.pilot and len(ts) > a.pilot:
        rows = [one(t) for t in ts[:a.pilot]]
        per = nurse.usage['cost'] / max(1, nurse.usage['calls']) if nurse.usage['calls'] else 0.0
        est = per * (len(ts) - a.pilot)
        print('pilot %s %s: %d new calls, $%.5f per call, estimate for the rest $%.4f, spent so far $%.4f, cap $%.3f' % (
            a.model, a.memory, nurse.usage['calls'], per, est, before + nurse.usage['cost'], a.cap), flush=True)
        if before + nurse.usage['cost'] + est > a.cap:
            print('SKIP %s %s: would pass the cap' % (a.model, a.memory), flush=True)
            s = spent(); s['total'] += nurse.usage['cost']
            s['runs'].append(dict(model=a.model, memory=a.memory, calls=nurse.usage['calls'], cost=nurse.usage['cost'], note='pilot only, skipped'))
            json.dump(s, open(SPEND, 'w'), indent=1)
            return
        ts = ts[a.pilot:]
    t0 = time.time()
    with ThreadPoolExecutor(a.threads) as ex:
        rows += list(ex.map(one, ts))
    os.makedirs(os.path.join(HERE, a.outdir), exist_ok=True)
    out = os.path.join(HERE, a.outdir, '%s_%s.jsonl' % (a.model, a.memory))
    with open(out, 'w') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    if paid:
        s = spent(); s['total'] += nurse.usage['cost']
        s['runs'].append(dict(model=a.model, memory=a.memory, calls=nurse.usage['calls'], cost=nurse.usage['cost']))
        json.dump(s, open(SPEND, 'w'), indent=1)
    by = collections.defaultdict(list)
    for r in rows:
        by[r['klass']].append(r)
    print('%s %s: ' % (a.model, a.memory) + ' | '.join('%s exact %d/%d' % (k, sum(r['exact'] for r in v), len(v)) for k, v in by.items())
          + ' | no answer %d, budget %d | new calls %d, $%.4f, %.0fs' % (
              sum(1 for r in rows if r['error'] == 'no answer'), sum(1 for r in rows if r['error'] == 'budget'),
              nurse.usage['calls'], nurse.usage['cost'], time.time() - t0), flush=True)


main()
