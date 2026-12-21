#!/usr/bin/env python3
"""E2A MINDSET EP10 V2 "FAST CUT" (owner 2026-12-21: more dopamine, real photos much earlier, less 3D at the start).
Same voice take, same mix, same plates as V1: only the picture edit changes.
  - Cold open 0.0-2.2 s: three fast real-photo cuts of Gregg Popovich (the coach) under the hook, with punch-in zooms.
    Only the coach is shown on "If you can't accept being corrected" (no real player is tied to the negative line).
  - 3D starts at "you're limiting your own potential" (open three).
  - Every 3D shot gets a slow push-in; shots > 4.5 s get a hard punch-in on a key word (new framing without a cut).
  - The real case starts 3.2 s earlier (on "Ask to understand"), and photos change every <= 3 s.
  python3 tactical/episodes/mindset10/_gen-ep10-cinematic-v2.py --out /tmp/ep10/props_v2.json --meta /tmp/ep10/plates-meta.json"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
G = __import__('_gen-ep10-cinematic')  # V1 generator: GROUPS, PH, subs(), photo(), THEME
import ep10_edit as XE  # noqa: E402

GOLD, r3, wt = G.GOLD, G.r3, XE.wt
# key word (nth) where a long 3D shot punches in to a tighter framing
PUNCH = {'s2': ('skip', 1), 's6': ('listens', 1), 's8': ('sprints', 1), 's9': ('silent', 1)}


def plate_motion(sg, sid):
    a, b = sg['from'], sg['to']
    if sid in PUNCH and b - a > 3.0:
        tp = wt(*PUNCH[sid]) - 0.04
        assert a + 0.5 < tp < b - 0.5, (sid, a, tp, b)
        sg['zoom'] = [[a, 1.0], [r3(tp - 0.01), 1.04], [r3(tp + 0.12), 1.13], [b, 1.16]]
    else:
        sg['zoom'] = [[a, 1.0], [b, 1.06]]
    return sg


def build(meta, plates):
    DUR = XE.DUR
    WIPES = {'s5': 'left', 's6': 'right', 's8': 'left', 's10': 'right'}
    t_hook3d = r3(wt("you're") - 0.06)           # 2.22: 3D takes over on "you're limiting your own potential"
    t_case = r3(wt('ask') - 0.06)                # 38.10: the real case starts on "Ask to understand"
    t_tim = r3(wt('tim') - 0.06)
    t_pop, t_hard, t_said = r3(wt('gregg') - 0.1), r3(wt('and', 1) - 0.08), r3(wt('popovich', 2) - 0.08)
    t_crit = r3(wt('critically') - 0.3)
    t_end = meta['map'][9]['edit'][0]
    segs = []
    for m in meta['map']:
        a, b = m['edit']
        if m['id'] == 's1':                      # hook plate: only its last part (the three goes in)
            a = t_hook3d
        if m['id'] == 's9':
            b = t_case
        sg = {'type': 'plate', 'from': a, 'to': b, 'src': plates, 'srcFrom': r3(m['plate'] + (a - m['edit'][0])), 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
        if m['id'] in WIPES:
            sg['enter'] = {'mode': WIPES[m['id']], 'dur': 0.2, 'line': GOLD}
        if m['id'] == 's1':
            sg['enter'] = {'mode': 'right', 'dur': 0.18, 'line': GOLD}
        segs.append(plate_motion(sg, m['id']))
    under = []
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0 and segs[i - 1]['to'] >= sg['from'] - 1e-6:
            pv = segs[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            u = dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True})
            u.pop('enter', None)
            under.append(u)
    P = G.photo
    hook = [P('pop_up', 0.0, 0.72, 1.32, 1.22, cx=740, cy=560),
            P('pop_side', 0.72, 1.5, 1.1, 1.22, cx=880, cy=[[0.72, 700], [1.5, 640]], enter={'mode': 'left', 'dur': 0.14, 'line': GOLD}),
            P('pop_up', 1.5, r3(t_hook3d + 0.2), 1.55, 1.75, cx=[[1.5, 900], [t_hook3d, 930]], cy=520, enter={'mode': 'right', 'dur': 0.14, 'line': GOLD})]
    hook[-1]['shade'] = {'top': 0.72}            # the series title lands on the third cut (1.5 s)
    for h in hook[:2]:                           # keep the outgoing photo under the next wipe
        h['to'] = r3(h['to'] + 0.16)
    # photo under the hook-3D wipe
    under.append(dict(hook[-1], **{'enter': None}))
    hook[-1]['to'] = t_hook3d
    under[-1]['from'] = t_hook3d
    under[-1].pop('enter')
    s9 = [s for s in segs if s['from'] < t_case <= s['to'] + 1e-6][-1]
    under.append(dict(s9, **{'from': t_case, 'to': r3(t_case + 0.28), 'srcFrom': r3(s9['srcFrom'] + (s9['to'] - s9['from']) - 1 / 30), 'freeze': True, 'zoom': s9['zoom'][-1][1]}))
    case = [P('duncan_bench', t_case, t_tim, 1.0, 1.1, cy=[[t_case, 700], [t_tim, 640]], tag='TIM DUNCAN · SAN ANTONIO SPURS · 1997–2016',
              enter={'mode': 'left', 'dur': 0.22, 'line': GOLD}),
            P('duncan_2011', t_tim, t_pop, 1.12, 1.24, cy=[[t_tim, 760], [t_pop, 700]], tag='TIM DUNCAN'),
            P('pop_up', t_pop, t_hard, 1.0, 1.1, cx=[[t_pop, 840], [t_hard, 900]], tag='GREGG POPOVICH · HEAD COACH'),
            P('pop_side', t_hard, t_said, 1.15, 1.32, cy=[[t_hard, 900], [t_said, 820]], tag='GREGG POPOVICH'),
            P('duncan_2011', t_said, t_crit, 1.0, 1.08, cy=[[t_said, 820], [t_crit, 780]], tag='TIM DUNCAN'),
            P('duncan_bench', t_crit, r3(t_end + 0.3), 1.3, 1.45, cy=[[t_crit, 560], [t_end, 520]], tag='TIM DUNCAN')]
    for h in case:
        h['shade'] = {'all': 0.22}
    segs = [s for s in segs if s['to'] > s['from']]
    segs = sorted(hook + segs + case + under, key=lambda s: (s['from'], 0 if s.get('freeze') or s.get('type') == 'photo' and s['from'] == t_hook3d else 1))
    for s in segs:
        if s.get('enter') is None:
            s.pop('enter', None)
    titles = [
        {'from': 1.5, 'to': r3(wt('watch') - 0.1), 'kicker': 'E2A MINDSET · EP10', 'lines': ['RESPECT', 'YOUR COACH'], 'accent': [1], 'y': 150, 'size': 112},
        {'from': r3(wt('coach') - 0.1), 'to': r3(wt('shakes') - 0.1), 'kicker': "COACH'S CORRECTION", 'lines': ['SINK EARLY.'], 'accent': [0], 'y': 150, 'size': 96},
        {'from': r3(meta['map'][4]['edit'][0] + 0.12), 'to': r3(wt('same', 3) - 0.1), 'lines': ['NEXT POSSESSION.'], 'accent': [0], 'y': 150, 'size': 92},
        {'from': r3(wt('same', 3) - 0.05), 'to': r3(wt('before') - 0.1), 'kicker': 'SAME CORRECTION', 'lines': ['DIFFERENT', 'PLAYER.'], 'accent': [1], 'y': 150, 'size': 96},
        {'from': r3(wt('before') - 0.05), 'to': r3(wt('before', 2) - 0.05), 'kicker': 'HIS QUESTION', 'lines': ['BEFORE THE PASS', 'OR ON THE PASS?'], 'accent': [1], 'y': 150, 'size': 84},
        {'from': r3(wt('before', 2) - 0.02), 'to': r3(wt('next', 2) - 0.05), 'kicker': 'COACH', 'lines': ['BEFORE.'], 'accent': [0], 'y': 150, 'size': 110},
        {'from': r3(wt('next', 2) - 0.05), 'to': r3(wt('respecting') - 0.1), 'lines': ['NEXT POSSESSION.'], 'accent': [0], 'y': 150, 'size': 92},
        {'from': r3(t_case + 0.05), 'to': r3(t_tim), 'lines': ['ASK TO UNDERSTAND,', 'NOT TO DEFEND.'], 'accent': [1], 'y': 980, 'size': 84},
        {'from': r3(wt('nineteen') - 0.05), 'to': t_pop, 'lines': ['19 SEASONS.', 'ONE COACH.'], 'accent': [1], 'y': 980, 'size': 100},
        {'from': r3(wt('five') - 0.05), 'to': t_hard, 'kicker': '1999 · 2003 · 2005 · 2007 · 2014', 'lines': ['5 TITLES', 'TOGETHER'], 'accent': [0], 'y': 980, 'size': 104},
        {'from': t_crit, 'to': r3(t_end), 'kicker': 'GREGG POPOVICH · 12 JULY 2016', 'lines': ['"COACH HIM', 'CRITICALLY."'], 'accent': [1], 'y': 980, 'size': 100},
        {'from': r3(wt('being', 2) - 0.05), 'to': DUR, 'lines': ['BEING COACHABLE', 'IS A COMPETITIVE', 'ADVANTAGE.'], 'accent': [2], 'y': 170, 'size': 92}]
    flashes = [{'t': 0.0, 'dur': 0.18, 'o': 0.55}, {'t': 0.72, 'dur': 0.12, 'o': 0.35}, {'t': 1.5, 'dur': 0.12, 'o': 0.35},
               {'t': t_case, 'dur': 0.16, 'o': 0.4}]
    stamps = [{'from': r3(wt('advantage', end=True) + 0.1), 'to': DUR, 'src': G.BRAND, 'x': 470, 'y': 1395, 'w': 140}]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': G.subs(), 'titles': titles, 'trails': [], 'marks': [], 'chips': [],
            'bars': [], 'stamps': stamps, 'flashes': flashes, 'theme': G.THEME, 'previewTag': None, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/ep10/plates-meta.json')
    ap.add_argument('--plates', default='mindset10/plates.mp4')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates)
    json.dump(p, open(a.out, 'w'), indent=1)
    first_photo = min(s['from'] for s in p['segs'] if s['type'] == 'photo')
    print(a.out, p['duration'], len(p['segs']), 'segs; first photo at', first_photo,
          '; case starts', min(s['from'] for s in p['segs'] if s['type'] == 'photo' and s['from'] > 5))
