#!/usr/bin/env python3
"""THE LAST MAN V002 - E2ACinematic props (9:16) on the plates of v2/_gen-lm2-plates.py (owner Master Revision Prompt V002).
Hook (§2): BASKETBALL IQ TEST on frame 0, then ONE DEFENDER. / TWO SHOOTERS. (gold) on the words, then WHAT'S YOUR MOVE?; the
narrator's challenge line is only in the subtitles and the titled words are NOT repeated in the subtitles (no top/bottom
duplicate). Reset chip SAME SITUATION · READ THE PASS. Recap during the real-speed replay: one word per event in the role colour
(HELP cyan = low man, READ gold = the split defender, RECOVER white = both), then HELP · READ · RECOVER small + discreet CTA.
Subtitles: E2A Minimal White from the REAL STT words of the V002 take, opt-in firmer soft shadow (contrast) for the light floor.
  python3 tactical/episodes/lastman/v2/_gen-lm2-cinematic.py --out /tmp/lm2/props-master.json [--nosubs]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lm2_edit as ED  # noqa: E402

GOLD, NAVY, CORAL = '#C9A24D', '#0B1C3D', '#E5483A'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
W = ED.wt
WIPES = {'w1': ('left', CORAL), 'r1': ('right', GOLD)}
Y, SZ = 120, 104
WEAK = ('to', 'the', 'and', 'a', 'for', 'is', 'how', 'do', 'are', 'as')


def groups(words, maxw=6):
    out, cur = [], []
    for w in words:
        cur.append(w)
        weak = w['text'].lower().strip('.,?!') in WEAK
        if w['text'][-1] in '.,?!:' or (len(cur) >= maxw and not weak):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    fixed = []
    for g in out:
        if fixed and len(fixed[-1]) <= 2 and g[0]['start'] - fixed[-1][-1]['end'] < 0.3 and len(fixed[-1]) + len(g) <= 5:
            fixed[-1] = fixed[-1] + g
        else:
            fixed.append(g)
    res = [{'from': r3(g[0]['start'] - 0.05), 'to': r3(g[-1]['end'] + 0.3), 'text': ' '.join(w['text'] for w in g).replace('’', "'")}
           for g in fixed]
    for a, b in zip(res, res[1:]):
        a['to'] = min(a['to'], b['from'])
    return res


# semantic subtitle groups (owner V002 §6): a new group starts at these words (text, occurrence)
STARTS = [('Don\'t', 1), ('a', 1), ('if', 1), ('When', 1), ('the', 1), ('to', 1), ('Now', 1), ("He's", 1), ('Guess', 1), ('and', 1),
          ('Instead,', 1), ('Make', 1), ('As', 1), ('close', 1), ('At', 1), ('the', 10), ('Both', 1), ("That's", 1)]


def sem_groups(words):
    seen, out, cur = {}, [], []
    marks = set(STARTS)
    for w in words:
        k = w['text']
        seen[k] = seen.get(k, 0) + 1
        if (k, seen[k]) in marks and cur:
            out.append(cur)
            cur = []
        cur.append(w)
    out.append(cur)
    res = [{'from': r3(g[0]['start'] - 0.05), 'to': r3(g[-1]['end'] + 0.3), 'text': ' '.join(x['text'] for x in g)} for g in out]
    for a, b in zip(res, res[1:]):
        a['to'] = min(a['to'], b['from'])
    return res


def build(meta, plates, nosubs=False):
    DUR = r3(ED.DUR)
    M = {m['id']: m for m in meta['map']}
    E = lambda i: M[i]['edit']
    segs = []
    for m in meta['map']:
        a, b = E(m['id'])
        s = {'type': 'plate', 'from': a, 'to': b, 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
        if m['id'] in WIPES:
            s['enter'] = {'mode': WIPES[m['id']][0], 'dur': 0.2, 'line': WIPES[m['id']][1]}
        segs.append(s)
    under = []
    for k, sg in enumerate(segs):
        if sg.get('enter') and k > 0:
            pv = segs[k - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            u = dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True})
            u.pop('enter', None)
            under.append(u)
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))

    T = []
    KICK = 'BASKETBALL IQ TEST'

    def title(a, b, lines, accent=(), size=SZ, kicker=None, color=None, y=Y):
        T.append({'from': r3(a), 'to': r3(b), 'lines': list(lines), 'accent': list(accent), 'y': y, 'size': size,
                  **({'kicker': kicker} if kicker else {}), **({'accentColor': color} if color else {})})
    t_one, t_two, t_what = W('one') - 0.05, W('two') - 0.05, W("what's") - 0.05
    title(-0.4, t_one, ['BASKETBALL', 'IQ TEST'], [1], 124)   # fully on at frame 0 (no fade-in)
    title(t_one, t_two, ['ONE DEFENDER.'], [], 112, KICK)
    title(t_two, t_what, ['ONE DEFENDER.', 'TWO SHOOTERS.'], [1], 104, KICK)
    title(t_what, E('h1')[1] - 0.08, ["WHAT'S", 'YOUR MOVE?'], [1], 112, KICK)
    rp0 = E('rp')[0]
    rm = M['rp']['remap']
    sp = (rm[-1][1] - rm[0][1]) / (rm[-1][0] - rm[0][0])
    pt = lambda play_t: rp0 + (play_t - rm[0][1]) / sp
    from lm2_lib import M as MK  # noqa: E402
    R = MK['R']
    title(pt(R['LOWMAN_HELP']) - 0.1, pt(R['kick']) - 0.15, ['HELP'], [0], 124, color='#5FD3E6')
    title(pt(R['kick']) - 0.15, pt(R['CLOSEOUT_SET']) - 0.25, ['READ'], [0], 124)
    title(pt(R['CLOSEOUT_SET']) - 0.25, E('rp')[1], ['RECOVER'], [], 124)
    title(E('end')[0], DUR - 0.05, ['HELP · READ · RECOVER'], [], 84)
    chips = [{'from': r3(E('r1')[0] + 0.1), 'to': r3(E('r1')[1] + 0.9), 'text': 'SAME SITUATION · READ THE PASS', 'y': 360, 'size': 36, 'plate': True},
             {'from': r3(W('one', 2, end=True) + 0.15), 'to': r3(DUR - 0.05), 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1500, 'size': 34,
              'plate': True}]
    hook_titled = (t_one, E('h1')[1])
    words = [w for w in ED.edit_words() if not (hook_titled[0] <= w['start'] < hook_titled[1])]
    S = [] if nosubs else [dict(g, contrast=True) for g in sem_groups(words)]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': T, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': [], 'badges': [], 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 1450, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/lm2/plates-meta.json')
    ap.add_argument('--plates', default='lm2/plates.mp4')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.nosubs)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
    for t in p['titles']:
        print(f"  T {t['from']:6.2f}-{t['to']:6.2f} {' / '.join(t['lines'])}")
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
