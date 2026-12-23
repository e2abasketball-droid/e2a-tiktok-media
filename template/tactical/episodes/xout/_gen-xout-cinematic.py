#!/usr/bin/env python3
"""THE X-OUT - E2ACinematic props (9:16), Twirl / Veer V2 edit architecture, 100% original 3D (no third-party footage).

Acts: I hook (the low man stops the layup, the skip, the corner three: WHOSE FAULT?) -> II the dialogue (look at the wing
defender; leave his man?) -> III THE X-OUT title over the two crossing paths -> IV rewind: you on the corner shooter, the
baseline drive, two shooters, where does he stand, the sink, the pass, the corner, the wing, SEE THE X? -> V game speed
(corner / wing / already there) -> VI quiz from the driver's side (A rim / B corner / C wing) + COMMENT A, B OR C + logo.
White minimal subtitles (subsV4). ONE SCREEN ONE FOCUS.

modes: public (main reel) | trial (same edit, different opening title + hook chip; the trial-variant pass is applied after)
  python3 tactical/episodes/xout/_gen-xout-cinematic.py --out /tmp/xo/props.json --mode public --meta /tmp/xo/plates-meta.json --plates xout/plates.mp4
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xout_edit as XE  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY, WHITE, RED = '#C9A24D', '#0B1C3D', '#FFFFFF', '#E5484D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)

GROUPS = ['I stopped the layup!', 'So how is that corner three on me?', "Nobody's blaming you.", 'Look at your teammate on the wing.',
          "Hold on, he's supposed to leave his man?", 'Yep.', "That's the X-out.", 'Rewind.', 'You start on the corner shooter.',
          'The drive gets past us on the baseline,', 'so you slide over and stop the ball.', 'Now your wing defender', 'is guarding two shooters.',
          'So where does he stand?', 'Right in the middle of them?', 'Exactly.', 'He sinks while the driver still has the ball.',
          'The second that pass is thrown,', 'he flies to the corner.', 'And I pick up his man?', 'You got it.', 'Call it out and sprint to the wing.',
          "Don't wait for the catch.", 'Move while the ball is in the air.', 'See the X?', 'Now at game speed.', 'Corner.', 'Wing.', 'Already there.',
          'Now flip it.', "You're the driver,", 'and the low man steps up.', "What's your read?", 'Comment A, B or C.']


def subs(skip):
    out, i = [], 0
    W = XE.WORDS
    for g in GROUPS:
        n = len(g.split())
        ws = W[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        s0, s1 = XE.edit_t(ws[0]['start']), XE.edit_t(ws[-1]['end'], ws[-1]['start'])
        out.append({'from': r3(s0 - 0.06), 'to': r3(s1 + 0.3), 'text': g})
    assert i == len(W), (i, len(W))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(a <= s['from'] < b for a, b in skip)]


def build(meta, plates, mode='public'):
    DUR = XE.DUR
    wt = XE.wt
    segs = [{'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
            for m in meta['map']]
    # clean wipes on the act changes (no black / blue reset): rewind into the dialogue, the title, the rewind, game speed, the quiz
    for s in segs:
        if s['from'] in (6.85, 16.2, 44.15, 50.6):
            s['enter'] = {'mode': 'left' if s['from'] != 44.15 else 'right', 'dur': 0.24, 'line': GOLD}
    under = []
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0:
            pv = segs[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            under.append(dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True}))
            under[-1].pop('enter', None)
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))
    titles, chips, stamps, skip = [], [], [], []
    # I hook question
    titles.append({'from': r3(wt('so') - 0.1), 'to': 6.85, 'lines': ['WHOSE FAULT?'], 'accent': [0], 'y': 170, 'size': 112})
    if mode == 'trial':
        titles.append({'from': 0.0, 'to': r3(wt('so') - 0.1), 'kicker': 'BASKETBALL IQ', 'lines': ['HELP DEFENSE'], 'accent': [0], 'y': 170, 'size': 100})
    # III THE X-OUT
    tx = wt('x-out')
    titles.append({'from': r3(tx - 0.15), 'to': 16.2, 'kicker': 'E2A BASKETBALL · DEFENSE', 'lines': ['THE', 'X-OUT'], 'accent': [1], 'y': 170, 'size': 124})
    skip.append((tx - 0.3, 16.2))
    # IV key words
    titles.append({'from': r3(wt('two') - 0.1), 'to': 27.55, 'lines': ['TWO SHOOTERS.'], 'accent': [0], 'y': 170, 'size': 104})
    titles.append({'from': r3(wt('sinks') - 0.1), 'to': 32.55, 'lines': ['SINK EARLY.'], 'accent': [0], 'y': 170, 'size': 104})
    titles.append({'from': r3(wt('move') - 0.1), 'to': r3(wt('see') - 0.05), 'lines': ['BALL IN THE AIR.'], 'accent': [0], 'y': 170, 'size': 100})
    titles.append({'from': r3(wt('see') - 0.05), 'to': 44.15, 'lines': ['SEE THE X?'], 'accent': [0], 'y': 170, 'size': 124})
    skip.append((wt('see') - 0.2, 44.15))
    titles.append({'from': 44.2, 'to': r3(wt('corner', 4) - 0.1), 'lines': ['GAME SPEED.'], 'accent': [0], 'y': 170, 'size': 104})
    # VI quiz
    tr = wt('read')
    titles.append({'from': r3(tr - 0.2), 'to': r3(wt('comment') - 0.05), 'kicker': 'NOW FLIP IT', 'lines': ["WHAT'S YOUR", 'READ?'], 'accent': [1], 'y': 170, 'size': 104})
    for k, (idx, txt) in enumerate((('A', 'FINISH AT THE RIM'), ('B', 'SKIP TO THE CORNER'), ('C', 'HIT THE WING'))):
        chips.append({'from': r3(tr - 0.4 + 0.35 * k), 'to': DUR, 'index': idx, 'text': txt, 'y': 1110 + 92 * k, 'size': 36, 'plate': True})
    tc = wt('comment')
    titles.append({'from': r3(tc - 0.05), 'to': DUR, 'kicker': 'E2A BASKETBALL', 'lines': ['COMMENT', 'A, B OR C'], 'accent': [1], 'y': 170, 'size': 110})
    skip.append((tc - 0.2, DUR))
    stamps.append({'from': r3(tc + 0.2), 'to': DUR, 'src': BRAND, 'x': 440, 'y': 1420, 'w': 200})
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(skip), 'titles': titles, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': stamps, 'theme': THEME, 'previewTag': None, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/xo/plates-meta.json')
    ap.add_argument('--plates', default='xout/plates.mp4')
    ap.add_argument('--mode', default='public', choices=['public', 'trial'])
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.mode)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
