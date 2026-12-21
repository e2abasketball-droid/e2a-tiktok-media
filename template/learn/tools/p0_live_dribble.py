#!/usr/bin/env python3
"""P0 double-dribble fix (E2A Learn V005, 21 Dec 2026): keep the dribble ALIVE while the handler waits.

Problem (FIBA Official Basketball Rules 2024, Art. 24.1.3: a player shall not dribble a second time after his first
dribble has ended): several plays had  dribble -> hold (ball in the hands, no dribble, >= 0.15 s) -> dribble  for the
same player. The renderer (template/src/tactical/play.ts ballAtRaw) draws a hold without `dribble` as a ball held still
in the hands and the v33 rig (compile33.ts) gives it a 'gather' pose, so the picture shows a pick-up and a re-dribble.

Fix (minimal, data only, same precedent as compile33.ts dribbleGuard "merges back-to-back dribbles into ONE live
dribble"): the dribble A, the held segment(s) B and the dribble C become ONE live-dribble hold from A.from to C.to.
Tracks, passes, shots, marks, overlays and timing are untouched. Hand continuity: the merged hold starts with A's hand,
keeps A's crossovers and C's crossovers (re-timed as they were), and when A ends on one hand and C starts on the other a
crossover is added in the middle of B (play.ts / rig switch the hand on a low bounce there). A pocket / present (two-hand
handoff offer) inside B is dropped: presenting the ball with two hands ends the dribble; the fake now happens with the
dribble alive (the legal way to fake a dribble handoff and keep it).

  fix:     python3 p0_live_dribble.py fix   PROPS_IN PROPS_OUT [--plays deny,g4] [--report R.json]
  play:    python3 p0_live_dribble.py play  PLAY_IN.json PLAY_OUT.json            (a template/tactical/plays file)
  ranges:  python3 p0_live_dribble.py ranges PROPS R.json [--margin 0.25]         -> master frame ranges a-b,c-d of
           every shot that shows a changed play-time window (for master_splice.py --ranges)
  scan:    python3 p0_live_dribble.py scan  PROPS                                   (list the pattern, exit 1 if found)
"""
import argparse
import copy
import json
import sys

MIN_HELD = 0.15        # s held between two dribbles = a pick-up (same threshold as learn_qa_v3 TH3['dd_pickup'])


def _drib(e, p=None):
    return e.get('type') == 'hold' and bool(e.get('dribble')) and (p is None or e.get('player') == p)


def _held(e, p):
    return e.get('type') == 'hold' and not e.get('dribble') and e.get('player') == p


def side_at(e, t):
    """dribbleSide of play.ts at time t, as a sign (+1 right / -1 left)"""
    s = e.get('hand', 1) or 1
    for c in e.get('cross') or []:
        if t >= c:
            s = -s
    return s


def handed(e):
    return _drib(e) and (e.get('hand') is not None or bool(e.get('cross')))


def find(ball, min_held=MIN_HELD):
    """[(ia, [ib...], ic)]: dribble A, held B..., dribble C of the same player, B total >= min_held"""
    out, i = [], 0
    while i < len(ball) - 2:
        a = ball[i]
        # a zero-length 'dribble' (0.0-0.0, a kit's hand marker) is no dribble: compile33 draws no bounce (same rule as
        # learn_qa_v3 B-DOUBLE-DRIBBLE: the first dribble must last >= 0.1 s)
        if not _drib(a) or a['to'] - a['from'] < 0.1:
            i += 1
            continue
        p = a.get('player')
        j = i + 1
        while j < len(ball) and _held(ball[j], p):
            j += 1
        mids = list(range(i + 1, j))
        if mids and j < len(ball) and _drib(ball[j], p):
            held = sum(ball[k]['to'] - ball[k]['from'] for k in mids)
            if held >= min_held:
                out.append((i, mids, j))
                i = j
                continue
        i += 1
    return out


def fix_ball(ball, min_held=MIN_HELD):
    """returns (new ball list, changes). Repeats until no pattern is left (a chain A-B-C-B-D merges into one)."""
    ball = copy.deepcopy(ball)
    changes = []
    while True:
        hits = find(ball, min_held)
        if not hits:
            return ball, changes
        ia, mids, ic = hits[0]
        a, c = ball[ia], ball[ic]
        b0, b1 = ball[mids[0]]['from'], ball[mids[-1]]['to']
        s_end, s_c = side_at(a, a['to']), (c.get('hand', 1) or 1)
        cross = [x for x in (a.get('cross') or []) if a['from'] < x < a['to']]
        added = None
        if s_end != s_c:
            added = round((b0 + b1) / 2, 3)
            cross.append(added)
        cross += [x for x in (c.get('cross') or []) if c['from'] < x < c['to']]
        m = {'type': 'hold', 'player': a['player'], 'from': a['from'], 'to': c['to'], 'dribble': True}
        for k in ('handSet', 'clockFrom'):
            if k in a:
                m[k] = a[k]
        if a.get('hand') is not None:
            m['hand'] = a['hand']
        elif handed(a) or handed(c) or cross:
            m['hand'] = 1          # A's default hand (play.ts / compile33 both start a hand-less dribble on the right)
        if cross:
            m['cross'] = sorted(cross)
        if not handed(a) and not handed(c) and not cross:
            m.pop('hand', None)
        dropped = sorted({k for i in mids for k in ball[i] if k in ('pocket', 'present')})
        changes.append({'player': a['player'], 'dribble_a': [a['from'], a['to']], 'held': [b0, b1], 'held_s': round(b1 - b0, 3),
                        'dribble_c': [c['from'], c['to']], 'merged': [m['from'], m['to']], 'cross_added': added,
                        'dropped_keys': dropped, 'before': [a] + [ball[i] for i in mids] + [c], 'after': m})
        ball = ball[:ia] + [m] + ball[ic + 1:]


def fix_play(play, min_held=MIN_HELD):
    p = copy.deepcopy(play)
    p['ball'], ch = fix_ball(play['ball'], min_held)
    if ch:
        notes = p.get('notes')
        line = ('V005 P0 (FIBA Art. 24.1.3): dribble -> pick-up -> re-dribble merged into one live dribble '
                + ', '.join(f"{c['player']} {c['held'][0]:.2f}-{c['held'][1]:.2f}s" for c in ch))
        if isinstance(notes, list):
            p['notes'] = notes + [line]
        elif isinstance(notes, str):
            p['notes'] = notes + ' | ' + line
        else:
            p['notes'] = [line]
    return p, ch


def fix_props(props, only=None, min_held=MIN_HELD):
    P = copy.deepcopy(props)
    rep = {}
    for k, pl in P['episode']['plays'].items():
        if only and k not in only:
            continue
        newp, ch = fix_play(pl, min_held)
        if ch:
            P['episode']['plays'][k] = newp
            rep[k] = ch
    return P, rep


def _remap(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def master_frames(props, rep, margin=0.25, total_frames=None):
    """master frame ranges [(f0, f1)] where a changed play-time window [merged.from - margin, merged.to + margin] is
    on screen (whole frames, every shot of every changed play), merged when they touch"""
    ep = props['episode']
    fps = ep['fps']
    shots = ep['shots']
    out = []
    for si, s in enumerate(shots):
        k = s.get('play')
        if k not in rep:
            continue
        s_end = shots[si + 1]['at'] if si + 1 < len(shots) else (total_frames / fps if total_frames else s['at'] + 60)
        L = s_end - s['at']
        rm = s.get('remap') or [[0, 0], [L, L]]
        f0, f1 = int(round(s['at'] * fps)), int(round(s_end * fps)) - 1
        hit = []
        for f in range(f0, f1 + 1):
            pt = _remap(rm, f / fps - s['at'])
            if any(c['merged'][0] - margin <= pt <= c['merged'][1] + margin for c in rep[k]):
                hit.append(f)
        if hit:
            out.append([hit[0], hit[-1], s.get('id'), k])
    merged = []
    for a, b, sid, k in sorted(out):
        if merged and a <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], b)
            merged[-1][2].append(sid)
        else:
            merged.append([a, b, [sid]])
    return merged


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['fix', 'play', 'ranges', 'scan'])
    ap.add_argument('src')
    ap.add_argument('dst', nargs='?')
    ap.add_argument('--plays')
    ap.add_argument('--report')
    ap.add_argument('--margin', type=float, default=0.25)
    ap.add_argument('--frames', type=int, help='total master frames (end of the last shot)')
    a = ap.parse_args(argv)
    src = json.load(open(a.src))
    if a.cmd == 'scan':
        plays = src['episode']['plays'] if 'episode' in src else {src.get('id', 'play'): src}
        hits = {k: [(pl['ball'][i]['player'], pl['ball'][m[0]]['from'], pl['ball'][m[-1]]['to']) for i, m, _ in find(pl['ball'])]
                for k, pl in plays.items()}
        hits = {k: v for k, v in hits.items() if v}
        print(json.dumps(hits))
        return 1 if hits else 0
    if a.cmd == 'play':
        out, ch = fix_play(src)
        json.dump(out, open(a.dst, 'w'), indent=1)
        print(json.dumps([{k: v for k, v in c.items() if k not in ('before', 'after')} for c in ch]))
        return 0
    if a.cmd == 'fix':
        only = set(a.plays.split(',')) if a.plays else None
        out, rep = fix_props(src, only)
        json.dump(out, open(a.dst, 'w'), separators=(',', ':'))
        if a.report:
            json.dump(rep, open(a.report, 'w'), indent=1)
        print(json.dumps({k: [{kk: vv for kk, vv in c.items() if kk not in ('before', 'after')} for c in v] for k, v in rep.items()}))
        return 0
    rep = json.load(open(a.dst))
    rg = master_frames(src, rep, a.margin, a.frames)
    print(json.dumps(rg))
    print(','.join(f'{x[0]}-{x[1]}' for x in rg))
    return 0


if __name__ == '__main__':
    sys.exit(main())
