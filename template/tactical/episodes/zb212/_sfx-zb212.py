#!/usr/bin/env python3
"""ZONE BREAKER sound design (SOUND DESIGN SYSTEM v1, CLAUDE.md rule 12): builds public/zb212/{v}/events.json from the
212-{A,B,C} templates (produccion/sound-design/templates/) with every event anchored to the EDIT (props of the version's
generator: shot cuts, score/ring/route items) or to a real spoken word. Designs differ per version (template notes).
  python3 tactical/episodes/zb212/_sfx-zb212.py a|b|c /tmp/zb/props-a.json   (run from template/)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..')); R = os.path.dirname(T)
v, props = sys.argv[1], json.load(open(sys.argv[2]))['episode']
S = {s['id']: s for s in props['shots']}
W = json.load(open(os.path.join(D, f'zb212{v}.words.json')))
cut = lambda sid: S[sid]['at']
end = lambda sid: round(S[sid]['at'] + S[sid]['remap'][-1][0], 3)


def item(sid, typ, key=None, val=None, src='screen', k=0):
    xs = [o for o in S[sid][src] if o['type'] == typ and (key is None or o.get(key) == val)]
    return round(S[sid]['at'] + xs[k]['from'], 3)


def word(text, k=0):
    xs = [w for w in W if w['text'].lower().strip('.,?!') == text]
    return xs[k]['start']


tpl = json.load(open(os.path.join(R, 'produccion', 'sound-design', 'templates', f'212-{v.upper()}.events.template.json')))
if v == 'a':
    T_ = {'hook': round(W[0]['start'] - 0.02, 3), 'screener': item('s4', 'ring', 'player', 'O5', 'ov3'),
          'route': round(item('s3', 'route', 'player', 'O3', 'ov3') + 0.5, 3), 'pin': item('s4', 'ring', 'player', 'X4', 'ov3'),
          'skip': end('s5'), 'read2': cut('s7'), 'finish': item('s6', 'score')}
    extra = [{'id': 'finish2', 'type': 'MUSICAL_RESOLUTION', 'sound': 'resolve_hit_d', 't': item('s8', 'score'), 'priority': 2, 'gain_db': -2,
              'visual': '+2 inside finish'}]
elif v == 'b':
    T_ = {'hook': W[0]['start'], 'way1': item('s1', 'chip', 'text', '+3'), 'way2': item('s1', 'chip', 'text', '+2'), 'defender': round(cut('s5') + 0.05, 3),
          'freeze': cut('s5'), 'compare': cut('close'), 'res1': item('s5', 'score'), 'res2': item('s6', 'score')}
    extra = []
else:
    T_ = {'space': word('blind'), 'map1': item('s2', 'ring', 'player', 'X4', 'ov3'), 'map2': item('s3', 'ring', 'player', 'O5', 'ov3'),
          'cover': cut('s5'), 'build': item('s4', 'score'), 'inside': item('s5', 'ring', 'player', 'O5', 'ov3', 1) if False else
          round(S['s5']['at'] + [o for o in S['s5']['ov3'] if o['type'] == 'ring' and o['player'] == 'O5'][0]['from'], 3),
          'final': item('close', 'chip', 'text', '3 · ATTACK THE SPACE')}
    extra = []
ev = []
for e in tpl['events']:
    if v == 'a' and e['id'] == 'route':
        continue          # density: 7 events in 27 s (the route draw is already carried by the voice)
    e = {k: x for k, x in e.items() if k not in ('todo', 'at_word', 'at_phrase', 'enabled')}
    e['t'] = T_[e['id']]
    if v == 'b' and e['id'] == 'res2':
        e['gain_db'] = -2
    if v == 'a' and e['id'] in ('screener', 'finish', 'read2'):
        e['gain_db'] = -3          # gate G3 margin (click) / G5b pile-up (finish + rewind 0.27 s apart)
    if v == 'c' and e['id'] == 'cover':
        continue                   # gate G10: the riser resolves 0.18 s before this swell on the same cut
    ev.append(e)
ev += extra
out = {**{k: x for k, x in tpl.items() if k != 'events'}, 'voice': os.path.join(T, f'public/zb212/{v}/voice.proc.wav'),
       'words': os.path.join(D, f'zb212{v}.words.json'), 'library': os.path.join(T, 'public/sfx/e2a/library.json'),
       'duration': round(props['words'][-1]['end'] + props['tail'], 3), 'events': sorted(ev, key=lambda e: e['t'])}
json.dump(out, open(os.path.join(T, f'public/zb212/{v}/events.json'), 'w'), indent=1)
print(v, [(e['id'], e['t']) for e in out['events']])
