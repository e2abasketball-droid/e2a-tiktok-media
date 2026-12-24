#!/usr/bin/env python3
"""E2AL-016 on the Graphics Engine bridge: a Learn reuses one play in several chapters to teach a DIFFERENT point (the narration
names it), so the lint 'replay' rule (meant for reels: what comes again must say REPLAY) does not apply. This writes shot.again =
the chapter reason on every shot whose play was already shown earlier in the episode. Usage: mark_again.py <edit.json>"""
import json, sys
p = sys.argv[1]
e = json.load(open(p))
seen, n = set(), 0
for s in e['shots']:
    pid = (s.get('play') or {}).get('id') if isinstance(s.get('play'), dict) else s.get('play')
    if pid in seen and not s.get('again'):
        s['again'] = 'E2A Learn: the same play is shown again to teach another point of the lesson (named by the narration); not a replay of an attack'
        n += 1
    seen.add(pid)
json.dump(e, open(p, 'w'))
print('again marked on', n, 'shots')
