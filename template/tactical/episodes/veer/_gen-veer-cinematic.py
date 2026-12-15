#!/usr/bin/env python3
"""THE VEER ACTION (owner brief 2026-12-15) - E2ACinematic props of the master (9:16, 33.6 s).

Acts: I hook (3D close action) -> II THE VEER ACTION (title inside the live scene, no black card) -> III ball screen ->
IV the veer (EXPECTED ROLL dashed, erased; real path solid) -> V the defensive dilemma (shared decision frame) ->
VI 01 HELP (pin-down, diagonal pass, three) -> VII match cut to the SAME frame -> 02 STAY HOME (drive, layup) ->
VIII recap (two screens, two threats) -> IX close (type + discreet visual CTA, not spoken).
White minimal subtitles only (subsV4, E2A standard); editorial titles only on the key moments; ONE SCREEN ONE FOCUS.

  python3 tactical/episodes/veer/_gen-veer-cinematic.py --out /tmp/veer/props.json [--meta /tmp/veer/plates-meta.json] [--plates veer/plates.mp4]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from veer_edit import WORDS, DUR, edit_t, wt  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY, WHITE = '#C9A24D', '#0B1C3D', '#FFFFFF'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
TAG = 'INTERNAL PREVIEW · NOT PUBLISHED'
r3 = lambda x: round(x, 3)
PLATE_TONE = {'b': 1.0, 's': 1.0}

# natural phrase groups (1-2 lines), level 2 = key phrase; must add up to every word of the take (STT words)
GROUPS = [('One of the deadliest actions', 1), ('in basketball:', 1), ('the veer action.', 2), ('It starts like a pick and roll,', 1),
          ('but watch what the screener', 1), ('does next.', 1), ('Instead of rolling to the basket,', 1), ('he changes direction', 2),
          ('and sets another screen', 1), ('for the shooter.', 1), ('Now the defense has a problem.', 2), ('Help on the drive,', 2),
          ('and the shooter can come off the screen', 1), ('for an open three.', 1), ('Stay with the shooter,', 2), ('and the ball handler', 1),
          ('can attack the basket.', 1), ('Two screens, two threats,', 2), ('one intelligent action.', 2), ("That's the beauty", 1),
          ('of European basketball', 1)]
# subtitle text = the script's punctuation (the STT writes "basketball:" and drops the final full stop)
FIX = {'in basketball:': 'in basketball?', 'the veer action.': 'The Veer Action.', 'Two screens, two threats,': 'Two screens. Two threats.',
       'one intelligent action.': 'One intelligent action.', 'of European basketball': 'of European basketball.'}


def subs(skip, holds=()):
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
    for s in out:      # never show a subtitle while a wipe still covers part of the frame (owner rule: no half-hidden subtitles)
        for a, b in holds:
            if a - 0.06 <= s['from'] < b:
                s['from'] = r3(b + 0.02)
    return [s for s in out if not any(a <= s['from'] < b for a, b in skip)]


def build(meta, plates):
    AT = {m['id']: (m['edit'][0], m['plate']) for m in meta['map']}

    def plate(fr, to, shot, **kw):
        e0, p0 = AT[shot]
        d = {'type': 'plate', 'from': r3(fr), 'to': r3(to), 'src': plates, 'srcFrom': r3(p0 + (fr - e0)), 'tone': PLATE_TONE, 'grade': 0.02}
        d.update(kw)
        return d

    segs, titles, chips = [], [], []
    skip, holds = [], []
    for m in meta['map']:
        kw = {}
        if m['id'] == 'b1':
            kw['enter'] = {'mode': 'left', 'dur': 0.25, 'line': WHITE}       # the match cut back to the decision frame (a short wipe, no rewind)
            holds.append((m['edit'][0], m['edit'][0] + 0.25))
        if m['id'] == 'c1':
            segs.append(plate(m['edit'][0], 31.35, 'c1'))
            continue
        segs.append(plate(m['edit'][0], m['edit'][1], m['id'], **kw))
    # II THE VEER ACTION (inside the live establishing shot)
    titles.append({'from': r3(wt('veer') - 0.25), 'to': 4.45, 'kicker': 'E2A BASKETBALL · TACTICS', 'lines': ['THE VEER', 'ACTION'], 'accent': [1], 'y': 170, 'size': 124})
    skip += [(wt('the', 2) - 0.2, 4.5)]
    # VI / VII the two answers
    titles.append({'from': r3(wt('help') - 0.1), 'to': r3(wt('help') + 1.9), 'kicker': 'X2 HELPS ON THE DRIVE', 'lines': ['01 — HELP'], 'accent': [0], 'y': 170, 'size': 104})
    titles.append({'from': 21.0, 'to': r3(wt('stay') + 1.8), 'kicker': 'X2 STAYS WITH THE SHOOTER', 'lines': ['02 — STAY HOME'], 'accent': [0], 'y': 170, 'size': 104})
    # VIII recap (payoff): the type carries the line, the subtitle steps aside
    titles.append({'from': r3(wt('two') - 0.1), 'to': 28.85, 'lines': ['TWO SCREENS.', 'TWO THREATS.'], 'accent': [1], 'y': 170, 'size': 112})
    skip += [(wt('two') - 0.2, wt('two') + 0.1)]
    chips.append({'from': r3(wt('intelligent') - 0.1), 'to': 28.85, 'index': '1', 'text': 'INTELLIGENT ACTION', 'y': 1360, 'size': 24})
    # IX close: type-only card, the path draws the action (screen -> veer -> pin-down), discreet visual CTA (not spoken)
    segs.append({'type': 'legacy', 'from': 31.35, 'to': DUR, 'cutout': '', 'cutAspect': 1, 'cutH': 1, 'cutCX': 540, 'cutY': 0, 'num': '',
                 'path': [[700, 1080], [600, 930], [430, 900], [330, 760]], 'dots': [[600, 930], [330, 760]],
                 'at': {'cut': 31.35, 'path': [31.4, 32.2], 'lines': 31.45, 'cta': 32.3}, 'lines': ['THE VEER', 'ACTION.'],
                 'cta': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'brand': BRAND, 'credit': '3D = E2A didactic reconstruction'})
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(skip, holds), 'titles': titles, 'trails': [], 'marks': [], 'chips': chips, 'bars': [],
            'stamps': [], 'theme': THEME, 'previewTag': TAG, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/veer/plates-meta.json')
    ap.add_argument('--plates', default='veer/plates.mp4')
    ap.add_argument('--until', type=float)
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates)
    if a.until:
        p['duration'] = a.until
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, len(p['segs']), 'segs', len(p['subsV4']), 'subs')
