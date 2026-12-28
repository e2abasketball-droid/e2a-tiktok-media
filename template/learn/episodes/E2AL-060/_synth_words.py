# DEV ONLY: synthetic fit words (estimated timing) so the edit can be built before the take exists. Overwritten by _voice.py.
import json, sys, re, importlib.util
D = 'learn/episodes/E2AL-060'
spec = importlib.util.spec_from_file_location('v', f'{D}/_voice.py'); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
lines = json.load(open(f'{D}/script.json'))['lines']
t = v.LEAD; fit = []
for k, (tag, text) in enumerate(lines):
    ws = text.split()
    for j, w in enumerate(ws):
        d = 0.13 + 0.052 * len(re.sub('[^A-Za-z0-9]', '', w))
        fit.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3), 'line': k})
        t += d + (0.28 if w[-1] in '.?:!' else 0.12 if w[-1] == ',' else 0.04)
        if (k, w) in v.MID: t += v.MID[(k, w)]
    t += 0.18 + v.PAUSES.get(k, 0)
json.dump(fit, open(f'{D}/e2al060.fit.words.json', 'w'))
print('synthetic voice end', round(fit[-1]['end'], 1))
