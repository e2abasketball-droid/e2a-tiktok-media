#!/usr/bin/env python3
"""E2A COACHING LAB 001 - E2ACinematic props (9:16) on the 3D plates of _gen-cl-plates.py (plates timeline = edit timeline).
Editorial titles only on the teaching beats (MISSED ADVANTAGE, E2A COACHING LAB / DRILL 001, SETUP, COACH 3 THINGS, the three
coaching points 1/3 2/3 3/3, PROGRESSION, 2 v 1, SAVE THIS...), IF/THEN chips for the read, discreet 2026 logo on the title and
the CTA. E2A Minimal White subtitles from the REAL STT words (the CTA words are on the title, not repeated in the subtitles).
  python3 tactical/episodes/coachinglab/cl001/_gen-cl-cinematic.py --out /tmp/cl/props-master.json [--nosubs]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cl_edit as ED  # noqa: E402

GOLD, NAVY, WHITE, CORAL, BLUE = '#C9A24D', '#0B1C3D', '#FFFFFF', '#FF6B57', '#8DB2F0'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
LOGO = 'brand/e2a-logo-2026.png'
r3 = lambda x: round(x, 3)
W = ED.wt
Y = 120


def subtext(t):
    return (t.replace('three-on-two', '3-on-2').replace('two-on-one', '2-on-1').replace('’', "'"))


SPLIT_BEFORE = ('in', 'to', 'against', 'until', 'so', 'attack', 'sprints')


def groups(words, max_words=6):
    """clauses (. ? , or a pause > 0.45 s); a clause longer than max_words splits before a function word (1-2 line groups)"""
    clauses, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or w['text'][-1] in '.?!,' or nxt['start'] - w['end'] > 0.45:
            clauses.append(cur)
            cur = []
    out = []
    for c in clauses:
        if len(c) > max_words:
            k = next((j for j in range(2, len(c) - 1) if c[j]['text'].lower() in SPLIT_BEFORE), len(c) // 2)
            out += [c[:k], c[k:]]
        else:
            out.append(c)
    res = [{'from': r3(g[0]['start'] - 0.05), 'to': r3(g[-1]['end'] + 0.3), 'text': subtext(' '.join(x['text'] for x in g))} for g in out]
    for a, b in zip(res, res[1:]):
        a['to'] = min(a['to'], b['from'])
    return res


def build(meta, plates, nosubs=False):
    DUR = r3(ED.DUR)
    M = {m['id']: m for m in meta['map']}
    E = lambda i: tuple(M[i]['edit'])
    segs = [{'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0},
             'grade': 0.02} for m in meta['map']]
    assert abs(segs[-1]['to'] - DUR) < 0.01
    T, C, ST = [], [], []

    def title(a, b, lines, accent=(), size=104, kicker=None, color=None, y=Y):
        T.append({'from': r3(a), 'to': r3(b), 'lines': list(lines), 'accent': list(accent), 'y': y, 'size': size,
                  **({'kicker': kicker} if kicker else {}), **({'accentColor': color} if color else {})})

    def chip(a, b, text, index=None, y=1290, size=40):
        C.append({'from': r3(a), 'to': r3(b), 'text': text, 'y': y, 'size': size, 'plate': True, **({'index': index} if index else {})})
    KICK = 'E2A COACHING LAB'
    title(E('h2')[0], E('h3')[1] - 0.25, ['MISSED', 'ADVANTAGE'], [1], 112, color=CORAL)
    title(E('st')[0] + 0.1, W('three', 1) - 0.15, ['DRILL 001', 'CONTINUOUS 3v2'], [1], 100, KICK)
    ST.append({'from': r3(E('st')[0] + 0.1), 'to': r3(W('three', 1) - 0.15), 'src': LOGO, 'x': 450, 'y': 1180, 'w': 180})
    title(W('three', 1) - 0.1, E('st')[1] - 0.05, ['3 OFFENSE', '2 DEFENSE'], [1], 92, 'SETUP', color=BLUE)
    title(E('ln')[0] + 0.05, E('ln')[1] - 0.1, ['FILL', '3 LANES'], [1], 92, 'SETUP')
    title(E('k0')[0] + 0.05, E('k0')[1] - 0.02, ['COACH', '3 THINGS'], [1], 112, KICK)
    title(E('k1')[0], E('k1')[1] - 0.05, ['SPACING'], [0], 112, '1 / 3')
    title(E('k2')[0], E('k2')[1] - 0.05, ['FIX THE', 'DEFENDER'], [1], 104, '2 / 3')
    title(E('k3')[0], E('k3')[1] - 0.05, ['READ', 'AND REACT'], [1], 104, '3 / 3')
    chip(W('if', 1) - 0.1, W('if', 2) - 0.2, 'RIM PROTECTED  >  SHOOT', 'IF')
    chip(W('if', 2) - 0.1, E('k3')[1] - 0.05, 'HE JUMPS OUT  >  EXTRA PASS', 'IF')
    title(E('p1')[0], W('now', 2) - 0.1, ['MAKE IT', 'CONTINUOUS'], [1], 100, 'PROGRESSION')
    title(W('now', 2) - 0.1, E('q')[1] - 0.05, ['2 v 1', 'SAME READ'], [1], 112, 'PROGRESSION')
    t_save = W('save') - 0.1
    title(t_save, DUR + 0.3, ['SAVE THIS', 'FOR YOUR NEXT PRACTICE'], [1], 92, KICK)
    ST.append({'from': r3(t_save + 0.2), 'to': r3(DUR + 0.5), 'src': LOGO, 'x': 430, 'y': 1440, 'w': 220})
    words = [w for w in ED.edit_words() if w['start'] < t_save]
    S = [] if nosubs else [dict(g, contrast=True) for g in groups(words)]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': T, 'trails': [], 'marks': [], 'chips': C,
            'bars': [], 'stamps': ST, 'phases': [], 'clocks': [], 'badges': [], 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 1450, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/cl/plates-meta.json')
    ap.add_argument('--plates', default='cl/plates.mp4')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    meta = json.load(open(a.meta))
    p = build(meta, a.plates, a.nosubs)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles', len(p['chips']), 'chips')
    for t in p['titles']:
        print(f"  T {t['from']:6.2f}-{t['to']:6.2f} {' / '.join(t['lines'])}")
    for c in p['chips']:
        print(f"  C {c['from']:6.2f}-{c['to']:6.2f} {c['text']}")
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
