#!/usr/bin/env python3
"""THE ART OF PLAYING POINT GUARD V002 - E2ACinematic props (9:16, 37.5 s, ONE cycle) on the plates of _gen-pg2-plates.py.
Owner Master Prompt V002: no logo or series intro at the start, no permanent SCAN-READ-EXECUTE bar, no small headers, no
repeated logos; one highlight at a time, 1-4 word texts; hook text shown once; CTA integrated ~0.9 s; visual loop (the last
shot is the catch / face-up / first dribble of the hook play, ending on the plate frame where the video starts).
E2A Minimal White Subtitles (phrase groups on the real voice). Transitions: hard cuts, 6-frame wipes between the three reads.
  python3 tactical/episodes/pointguard/v2/_gen-pg2-cinematic.py --out /tmp/pg2/props-master.json [--nosubs]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pg2_edit as ED  # noqa: E402

GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
wt = ED.wt
WIPES = ('r06', 'r07')              # read 1 -> read 2 -> read 3 (same framing, same instant: a wipe says "again")
Y, SZ = 120, 104                    # one title position for the whole film (top safe zone)


def groups(words, maxw=7):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['text'][-1] in '.,?!:' or len(cur) >= maxw:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    fixed = []
    for g in out:
        # a lone question word ("Numbers?") joins its answer ("Push.") when they are close
        if fixed and len(fixed[-1]) <= 2 and fixed[-1][-1]['text'].endswith('?') and g[0]['start'] - fixed[-1][-1]['end'] < 0.4 and len(fixed[-1]) + len(g) <= 5:
            fixed[-1] = fixed[-1] + g
        else:
            fixed.append(g)
    res = [{'from': r3(g[0]['start'] - 0.05), 'to': r3(g[-1]['end'] + 0.3), 'text': ' '.join(w['text'] for w in g)} for g in fixed]
    for a, b in zip(res, res[1:]):
        a['to'] = min(a['to'], b['from'])
    return res


def build(meta, plates, nosubs=False):
    DUR = ED.DUR
    M = {m['id']: m for m in meta['map']}
    E = lambda i: M[i]['edit']
    segs = []
    for m in meta['map']:
        segs.append({'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02})
    for s, m in zip(segs, meta['map']):
        if m['id'] in WIPES:
            s['enter'] = {'mode': 'left' if m['id'] == 'r06' else 'right', 'dur': 0.2, 'line': GOLD}
    under = []
    for k, sg in enumerate(segs):
        if sg.get('enter') and k > 0:
            pv = segs[k - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            under.append(dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True}))
            under[-1].pop('enter', None)
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))

    T = []
    def title(a, b, lines, accent=(), size=SZ):
        T.append({'from': r3(a), 'to': r3(b), 'lines': list(lines), 'accent': list(accent), 'y': Y, 'size': size})
    # R01 hook text, once
    title(0.1, E('r02')[0] + 1.85, ['GREAT POINT GUARDS', 'SEE THE NEXT PLAY'], [1], 92)  # owner hook text, shown once
    # R02 scan: HELP, SPACE, CLOCK in sequence (the new word gold, the earlier ones white)
    th, ts, tc = wt('help'), wt('spacing'), wt('clock')
    title(th - 0.05, ts - 0.05, ['HELP'], [0])
    title(ts - 0.05, tc - 0.05, ['HELP · SPACE'], [])
    title(tc - 0.05, E('r02')[1] - 0.05, ['HELP · SPACE · CLOCK'], [], 88)
    clocks = [{'from': r3(tc - 0.05), 'to': r3(E('r02')[1] - 0.05), 'start': 14.0, 'rate': 1.0, 'x': 790, 'y': 1150, 'label': 'SHOT CLOCK'}]
    # R03 / R04 tempo
    title(wt('push') - 0.1, E('r03')[1] - 0.05, ['PUSH'], [0], 130)
    title(wt('organize') - 0.1, E('r04')[1] - 0.05, ['ORGANIZE'], [0], 120)
    # R05-R07 the three reads: the defender's choice (white) then the answer (gold)
    for sid, q, qw, aw, a_txt in (('r05', 'DROP', 'drops', 'attack', 'SPACE'), ('r06', 'UP', 'up', 'roller', 'ROLLER'), ('r07', 'HELP', 'commits', 'shooter', 'SHOOTER')):
        a, b = E(sid)
        tq = wt(qw, 2 if qw == 'help' else 1) if qw != 'up' else wt('up', 1)
        ta = wt(aw)
        title(max(a + 0.1, tq - 0.25), ta - 0.1, [q], [])
        title(ta - 0.1, b - 0.08, [q, a_txt], [1])
    # R08 skills: one chip-sized title at a time
    title(wt('both') - 0.08, wt('change') - 0.08, ['BOTH HANDS'], [0])
    title(wt('change') - 0.08, wt('pull') - 0.08, ['CHANGE PACE'], [0])
    title(wt('pull') - 0.08, E('r08')[1] - 0.05, ['PULL UP'], [0])
    # R09 defense
    title(wt('contain') - 0.1, wt('communicate') - 0.1, ['CONTAIN'], [0])
    title(wt('communicate') - 0.1, E('r09')[1] - 0.05, ['COMMUNICATE'], [0], 96)
    # R10 payoff
    title(wt('make') - 0.15, E('r10')[1] - 0.02, ['MAKE EVERYONE', 'BETTER'], [1], 100)
    # R11 CTA (integrated, ~0.95 s), then the loop frame
    a11, b11 = E('r11')
    chips = [{'from': r3(a11 + 0.08), 'to': r3(a11 + 1.03), 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1430, 'size': 36, 'plate': True}]
    words = ED.edit_words()
    S = [] if nosubs else groups(words)
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': T, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': clocks, 'badges': [], 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/pg2/plates-meta.json')
    ap.add_argument('--plates', default='pg2/plates.mp4')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.nosubs)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
    for t in p['titles']:
        print(f"  T {t['from']:6.2f}-{t['to']:6.2f} {' / '.join(t['lines'])}")
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
