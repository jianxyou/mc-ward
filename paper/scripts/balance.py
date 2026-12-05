"""Prints the OpenRouter credit balance (the key is read from the file and never printed)."""
import json, os, sys, time, urllib.request
KEY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '.openrouter_key')
key = open(KEY).read().strip()
req = urllib.request.Request('https://openrouter.ai/api/v1/credits', headers={'Authorization': 'Bearer ' + key})
d = json.loads(urllib.request.urlopen(req, timeout=30).read())['data']
bal = d['total_credits'] - d['total_usage']
line = '%s balance $%.3f (credits %.2f, used %.3f)' % (time.strftime('%H:%M'), bal, d['total_credits'], d['total_usage'])
print(line)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'balance_log.txt'), 'a') as f:
    f.write(line + '\n')
if len(sys.argv) > 1 and bal < float(sys.argv[1]):
    sys.exit(3)
