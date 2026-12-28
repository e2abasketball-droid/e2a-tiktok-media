#!/usr/bin/env python3
"""ONE SCREEN. TWO WAYS TO SCORE. V001 - E2ACinematic props (9:16, ONE cycle) on the plates of _gen-osts-plates.py.
Owner Master Prompt V001: hook text "ONE SCREEN." at 0.2 s + "TWO WAYS TO SCORE." at 0.9 s (TWO WAYS TO SCORE in gold), 1-3 word
labels one at a time (PASS & CUT / LIFT / SCREEN / READ 01 SHOOT / READ 02 PASS / ONE ACTION TWO READS), question + discreet CTA.
E2A Minimal White Subtitles on the real voice (edit words from the real STT). Gold wipes: hook -> setup and read 01 -> read 02.
TRIAL (OSTS_TRIAL=1 env, owner rule 20 Dec "trials mucho mas distintos"): alt hook line from the SAME take, 1.2 s payoff cold open
(read 02 layup) before the hook, hard cuts only, titles low / subs high, typo C, no wipes; zoom/grade in final-osts.sh.
  python3 tactical/episodes/osts/_gen-osts-cinematic.py --out /tmp/os/props-master.json [--nosubs]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import osts_edit as ED  # noqa: E402

GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
wt = ED.wt
TRIAL = ED.TRIAL
COLD = 1.2 if TRIAL else 0.0         # trial: payoff cold open (read 02 finish) before the hook
WIPES = () if TRIAL else ('s1', 'rb')
Y, SZ = (1180, 96) if TRIAL else (120, 104)


def groups(words, maxw=6):
    out, cur = [], []
    for w in words:
        cur.append(w)
        weak = w['text'].lower() in ('to', 'the', 'and', 'a', 'if', 'for')    # never end a line on a weak word
        if w['text'][-1] in '.,?!:' or (len(cur) >= maxw and not weak):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    fixed = []
    for g in out:   # very short phrases ("One screen.") join the next one when they are close and the group stays short
        if fixed and len(fixed[-1]) <= 2 and g[0]['start'] - fixed[-1][-1]['end'] < 0.25 and len(fixed[-1]) + len(g) <= 5:
            fixed[-1] = fixed[-1] + g
        else:
            fixed.append(g)
    res = [{'from': r3(g[0]['start'] - 0.05), 'to': r3(g[-1]['end'] + 0.3), 'text': ' '.join(w['text'] for w in g)} for g in fixed]
    for a, b in zip(res, res[1:]):
        a['to'] = min(a['to'], b['from'])
    return res


def build(meta, plates, nosubs=False):
    DUR = r3(ED.DUR + COLD)
    M = {m['id']: m for m in meta['map']}
    E = lambda i: [r3(x + COLD) for x in M[i]['edit']]
    W = lambda *a, **k: r3(wt(*a, **k) + COLD)
    segs = []
    if TRIAL:   # cold open: the layup of read 02 (plate rb2 last 1.2 s)
        rb2 = M['rb2']
        segs.append({'type': 'plate', 'from': 0.0, 'to': COLD, 'src': plates, 'srcFrom': r3(rb2['plate'] + 0.45), 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02})
    for m in meta['map']:
        a, b = E(m['id'])
        segs.append({'type': 'plate', 'from': a, 'to': b, 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02})
    for s, m in zip(segs[1:] if TRIAL else segs, meta['map']):
        if m['id'] in WIPES:
            s['enter'] = {'mode': 'left' if m['id'] == 's1' else 'right', 'dur': 0.2, 'line': GOLD}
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
    h_end = E('h3')[1] - 0.05
    if TRIAL:
        title(0.08, COLD - 0.05, ["WHO'S OPEN?"], [0], 92)
        title(COLD + 0.1, h_end, ['THIS SCREEN', 'FORCES A CHOICE'], [1], 92)
    else:
        title(0.2, 0.9, ['ONE SCREEN.'], [], 112)                                  # hook text 1 at 0.2 s
        title(0.9, h_end, ['ONE SCREEN.', 'TWO WAYS TO SCORE.'], [1], 104)         # hook text 2 at 0.9 s, gold
    s1a, s1b = E('s1')
    title(W('passes') - 0.1, W('receive') - 0.25, ['PASS & CUT'], [0])
    title(W('receive') - 0.25, W('screens') - 0.1, ['LIFT'], [0])
    title(W('screens') - 0.1, W('finds') - 0.1, ['SCREEN'], [0])
    title(W('finds') - 0.1, s1b - 0.05, ['1 FINDS 3'], [0])
    ra_a, ra_b = E('ra')
    title(ra_a + 0.05, W('catch') - 0.1, ['READ 01'], [])
    title(W('catch') - 0.1, ra_b - 0.05, ['READ 01', 'SHOOT'], [1])
    rb_a, rb_b = E('rb')
    title(rb_a + 0.05, W('commit') - 0.1, ['READ 02'], [])
    title(W('commit') - 0.1, W('cuts', 2) - 0.1, ['READ 02', 'TWO ON THREE'], [1], 96)
    title(W('cuts', 2) - 0.1, E('rb2')[1] - 0.05, ['READ 02', 'PASS'], [1])
    title(E('r1')[0] + 0.05, E('r2')[0], ['ONE ACTION'], [0])
    title(E('r2')[0], W('How') - 0.1, ['TWO READS'], [0])
    title(W('How') - 0.1, r3(DUR - 1.3), ['HOW WOULD YOU', 'GUARD IT?'], [1], 100)
    chips = [{'from': r3(DUR - 1.25), 'to': r3(DUR - 0.05), 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1430, 'size': 36, 'plate': True}]
    if TRIAL:   # trial look: labels as navy plates with a gold edge (chips), low; no big display titles (readable on the floor)
        for t in T:
            for i, l in enumerate(t['lines']):
                chips.append({'from': r3(t['from'] + 0.08 * i), 'to': t['to'], 'text': l, 'y': 1120 + i * 96, 'size': 50, 'plate': True})
        T = []
    words = [dict(w, start=r3(w['start'] + COLD), end=r3(w['end'] + COLD)) for w in ED.edit_words()]
    S = [] if nosubs else groups(words, maxw=5 if TRIAL else 6)
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': T, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': [], 'badges': [], 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 300 if TRIAL else 1480, 'typo': 'C' if TRIAL else 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/os/plates-meta.json')
    ap.add_argument('--plates', default='osts/plates.mp4')
    ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.nosubs)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
    for t in p['titles']:
        print(f"  T {t['from']:6.2f}-{t['to']:6.2f} {' / '.join(t['lines'])}")
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
