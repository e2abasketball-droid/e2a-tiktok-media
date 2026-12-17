#!/usr/bin/env python3
"""E2A FILM BREAKDOWN - SPAIN PICK & ROLL: E2ACinematic props (9:16, 37 s), two versions from the same take and the same 3D plates.
  --version A  HYBRID (INTERNAL REVIEW ONLY): real broadcast acts (hook + freeze + court reveal + dissolve, the real payoff with
               overlays) rendered by tools/film_breakdown/fbk_real.py, 3D acts from the plates. Preview tag on every frame.
  --version B  ORIGINAL (only E2A assets): the same structure with the real acts replaced by the 3D reconstruction seen from the
               broadcast side (plates b_hook / to3d_b / b_pay). No third-party footage.
Acts and timings: spainhybrid_edit.py. E2A Minimal White Subtitles (phrase groups on the real voice); titles only for key moments.
  python3 tactical/episodes/spainhybrid/_gen-spainhybrid-cinematic.py --version A --out /tmp/sp/props-A.json --meta /tmp/sp/plates-meta.json
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spainhybrid_edit as SE  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
GROUPS = ['Everyone sees the pick-and-roll.', 'But the player who breaks this defense', "isn't the one setting it.", 'Watch this.',
          'The first screen', 'forces the defense to react.', 'Then a third player', "back-screens the roller's defender.",
          'Now the defense has a problem.', 'Protect the rim,', 'and the back-screener can pop for three.', 'Stay with the shooter,',
          'and the roller attacks the space inside.', "Here, the shooter's defender stays home.", 'So the ball finds the roller.',
          'Two screens.', 'Three threats.', 'One defensive dilemma.', 'This is the Spain pick-and-roll.', 'How would you guard it?']
TONE3D = {'b': 1.12, 's': 1.04}
PREVIEW_A = 'INTERNAL REVIEW ONLY · REAL FOOTAGE: NBA BROADCAST (OWNER RECORDING), RIGHTS NOT CLEARED'


def groups(words, gs, tf):
    out, i = [], 0
    for g in gs:
        n = len(g.split())
        ws = words[i:i + n]
        i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        out.append({'from': r3(tf(ws[0]['start']) - 0.05), 'to': r3(tf(ws[-1]['end'], ws[-1]['start']) + 0.25), 'text': g})
    assert i == len(words), (i, len(words))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return out


def subs():
    return groups(SE.WORDS, GROUPS, SE.edit_t)


def build(meta, plates, version, realdir='spainhybrid/real'):
    T, wt, DUR = SE.T, SE.wt, SE.DUR
    P = {m['id']: m for m in meta['map']}
    plate = lambda sid, a, b, off=0.0, **kw: {'type': 'plate', 'from': r3(a), 'to': r3(b), 'src': plates, 'srcFrom': r3(P[sid]['plate'] + off),
                                              'tone': TONE3D, 'grade': 0.02, **kw}
    real = lambda name, a, b, **kw: {'type': 'plate', 'from': r3(a), 'to': r3(b), 'src': f'{realdir}/{name}.mp4', 'srcFrom': 0.0, 'grade': 0.0, **kw}
    segs = []
    if version == 'A':
        segs += [real('hook', *T['hook']), real('freeze', *T['freeze']), real('reveal', T['reveal'][0], T['reveal'][1] + 0.3),
                 plate('to3d_a', T['reveal'][1] + 0.3, T['to3d'][1], 0.3)]
    else:
        last = r3(P['b_hook']['dur'] - 1 / 30)
        segs += [plate('b_hook', 0.0, T['hook'][1]),
                 plate('b_hook', T['hook'][1], T['reveal'][1], last, freeze=True),
                 plate('to3d_b', *T['to3d'])]
    segs += [plate('scr1', *T['scr1'], enter={'mode': 'left', 'dur': 0.22, 'line': GOLD}),
             plate('scr2', *T['scr2'], enter={'mode': 'right', 'dur': 0.22, 'line': GOLD}),
             plate('fork', *T['fork']),
             plate('optb', *T['optb'], enter={'mode': 'left', 'dur': 0.22, 'line': GOLD}),
             plate('opta', *T['opta'], enter={'mode': 'right', 'dur': 0.22, 'line': GOLD})]
    if version == 'A':
        segs.append(real('pay', *T['real']))
    else:
        segs.append(plate('b_pay', *T['real']))
    segs += [plate('recap', *T['recap']),
             plate('recap', T['end'][0], DUR, r3(P['recap']['dur'] - 1 / 30), freeze=True, tone={'b': 0.55, 's': 0.85})]
    # wipes: the outgoing picture stays frozen under the incoming wipe
    under = []
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0:
            pv = segs[i - 1]
            lastf = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30) if not pv.get('freeze') else pv['srcFrom']
            u = dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': lastf, 'freeze': True})
            u.pop('enter', None)
            under.append(u)
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') and s in under else 1))
    titles, chips, stamps = [], [], []
    titles.append({'from': r3(T['freeze'][0] + 0.25), 'to': r3(T['reveal'][0] - 0.05), 'kicker': 'E2A FILM BREAKDOWN', 'lines': ['WATCH THE', 'THIRD PLAYER'],
                   'accent': [1], 'y': 120, 'size': 104})
    titles.append({'from': r3(T['scr1'][0] + 0.15), 'to': r3(T['scr1'][1] - 0.05), 'kicker': 'SCREEN 01', 'lines': ['BALL SCREEN'], 'accent': [0], 'y': 56, 'size': 84})
    titles.append({'from': r3(T['scr2'][0] + 0.15), 'to': r3(T['scr2'][1] - 0.05), 'kicker': 'SCREEN 02', 'lines': ['BACK SCREEN'], 'accent': [0], 'y': 56, 'size': 84})
    titles.append({'from': r3(T['fork'][0] + 0.1), 'to': r3(T['fork'][1] - 0.05), 'kicker': 'THE DILEMMA · #11 HAS TO CHOOSE', 'lines': ['ROLLER', 'OR SHOOTER?'], 'accent': [1], 'y': 56, 'size': 84})
    titles.append({'from': r3(T['optb'][0] + 0.15), 'to': r3(T['optb'][1] - 0.05), 'kicker': 'POSSIBLE READ · #11 PROTECTS THE RIM', 'lines': ['OPTION B · SHOOTER'], 'accent': [0], 'y': 56, 'size': 76})
    titles.append({'from': r3(T['opta'][0] + 0.15), 'to': r3(T['opta'][1] - 0.05), 'kicker': 'POSSIBLE READ · #11 STAYS HOME', 'lines': ['OPTION A · ROLLER'], 'accent': [0], 'y': 56, 'size': 76})
    titles.append({'from': r3(T['real'][0] + 0.1), 'to': r3(wt('so') - 0.1), 'kicker': 'THE REAL POSSESSION' if version == 'A' else 'THE POSSESSION · 3D RECONSTRUCTION',
                   'lines': ['WHAT REALLY', 'HAPPENED'], 'accent': [1], 'y': 120, 'size': 92})
    titles.append({'from': r3(wt('two', 1) - 0.1), 'to': r3(T['recap'][1] - 0.05), 'kicker': 'SPAIN PICK & ROLL', 'lines': ['TWO SCREENS.', 'THREE THREATS.', 'ONE DILEMMA.'],
                   'accent': [2], 'y': 56, 'size': 80})
    titles.append({'from': r3(T['end'][0] + 0.05), 'to': r3(wt('how') - 0.1), 'kicker': 'E2A FILM BREAKDOWN', 'lines': ['THIS IS THE', 'SPAIN PICK & ROLL'], 'accent': [1], 'y': 520, 'size': 100})
    titles.append({'from': r3(wt('how') - 0.1), 'to': DUR, 'kicker': 'YOU ARE THE DEFENSE', 'lines': ['HOW WOULD', 'YOU GUARD IT?'], 'accent': [1], 'y': 430, 'size': 104})
    for k, (txt, w) in enumerate((('ROLLER', ('now', 1)), ('SHOOTER', ('problem', 1)))):
        chips.append({'from': r3(wt(*w) + 0.1), 'to': r3(T['fork'][1] - 0.05), 'index': 'AB'[k], 'text': txt, 'y': 1190 + 92 * k, 'size': 36, 'plate': True})
    for k, txt in enumerate(('SWITCH?', 'DROP?', 'BLITZ?')):
        chips.append({'from': r3(wt('guard') + 0.15 * k), 'to': DUR, 'index': str(k + 1), 'text': txt, 'y': 900 + 100 * k, 'size': 44, 'plate': True})
    stamps.append({'from': r3(wt('guard')), 'to': DUR, 'src': BRAND, 'x': 475, 'y': 1660, 'w': 130})
    flashes = [{'t': T['freeze'][0], 'dur': 0.14, 'o': 0.35}, {'t': T['real'][0], 'dur': 0.12, 'o': 0.3}]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(), 'titles': titles, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': stamps, 'flashes': flashes, 'theme': THEME, 'previewTag': PREVIEW_A if version == 'A' else None,
            'previewAll': version == 'A', 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/sp/plates-meta.json')
    ap.add_argument('--plates', default='spainhybrid/plates.mp4')
    ap.add_argument('--version', choices=['A', 'B', 'clean'], required=True)
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, 'B' if a.version == 'clean' else a.version)
    if a.version == 'clean':   # 3D master for Film Room: Version B picture without subtitles, titles or chips (logo stamp kept)
        p.update(subsV4=[], titles=[], chips=[])
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
