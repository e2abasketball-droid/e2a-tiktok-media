#!/usr/bin/env python3
"""THE X-OUT V2 - E2ACinematic props (9:16, 43.7 s). Hook A (owner choice) in the master; hooks B / C only as internal
previews (--hook B|C replaces the opening voice line in the hook comparison, never in the master).
Acts: hook (correct help, late weak side, open three) -> "Because the rotation wasn't finished. This is the X-Out." (the X
from the real routes) -> low man / abandoned corner -> two shooters -> rewind: sink early -> ball in the air (both rotations,
slow) -> the X from above -> replay at the release -> game speed -> quiz (finish / corner / wing) -> short close (1.9 s).
White minimal subtitles, titles only for key moments, ONE SCREEN ONE FOCUS.
  python3 tactical/episodes/xout/v2/_gen-xout2-cinematic.py --out /tmp/xo2/props.json --meta /tmp/xo2/plates-meta.json --plates xout/plates-v2.mp4
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xout2_edit as XE  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
GROUPS = ['You stopped the layup.', 'So why did they get', 'a wide-open three?', "Because the rotation wasn't finished.", 'This is the X-Out.',
          'Watch the low man.', 'He leaves the corner', 'to stop the baseline drive.', 'Now the wing defender', 'has two shooters to cover.',
          'So what does he do?', 'Sink early.', 'As soon as the pass', "leaves the driver's hands,", 'he sprints to the corner.',
          'The low man recovers to the wing.', 'Two defenders.', 'Two crossing rotations.', "Don't wait for the catch.",
          'Move while the ball is in the air.', 'Now watch it at game speed.', 'Corner.', 'Wing.', 'Already there.',
          "Now you're the driver.", 'The low man steps up.', "What's your read?", 'Finish, corner or wing?']
if XE.HOOK == 'B':
    GROUPS = ['You saved two points.', 'But you just', 'gave up three.'] + GROUPS[3:]
WIPES = (15.6, 27.2, 30.9, 36.4)          # rewind to the successful branch, the replay, game speed, the quiz


def subs(skip=()):
    out, i, W = [], 0, XE.WORDS
    for g in GROUPS:
        n = len(g.split())
        ws = W[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        s0, s1 = XE.edit_t(ws[0]['start']), XE.edit_t(ws[-1]['end'], ws[-1]['start'])
        out.append({'from': r3(s0 - 0.05), 'to': r3(s1 + 0.25), 'text': g})
    assert i == len(W), (i, len(W))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(a <= s['from'] < b for a, b in skip)]


def build(meta, plates):
    DUR, wt = XE.DUR, XE.wt
    segs = [{'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
            for m in meta['map']]
    for s in segs:
        if s['from'] in WIPES:
            s['enter'] = {'mode': 'right' if s['from'] in (30.9,) else 'left', 'dur': 0.24, 'line': GOLD}
    under = []
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0:
            pv = segs[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            under.append(dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True}))
            under[-1].pop('enter', None)
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))
    titles, chips, stamps = [], [], []
    tx = wt('x-out')
    if XE.HOOK == 'B':      # trial reel: a different opening card over the hook
        titles.append({'from': 0.25, 'to': 4.45, 'kicker': 'BASKETBALL IQ · DEFENSE', 'lines': ['+2 SAVED.', '+3 ALLOWED.'], 'accent': [1], 'y': 150, 'size': 104})
    titles.append({'from': r3(tx - 0.2), 'to': 9.0, 'kicker': 'E2A BASKETBALL · DEFENSE', 'lines': ['THE', 'X-OUT'], 'accent': [1], 'y': 150, 'size': 118})
    titles.append({'from': 15.65, 'to': r3(wt('sink') - 0.05), 'lines': ['REWIND.'], 'accent': [0], 'y': 150, 'size': 92})
    titles.append({'from': 27.25, 'to': 30.9, 'kicker': 'REPLAY', 'lines': ['BALL IN THE AIR.'], 'accent': [0], 'y': 150, 'size': 92})
    titles.append({'from': 30.95, 'to': r3(wt('corner', 3) - 0.1), 'lines': ['GAME SPEED.'], 'accent': [0], 'y': 150, 'size': 96})
    tr = wt('read')
    titles.append({'from': r3(tr - 0.15), 'to': DUR, 'kicker': 'YOU ARE THE DRIVER', 'lines': ["WHAT'S YOUR", 'READ?'], 'accent': [1], 'y': 150, 'size': 100})
    for k, (idx, txt, w) in enumerate((('A', 'FINISH AT THE RIM', ('finish', 1)), ('B', 'SKIP TO THE CORNER', ('corner', 4)), ('C', 'HIT THE WING', ('wing', 4)))):
        chips.append({'from': r3(wt(*w) - 0.05), 'to': DUR, 'index': idx, 'text': txt, 'y': 1090 + 92 * k, 'size': 36, 'plate': True})
    stamps.append({'from': r3(wt('wing', 4, end=True) + 0.1), 'to': DUR, 'src': BRAND, 'x': 470, 'y': 1395, 'w': 140})
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(), 'titles': titles, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': stamps, 'theme': THEME, 'previewTag': None, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/xo2/plates-meta.json')
    ap.add_argument('--plates', default='xout/plates-v2.mp4')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
