#!/usr/bin/env python3
"""E2A SPAIN PnR HYBRID V002: E2ACinematic props (9:16, 33.367 s = 1001 frames, loops seamlessly into its own first frame).
Hierarchy: ACTION > graphics > subtitles > brand. Three typography levels:
  1 HOOK / END (Anton, burned into the real plates by fbk_real draw_type: readable on frame 0 = works muted, DEADLIEST gold + punch-in)
  2 ONE tactical heading per act (Anton, top zone; kicker = small gold Inter line): BALL SCREEN, BACK SCREEN, THE DILEMMA,
    THREAT 1/2/3 (THE SHOOTER / THE ROLLER / THE HANDLER), THE REAL POSSESSION
  3 E2A Minimal White Subtitles (phrase groups on the real voice; none while the hook / end typography says the same words)
No end card: the CTA (HOW WOULD YOU GUARD IT? SWITCH? DROP? BLITZ?) lives on the last real shot, which runs into the opening.
  python3 v2/_gen-spainhybrid-v2-cinematic.py --out /tmp/sp2/props-A.json --meta /tmp/sp2/plates-meta.json [--alt]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spainhybrid_edit_v2 as SE  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
GROUPS = ['And the secret', "isn't the ball screen.", "It's the third player.", 'First, the big sets', 'a regular pick-and-roll.',
          'But as he rolls to the rim,', 'a shooter back-screens his defender.', 'Now the defense has a problem.', 'Protect the rim?',
          'The shooter can pop out for three.', 'Stay with the shooter?', 'The roller can attack the space inside.',
          "And if the ball-handler's defender", 'gets caught?', "There's another scoring opportunity.", 'Two screens.',
          'Three scoring threats.', 'One defensive dilemma.']
TONE3D = {'b': 1.06, 's': 1.04}
PREVIEW_A = 'INTERNAL REVIEW ONLY · REAL FOOTAGE: NBA BROADCAST (OWNER RECORDING), RIGHTS NOT CLEARED'


def subs():
    ws = [w for w in SE.WORDS if 2.4 < w['start'] < 30.3]
    out, i = [], 0
    for g in GROUPS:
        n = len(g.split())
        seg = ws[i:i + n]
        i += n
        assert ' '.join(w['text'] for w in seg) == g, (g, [w['text'] for w in seg])
        out.append({'from': r3(seg[0]['start'] - 0.05), 'to': r3(seg[-1]['end'] + 0.25), 'text': g})
    assert i == len(ws), (i, len(ws))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    out[-1]['to'] = min(out[-1]['to'], SE.T['end'][0] - 0.02)
    return out


def build(meta, plates, realdir='spainhybrid/v2/real', alt=False, public=False, trial=False):
    T, wt, DUR = SE.T, SE.wt, SE.DUR
    P = {m['id']: m for m in meta['map']}
    plate = lambda sid, a, b, off=0.0, **kw: {'type': 'plate', 'from': r3(a), 'to': r3(b), 'src': plates, 'srcFrom': r3(P[sid]['plate'] + off),
                                              'tone': TONE3D, 'grade': 0.02, **kw}
    real = lambda name, a, b, **kw: {'type': 'plate', 'from': r3(a), 'to': r3(b), 'src': f'{realdir}/{name}.mp4', 'srcFrom': 0.0, 'grade': 0.0, **kw}
    t3 = T['third'][1]
    segs = [real('open_alt' if (alt or trial) else 'open', 0.0, t3), real('reveal', t3, r3(t3 + SE.REVEAL_DUR)),
            plate('to3d', r3(t3 + SE.REVEAL_DUR), T['to3d'][1], 0.3)]
    if alt:     # alternative hook preview = the opening only
        dur = T['to3d'][1]
        return {'fps': 30, 'duration': dur, 'segs': segs, 'subsV4': [s for s in subs() if s['from'] < dur - 0.3], 'titles': [], 'trails': [],
                'marks': [], 'chips': [], 'bars': [], 'stamps': [], 'flashes': [], 'theme': THEME, 'previewTag': PREVIEW_A, 'previewAll': True,
                'subY': 1690, 'typo': 'B'}
    for sid in ('scr1', 'scr2', 'fork', 'optb', 'opta', 'handler'):
        segs.append(plate(sid, *T[sid]))
    segs += [real('pay', *T['pay']), real('end', T['end'][0], DUR)]
    H = lambda a, b, kicker, lines, accent=(0,), size=96, y=64: {'from': r3(a), 'to': r3(b), 'kicker': kicker, 'lines': lines,
                                                               'accent': list(accent), 'y': y, 'size': size}
    titles = [H(T['scr1'][0] + 0.1, T['scr1'][1] - 0.05, 'SCREEN 1', ['BALL SCREEN']),
              H(T['scr2'][0] + 0.1, T['scr2'][1] - 0.05, 'SCREEN 2', ['BACK SCREEN']),
              H(T['fork'][0] + 0.1, T['fork'][1] - 0.05, 'THE DEFENSE HAS TO CHOOSE', ['THE DILEMMA']),
              H(T['optb'][0] + 0.1, T['optb'][1] - 0.05, 'THREAT 1 · PROTECT THE RIM?', ['THE SHOOTER']),
              H(T['opta'][0] + 0.1, T['opta'][1] - 0.05, 'THREAT 2 · STAY WITH THE SHOOTER?', ['THE ROLLER']),
              H(T['handler'][0] + 0.1, T['handler'][1] - 0.05, "THREAT 3 · BALL-HANDLER'S DEFENDER CAUGHT", ['THE HANDLER']),
              H(wt('two') - 0.05, T['pay'][1] - 0.05, 'THE REAL POSSESSION', ['TWO SCREENS.', 'THREE THREATS.', 'ONE DILEMMA.'], (2,), 74, 56)]
    stamps = [{'from': r3(T['end'][0] + 0.2), 'to': r3(DUR - 0.25), 'src': BRAND, 'x': 485, 'y': 1770, 'w': 110}]
    flashes = [{'t': T['pay'][0], 'dur': 0.12, 'o': 0.25}]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(), 'titles': titles, 'trails': [], 'marks': [], 'chips': [],
            'bars': [], 'stamps': stamps, 'flashes': flashes, 'theme': THEME, 'previewTag': None if public else PREVIEW_A, 'previewAll': not public,
            'subY': 1690, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/sp2/plates-meta.json')
    ap.add_argument('--plates', default='spainhybrid/v2/plates.mp4')
    ap.add_argument('--alt', action='store_true')
    ap.add_argument('--public', action='store_true', help='owner publication order 17 Dec 20:48Z: no INTERNAL REVIEW tag')
    ap.add_argument('--trial', action='store_true', help='IG trial: alt hook opening (THE DEADLIEST PLAY IN BASKETBALL?)')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, alt=a.alt, public=a.public, trial=a.trial)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
