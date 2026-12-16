#!/usr/bin/env python3
"""THE TWIRL ACTION V2 - E2ACinematic props (9:16). V2 = same edit/VO/mix as V1 on the V2 plates (_gen-twirl-v2-plates.py);
the real section sits on a designed navy still (bg image) instead of the duplicated blurred footage.

V1 doc: THE TWIRL ACTION - E2ACinematic props (9:16). Built on the Veer Action V2 edit architecture.

Acts: I 3D hook (everyone watches the shooter: the dashed route the defence expects; he CURLS instead) -> II THE TWIRL ACTION
(title over the crane) -> III the diagonal stagger (01 / 02) -> IV the curl (EXPECTED dashed dissolves, the real route solid)
-> V the first screener's defender (attention effect: HELP or STAY?) -> VI A HELP (X4 walls the curl, O4 twirls off O5,
catch-and-shoot three, late contest) -> VII match cut to the SAME decision frame -> B STAY (the curl attacks the rim,
contested finish) -> VIII PLAYBOOK TO REALITY (sideline 3D -> gold-line wipe -> the real possession, ONE picture) ->
IX real game, hand-annotated telestration (cutter, second screen, the first screener's separation, the real pass) -> X TWO
SCREENS / TWO THREATS / DECEPTION -> XI one more time from above (end composition over the 3D, not a black card).
White minimal subtitles (subsV4). ONE SCREEN ONE FOCUS everywhere.

modes: preview = INTERNAL PREVIEW with the real NBA section (rights pending) | public = 3D only (the real-game line is left
out, "One player cuts inside..." plays over a 3D replay) | trial = public + a different opening (top-view hook, hook C)

  python3 tactical/episodes/twirl/_gen-twirl-v2-cinematic.py --out /tmp/tw/v2_props.json --mode preview [--meta ...] [--plates twirl/plates.mp4]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import twirl_edit as TE  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
REAL = 'twirl/real/twirl-real.mp4'      # source 16.9-22.8 s of the owner's screen recording, muted, gitignored (never committed)
GOLD, NAVY, WHITE, RED = '#C9A24D', '#0B1C3D', '#FFFFFF', '#E5484D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
TAG = 'INTERNAL PREVIEW · NOT PUBLISHED'
r3 = lambda x: round(x, 3)
TRK = json.load(open(os.path.join(HERE, 'real', 'twirl-real-tracks.json')))
SW, SH = 1782, 912

# edit time -> clip time of the real fragment (piecewise constant rate; each piece = one video seg of the SAME picture)
RMAP = [(25.9, 0.5), (27.5, 1.9), (29.6, 3.0), (32.0, 5.4)]
ZK = [[25.9, 1.6], [27.5, 1.6], [29.6, 1.62], [32.0, 1.65]]   # the whole right side stays in: the broadcaster's mark (top right) is never cropped
CK = [[25.9, SW], [32.0, SW]]          # clamped to the right edge by the engine
YK = [[t, r3(880 - SH * (1080 / SW) * z / 2)] for t, z in ZK]

GROUPS = [('Everyone watches the shooter.', 2), ("That's the mistake.", 2), ('This is the twirl action.', 2),
          ('It starts like a regular stagger screen,', 1), ('but instead of using both screens,', 1), ('the shooter curls toward the basket.', 2),
          ("Watch the first screener's defender.", 2), ('If he helps inside,', 1), ('the screener turns,', 1), ('uses the second screen,', 1),
          ('and creates a shooting opportunity.', 2), ('If he stays home,', 1), ('the cutter can attack the rim.', 2), ('Now watch it happen', 1),
          ('in a real NBA game.', 2), ('One player cuts inside,', 1), ('the other uses the second screen', 1), ('to create separation.', 2),
          ('Two screens,', 2), ('two threats.', 2), ('The real weapon is deception.', 2), ('Watch it one more time from above', 1)]
FIX = {'This is the twirl action.': 'This is the Twirl Action.', 'Watch it one more time from above': 'Watch it one more time from above.',
       'One player cuts inside,': 'One player cuts inside.', 'the other uses the second screen': 'The other uses the second screen',
       'Two screens,': 'Two screens.', 'two threats.': 'Two threats.'}


def subs(skip, mode):
    out, i = [], 0
    W = TE.WORDS
    for g, lvl in GROUPS:
        n = len(g.split())
        ws = W[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        s0, s1 = TE.edit_t(ws[0]['start'], mode), TE.edit_t(ws[-1]['end'], mode)
        if s0 is None:
            continue
        d = {'from': r3(s0 - 0.06), 'to': r3(s1 + 0.35), 'text': FIX.get(g, g)}
        if lvl == 2:
            d['level'] = 2
        out.append(d)
    assert i == len(W), (i, len(W))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if not any(a <= s['from'] < b for a, b in skip)]


def e_of(ct):
    for (a, ca), (b, cb) in zip(RMAP, RMAP[1:]):
        if ca - 1e-6 <= ct <= cb + 1e-6:
            return r3(a + (b - a) * (ct - ca) / (cb - ca))
    raise ValueError(ct)


def keys(name, c0=None, c1=None):
    src = TRK['ball'] if name == 'ball' else TRK['tracks'][name]
    return [[e_of(t), x, y] for t, x, y in src if (c0 is None or t >= c0 - 1e-6) and (c1 is None or t <= c1 + 1e-6)]


def timeline(mode):
    """edit placement of the plate shots for a mode: [(shot id, e0, e1)]"""
    base = [('h0', 0.0, 3.65), ('t0', 3.65, 5.95), ('m1', 5.95, 8.15), ('m2', 8.15, 12.4), ('fk', 12.4, 14.6), ('a1', 14.6, 17.6),
            ('a2', 17.6, 20.95), ('b1', 20.95, 24.6)]
    if mode == 'preview':
        return base + [('pr', 24.6, 25.9), ('r1', 32.0, 34.2), ('c1', 34.2, 36.4), ('ov', 36.4, 42.6)]
    if mode == 'trial':
        base[0] = ('hC', 0.0, 3.65)
    return base + [('rp', 24.6, 30.0), ('r1', 30.0, 32.2), ('c1', 32.2, 34.4), ('ov', 34.4, 40.6)]


def build(meta, plates, mode='preview'):
    vmode = 'master' if mode == 'preview' else 'public'
    DUR = TE.DUR[vmode]
    PT = {m['id']: m['plate'] for m in meta['map']}
    wt = lambda w, n=1, end=False: TE.wt(w, n, end, vmode)
    sh = 0.0 if mode == 'preview' else -2.0          # public / trial: everything after the stay read is 2.0 s earlier

    def plate(sid, fr, to, **kw):
        d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': plates, 'srcFrom': r3(PT[sid]), 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
        d.update(kw)
        return d

    segs, titles, chips, marks, stamps, skip = [], [], [], [], [], []
    for sid, e0, e1 in timeline(mode):
        kw = {}
        if sid == 'b1':     # MATCH CUT to the same decision frame and camera: a short clean wipe, no rewind, no blue / black screen
            kw['enter'] = {'mode': 'left', 'dur': 0.22, 'line': WHITE}
        segs.append(plate(sid, e0, e1, **kw))
    RS = None
    if mode == 'preview':
        fr = {'y': YK[0][1], 'zoomK': ZK, 'cxK': CK, 'yK': YK, 'bg': 'image', 'bgSrc': 'twirl/real-bg-v2.png',   # V2: no duplicated blurred footage 'kicker': 'REAL NBA GAME',
              'source': 'Broadcast footage · analysis use · rights pending'}
        for i, ((a, ca), (b, cb)) in enumerate(zip(RMAP, RMAP[1:])):
            sg = {'type': 'video', 'from': a, 'to': b, 'src': REAL, 'srcW': SW, 'srcH': SH, 'srcT': ca, 'rate': r3((cb - ca) / (b - a)), 'frame': fr, 'grade': 0.06}
            if i == 0:   # PLAYBOOK TO REALITY: clean mask with a gold court line, wiping in the attack direction
                sg['enter'] = {'mode': 'right', 'dur': 0.35, 'line': GOLD}
            segs.append(sg)
    segs.sort(key=lambda s: s['from'])
    under = []
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0 and segs[i - 1]['type'] == 'plate':
            pv = segs[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            under.append(dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True}))
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))
    for a, b in zip(segs, segs[1:]):
        if not a.get('freeze') and not b.get('freeze'):
            assert abs(a['to'] - b['from']) < 1e-6 or b['from'] >= a['to'], (a['from'], b['from'])
    if mode == 'preview':
        RS = next(i for i, s in enumerate(segs) if s['type'] == 'video')

    # ------------------------------------------------ titles (key moments only)
    titles.append({'from': r3(wt('twirl') - 0.25), 'to': 5.9, 'kicker': 'E2A BASKETBALL · TACTICS', 'lines': ['THE TWIRL', 'ACTION'], 'accent': [1], 'y': 170, 'size': 124})
    skip.append((wt('this') - 0.2, 5.9))
    titles.append({'from': 14.62, 'to': 16.3, 'kicker': 'X4 HELPS INSIDE', 'lines': ['A — HELP'], 'accent': [0], 'y': 170, 'size': 104})
    titles.append({'from': 20.97, 'to': 22.6, 'kicker': 'X4 STAYS HOME', 'lines': ['B — STAY'], 'accent': [0], 'y': 170, 'size': 104})
    t_two1, t_two2 = wt('two'), wt('two', 2)
    titles.append({'from': r3(32.0 + sh), 'to': r3(t_two2 - 0.05), 'lines': ['TWO SCREENS.'], 'accent': [0], 'y': 170, 'size': 112})
    titles.append({'from': r3(t_two2 - 0.05), 'to': r3(34.2 + sh), 'lines': ['TWO THREATS.'], 'accent': [0], 'y': 170, 'size': 112})
    skip.append((t_two1 - 0.2, t_two2 + 0.2))
    titles.append({'from': r3(wt('real', 2) - 0.35), 'to': r3(36.4 + sh), 'kicker': 'THE REAL WEAPON IS', 'lines': ['DECEPTION.'], 'accent': [0], 'y': 170, 'size': 130})
    skip.append((wt('real', 2) - 0.45, 36.3 + sh))
    # XI end composition over the 3D top view (not spoken, not a black card)
    t_end = r3(DUR - 2.4)
    titles.append({'from': t_end, 'to': DUR, 'kicker': 'E2A BASKETBALL', 'lines': ['THE TWIRL', 'ACTION'], 'accent': [1], 'y': 170, 'size': 110})
    chips.append({'from': r3(t_end + 0.3), 'to': DUR, 'index': 'E2A', 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1240, 'size': 30})
    stamps.append({'from': r3(t_end + 0.2), 'to': DUR, 'src': BRAND, 'x': 440, 'y': 1420, 'w': 200})

    # ------------------------------------------------ IX telestration on the real footage (hand-annotated keys only)
    if mode == 'preview':
        t_one, t_other = wt('one', 1), wt('other')
        marks += [
            {'type': 'track', 'from': r3(t_one - 0.25), 'to': e_of(3.4), 'seg': RS, 'keys': keys('C'), 'color': WHITE, 'label': 'CUTS INSIDE', 'r': 40},
            {'type': 'ptrail', 'from': r3(t_one - 0.1), 'to': e_of(3.5), 'seg': RS, 'keys': keys('C'), 'color': WHITE, 'tail': 1.2, 'width': 7},
            {'type': 'track', 'from': e_of(2.25), 'to': r3(t_other - 0.05), 'seg': RS, 'keys': keys('S'), 'color': GOLD, 'label': 'FIRST SCREENER', 'r': 42},
            {'type': 'track', 'from': r3(t_other - 0.05), 'to': e_of(3.05), 'seg': RS, 'keys': keys('SC'), 'color': WHITE, 'label': 'SECOND SCREEN', 'r': 38},
            {'type': 'ptrail', 'from': r3(t_other - 0.05), 'to': e_of(3.6), 'seg': RS, 'keys': keys('S', 1.7, 3.6), 'color': GOLD, 'width': 9},
            {'type': 'track', 'from': e_of(3.05), 'to': e_of(4.2), 'seg': RS, 'keys': keys('S'), 'color': GOLD, 'label': 'SEPARATION', 'r': 44},
            {'type': 'ballArc', 'from': e_of(2.7), 'to': r3(e_of(3.1) + 0.12), 'seg': RS, 'keys': keys('ball'), 'color': GOLD, 'width': 6},
        ]
    pv = TAG if mode == 'preview' else None
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(skip, vmode), 'titles': titles, 'trails': [], 'marks': marks, 'chips': chips,
            'bars': [], 'stamps': stamps, 'theme': THEME, 'previewTag': pv, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/tw/v2_plates-meta.json')
    ap.add_argument('--plates', default='twirl/plates-v2.mp4')
    ap.add_argument('--mode', default='preview', choices=['preview', 'public', 'trial'])
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.mode)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['marks']), 'marks')
