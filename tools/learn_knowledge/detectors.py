#!/usr/bin/env python3
"""E2A Continuous Learning System: small prevention detectors that were MISSING from learn_qa / learn_qa_v3 (V005, 21 Dec 2026).

DETECTS, NEVER EDITS. Each detector encodes one owner correction from the historic error library
(docs/e2a-learn/knowledge/errors.json, field `test`). Play detectors work in PLAY time on a raw play dict (same shape as
props.episode.plays[id]); episode detectors work in MASTER time on a whole props dict. Findings use the learn_qa schema
(cat, code, severity, confidence, judge, pt0/pt1 or t0/t1, who, msg) with codes prefixed `K-` so they never collide with
learn_qa codes. Coordinates = engine metres: rim (0, 1.575), baseline y = 0, half line y = 14, sidelines x = +-7.5.

Play detectors                                   error id
  K-STANCE-SHUFFLE  defender rocking in place      ERR-ANIM-STANCE-SHUFFLE  (011 V4, 055 V4)
  K-CORNER-EMPTY    occupied corner left empty     ERR-TACT-CORNER-EMPTY    (015 V3)
  K-CUT-DRIVER-PATH cutter runs into the drive     ERR-TACT-CUT-DRIVER-PATH (015 V3 item 7)
  K-DRIVE-STATIC    nobody adjusts on a drive      ERR-TACT-DRIVE-STATIC    (015 V3 item 10)
  K-SHORT-CORNER    corner defender leaves shooter ERR-TACT-SHORT-CORNER    (057 V3, 012 V4)
  K-HELP-LATE       help meets driver at the rim   ERR-TACT-LOWMAN-LATE     (009 V6 item 2/3)
  K-HELP-COMMIT     helper abandons nearest pass   ERR-TACT-HELP-COMMIT     (009 V6 item 1/6)
  K-NOT-GOAL-SIDE   recovery ends on wrong side    ERR-TACT-NOT-GOAL-SIDE   (060 V4, 056 V4, 054 V3)
  K-3V2-SPACING     both 3v2 helpers outside       ERR-TACT-3V2-SPACING     (019 V3, 011 V4)
  K-PASS-THEN-RUN   passer moves before release    ERR-BALL-RUN-BEFORE-PASS (QUALITY_RULES 13, 006)
Episode detectors
  K-LEGS-FLAG       v33 play without v33legs       ERR-ANIM-LEGS-LUNGE      (008/011/014/051-059 V*)
  K-BOUNCE-SFX      ball-bounce / sneaker SFX      ERR-AV-BOUNCE-SFX        (owner rule 18 Nov)
  K-MISTAKE-NO-FIX  MISTAKE without THE RIGHT WAY  ERR-EDIT-MISTAKE-NO-FIX  (053 V3 item 4)
  K-MISTAKE-SILENT  MISTAKE with no narration      ERR-EDIT-MISTAKE-NO-FIX
  K-OUTRO           non-standard spoken outro      ERR-AV-OUTRO             (010/012/014/018/020/051/054 V*)
  K-SAY-RING        narration names X/D n, ring    ERR-NARR-CONTRADICTS     (010 V6 5:55)
                    marks another defender
  K-REUSED-PLAY     play shown in >= 2 shots       ERR-EDIT-FIX-NOT-PROPAGATED (010 V6, 013 V5, 059 V3)
"""
import math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'template', 'learn', 'tools'))
import learn_qa as Q  # noqa: E402

RIM = Q.RIM
TH = dict(
    shuffle_win=2.0, shuffle_path=1.3, shuffle_rev=3, shuffle_net=0.35, shuffle_vmax=2.2,      # m / s
    drive_min=2.0, drive_end=5.5,             # m closer to the rim during one dribble; end within this of the rim
    corner_x=5.0, corner_y=3.0, corner_grace=0.8,
    cut_speed=2.5, cut_gap=1.4,
    static_move=0.5, drive_dur=1.0,
    sc_x=(2.45, 5.6), sc_y=2.6, sc_open=2.5,  # short corner box (outside the lane, near the baseline)
    restricted=1.25, help_touch=1.3,
    stunt_max=2.6,
    goal_tol=0.3, goal_far=1.0, goal_zone=9.0,
    v3_near=3.6, v3_outside=5.0,
    run_before=2.5,
)
NUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, '1': 1, '2': 2, '3': 3, '4': 4, '5': 5}


def F(code, sev, conf, judge, t0, t1, who, msg, cat='TACT'):
    return Q.F(cat, code, sev, conf, judge, t0, t1, who, msg)


def E(code, sev, conf, judge, t0, t1, who, msg, cat='EDIT'):
    return dict(cat=cat, code=code, severity=sev, confidence=conf, judge=judge, t0=round(t0, 3), t1=round(t1, 3), who=who, msg=msg)


def _play(play):
    return play if isinstance(play, Q.Play) else Q.Play(play.get('id', 'p'), play)


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def drives(pl):
    """Dribble holds during which the handler gets >= drive_min closer to the rim and ends within drive_end of it."""
    out = []
    for b in pl.ball:
        if b['type'] != 'hold' or not b.get('dribble') or b.get('player') not in pl.tracks:
            continue
        p = b['player']
        a, e = Q.interp(pl.tracks[p], b['from']), Q.interp(pl.tracks[p], b['to'])
        if a[1] > 14 or e[1] > 14:
            continue
        if _dist(a, RIM) - _dist(e, RIM) >= TH['drive_min'] and _dist(e, RIM) <= TH['drive_end'] and b['to'] - b['from'] >= 0.5:
            out.append((p, b['from'], b['to']))
    return out


def in_corner(q):
    return abs(q[0]) >= TH['corner_x'] and q[1] <= TH['corner_y']


# ------------------------------------------------------------------------------------------------ play detectors
def stance_shuffle(play):
    """Owner 20 Dec (011 V4, 055 V4): a defender who has arrived must stand still in a defensive stance; the
    'alive shuffle' (0.4 m every 0.5 s) read as nervous rocking. Window path >= 0.9 m with net displacement <= 0.35 m."""
    pl = _play(play)
    out = []
    n = max(1, int(TH['shuffle_win'] / pl.dt))
    for x in pl.X:
        if x not in pl.P:
            continue
        xs = pl.P[x]
        flags = [False] * len(xs)
        for i in range(0, len(xs) - n):
            seg = xs[i:i + n + 1]
            path = sum(_dist(a, b) for a, b in zip(seg, seg[1:]))
            net = _dist(seg[0], seg[-1])
            vmax = max(_dist(a, b) / pl.dt for a, b in zip(seg, seg[1:]))
            rev = 0
            for a, b, c in zip(seg, seg[2::2], seg[4::2]):
                if (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) < 0:
                    rev += 1
            if path >= TH['shuffle_path'] and net <= TH['shuffle_net'] and vmax <= TH['shuffle_vmax'] and rev >= TH['shuffle_rev']:
                for k in range(i, i + n + 1):
                    flags[k] = True
        for a, b, _, _ in Q.runs(flags, pl.ts, TH['shuffle_win'])[:1]:   # one finding per defender and play
            out.append(F('K-STANCE-SHUFFLE', 'warn', 'medium', 'auto', a, b, x,
                         f'{x} rocks in place ({TH["shuffle_path"]}+ m of back-and-forth, <= {TH["shuffle_net"]} m net): stand still in stance on arrival', 'ANIM'))
    return out


def corner_empty(play):
    """Owner 20 Dec (015 V3): on penetration the corners stay occupied; a corner that leaves is refilled ('a corner never
    stays empty'). Flags a corner occupied at drive start that is empty at the end of the drive (+ grace)."""
    pl = _play(play)
    out = []
    for p, t0, t1 in drives(pl):
        k0 = pl.idx(t0)
        for side in (-1, 1):
            occ0 = [o for o in pl.O if o != p and o in pl.P and in_corner(pl.P[o][k0]) and pl.P[o][k0][0] * side > 0]
            if not occ0:
                continue
            ok = False
            t = t1
            while t <= min(pl.T, t1 + TH['corner_grace']) + 1e-9:
                k = pl.idx(t)
                if any(o in pl.P and in_corner(pl.P[o][k]) and pl.P[o][k][0] * side > 0 for o in pl.O if o != p):
                    ok = True
                    break
                t += pl.dt
            if not ok:
                out.append(F('K-CORNER-EMPTY', 'warn', 'medium', 'coach', t0, t1 + TH['corner_grace'], ','.join(occ0),
                             f'{"right" if side > 0 else "left"} corner ({",".join(occ0)}) empty at the end of {p}\'s drive: corners stay occupied or are refilled'))
    return out


def cut_driver_path(play):
    """Owner 20 Dec (015 V3 item 7): a cut never takes the driver's path (no baseline cut on a baseline drive)."""
    pl = _play(play)
    out = []
    for p, t0, t1 in drives(pl):
        path = [Q.interp(pl.tracks[p], t0 + i * 0.1) for i in range(int((t1 - t0) / 0.1) + 2)]
        for o in pl.O:
            if o == p or o not in pl.P:
                continue
            hit = None
            t = t0
            while t <= t1:
                k = pl.idx(t)
                v = math.hypot(*pl.V[o][k])
                if v >= TH['cut_speed'] and not pl.screened(o, t):
                    q = pl.P[o][k]
                    me = Q.interp(pl.tracks[p], t)
                    fut = [c for c in path if _dist(c, RIM) <= _dist(me, RIM)]      # where the driver is going
                    if fut and min(_dist(q, c) for c in fut) < TH['cut_gap'] and _dist(q, RIM) < _dist(me, RIM) + 1.0:
                        hit = t
                        break
                t += pl.dt
            if hit is not None:
                out.append(F('K-CUT-DRIVER-PATH', 'warn', 'medium', 'coach', hit, hit + 0.4, f'{o}/{p}',
                             f'{o} cuts into {p}\'s driving path (< {TH["cut_gap"]} m ahead of the drive): cuts never take the driver\'s path'))
    return out


def drive_static(play):
    """Owner 20 Dec (015 V3 item 10): off-ball players adjust on drives (no static weak-side wing). Info when NOBODY moves."""
    pl = _play(play)
    out = []
    for p, t0, t1 in drives(pl):
        if t1 - t0 < TH['drive_dur']:
            continue
        k0, k1 = pl.idx(t0), pl.idx(t1)
        moved = [o for o in pl.O if o != p and o in pl.P and _dist(pl.P[o][k0], pl.P[o][k1]) >= TH['static_move']]
        if not moved and len([o for o in pl.O if o != p]) >= 2:
            out.append(F('K-DRIVE-STATIC', 'info', 'low', 'coach', t0, t1, 'O',
                         f'nobody adjusts during {p}\'s {t1 - t0:.1f} s drive (corners may stay, but the weak-side wing slides / fills)'))
    return out


def short_corner(play):
    """Owner 20 Dec (057 V3; 012 V4; 014 V5): on a pass to the short corner the CORNER defender must not leave his shooter;
    the receiver belongs to the middle/next defender. Flags: closest defender to the short-corner receiver after the
    catch was the defender of a same-side corner shooter at the pass, and that shooter is left open."""
    pl = _play(play)
    out = []
    for b in pl.ball:
        if b['type'] != 'pass' or b.get('to') not in pl.tracks:
            continue
        r = b['to']
        q = Q.interp(pl.tracks[r], b['t1'])
        if not (TH['sc_x'][0] <= abs(q[0]) <= TH['sc_x'][1] and q[1] <= TH['sc_y']):
            continue
        side = 1 if q[0] > 0 else -1
        ta, tb = b['t0'], min(pl.T, b['t1'] + 0.5)
        shooters = [o for o in pl.O if o != r and o in pl.tracks and abs(Q.interp(pl.tracks[o], ta)[0]) >= 5.8
                    and Q.interp(pl.tracks[o], ta)[1] <= 2.3 and Q.interp(pl.tracks[o], ta)[0] * side > 0]
        xs = [x for x in pl.X if x in pl.tracks]
        if not shooters or not xs:
            continue
        closer = min(xs, key=lambda x: _dist(Q.interp(pl.tracks[x], tb), Q.interp(pl.tracks[r], tb)))
        for s in shooters:
            guard = min(xs, key=lambda x: _dist(Q.interp(pl.tracks[x], ta), Q.interp(pl.tracks[s], ta)))
            open_d = min(_dist(Q.interp(pl.tracks[x], tb), Q.interp(pl.tracks[s], tb)) for x in xs)
            if guard == closer and open_d > TH['sc_open']:
                out.append(F('K-SHORT-CORNER', 'warn', 'medium', 'coach', ta, tb, f'{closer}:{s}->{r}',
                             f'{closer} guarded corner shooter {s} and leaves him ({open_d:.1f} m open) to play short-corner receiver {r}: the middle plays the ball, the low stays in the corner'))
    return out


def _defenders_of(pl, o):
    return [x for x in pl.X if pl.players.get(x, {}).get('guards') == o]


def help_late(play):
    """Owner 20 Dec (009 V6): the low man reads early and stops the ball BEFORE the restricted area; he never waits under
    the rim. Flags the first non-own defender reaching the driver inside 1.25 m of the rim."""
    pl = _play(play)
    out = []
    for p, t0, t1 in drives(pl):
        own = set(_defenders_of(pl, p))
        t = t0
        while t <= t1 + 0.2:
            k = pl.idx(t)
            me = pl.P[p][k]
            near = [x for x in pl.X if x not in own and x in pl.P and _dist(pl.P[x][k], me) <= TH['help_touch']]
            if near:
                d = _dist(me, RIM)
                if d < TH['restricted']:
                    out.append(F('K-HELP-LATE', 'warn', 'medium', 'coach', t, t + 0.4, ','.join(near),
                                 f'help ({",".join(near)}) meets {p} {d:.2f} m from the rim (inside the restricted area): the low man stops the ball before it'))
                break
            t += pl.dt
    return out


def help_commit(play):
    """Owner 20 Dec (009 V6 items 1/6): the nearest (gap) defender only stunts and recovers, he never abandons the nearest
    pass. Flags a kick-out from a driver to R while R's own defender is > 2.6 m away and closer to the driver."""
    pl = _play(play)
    out = []
    drv = {(p, round(t1, 3)) for p, t0, t1 in drives(pl)}
    for b in pl.ball:
        if b['type'] != 'pass' or b.get('to') not in pl.tracks:
            continue
        src, r = b['from'], b['to']
        if not any(p == src and abs(t1 - b['t0']) <= 0.6 for p, t1 in drv):
            continue
        k = pl.idx(b['t0'])
        for x in _defenders_of(pl, r):
            if x not in pl.P:
                continue
            dr, dd = _dist(pl.P[x][k], pl.P[r][k]), _dist(pl.P[x][k], pl.P[src][k])
            kc = pl.idx(min(pl.T, b['t1'] + 0.3))
            covered = min(_dist(pl.P[y][kc], pl.P[r][kc]) for y in pl.X if y in pl.P)
            if dr > TH['stunt_max'] and dd < dr and covered > TH['stunt_max']:
                out.append(F('K-HELP-COMMIT', 'warn', 'medium', 'coach', b['t0'], b['t1'], f'{x}->{r}',
                             f'{x} left {r} ({dr:.1f} m at the kick-out) to help on {src} and nobody rotates ({covered:.1f} m open at the catch): stunt and recover, never give up the nearest pass'))
    return out


def not_goal_side(play):
    """Owner 20 Dec (060 V4 0:27 switch, 056 V4 chase over, 054 V3 gap help): after a recovery / switch the defender ends
    between his man and the rim. Checked at the last frame for every 'guards' pair within 9 m of the rim."""
    pl = _play(play)
    out = []
    k = len(pl.ts) - 1
    t = pl.ts[k]
    for x in pl.X:
        o = pl.players.get(x, {}).get('guards')
        if not o or o not in pl.P or x not in pl.P:
            continue
        po, px_ = pl.P[o][k], pl.P[x][k]
        if po[1] > 14 or _dist(po, RIM) > TH['goal_zone']:
            continue
        if _dist(px_, RIM) > _dist(po, RIM) + TH['goal_tol'] and _dist(px_, po) > TH['goal_far']:
            out.append(F('K-NOT-GOAL-SIDE', 'info', 'low', 'coach', max(0, t - 0.5), t, f'{x}->{o}',
                         f'{x} ends {(_dist(px_, RIM) - _dist(po, RIM)):.1f} m farther from the rim than {o}: recover/switch to the goal side'))
    return out


def spacing_3v2(play):
    """Owner 20 Dec (019 V3, 011 V4, 059 V3): in a 3 v 2 the ball attacks the middle, one teammate is wide in the corner and
    the other stays near the rim. Flags 3 O vs 2 X plays where both off-ball attackers are outside 5 m at the decision
    moment: the first pass, or the ball handler first within 6 m of the rim, whichever comes first."""
    pl = _play(play)
    O = [o for o in pl.O if o in pl.P]
    X = [x for x in pl.X if x in pl.P]
    if len(O) != 3 or len(X) != 2:
        return []
    for k, t in enumerate(pl.ts):
        h = pl.holder_at(t)
        first_pass = any(b['type'] == 'pass' and abs(b['t0'] - t) <= pl.dt / 2 for b in pl.ball)
        if h in pl.P and pl.P[h][k][1] < 14 and (_dist(pl.P[h][k], RIM) <= 6.0 or first_pass):
            off = [o for o in O if o != h]
            d = sorted(_dist(pl.P[o][k], RIM) for o in off)
            if d[0] > TH['v3_outside']:
                return [F('K-3V2-SPACING', 'warn', 'medium', 'coach', t, t + 0.5, ','.join(off),
                          f'3 v 2: both off-ball attackers {d[0]:.1f}/{d[1]:.1f} m from the rim; one wide in the corner and one near the rim (<= {TH["v3_near"]} m)')]
            return []
    return []


def pass_then_run(play):
    """QUALITY_RULES 13 (E2AL-006 p1): pass, then run; the cut starts at the release. Info when the passer, holding (no
    dribble) and having been set, already runs >= 2.5 m/s in the 0.25 s before the release."""
    pl = _play(play)
    out = []
    holds = {}
    for b in pl.ball:
        if b['type'] == 'hold':
            holds.setdefault(b.get('player'), []).append(b)
    for b in pl.ball:
        if b['type'] != 'pass' or b.get('from') not in pl.P:
            continue
        p = b['from']
        h = [x for x in holds.get(p, []) if abs(x['to'] - b['t0']) < 0.05 and not x.get('dribble')]
        if not h or h[0]['to'] - h[0]['from'] < 0.6:
            continue
        k0, k1 = pl.idx(h[0]['from'] + 0.3), pl.idx(b['t0'] - 0.25)
        if k1 <= k0:
            continue
        v_set = math.hypot(*pl.V[p][k0])
        v_end = math.hypot(*pl.V[p][pl.idx(b['t0'] - 0.05)])
        if v_set < 1.0 and v_end >= TH['run_before']:
            out.append(F('K-PASS-THEN-RUN', 'info', 'low', 'coach', b['t0'] - 0.25, b['t0'], p,
                         f'{p} already runs {v_end:.1f} m/s before releasing the pass: pass first, then cut', 'BALL'))
    return out


PLAY_DETECTORS = [stance_shuffle, corner_empty, cut_driver_path, drive_static, short_corner, help_late, help_commit,
                  not_goal_side, spacing_3v2, pass_then_run]


MISTAKE_PLAY = re.compile(r'(^|[-_])(m\d*|bad|mistake|wrong|err\d*|late|nocall|norecover)([-_]|$)', re.I)


def scan_play(play, only=None):
    """Coach-judged findings in a taught-mistake play (id like m3-..., ...-bad, ...-wrong) are downgraded to info and tagged
    taught=True: the error may be the lesson (same convention as learn_qa_v3)."""
    pl = _play(play)
    out = []
    taught = bool(MISTAKE_PLAY.search(str(pl.id)) or MISTAKE_PLAY.search(str(pl.key)))
    for fn in PLAY_DETECTORS:
        if only and fn.__name__ not in only:
            continue
        for f in fn(pl):
            if taught and f['judge'] == 'coach':
                f['severity'], f['taught'] = 'info', True
            out.append(f)
    return out


# ------------------------------------------------------------------------------------------------ episode detectors
def legs_flag(props):
    """Owner 20 Dec (008, 011, 014, 015, 051, 052, 053, 055, 056, 059): v33 lunge/fall legs. Root fix = engine flag v33legs
    on EVERY play of the episode. A v33 play without it has to pass leg_audit33.mts before render."""
    e = props.get('episode', props)
    out = []
    miss = sorted(k for k, p in e.get('plays', {}).items() if p.get('v33') and not p.get('v33legs'))
    if miss:
        out.append(E('K-LEGS-FLAG', 'warn', 'high', 'auto', 0, 0, f'{len(miss)} plays',
                     f'{len(miss)}/{len(e.get("plays", {}))} v33 plays without v33legs ({", ".join(miss[:6])}{"..." if len(miss) > 6 else ""}): '
                     'set v33legs on every play or run leg_audit33.mts and attach the report', 'ANIM'))
    return out


BOUNCE = re.compile(r'bounce|dribble|sneaker|squeak|bote|zapatilla', re.I)


def bounce_sfx(props):
    """Owner rule (18 Nov, CLAUDE.md rule 2): never any ball-bounce or sneaker sound."""
    e = props.get('episode', props)
    out = []
    if e.get('autoSfx'):
        out.append(E('K-BOUNCE-SFX', 'error', 'high', 'auto', 0, 0, '-', 'episode.autoSfx is on (engine bounce SFX): must be false', 'AUDIO'))
    for s in e.get('shots', []):
        for x in s.get('sfx', []) or []:
            name = ' '.join(str(x.get(k, '')) for k in ('src', 'file', 'name', 'id')) if isinstance(x, dict) else str(x)
            if BOUNCE.search(name):
                t = s.get('at', 0) + (x.get('at', 0) if isinstance(x, dict) else 0)
                out.append(E('K-BOUNCE-SFX', 'error', 'high', 'auto', t, t, s.get('id', '-'), f'bounce/sneaker SFX "{name.strip()}" in shot {s.get("id")}', 'AUDIO'))
    return out


def _words_in(words, t0, t1):
    return [w for w in words if w.get('start', 0) < t1 and w.get('end', 0) > t0]


def mistake_pairs(props):
    """QUALITY_RULES 9/16 + owner 20 Dec (053 V3 item 4: 'mistake #1 no voice'): every MISTAKE verdict is followed by THE RIGHT
    WAY / CORRECT before the next mistake, and every mistake and fix has narration."""
    words = props.get('episode', {}).get('words', [])
    ver = sorted((x for x in props.get('learn', []) if x.get('type') == 'verdict'), key=lambda x: x.get('from', 0))
    out = []
    for i, v in enumerate(ver):
        if v.get('kind') != 'mistake':
            continue
        nxt = ver[i + 1] if i + 1 < len(ver) else None
        if not nxt or nxt.get('kind') == 'mistake':
            out.append(E('K-MISTAKE-NO-FIX', 'warn', 'medium', 'auto', v['from'], v.get('to', v['from']), v.get('label', '-'),
                         f'{v.get("label", "MISTAKE")} has no THE RIGHT WAY / CORRECT verdict after it'))
        for w in (v, nxt):
            if w and not _words_in(words, w['from'], w.get('to', w['from'] + 1)):
                out.append(E('K-MISTAKE-SILENT', 'warn', 'high', 'auto', w['from'], w.get('to', w['from']), w.get('label', '-'),
                             f'{w.get("label")} is shown with no narration (every mistake and its fix are spoken)'))
    return out


OUTRO = ['e2a', 'learn', 'more', 'than', 'a', 'game']


def _norm(w):
    return re.sub(r'[^a-z0-9]', '', w.get('text', '').lower())


def outro(props):
    """Owner 20 Dec (010, 012, 014, 018, 020, 051, 054 V*): the spoken outro is E2AL-001's line 'E2A Learn. More than a game.'
    reused (never generated), starting when the end card is fully on screen, without the long pause between E2A and
    Learn, said exactly once."""
    e = props.get('episode', {})
    words = e.get('words', [])
    card = next((x for x in props.get('learn', []) if x.get('type') in ('outro', 'end')), None)
    out = []
    norm = [_norm(w) for w in words]
    hits = [i for i in range(len(norm) - 5) if norm[i:i + 6] == OUTRO]
    tail = [i for i in hits if words[i]['start'] >= (words[-1]['end'] - 20 if words else 0)]
    if not tail:
        out.append(E('K-OUTRO', 'info', 'low', 'auto', words[-1]['end'] if words else 0, words[-1]['end'] if words else 0, '-',
                     'no spoken outro "E2A Learn. More than a game." in props.words (it may be added at the mix stage by outro_standard.py: verify with STT of the last 10 s)', 'AUDIO'))
        return out
    if len(tail) > 1:
        out.append(E('K-OUTRO', 'warn', 'high', 'auto', words[tail[0]]['start'], words[tail[-1]]['end'], '-',
                     f'outro said {len(tail)} times in the last 20 s (exactly once)', 'AUDIO'))
    i = tail[-1]
    gap = words[i + 1]['start'] - words[i]['end']
    if gap > 0.6:
        out.append(E('K-OUTRO', 'warn', 'high', 'auto', words[i]['start'], words[i + 1]['end'], '-',
                     f'{gap:.2f} s pause between "E2A" and "Learn" (non-standard take): use the E2AL-001 line', 'AUDIO'))
    if card and words[i]['start'] < card.get('from', 0) - 0.1:
        out.append(E('K-OUTRO', 'warn', 'high', 'auto', words[i]['start'], card['from'], '-',
                     f'outro voice starts {card["from"] - words[i]["start"]:.2f} s before the end card: start it with the card', 'AUDIO'))
    return out


SAY = re.compile(r'^(d|x)$', re.I)


def say_ring(props):
    """Owner 20 Dec (010 V6 5:55: 'D five stops the ball' with the gold ring on D5 while D3 stopped it). Coach flag when the
    narration names defender n (D/X + number word) inside a shot whose ring/pin overlays at that moment mark a different
    defender and never defender n."""
    e = props.get('episode', {})
    words = e.get('words', [])
    out = []
    for i in range(len(words) - 1):
        a, b = _norm(words[i]), _norm(words[i + 1])
        if not SAY.match(a) or b not in NUM:
            continue
        n = NUM[b]
        t = words[i]['start']
        shot = None
        for s in e.get('shots', []):
            L = s['remap'][-1][0] if s.get('remap') else 0
            if s.get('at', 0) <= t < s.get('at', 0) + L:
                shot = s
        if not shot:
            continue
        lt = t - shot['at']
        marks = {o.get('player') for o in shot.get('ov3', []) + shot.get('screen', [])
                 if o.get('type') in ('ring', 'pin') and o.get('from', 0) - 1.0 <= lt <= o.get('to', 0) + 1.0 and str(o.get('player', '')).startswith('X')}
        if marks and f'X{n}' not in marks:
            out.append(E('K-SAY-RING', 'warn', 'medium', 'coach', t, words[i + 1]['end'], f'X{n}',
                         f'narration says "{words[i]["text"]} {words[i + 1]["text"]}" but the ring/pin marks {", ".join(sorted(marks))} (shot {shot.get("id")})'))
    return out


def reused_plays(props):
    """Owner 20 Dec (010 V6: the double dribble was also in ch7 and ch10; 013 V5, 059 V3): a fix to a play must reach every
    shot that shows it. Info listing plays used in >= 2 shots (the fix scope)."""
    e = props.get('episode', {})
    use = {}
    for s in e.get('shots', []):
        if s.get('play'):
            use.setdefault(s['play'], []).append(s)
    out = []
    for p, ss in sorted(use.items()):
        if len(ss) >= 2:
            out.append(E('K-REUSED-PLAY', 'info', 'high', 'auto', ss[0]['at'], ss[-1]['at'], p,
                         f'play {p} is shown in {len(ss)} shots ({", ".join(Q.mmss(s["at"]) for s in ss[:8])}): a fix must be checked in all of them'))
    return out


def fix_scope(props, play_id):
    e = props.get('episode', {})
    return [dict(shot=s.get('id'), at=s['at'], mmss=Q.mmss(s['at'])) for s in e.get('shots', []) if s.get('play') == play_id]


EPISODE_DETECTORS = [legs_flag, bounce_sfx, mistake_pairs, outro, say_ring, reused_plays]


def scan_props(props, include_plays=True):
    """All K-detectors on a props dict. Play findings are mapped to master time through every shot that shows the play
    (first visible occurrence), like learn_qa does."""
    out = []
    for fn in EPISODE_DETECTORS:
        out += fn(props)
    if not include_plays:
        return out
    e = props.get('episode', {})
    plays = e.get('plays', {})
    shown = {}
    for s in e.get('shots', []):
        shown.setdefault(s.get('play'), []).append(s)
    for pid, play in plays.items():
        fs = scan_play(play)
        for f in fs:
            f['play'] = pid
            for s in shown.get(pid, []):
                rm = s.get('remap') or []
                hit = [lt for lt, ptt in rm if f['pt0'] - 0.05 <= ptt <= f['pt1'] + 0.05]
                if not hit and rm:
                    for (l0, p0), (l1, p1) in zip(rm, rm[1:]):
                        if p1 > p0 and p0 <= f['pt0'] <= p1:
                            hit = [l0 + (f['pt0'] - p0) * (l1 - l0) / (p1 - p0)]
                            break
                if hit:
                    f['t0'] = round(s['at'] + hit[0], 3)
                    f['shot'] = s.get('id')
                    break
            else:
                f['shot'] = None   # not on screen
            out.append(f)
    return out
