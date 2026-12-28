#!/usr/bin/env python3
"""ZONE OVERLOAD V001 - E2ACinematic props (9:16) on the 3D plates of _gen-zo-plates.py (built on the hook-A master timeline).

MASTER (ZO_HOOK=A, owner hook "This is how you destroy a 2-3 zone... without shooting a single three."):
  frame 0 = the organised 2-3 with ZONE OVERLOAD on screen (no logo intro, no black), DESTROY / THE 2-3 ZONE on "destroy",
  the preview of the free finish under "without shooting a single three"; one editorial title per teaching beat (SCREEN THE
  TOP, FORCE THE HELP, DOUBLE PIN, ATTACK BEHIND THE ZONE, WIDE OPEN, READ 2, BEFORE / AFTER, MAKE IT MOVE.) + discreet CTA.
  E2A Minimal White subtitles from the REAL STT words (the words of a title on screen are not repeated in the subtitles).
HOOK B / C (ZO_HOOK=B|C): the same take's alternative hooks; the hook picture is the same opening shortened by |SHIFT| at the
  end of h1 (the organised 2-3 stays on frame 0), the body is the master picture shifted by SHIFT; hook titles follow the line.
TRIAL (--trial, uses hook B; owner rule 20 Dec: MUCH more different): cold open on the PAYOFF (the cut arriving, WIDE OPEN
  freeze, the finish) under "Three screens, five defenders, one wide-open layup", then the explanation; no display titles
  (low navy chips), subtitles at the TOP in typo C, hard cuts, 6 % punch-in + colder/saturated grade on every plate, another
  E2A library track (audio spec).
  ZO_HOOK=A python3 tactical/episodes/zoverload/_gen-zo-cinematic.py --out /tmp/zo/props-master.json [--nosubs]
  ZO_HOOK=B python3 tactical/episodes/zoverload/_gen-zo-cinematic.py --out /tmp/zo/props-trial.json --trial
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zo_edit as ED  # noqa: E402

GOLD, NAVY, CYAN, WHITE = '#C9A24D', '#0B1C3D', '#5FD3E6', '#FFFFFF'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
W = ED.wt
Y, SZ = 120, 104
SH = ED.SHIFT
HL = ED.hook_len()


def subtext(t):
    return t.replace('two-three', '2-3').replace('’', "'")


# semantic subtitle groups: a new group starts at these words. Body = (text, master edit time), shifted by SHIFT for B / C.
BODY_STARTS = [('First,', 5.58), ('to', 7.88), ('Now,', 10.04), ('As', 11.93), ('the', 13.66), ('the', 14.74), ('And', 17.85),
               ('The', 19.47), ('behind', 20.79), ('The', 23.39), ('A', 24.27), ('If', 27.57), ('the', 29.25), ("Don't", 32.04),
               ('make', 33.82), ('Follow', 34.9)]
HOOK_STARTS = {'A': ['without'], 'B': ['five', 'one'], 'C': ['you']}


def sem_groups(words):
    marks = [(t, at + SH) for t, at in BODY_STARTS]
    out, cur = [], []
    for w in words:
        k = w['text']
        brk = (w['start'] < HL and k in HOOK_STARTS[ED.HOOK]) or any(k == t and abs(w['start'] - at) < 0.25 for t, at in marks)
        if brk and cur:
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    res = [{'from': r3(g[0]['start'] - 0.05), 'to': r3(g[-1]['end'] + 0.3), 'text': subtext(' '.join(x['text'] for x in g))} for g in out]
    for a, b in zip(res, res[1:]):
        a['to'] = min(a['to'], b['from'])
    return res


def plate_segs(meta, plates):
    """master picture on the hook-X timeline: h1 shortened at its end by -SHIFT, everything after shifted by SHIFT"""
    segs = []
    for m in meta['map']:
        a, b = m['edit']
        s0 = m['plate']
        if m['id'] == 'h1':
            b = b + SH
        elif m['id'] != 'h1':
            a, b = a + SH, b + SH
        segs.append({'type': 'plate', 'from': r3(a), 'to': r3(b), 'src': plates, 'srcFrom': r3(s0), 'tone': {'b': 1.0, 's': 1.0},
                     'grade': 0.02})
    assert abs(segs[-1]['to'] - ED.DUR) < 0.01, (segs[-1]['to'], ED.DUR)
    return segs


def build(meta, plates, nosubs=False):
    DUR = r3(ED.DUR)
    M = {m['id']: m for m in meta['map']}
    E = lambda i: (r3(M[i]['edit'][0] + (0 if i == 'h1' else SH)), r3(M[i]['edit'][1] + SH))
    segs = plate_segs(meta, plates)
    T = []

    def title(a, b, lines, accent=(), size=SZ, kicker=None, color=None, y=Y):
        T.append({'from': r3(a), 'to': r3(b), 'lines': list(lines), 'accent': list(accent), 'y': y, 'size': size,
                  **({'kicker': kicker} if kicker else {}), **({'accentColor': color} if color else {})})
    KICK = 'ZONE OVERLOAD'
    if ED.HOOK == 'A':
        t_des, t_without = W('destroy') - 0.05, W('without') - 0.08
        title(-0.4, t_des, ['ZONE', 'OVERLOAD'], [1], 124)                 # fully on at frame 0
        title(t_des, t_without, ['DESTROY', 'THE 2-3 ZONE'], [0], 118, KICK)
        hook_titled = (t_des, t_without)
    elif ED.HOOK == 'B':
        t3, t5, t1 = W('three') - 0.05, W('five') - 0.05, W('one') - 0.05
        title(-0.4, t5, ['THREE', 'SCREENS'], [0], 124, KICK)
        title(t5, t1, ['FIVE', 'DEFENDERS'], [0], 124, KICK)
        title(t1, HL - 0.08, ['ONE', 'OPEN LAYUP'], [1], 124, KICK)
        hook_titled = (0.0, HL)
    else:
        t_you = W('you') - 0.05
        title(-0.4, t_you, ['ZONE', 'OVERLOAD'], [1], 124)
        title(t_you, HL - 0.08, ['KNOW', 'THIS PLAY'], [1], 118, KICK)
        hook_titled = (t_you, HL)
    s1, s2, s3, s5, s6a, s7, s8a, s8b, s9 = (E(k) for k in ('s1', 's2', 's3', 's5', 's6a', 's7', 's8a', 's8b', 's9'))
    title(W('step-up') - 0.1, s1[1] - 0.1, ['SCREEN', 'THE TOP'], [1], 104)
    title(s2[0] + 0.05, s2[1] - 0.05, ['FORCE', 'THE HELP'], [1], 104, color=CYAN)
    title(W('screen', 2) - 0.1, s3[1] - 0.6, ['DOUBLE', 'PIN'], [1], 112)
    title(W('cuts') - 0.1, s5[1] - 0.05, ['ATTACK BEHIND', 'THE ZONE'], [1], 96)
    title(s6a[0], E('s6b')[1] - 0.1, ['WIDE', 'OPEN'], [1], 132)
    title(s7[0] + 0.05, s7[1] - 0.1, ['READ 2', 'KEEP ATTACKING'], [0], 96, color=CYAN)
    title(s8a[0] + 0.03, s8a[1], ['BEFORE'], [], 96)
    title(s8b[0], W('make') - 0.08, ['AFTER'], [0], 96)
    title(W('make') - 0.08, s8b[1], ['MAKE IT', 'MOVE.'], [1], 124, 'AFTER')     # the AFTER label stays as the kicker
    title(s8b[1], s9[0] + 1.6, ['MAKE IT', 'MOVE.'], [1], 124)
    chips = []   # the CTA is spoken and subtitled (no duplicate chip over the subtitles)
    words = [w for w in ED.edit_words() if not (hook_titled[0] <= w['start'] < hook_titled[1])]
    S = [] if nosubs else [dict(g, contrast=True) for g in sem_groups(words)]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': T, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': [], 'badges': [], 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 1450, 'typo': 'B'}


def build_trial(meta, plates, nosubs=False):
    assert ED.HOOK == 'B', 'the trial uses hook B (ZO_HOOK=B)'
    DUR = r3(ED.DUR)
    M = {m['id']: m for m in meta['map']}
    # cold open (plates time): the cut arriving + pass, the WIDE OPEN freeze, the finish (rim cam)
    cold = [(22.95, 23.9), (23.9, 24.95)]
    used = sum(b - a for a, b in cold)
    cold.append((24.95, 24.95 + (HL - used)))
    segs, t = [], 0.0
    for a, b in cold:
        segs.append({'from': r3(t), 'to': r3(t + b - a), 'srcFrom': r3(a)})
        t += b - a
    assert abs(t - HL) < 0.01
    for m in meta['map']:
        if m['id'] in ('h1', 'h2'):
            continue
        a, b = m['edit']
        segs.append({'from': r3(a + SH), 'to': r3(b + SH), 'srcFrom': r3(m['plate'])})
    segs[-1]['to'] = DUR
    for x, y in zip(segs, segs[1:]):
        assert abs(x['to'] - y['from']) < 0.01, (x, y)
    segs = [dict(s, type='plate', src=plates, zoom=1.06, tone={'b': 0.97, 's': 1.12}, grade=0.07) for s in segs]
    E = lambda i: (r3(M[i]['edit'][0] + SH), r3(M[i]['edit'][1] + SH))
    chips = []

    def chip(a, b, text, y=1180, size=46):
        chips.append({'from': r3(a), 'to': r3(b), 'text': text, 'y': y, 'size': size, 'plate': True})
    chip(0.1, HL - 0.05, 'BEAT THE 2-3 ZONE')
    chip(W('step-up') - 0.1, E('s1')[1] - 0.1, '1 · STEP-UP SCREEN')
    chip(E('s2')[0] + 0.05, E('s3')[0] + 1.4, '2 · FORCE THE HELP')
    chip(W('screen', 2) - 0.1, E('s3')[1] - 0.4, '3 · DOUBLE PIN')
    chip(W('cuts') - 0.1, E('s5')[1], '4 · BASELINE CUT')
    chip(E('s6a')[0], E('s6b')[1] - 0.1, 'WIDE OPEN')
    chip(E('s7')[0] + 0.05, E('s7')[1] - 0.1, 'READ 2 · HE STAYS')
    chip(E('s8a')[0], E('s8a')[1], 'BEFORE')
    chip(E('s8b')[0], E('s8b')[1], 'AFTER')
    S = [] if nosubs else sem_groups(ED.edit_words())
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': [], 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': [], 'badges': [], 'theme': THEME, 'previewTag': None,
            'previewAll': True, 'subY': 300, 'typo': 'C'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/zo/plates-meta.json')
    ap.add_argument('--plates', default='zo/plates.mp4')
    ap.add_argument('--nosubs', action='store_true')
    ap.add_argument('--trial', action='store_true')
    a = ap.parse_args()
    meta = json.load(open(a.meta))
    p = (build_trial if a.trial else build)(meta, a.plates, a.nosubs)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, ED.HOOK, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles', len(p['chips']), 'chips')
    for t in p['titles']:
        print(f"  T {t['from']:6.2f}-{t['to']:6.2f} {' / '.join(t['lines'])}")
    for c in p['chips']:
        print(f"  C {c['from']:6.2f}-{c['to']:6.2f} {c['text']}")
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
