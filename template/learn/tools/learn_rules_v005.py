#!/usr/bin/env python3
"""E2A Learn V005 rules scan: FIBA time/possession rules that the QC V3 scanner does not check, read from the play data
of the props (play time) and mapped to the master timecode of every shot that shows them. DETECTS, NEVER EDITS.

Already covered by learn_qa.py / learn_qa_v3.py (not repeated here): 3 seconds (T-3SEC, Art. 26), travel (B-TRAVEL /
B-CARRY, Art. 25), double dribble (B-DOUBLE-DRIBBLE, Art. 24), moving screen (A-MOVING-SCREEN, Art. 33.7).

Rules added (FIBA Official Basketball Rules 2024; offence attacks the rim at y = 0, half line y = 14, court y 0..28):
  R-5S-GUARDED  Art. 28   a player HOLDING (not dribbling) a live ball with an opponent <= 1.0 m for >= 5 s
                          (FIBA: dribbling does not count; NBA differs: 5 s also while dribbling below the FT line extended
                          with the back to the basket).
  R-8S          Art. 29.2 (8 seconds) the offence keeps the ball in its backcourt (y > 14) for >= 8 s from the first
                          in-bounds control there.
  R-24S         Art. 29.1 a continuous offensive possession (no shot, no change of team) >= 24 s inside one play.
  R-INBOUND-5S  Art. 17.3.1 the thrower-in (out of bounds) holds the ball >= 5 s before releasing the pass.
  R-BACKCOURT   Art. 30   the offence has control in its frontcourt (holder in y < 14) and the next O holder after a
                          pass/dribble is in the backcourt (y > 14) (the 2024 rule: the team caused the ball to go to the
                          backcourt and is the first to touch it there).
Each finding: warn when the duration the viewer actually SEES in one continuous stretch of play time reaches the limit
(slow motion counts in play time, a cut that jumps forward breaks the stretch), else info. All are REVIEW_REQUIRED (coach):
the data can say "the numbers exceed the limit", the coach decides whether the shown action is a violation (e.g. a
defender at 0.9 m but not in an active guarding position).

  python3 learn/tools/learn_rules_v005.py --props-dir /tmp/learnreg/props_latest --out-json r.json --out-csv r.csv
"""
import argparse, csv, glob, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import learn_qa as Q  # noqa: E402

HALF = 14.0
LIM = {'R-5S-GUARDED': 5.0, 'R-8S': 8.0, 'R-24S': 24.0, 'R-INBOUND-5S': 5.0}
ART = {'R-5S-GUARDED': 'FIBA 2024 Art. 28 (closely guarded player, 5 s)', 'R-8S': 'FIBA 2024 Art. 29.2 (8 seconds)',
       'R-24S': 'FIBA 2024 Art. 29.1 (shot clock 24 s)', 'R-INBOUND-5S': 'FIBA 2024 Art. 17.3.1 (throw-in within 5 s)',
       'R-BACKCOURT': 'FIBA 2024 Art. 30 (ball returned to the backcourt)'}
GUARD_D = 1.0
DT = 1.0 / 30


def in_bounds(q):
    return abs(q[0]) <= Q.COURT_HALF_W and 0.0 <= q[1] <= Q.COURT_L


def team_of(pl, pid):
    t = pl.players.get(pid, {}).get('team')
    if t:
        return t
    return 'O' if str(pid).startswith('O') else ('X' if str(pid)[:1] in 'XD' else '?')


def holds(pl):
    return [b for b in pl.ball if b['type'] == 'hold' and b.get('player')]


def runs_of(ts, flags):
    out, s = [], None
    for t, f in zip(ts, flags):
        if f and s is None:
            s = t
        if not f and s is not None:
            out.append((s, t))
            s = None
    if s is not None:
        out.append((s, ts[-1] + DT))
    return out


def check_play(pl):
    """play-time findings: dicts code, who, pt0, pt1, dur, msg"""
    out = []
    H = holds(pl)
    # ---- R-5S-GUARDED: chain consecutive non-dribble holds of the same player
    i = 0
    while i < len(pl.ball):
        b = pl.ball[i]
        if not (b['type'] == 'hold' and not b.get('dribble') and b.get('player')):
            i += 1
            continue
        p, t0, t1 = b['player'], b['from'], b['to']
        j = i + 1
        while j < len(pl.ball) and pl.ball[j]['type'] == 'hold' and not pl.ball[j].get('dribble') and pl.ball[j].get('player') == p:
            t1 = pl.ball[j]['to']
            j += 1
        i = j
        if t1 - t0 < LIM['R-5S-GUARDED'] - 1.0 or p not in pl.tracks:
            continue
        opp = [x for x in pl.tracks if team_of(pl, x) != team_of(pl, p) and x not in ('ball',)]
        ts = [t0 + k * DT for k in range(int((t1 - t0) / DT) + 1)]
        fl = []
        for t in ts:
            q = Q.interp(pl.tracks[p], t)
            fl.append(in_bounds(q) and any(math.dist(q, Q.interp(pl.tracks[x], t)) <= GUARD_D for x in opp))
        for a, c in runs_of(ts, fl):
            if c - a >= LIM['R-5S-GUARDED'] - 1.0:
                out.append(dict(code='R-5S-GUARDED', who=p, pt0=a, pt1=c, dur=c - a,
                                msg=f'{p} holds the ball (no dribble) {c - a:.1f} s with an opponent <= {GUARD_D} m'))
    # ---- R-INBOUND-5S
    for b in H:
        p = b['player']
        if p in pl.tracks and not in_bounds(Q.interp(pl.tracks[p], (b['from'] + b['to']) / 2)) and team_of(pl, p) == 'O':
            d = b['to'] - b['from']
            if d >= LIM['R-INBOUND-5S'] - 1.0:
                out.append(dict(code='R-INBOUND-5S', who=p, pt0=b['from'], pt1=b['to'], dur=d,
                                msg=f'thrower-in {p} holds the ball {d:.1f} s out of bounds'))
    # ---- possession runs of team O (holds + passes between O players, broken by shot/layup or an X holder)
    segs = []
    cur = None
    for b in pl.ball:
        if b['type'] in ('shot', 'layup'):
            if cur:
                cur[1] = b['t0']
                segs.append(cur)
            cur = None
            continue
        own = b.get('player') if b['type'] == 'hold' else b.get('from')
        if own and team_of(pl, own) == 'O':
            t0, t1 = pl.seg_t(b)
            if cur is None:
                cur = [t0, t1]
            else:
                cur[1] = t1
        else:
            if cur:
                segs.append(cur)
            cur = None
    if cur:
        segs.append(cur)
    for a, c in segs:
        if c - a >= LIM['R-24S'] - 4.0:
            out.append(dict(code='R-24S', who='O', pt0=a, pt1=c, dur=c - a, msg=f'one offensive possession lasts {c - a:.1f} s with no shot'))
    # ---- R-8S: ball held by O in the backcourt (in bounds) from the first in-bounds control there
    ts = [k * DT for k in range(int(pl.T / DT) + 1)]
    fl = []
    for t in ts:
        h = pl.holder_at(t)
        q = Q.interp(pl.tracks[h], t) if h in pl.tracks else None
        bc = bool(q) and team_of(pl, h) == 'O' and in_bounds(q) and q[1] > HALF
        if not bc and fl and fl[-1] and h is None:   # ball in the air on a pass between two backcourt players
            bc = True
        fl.append(bc)
    for a, c in runs_of(ts, fl):
        if c - a >= LIM['R-8S'] - 2.0:
            out.append(dict(code='R-8S', who='O', pt0=a, pt1=c, dur=c - a, msg=f'the offence keeps the ball in its backcourt {c - a:.1f} s'))
    # ---- R-BACKCOURT
    oh = [b for b in H if team_of(pl, b['player']) == 'O' and b['player'] in pl.tracks]
    for a, b in zip(oh, oh[1:]):
        qa = Q.interp(pl.tracks[a['player']], a['to'])
        qb = Q.interp(pl.tracks[b['player']], b['from'])
        between = [x for x in pl.ball if x['type'] in ('shot', 'layup') and a['to'] - 1e-6 <= x['t0'] <= b['from'] + 1e-6]
        xh = [x for x in H if team_of(pl, x['player']) != 'O' and a['to'] - 1e-6 <= x['from'] <= b['from'] + 1e-6]
        if between or xh:
            continue
        # frontcourt control = the holder was inside the frontcourt (in bounds, y < 14 - 0.3)
        q0 = Q.interp(pl.tracks[a['player']], a['from'])
        if in_bounds(q0) and in_bounds(qa) and qa[1] < HALF - 0.3 and in_bounds(qb) and qb[1] > HALF + 0.3:
            out.append(dict(code='R-BACKCOURT', who=f"{a['player']}->{b['player']}", pt0=a['to'] - 0.3, pt1=b['from'] + 0.3, dur=0.0,
                            msg=f"ball from {a['player']} in the frontcourt (y {qa[1]:.1f}) to {b['player']} in the backcourt (y {qb[1]:.1f})"))
    return out


def visible(props, play_key, pt0, pt1, fps=30):
    """shots showing [pt0, pt1] of this play: list of (shot id, master t0, master t1, longest continuous play-time seen)"""
    ep = props['episode']
    shots = sorted(ep.get('shots', []), key=lambda s: s['at'])
    end = max([o.get('to', 0) for o in props.get('learn', [])] + [shots[-1]['at'] + 1 if shots else 0])
    res = []
    for si, s in enumerate(shots):
        if s.get('play') != play_key:
            continue
        L = (shots[si + 1]['at'] if si + 1 < len(shots) else end) - s['at']
        if L <= 0:
            continue
        rm = s.get('remap') or [[0, 0], [L, L]]
        n = max(1, int(round(L * fps)))
        pts = [Q.remap(rm, k / fps) for k in range(n)]
        ins = [pt0 - 1e-3 <= p <= pt1 + 1e-3 for p in pts]
        if not any(ins):
            continue
        k0 = ins.index(True)
        k1 = len(ins) - 1 - ins[::-1].index(True)
        seen, run, last = 0.0, 0.0, None
        for k in range(k0, k1 + 1):
            if not ins[k]:
                run, last = 0.0, None
                continue
            if last is not None and 0 <= pts[k] - last <= 0.2:
                run += pts[k] - last
            else:
                run = 0.0
            last = pts[k]
            seen = max(seen, run)
        res.append((s.get('id'), round(s['at'] + k0 / fps, 2), round(s['at'] + (k1 + 1) / fps, 2), round(seen, 2)))
    return res


def scan(props, episode):
    out = []
    for k, d in props['episode'].get('plays', {}).items():
        pl = Q.Play(k, d)
        for f in check_play(pl):
            vis = visible(props, k, f['pt0'], f['pt1'])
            if not vis:
                continue
            lim = LIM.get(f['code'])
            for sid, m0, m1, s_ in vis:
                seen = s_
                sev = 'warn' if (lim is None or seen >= lim - 1e-6) else 'info'
                out.append(dict(episode=episode, code=f['code'], severity=sev, who=f['who'], play=k, shot=sid, t0=m0, t1=m1,
                                tc=Q.mmss(m0), play_t=f"{f['pt0']:.2f}-{f['pt1']:.2f}", data_dur=round(f['dur'], 2), seen=s_,
                                rule=ART[f['code']], review='REVIEW_REQUIRED (coach)',
                                msg=f['msg'] + (f' · seen continuously {seen:.1f} s' if lim else '')))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--props-dir', required=True)
    ap.add_argument('--out-json')
    ap.add_argument('--out-csv')
    a = ap.parse_args(argv)
    rows = []
    for p in sorted(glob.glob(os.path.join(a.props_dir, '[0-9][0-9][0-9].json'))):
        n = os.path.basename(p)[:3]
        rows += scan(json.load(open(p)), f'E2AL-{n}')
    from collections import Counter
    c = Counter((r['code'], r['severity']) for r in rows)
    print(f'[learn_rules_v005] {len(rows)} rows · ' + ', '.join(f'{k[0]}:{k[1]} {v}' for k, v in sorted(c.items())))
    if a.out_json:
        json.dump({'schema': 'e2a.learn.rules_scan/v1', 'rows': rows}, open(a.out_json, 'w'), indent=1)
    if a.out_csv:
        F = ['episode', 'tc', 't0', 't1', 'code', 'severity', 'who', 'play', 'shot', 'play_t', 'data_dur', 'seen', 'rule', 'review', 'msg']
        with open(a.out_csv, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=F, extrasaction='ignore')
            w.writeheader()
            w.writerows(rows)
    return rows


if __name__ == '__main__':
    main()
