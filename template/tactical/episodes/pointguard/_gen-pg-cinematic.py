#!/usr/bin/env python3
"""THE ART OF PLAYING POINT GUARD (MASTER YOUR POSITION EP01) - E2ACinematic props (9:16, 64.0 s) on the plates of
_gen-pg-plates.py. One single cycle (no repeated edit inside the file).
Acts: hook (player height -> freeze -> overhead, four thin options) -> SCAN (shot clock in the arena) -> tempo (PUSH / ORGANIZE)
-> pick and roll: MAKE THE DEFENSE CHOOSE + READ A / B / C on ONE shared overhead framing (wipes between reads) -> BE A THREAT
-> skills montage -> defense -> leadership (SCAN / READ / EXECUTE again) -> MAKE EVERYONE BETTER + logo + CTA.
E2A Minimal White Subtitles (phrase groups synced to the real voice), editorial titles only for key moments; the series kit
(DecisionPhase, ShotClock, SeriesBadge) lives in src/cinematic/e2aPosition.tsx.
  python3 tactical/episodes/pointguard/_gen-pg-cinematic.py --out /tmp/pg/props-master.json [--trial] [--nosubs]
--trial  = the TRIAL version: same take, the ALTERNATIVE hook line (raw 46.2-50.48 'Most point guards watch the ball. The great
           ones watch everything.') replaces the hook line; different hook title. Same 64.0 s.
--nosubs = the no-subtitles deliverable (titles/graphics kept)."""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pg_edit as ED  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
wt = ED.wt
ALT = (46.2, 50.48, -46.1)            # raw a, raw b, offset (edit = raw + off): 'Most' at edit 0.30, ends before the scan chunk
WIPES = ('s7', 's8', 's9', 's10')     # into read A / read B / read C / scoring threat
TONE = {}                             # per-shot tone fixes after the luma check
# plates frames 131-502 (s3 camera pitch 64, s4 3 v 2 trailers 4 m back) and 1353-1529 (s13 kit swap: our PG in white on
# defence) re-rendered after the first pass; same props otherwise (plates-look2-fix.json)
FIX = [('fixA.mp4', 131, ('s3', 's4')), ('fixB.mp4', 1353, ('s13a', 's13b', 's13c'))]


def groups(words, maxw=5):
    """phrase groups: break at punctuation, never more than maxw words, never a 1-word orphan when avoidable"""
    out, cur = [], []
    for w in words:
        cur.append(w)
        end = w['text'][-1] in '.,?!:'
        if end or len(cur) >= maxw:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    fixed = []
    for g in out:
        if len(g) == 1 and fixed and not fixed[-1][-1]['text'][-1] in '.?!' and len(fixed[-1]) < 6:
            fixed[-1] = fixed[-1] + g
        else:
            fixed.append(g)
    res = [{'from': r3(g[0]['start'] - 0.05), 'to': r3(g[-1]['end'] + 0.25), 'text': ' '.join(w['text'] for w in g)} for g in fixed]
    for a, b in zip(res, res[1:]):
        a['to'] = min(a['to'], b['from'])
    return res


def build(meta, plates, trial=False, nosubs=False):
    DUR = ED.DUR
    M = {m['id']: m for m in meta['map']}
    def src_of(m):
        # re-rendered plate ranges (camera / kit / 3 v 2 fixes) live in their own files: (file, first frame) per shot
        for f, f0, ids_ in FIX:
            if m['id'] in ids_:
                return os.path.join(os.path.dirname(plates), f), r3(m['plate'] - f0 / 30)
        return plates, m['plate']
    segs = []
    for m in meta['map']:
        sp, sf = src_of(m)
        segs.append({'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': sp, 'srcFrom': sf,
                     'tone': TONE.get(m['id'], {'b': 1.0, 's': 1.0}), 'grade': 0.02})
    ids = [m['id'] for m in meta['map']]
    for s, i in zip(segs, ids):
        if i in WIPES:
            s['enter'] = {'mode': 'left' if i in ('s7', 's9') else 'right', 'dur': 0.22, 'line': GOLD}
    under = []
    for k, sg in enumerate(segs):
        if sg.get('enter') and k > 0:
            pv = segs[k - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            under.append(dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True}))
            under[-1].pop('enter', None)
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))

    E = lambda i: M[i]['edit']
    titles, chips, stamps, phases, clocks, badges = [], [], [], [], [], []
    # HOOK: no logo, no intro: the title lands on the freeze
    if trial:
        titles.append({'from': 1.5, 'to': r3(E('s2')[1] - 0.05), 'kicker': 'MASTER YOUR POSITION', 'lines': ['WATCH', 'EVERYTHING'], 'accent': [1], 'y': 150, 'size': 112})
    else:
        titles.append({'from': 1.5, 'to': r3(E('s2')[1] - 0.05), 'kicker': 'MASTER YOUR POSITION', 'lines': ['THINK TWO', 'MOVES AHEAD'], 'accent': [1], 'y': 150, 'size': 112})
    # SCAN
    titles.append({'from': r3(wt('scan') - 0.1), 'to': r3(E('s3')[1] - 0.1), 'kicker': 'STEP 1 · COURT VISION', 'lines': ['SCAN BEFORE', 'YOU ATTACK'], 'accent': [1], 'y': 70, 'size': 92})
    phases.append({'from': r3(wt('scan') - 0.1), 'to': r3(E('s3')[1] - 0.1), 'active': 0, 'y': 1640})
    clocks.append({'from': r3(wt('know') - 0.2), 'to': r3(E('s3')[1] - 0.1), 'start': 21.0, 'rate': 1.0, 'x': 790, 'y': 1150, 'label': 'SHOT CLOCK'})
    # TEMPO
    titles.append({'from': r3(wt('push') - 0.15), 'to': r3(E('s4')[1] - 0.1), 'kicker': 'TEMPO · 3 ON 2', 'lines': ['ADVANTAGE?', 'PUSH.'], 'accent': [1], 'y': 70, 'size': 96})
    titles.append({'from': r3(wt('advantage') - 0.15), 'to': r3(E('s5')[1] - 0.05), 'kicker': 'TEMPO · DEFENSE SET', 'lines': ['NO ADVANTAGE?', 'ORGANIZE.'], 'accent': [1], 'y': 70, 'size': 92})
    # PICK AND ROLL
    titles.append({'from': r3(E('s6')[0] + 0.1), 'to': r3(E('s6')[1] - 0.05), 'kicker': 'THE PICK AND ROLL', 'lines': ['MAKE THE', 'DEFENSE CHOOSE'], 'accent': [1], 'y': 70, 'size': 92})
    phases.append({'from': r3(E('s6')[0] + 0.1), 'to': r3(E('s6')[1] - 0.05), 'active': 0, 'y': 1640})
    for sid, kick, line, ans in (('s7', 'READ A · BIG DROPS', 'ATTACK THE SPACE', ('attack', 1)),
                                 ('s8', 'READ B · BIG STEPS UP', 'FIND THE ROLLER', ('look', 1)),
                                 ('s9', 'READ C · HELP COMMITS', 'FIND THE OPEN SHOOTER', ('find', 1))):
        a, b = E(sid)
        ta = wt(*ans)
        titles.append({'from': r3(a + 0.15), 'to': r3(b - 0.05), 'kicker': kick, 'lines': [line], 'accent': [0], 'y': 70, 'size': 84 if sid != 's9' else 74})
        phases.append({'from': r3(a + 0.15), 'to': r3(ta - 0.1), 'active': 1, 'y': 1640})
        phases.append({'from': r3(ta - 0.1), 'to': r3(b - 0.05), 'active': 2, 'y': 1640})
    # SCORING THREAT
    titles.append({'from': r3(E('s10')[0] + 0.2), 'to': r3(E('s11')[0]), 'kicker': 'YOUR SHOT OPENS THE FLOOR', 'lines': ['BE A THREAT.'], 'accent': [0], 'y': 70, 'size': 96})
    titles.append({'from': r3(E('s11')[0]), 'to': r3(E('s11')[1] - 0.05), 'kicker': 'TWO ON THE BALL = SOMEONE IS OPEN', 'lines': ['CREATE', 'ADVANTAGES.'], 'accent': [1], 'y': 70, 'size': 92})
    # SKILLS montage: the chips stack, one per cut
    for k, (sid, txt) in enumerate((('s12a', 'BOTH HANDS'), ('s12b', 'CHANGE OF PACE'), ('s12c', 'PULL-UP'), ('s12d', 'BALL SECURITY'))):
        chips.append({'from': r3(E(sid)[0] + 0.05), 'to': r3(E('s12d')[1] - 0.05), 'index': str(k + 1), 'text': txt, 'y': 110 + 86 * k, 'size': 40, 'plate': True})
    # DEFENSE
    titles.append({'from': r3(E('s13a')[0] + 0.1), 'to': r3(E('s13c')[1] - 0.05), 'kicker': 'ON DEFENSE', 'lines': ['CONTAIN.', 'COMMUNICATE.', 'COMPETE.'], 'accent': [2], 'y': 60, 'size': 78})
    # LEADERSHIP: the decision system once more on the final action, then the payoff
    a, b = E('s14')
    tsh = r3(a + (8.87 - 2.55) / 0.99)
    phases += [{'from': r3(a + 0.3), 'to': r3(a + 2.6), 'active': 0, 'y': 1640}, {'from': r3(a + 2.6), 'to': r3(a + 4.2), 'active': 1, 'y': 1640},
               {'from': r3(a + 4.2), 'to': r3(tsh + 0.4), 'active': 2, 'y': 1640}]
    titles.append({'from': r3(a + 0.3), 'to': r3(tsh - 0.3), 'kicker': 'LEADERSHIP', 'lines': ['NOT JUST', 'ASSISTS'], 'accent': [1], 'y': 70, 'size': 92})
    titles.append({'from': r3(tsh - 0.1), 'to': DUR, 'kicker': 'THE POINT GUARD', 'lines': ['MAKE EVERYONE', 'BETTER'], 'accent': [1], 'y': 70, 'size': 100})
    # END: logo + CTA after the last word (the voice ends ~59.4 s); the badge numbers the series
    tend = r3(ED.CH[-1]['words'][-1]['end'] + ED.CH[-1]['off'] + 0.35)
    stamps.append({'from': tend, 'to': DUR, 'src': BRAND, 'x': 450, 'y': 1180, 'w': 180})
    chips.append({'from': r3(tend + 0.3), 'to': DUR, 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1420, 'size': 36, 'plate': True})
    badges.append({'from': r3(tend + 0.15), 'to': DUR, 'series': 'MASTER YOUR POSITION', 'ep': 'EP01', 'num': '1', 'pos': 'THE POINT GUARD', 'y': 960, 'scrim': True})

    words = ED.edit_words()
    S = groups(words)
    if trial:
        alt = [w for w in ED.TAIL if ALT[0] <= w['start'] < ALT[1]]
        altw = [{'text': w['text'], 'start': r3(w['start'] + ALT[2]), 'end': r3(w['end'] + ALT[2])} for w in alt]
        S = groups(altw, 3) + [g for g in S if g['from'] > E('s2')[1] - 0.2]
        for x, y in zip(S, S[1:]):
            x['to'] = min(x['to'], y['from'])
    if nosubs:
        S = []
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': titles, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': stamps, 'phases': phases, 'clocks': clocks, 'badges': badges, 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/pg/plates-meta.json')
    ap.add_argument('--plates', default='pg/plates.mp4')
    ap.add_argument('--trial', action='store_true')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.trial, a.nosubs)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
    for s in p['subsV4']:
        print(f"  {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
