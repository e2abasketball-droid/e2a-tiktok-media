#!/usr/bin/env python3
"""THE LAST MAN · ONE DEFENDER. TWO SHOOTERS. V001 - E2ACinematic props (9:16) on the plates of _gen-lm-plates.py.
Owner Master Prompt V001 §8: hook "ONE DEFENDER." white + "TWO SHOOTERS." gold; role labels live on the players in 3D
(LOW MAN, SPLIT TWO, TOO EARLY, OPEN WING, WING / CORNER); top text only where it marks the structure: the reset to the same
moment (chip), the recap HELP / READ / RECOVER pulsed one at a time on the real-speed replay, then the three together with the
discreet CTA "FOLLOW FOR MORE EUROPEAN BASKETBALL". E2A Minimal White Subtitles from the REAL STT words of take B, grouped by
meaning. Wipes: coral into the mistake, gold back to the common state.
  python3 tactical/episodes/lastman/_gen-lm-cinematic.py --out /tmp/lm/props-master.json [--nosubs]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lm_edit as ED  # noqa: E402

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

    def title(a, b, lines, accent=(), size=SZ):
        T.append({'from': r3(a), 'to': r3(b), 'lines': list(lines), 'accent': list(accent), 'y': Y, 'size': size})
    title(0.0, W('two') - 0.05, ['ONE DEFENDER.'], [], 112)
    title(W('two') - 0.05, E('h1')[1] - 0.1, ['ONE DEFENDER.', 'TWO SHOOTERS.'], [1], 104)
    rp0 = E('rp')[0]
    rp_play0 = M['rp']['remap'][0][1]
    pt = lambda play_t: rp0 + (play_t - rp_play0)            # real speed shot
    from lm_lib import M as MK  # noqa: E402
    R = MK['R']
    title(pt(R['LOWMAN_HELP']) - 0.1, pt(R['kick']) - 0.15, ['HELP'], [0], 120)
    title(pt(R['kick']) - 0.15, pt(R['CLOSEOUT_SET']) - 0.2, ['READ'], [0], 120)
    title(pt(R['CLOSEOUT_SET']) - 0.2, E('rp')[1], ['RECOVER'], [0], 120)
    title(E('end')[0], DUR - 0.05, ['HELP · READ', '· RECOVER'], [0, 1], 96)
    chips = [{'from': r3(E('r1')[0] + 0.15), 'to': r3(E('r1')[0] + 1.9), 'text': 'SAME MOMENT. NO GUESS.', 'y': 340, 'size': 38, 'plate': True},
             {'from': r3(E('end')[0] + 0.3), 'to': r3(DUR - 0.05), 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1430, 'size': 36,
              'plate': True}]
    S = [] if nosubs else groups(ED.edit_words(), maxw=6)
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': T, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': [], 'badges': [], 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/lm/plates-meta.json')
    ap.add_argument('--plates', default='lm/plates.mp4')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.nosubs)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
    for t in p['titles']:
        print(f"  T {t['from']:6.2f}-{t['to']:6.2f} {' / '.join(t['lines'])}")
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
