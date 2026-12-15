#!/usr/bin/env python3
"""THE VEER ACTION V2 (owner brief 15 Dec 12:45Z + real-game addendum 12:59Z) - E2ACinematic props of the master (9:16, 39.4 s).

Acts: I 3D hook -> II THE VEER ACTION (title over the live slow motion) -> III ball screen, watch X5 -> IV screen exit ->
V defensive decision (shared frame held: SWITCH OR STAY?) -> VI OPTION A SWITCH (X5 on O1, X1 on O5, veer, pin-down, three) ->
VII match cut to the SAME decision frame -> OPTION B STAY (X5 attached to O5, X1 recovering, O1 turns the corner, layup) ->
VIII PLAYBOOK TO REALITY (sideline 3D angle -> clean gold-line mask -> the real possession, ONE picture, no split / PiP) ->
IX real game with E2A Elite Game Telestration (01 BALL SCREEN, SAME SCREENER progressive trail, 02 OFF-BALL SCREEN, real ball
path, SHOOTING WINDOW + CONTEST: the contest is shown because it exists) -> X payoff (TWO SCREENS / TWO THREATS: SWITCH and
STAY reveals as consecutive full-screen cuts) -> XI close composed over the 3D arena (title + CTA + logo, not a black card).
White minimal subtitles (subsV4). ONE SCREEN ONE FOCUS everywhere.

  python3 tactical/episodes/veer/_gen-veer-cinematic-v2.py --out /tmp/veer2/props.json [--meta /tmp/veer2/plates-meta.json] [--plates veer/v2/plates.mp4]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from veer_edit_v2 import WORDS, DUR, edit_t, wt  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
REAL = 'veer/real/veer-real.mp4'          # the owner's prepared fragment (source 7.20-13.15 of the screen recording), muted, gitignored
GOLD, NAVY, WHITE, RED = '#C9A24D', '#0B1C3D', '#FFFFFF', '#E5484D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
TAG = 'INTERNAL PREVIEW · NOT PUBLISHED'
r3 = lambda x: round(x, 3)
TRK = json.load(open(os.path.join(HERE, 'real', 'veer-real-tracks.json')))

# edit time -> clip time of the real fragment (piecewise constant rate; each piece = one video seg of the SAME picture)
RMAP = [(25.3, 0.0), (26.0, 0.5), (27.35, 1.15), (29.4, 2.25), (30.5, 2.85), (31.25, 3.45), (33.4, 5.6)]
# vertical broadcast composition: zoom (1 = full width) / source centre x, keyed in edit seconds; picture centred at y 930
ZK = [[25.3, 2.0], [27.0, 1.95], [28.3, 1.75], [30.3, 1.75], [31.0, 1.95], [33.4, 2.0]]
CK = [[25.3, 760], [27.0, 760], [28.3, 640], [30.3, 640], [31.0, 760], [32.3, 800], [33.4, 820]]
YK = [[t, r3(930 - 824 * (1080 / 1822) * z / 2)] for t, z in ZK]

GROUPS = [('One of the deadliest actions', 1), ('in basketball:', 1), ('the veer action.', 2), ('It starts like a pick and roll,', 1),
          ("but watch the screener's defender.", 2), ('The moment the guard', 1), ('comes off the screen,', 1), ('the big has a decision to make.', 2),
          ('Switch onto the ball?', 2), ('The screener changes direction', 1), ('and sets another screen', 1), ('to free the shooter.', 1),
          ('Stay with the screener?', 2), ('The guard can turn the corner', 1), ('before his defender recovers.', 1), ('Now watch it happen', 1),
          ('in a real game.', 2), ('One screen for the ball handler.', 1), ('The same screener', 2), ('changes direction.', 1), ('Another screen', 2),
          ('and a shooting opportunity.', 2), ('Two screens, two threats.', 2), ("That's the genius", 1), ('of the veer action', 2)]
FIX = {'in basketball:': 'in basketball?', 'the veer action.': 'The Veer Action.', 'Another screen': 'Another screen.',
       'and a shooting opportunity.': 'And a shooting opportunity.', 'Two screens, two threats.': 'Two screens. Two threats.',
       'of the veer action': 'of the Veer Action.'}


def subs(skip):
    out, i = [], 0
    for g, lvl in GROUPS:
        n = len(g.split())
        ws = WORDS[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        d = {'from': r3(edit_t(ws[0]['start']) - 0.06), 'to': r3(edit_t(ws[-1]['end']) + 0.35), 'text': FIX.get(g, g)}
        if lvl == 2:
            d['level'] = 2
        out.append(d)
    assert i == len(WORDS), (i, len(WORDS))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(a <= s['from'] < b for a, b in skip)]


def e_of(ct):
    """edit time of a clip time (inverse of RMAP)"""
    for (a, ca), (b, cb) in zip(RMAP, RMAP[1:]):
        if ca - 1e-6 <= ct <= cb + 1e-6:
            return r3(a + (b - a) * (ct - ca) / (cb - ca))
    raise ValueError(ct)


def keys(name, c0=None, c1=None):
    src = TRK['ball'] if name == 'ball' else TRK['tracks'][name]
    return [[e_of(t), x, y] for t, x, y in src if (c0 is None or t >= c0 - 1e-6) and (c1 is None or t <= c1 + 1e-6)]


def build(meta, plates, mode='preview'):
    """mode: preview (INTERNAL PREVIEW tag) | public (no tag) | trial (public + very different opening: the real ball screen as the hook)"""
    AT = {m['id']: (m['edit'][0], m['plate']) for m in meta['map']}

    def plate(fr, to, shot, **kw):
        e0, p0 = AT[shot]
        d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': plates, 'srcFrom': r3(p0 + (fr - e0)), 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
        d.update(kw)
        return d

    segs, titles, chips, marks, stamps = [], [], [], [], []
    skip = []
    for m in meta['map']:
        kw = {}
        if m['id'] == 'b1':     # MATCH CUT to the same decision frame and camera: a short clean wipe, no rewind, no blue / black screen
            kw['enter'] = {'mode': 'left', 'dur': 0.22, 'line': WHITE}
        if mode == 'trial' and m['id'] == 'h0':
            # TRIAL opening: the real ball screen (clip 0.3-1.6 s, slowed) under the hook line, then the 3D explains it
            yk = YK[0][1]
            segs.append({'type': 'video', 'from': 0.0, 'to': m['edit'][1], 'src': REAL, 'srcW': 1822, 'srcH': 824, 'srcT': 0.3,
                         'rate': r3(1.3 / m['edit'][1]), 'grade': 0.08,
                         'frame': {'y': yk, 'zoomK': [[0, 2.15], [m['edit'][1], 2.0]], 'cxK': [[0, 900], [m['edit'][1], 760]],
                                   'yK': [[0, 930 - 824 * (1080 / 1822) * 2.15 / 2], [m['edit'][1], yk]], 'kicker': 'REAL GAME',
                                   'source': 'Broadcast footage · analysis use'}})
            continue
        segs.append(plate(m['edit'][0], m['edit'][1], m['id'], **kw))
        if m['id'] == 'pr':
            # IX the real possession: ONE picture, consecutive pieces of the same footage at the rates of RMAP
            first = len(segs)
            fr = {'y': YK[0][1], 'zoomK': ZK, 'cxK': CK, 'yK': YK, 'kicker': 'REAL GAME', 'source': 'Broadcast footage · analysis use' + (' · rights pending' if mode == 'preview' else '')}
            for i, ((a, ca), (b, cb)) in enumerate(zip(RMAP, RMAP[1:])):
                sg = {'type': 'video', 'from': a, 'to': b, 'src': REAL, 'srcW': 1822, 'srcH': 824, 'srcT': ca, 'rate': r3((cb - ca) / (b - a)),
                      'frame': fr, 'grade': 0.08}
                if i == 0:     # PLAYBOOK TO REALITY: clean mask with a gold court line, wiping in the attack direction
                    sg['enter'] = {'mode': 'right', 'dur': 0.35, 'line': GOLD}
                segs.append(sg)
            RS = first
    segs.sort(key=lambda s: s['from'])
    # no navy reset during a wipe (owner rule): under each entering seg, hold the LAST frame of the previous plate so the new
    # picture slides over the old one instead of over the empty background
    under = []
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0 and segs[i - 1]['type'] == 'plate':
            pv = segs[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            under.append(dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True}))
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))
    RS = next(i for i, s in enumerate(segs) if s['type'] == 'video')

    # ------------------------------------------------ titles (key moments only)
    titles.append({'from': r3(wt('veer') - 0.2), 'to': 4.55, 'kicker': 'E2A BASKETBALL · TACTICS', 'lines': ['THE VEER', 'ACTION'], 'accent': [1], 'y': 170, 'size': 124})
    skip.append((wt('the', 2) - 0.2, 4.5))
    titles.append({'from': 12.32, 'to': 14.2, 'kicker': 'X5 SWITCHES ONTO THE BALL', 'lines': ['A — SWITCH'], 'accent': [0], 'y': 170, 'size': 104})
    titles.append({'from': 19.3, 'to': 21.1, 'kicker': 'X5 STAYS WITH THE SCREENER', 'lines': ['B — STAY'], 'accent': [0], 'y': 170, 'size': 104})
    titles.append({'from': 33.4, 'to': 34.05, 'lines': ['TWO SCREENS.'], 'accent': [0], 'y': 170, 'size': 112})
    titles.append({'from': 34.05, 'to': 34.9, 'lines': ['TWO THREATS.'], 'accent': [0], 'y': 170, 'size': 112})
    skip.append((wt('two') - 0.2, wt('two') + 0.1))
    # XI close over the 3D arena: title + CTA + logo (not spoken, not a black card)
    titles.append({'from': 35.0, 'to': DUR, 'kicker': "THAT'S THE GENIUS OF", 'lines': ['THE VEER', 'ACTION'], 'accent': [1], 'y': 560, 'size': 150})
    skip.append((wt('that\'s') - 0.2, DUR))
    chips.append({'from': 36.4, 'to': DUR, 'index': 'E2A', 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1240, 'size': 30})
    stamps.append({'from': 36.0, 'to': DUR, 'src': BRAND, 'x': 440, 'y': 1420, 'w': 200})

    # ------------------------------------------------ IX E2A Elite Game Telestration on the real footage (verified keys only)
    S_all = keys('S')
    t_one, t_same, t_another = wt('one', 2), wt('same'), wt('another', 2)
    t_shoot, t_two = wt('shooting'), wt('two')
    marks += [
        # 01 BALL SCREEN: the screener, a white floor marker (same identity as the 3D marker); the defenders are not labelled
        {'type': 'track', 'from': r3(t_one - 0.3), 'to': r3(t_same - 0.05), 'seg': RS, 'keys': S_all, 'color': WHITE, 'label': '01 — BALL SCREEN', 'r': 44},
        # the ball handler leaves the screen: a short trail only (no coverage label: the real coverage is not claimed)
        {'type': 'ptrail', 'from': e_of(0.75), 'to': r3(t_same + 0.4), 'seg': RS, 'keys': keys('B', 0.7, 2.5), 'color': WHITE, 'tail': 0.9, 'width': 7},
        # THE SAME SCREENER changes direction: the SAME marker turns gold and leaves a progressive floor trail behind him
        {'type': 'track', 'from': r3(t_same - 0.05), 'to': r3(t_another - 0.05), 'seg': RS, 'keys': S_all, 'color': GOLD, 'label': 'SAME SCREENER', 'r': 46},
        {'type': 'ptrail', 'from': r3(t_same - 0.05), 'to': r3(t_shoot - 0.1), 'seg': RS, 'keys': keys('S', 0.9, 2.9), 'color': GOLD, 'width': 9},
        # 02 OFF-BALL SCREEN: same marker, a screen-angle bar; the shooter's defender briefly in red; the shooter's real cut in white
        {'type': 'track', 'from': r3(t_another - 0.05), 'to': r3(e_of(2.95)), 'seg': RS, 'keys': S_all, 'color': GOLD, 'label': '02 — OFF-BALL SCREEN', 'r': 46,
         'bar': -18},
        {'type': 'track', 'from': r3(t_another + 0.1), 'to': r3(e_of(2.95)), 'seg': RS, 'keys': keys('SD', 1.9, 2.9), 'color': RED, 'r': 36, 'labelDy': 46},
        {'type': 'ptrail', 'from': r3(t_another - 0.1), 'to': r3(e_of(3.05)), 'seg': RS, 'keys': keys('SH', 1.9, 3.0), 'color': WHITE, 'tail': 1.2, 'width': 7},
        # the real pass: drawn only while the ball is visible, gone at the catch
        {'type': 'ballArc', 'from': e_of(2.5), 'to': r3(e_of(2.9) + 0.12), 'seg': RS, 'keys': keys('ball'), 'color': GOLD, 'width': 6},
        # the SHOOTING OPPORTUNITY: the shooter in gold, the contest in red (it exists: no "open" claim), then the graphics leave the shot alone
        {'type': 'track', 'from': r3(e_of(2.95)), 'to': e_of(3.8), 'seg': RS, 'keys': keys('SH', 2.9, 3.9), 'color': GOLD, 'label': 'SHOOTING WINDOW', 'r': 46},
        {'type': 'track', 'from': e_of(3.4), 'to': e_of(3.85), 'seg': RS, 'keys': keys('SD', 2.9, 3.9), 'color': RED, 'label': 'CONTEST', 'r': 36},
    ]
    assert t_two > e_of(5.0), 'the real shot resolution must play before the payoff'
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(skip), 'titles': titles, 'trails': [], 'marks': marks, 'chips': chips,
            'bars': [], 'stamps': stamps, 'theme': THEME, 'previewTag': TAG if mode == 'preview' else None, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/veer2/plates-meta.json')
    ap.add_argument('--plates', default='veer/v2/plates.mp4')
    ap.add_argument('--mode', default='preview', choices=['preview', 'public', 'trial'])
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.mode)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['marks']), 'marks')
