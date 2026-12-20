#!/usr/bin/env python3
"""THE ART OF PLAYING POINT GUARD V003 - E2ACinematic props (9:16, 37.0 s, ONE cycle) on the plates of _gen-pg3-plates.py.
Owner Master Prompt V002: no logo or series intro at the start, no permanent SCAN-READ-EXECUTE bar, no small headers, no
repeated logos; one highlight at a time, 1-4 word texts; hook text shown once; CTA integrated ~0.9 s; visual loop (the last
shot is the catch / face-up / first dribble of the hook play, ending on the plate frame where the video starts).
E2A Minimal White Subtitles (phrase groups on the real voice). Transitions: hard cuts, 6-frame wipes between the three reads.
  python3 tactical/episodes/pointguard/v3/_gen-pg3-cinematic.py --out /tmp/pg3/props-master.json [--nosubs]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pg3_edit as ED  # noqa: E402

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
    if ED.TRIAL:
        # TRIAL (owner 20 Dec: much more different than the original): a different EDIT of the same plates + take.
        # cold open = the payoff (extra pass -> corner three) as a flash-forward, hard cuts only (no wipes),
        # and the film ends on the hook play (player height) under the CTA instead of the corner three.
        r01, r10a = M['r01'], M['r10a']
        segs[0].update(srcFrom=r3(DUR - (r01['edit'][1] - r01['edit'][0])))
        segs[-1].update(srcFrom=0.0)
    for s, m in zip(segs, meta['map']):
        if m['id'] in WIPES and not ED.TRIAL:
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
    # V003: the image demonstrates the narration; text = 1-3 words per beat, one at a time
    title(0.1, E('r01')[1] - 0.05, ['THE BEST POINT GUARDS', "SEE WHAT YOU DON'T"] if ED.TRIAL else ['GREAT POINT GUARDS', 'SEE THE NEXT PLAY'], [1], 92)  # owner hook text, shown once
    th, ts, tc = wt('help'), wt('spacing'), wt('clock')
    title(th - 0.05, ts - 0.05, ['HELP'], [0])
    title(ts - 0.05, tc - 0.05, ['SPACE'], [0])
    title(tc - 0.05, E('r02')[1] - 0.05, ['CLOCK'], [0])
    # shot clock: real time, no freeze in r02 -> 14 -> 13 coherent (starts on the word, runs at 1 s/s)
    clocks = [{'from': r3(tc - 0.05), 'to': r3(E('r02')[1] - 0.05), 'start': 14.0, 'rate': 1.0, 'x': 790, 'y': 1150, 'label': 'SHOT CLOCK'}]
    title(wt('push') - 0.1, E('r03')[1] - 0.05, ['PUSH'], [0], 130)
    title(wt('organize') - 0.1, E('r04')[1] - 0.05, ['ORGANIZE'], [0], 120)
    for sid, ids, q, qw, qn, aw, a_txt in (('r05', ('r05a', 'r05b'), 'DROP', 'drops', 1, 'attack', 'SPACE'),
                                           ('r06', ('r06', 'r06'), 'UP', 'up', 1, 'roller', 'ROLLER'),
                                           ('r07', ('r07', 'r07'), 'HELP', 'commits', 1, 'shooter', 'SHOOTER')):
        a, b = E(ids[0])[0], E(ids[1])[1]
        tq, ta = wt(qw, qn), wt(aw)
        title(max(a + 0.1, tq - 0.25), ta - 0.1, [q], [])
        title(ta - 0.1, b - 0.08, [q, a_txt], [1])
    title(wt('both') - 0.08, wt('change') - 0.08, ['BOTH HANDS'], [0])
    title(wt('change') - 0.08, wt('pull') - 0.08, ['CHANGE PACE'], [0])
    title(wt('pull') - 0.08, E('r08')[1] - 0.05, ['PULL UP'], [0])
    title(wt('contain') - 0.1, wt('communicate') - 0.1, ['CONTAIN'], [0])
    title(wt('communicate') - 0.1, E('r09')[1] - 0.05, ['COMMUNICATE'], [0], 96)   # the ball screen is really coming (marker on 5)
    title(wt('make') - 0.15, 35.85, ['MAKE EVERYONE', 'BETTER'], [1], 100)        # BETTER in gold
    chips = [{'from': 35.9, 'to': 36.95, 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1430, 'size': 36, 'plate': True}]
    words = ED.edit_words()
    S = [] if nosubs else groups(words, maxw=9 if ED.TRIAL else 7)
    if ED.TRIAL:
        for t in T:                      # subtitles high, titles under them (dark stands), other typography: not the master layout
            t['y'] = 420
            t['size'] = min(t['size'], 84)
        T[0].update(size=72, lines=['THE BEST', 'POINT GUARDS', "SEE WHAT YOU DON'T"], accent=[2])
        for c in chips:
            c.update(y=1520, size=28)
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': T, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': clocks, 'badges': [], 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 250 if ED.TRIAL else 1480, 'typo': 'C' if ED.TRIAL else 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/pg3/plates-meta.json')
    ap.add_argument('--plates', default='pg3/plates.mp4')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.nosubs)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
    for t in p['titles']:
        print(f"  T {t['from']:6.2f}-{t['to']:6.2f} {' / '.join(t['lines'])}")
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
