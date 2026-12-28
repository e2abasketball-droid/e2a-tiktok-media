"""Play-level checks (MASTER PROMPT v2 §21 A ball, B movement, C tactics). Detect only, never edit.

Each check takes a Play and returns Finding objects with play times. Thresholds are physical / basketball limits,
written next to each check. A threshold is never lowered to make a video pass (§22): a justified exception goes in the
scene context instead (tools/learn_rules/context.py).
"""
import math
import os
import sys

from .model import RIM, dist, frange, in_paint, seg_point_dist, pos
from .rules import Finding

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:                                    # the E2A dribbling-hand rule (thread "Rehacer Learn 007", 28 Dec): one rule only
    import hand_rule                    # noqa: E402
except Exception:                       # pragma: no cover
    hand_rule = None

STEP = 0.05
CONTACT_ACTS = ('screen', 'bump', 'boxout', 'seal', 'trap', 'blitz', 'closeout', 'contest', 'topLock', 'deny', 'hide', 'help', 'crash', 'rebjump', 'tap')


def ev_span(e):
    """(start, end) of a ball event: holds use from/to, passes/shots/layups/rebounds t0/t1"""
    if e.get('type') == 'hold':
        return float(e['from']), float(e['to'])
    return float(e.get('t0', 0.0)), float(e.get('t1', 0.0))


def _cov(play, t):
    for e in play.ball:
        a, b = ev_span(e)
        if a - 0.04 <= t <= b + 0.04:
            return True
    return False


def _excused_contact(play, pid, t, acts=CONTACT_ACTS):
    for a in play.actions.get(pid, []):
        if a.get('type') in acts and a.get('from', 1e9) - 0.4 <= t <= a.get('to', -1e9) + 0.4:
            return True
    return False


def _pass_between(play, a, b, t, pad=0.5):
    for e in play.events('pass'):
        if {e.get('from'), e.get('to')} == {a, b} and e['t0'] - pad <= t <= e['t1'] + pad:
            return True
    return False


def _runs(ts, flags, min_len):
    """[(t0, t1)] of consecutive True samples lasting >= min_len"""
    out, start = [], None
    for t, f in zip(ts, flags):
        if f and start is None:
            start = t
        elif not f and start is not None:
            if t - start >= min_len:
                out.append((start, t))
            start = None
    if start is not None and ts and ts[-1] - start >= min_len:
        out.append((start, ts[-1]))
    return out


# ---------------------------------------------------------------- A. BALL
def check_ball_chain(play):
    out = []
    if not play.ball:
        return out
    t0, t1 = play.ball_window()
    shots_end = [e['t1'] for e in play.events('shot', 'layup')]
    ts = frange(t0, t1, STEP)
    gaps = _runs(ts, [not _cov(play, t) for t in ts], 0.1)
    for a, b in gaps:
        if any(abs(a - s) < 0.12 for s in shots_end) and b - a <= 1.6:
            continue                                     # ball on the rim between the shot and the rebound
        out.append(Finding('BALL_ORPHAN', play.name, None, a, b, 'no hold/pass/shot/rebound covers %.2f s' % (b - a)))
    for e in play.events('pass'):
        frm, to, p0, p1 = e.get('from'), e.get('to'), e['t0'], e['t1']
        if e.get('intercept'):
            continue
        # receiver already holds the ball before it arrives
        for h in play.events('hold'):
            if h.get('player') == to and h['from'] < p1 - 0.06 and h['to'] > p0 + 0.06:
                out.append(Finding('CATCH_EARLY', play.name, to, h['from'], p1, 'holds from %.2f, the pass lands at %.2f' % (h['from'], p1)))
                break
        # passer must have the ball when he throws (hold, rebound, or a tip of a pass that just reached him)
        ok = False
        for h in play.ball:
            ty = h.get('type')
            if ty == 'hold' and h.get('player') == frm and h['from'] - 0.05 <= p0 <= h['to'] + 0.12:
                ok = True
            if ty in ('pass', 'reb') and h.get('to', h.get('player')) == frm and abs(h['t1'] - p0) <= 0.15:
                ok = True
            if ty == 'reb' and h.get('player') == frm and abs(h['t1'] - p0) <= 0.4:
                ok = True
        if not ok and p0 > t0 + 0.05:
            out.append(Finding('PASS_FROM_NONHOLDER', play.name, frm, p0, p0, 'pass %s->%s at %.2f with no ball' % (frm, to, p0)))
        if frm not in play.tracks or to not in play.tracks:
            continue
        a, b = play.p(frm, p0), play.p(to, p1)
        d, dur = dist(a, b), max(1e-6, p1 - p0)
        v = d / dur
        lob = bool(e.get('lobbed')) or e.get('style') in ('overhead', 'lob', 'skip') or (e.get('arc') or 0) >= 2.4
        if v > 22.0:
            out.append(Finding('PASS_SPEED', play.name, frm, p0, p1, '%.1f m in %.2f s = %.1f m/s (> 22)' % (d, dur, v)))
        elif d > 4.0 and v < (3.0 if lob else 4.5):
            out.append(Finding('PASS_SPEED', play.name, frm, p0, p1, 'floating ball: %.1f m in %.2f s = %.1f m/s' % (d, dur, v)))
        if lob or e.get('style') == 'bounce' and d < 3.0:
            continue
        for pid in play.tracks:
            if pid in (frm, to):
                continue
            hit = None
            for u in frange(0.15, 0.85, 0.05):
                t = p0 + u * dur
                ball = (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]))
                dd = dist(ball, play.p(pid, t))
                if dd < 0.35:
                    hit = (t, dd)
                    break
            if hit:
                out.append(Finding('PASS_THROUGH', play.name, pid, hit[0], hit[0], 'flat pass %s->%s passes %.2f m from %s' % (frm, to, hit[1], pid)))
    # dead-ball travel: holds without a live dribble
    nexts = sorted(play.ball, key=lambda e: ev_span(e)[0])
    for i, h in enumerate(nexts):
        if h.get('type') != 'hold' or h.get('dribble') or h.get('player') not in play.tracks:
            continue
        pid = h['player']
        a0 = h['from'] + 0.15
        if h['to'] - a0 < 0.2:
            continue
        disp = dist(play.p(pid, a0), play.p(pid, h['to']))
        nxt = next((e for e in nexts[i + 1:] if ev_span(e)[0] >= h['to'] - 0.05), None)
        limit = 2.6 if (nxt and nxt.get('type') == 'layup' and nxt.get('player') == pid) else 1.9
        if nxt and nxt.get('type') == 'hold' and nxt.get('player') == pid and nxt.get('dribble'):
            limit = 1.9                                   # catch -> first bounce
        if disp > limit:
            out.append(Finding('DEAD_BALL_TRAVEL', play.name, pid, h['from'], h['to'], '%.2f m with the ball in his hands (limit %.1f)' % (disp, limit)))
    return out


def check_dribble_hand(play):
    out = []
    holds = [e for e in play.events('hold') if e.get('dribble') and e.get('player') in play.tracks]
    for e in holds:
        if e.get('cross'):
            cs = sorted(e['cross'])
            for x, y in zip(cs, cs[1:]):
                if y - x < 0.3:
                    out.append(Finding('HAND_SNAP', play.name, e['player'], x, y, 'two changes of hands %.2f s apart' % (y - x)))
    # instant switch between two consecutive dribble holds of the same player
    by = {}
    for e in sorted(holds, key=lambda e: e['from']):
        by.setdefault(e['player'], []).append(e)
    for pid, hs in by.items():
        for a, b in zip(hs, hs[1:]):
            if b['from'] - a['to'] < 0.2 and a.get('hand') and b.get('hand'):
                end_a = a['hand'] * (-1) ** len(a.get('cross') or [])
                if end_a != b['hand']:
                    out.append(Finding('HAND_SNAP', play.name, pid, a['to'], b['from'], 'hand %s -> %s between holds without a crossover' % (end_a, b['hand'])))
    if hand_rule is None or play.d.get('handRule') is False:
        return out
    for e in holds:
        if e.get('handRule') is False or e['to'] - e['from'] < 0.5:
            continue
        if not e.get('hand'):
            continue                                       # engine default hand: the bake decides, checked on the render
        try:
            hand, cross, segs, why = hand_rule.plan(play.d, e)
        except Exception:
            continue
        ref = dict(e, hand=hand, cross=cross)
        ts = frange(e['from'] + 0.2, e['to'] - 0.2, 0.05)
        judged, bad, prev = 0, [], None
        for t in ts:
            side, why = hand_rule.want(play.d, e['player'], t, prev)
            prev = side or prev
            if why == 'keep' or not side:
                continue                                   # the rule has no reason here: any hand is fine
            judged += 1
            if hand_rule.side_at(e, t) != hand_rule.side_at(ref, t):
                bad.append(t)
        if judged and len(bad) > 0.4 * judged and bad[-1] - bad[0] >= 0.3:
            out.append(Finding('DRIBBLE_HAND', play.name, e['player'], bad[0], bad[-1],
                               'wrong hand %d%% of the judged time; rule: %s' % (100 * len(bad) // judged, hand_rule.describe(segs, why))))
    return out


# ---------------------------------------------------------------- B. MOVEMENT
def check_motion(play):
    out = []
    T = play.duration
    for pid, tr in play.tracks.items():
        for a, b in zip(tr, tr[1:]):
            dt = b[0] - a[0]
            d = math.hypot(b[1] - a[1], b[2] - a[2])
            if d > 0.5 and (dt <= 0.04 or d / max(dt, 1e-6) > 15.0):
                out.append(Finding('TELEPORT', play.name, pid, a[0], b[0], '%.2f m in %.3f s' % (d, dt)))
        ts = frange(0.1, max(0.1, T - 0.1), STEP)
        sp = [math.hypot(*_v(tr, t)) for t in ts]
        for r in _runs(ts, [s > 9.2 for s in sp], 0.2):
            out.append(Finding('SPEED', play.name, pid, r[0], r[1], 'peak %.1f m/s (> 9.2)' % max(s for t, s in zip(ts, sp) if r[0] <= t <= r[1])))
        acc = []
        for t in ts:
            v0, v1 = _v(tr, t - 0.1), _v(tr, t + 0.1)
            acc.append(math.hypot(v1[0] - v0[0], v1[1] - v0[1]) / 0.2)
        for r in _runs(ts, [x > 18.0 for x in acc], 0.1):
            out.append(Finding('ACCEL', play.name, pid, r[0], r[1], 'peak %.0f m/s2 (> 18): start/stop without transition' % max(x for t, x in zip(ts, acc) if r[0] <= t <= r[1])))
        # circles: absolute turning while running
        heads = []
        for t, s in zip(ts, sp):
            v = _v(tr, t)
            heads.append(math.atan2(v[1], v[0]) if s > 1.0 else None)
        i = 0
        while i < len(ts):
            turn, j = 0.0, i
            while j + 1 < len(ts) and ts[j + 1] - ts[i] <= 3.0:
                if heads[j] is not None and heads[j + 1] is not None:
                    d = (heads[j + 1] - heads[j] + math.pi) % (2 * math.pi) - math.pi
                    turn += abs(d)
                j += 1
            if turn > 3 * math.pi:
                out.append(Finding('CIRCLE', play.name, pid, ts[i], ts[j], 'turns %.0f deg in 3 s' % math.degrees(turn)))
                i = j
            i += 1
    # collisions
    ids = list(play.tracks)
    ts = frange(0, T, STEP)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            flags = []
            for t in ts:
                close = dist(play.p(a, t), play.p(b, t)) < 0.45
                if close and (_excused_contact(play, a, t) or _excused_contact(play, b, t) or _pass_between(play, a, b, t, 0.4)):
                    close = False
                flags.append(close)
            for r in _runs(ts, flags, 0.1):
                out.append(Finding('COLLISION', play.name, '%s-%s' % (a, b), r[0], r[1], 'bodies overlap (< 0.45 m between centres)'))
    # pause before the layup
    for e in play.events('layup'):
        pid, t0 = e.get('player'), e['t0']
        if pid not in play.tracks or t0 < 1.3:
            continue
        before = max(play.speed(pid, t) for t in frange(t0 - 1.2, t0 - 0.7, 0.05))
        stop = min(play.speed(pid, t) for t in frange(t0 - 0.6, t0 - 0.05, 0.05))
        if before > 2.5 and stop < 0.6:
            out.append(Finding('PAUSE_BEFORE_FINISH', play.name, pid, t0 - 0.6, t0, 'from %.1f m/s down to %.1f m/s before the take-off' % (before, stop)))
    return out


def _v(tr, t, h=0.1):
    a, b = pos(tr, t - h), pos(tr, t + h)
    return ((b[0] - a[0]) / (2 * h), (b[1] - a[1]) / (2 * h))


def _in_corner(p):
    return abs(p[0]) > 5.2 and p[1] < 3.2


def check_frozen(play):
    """§03: after a pass / drive every player re-evaluates. Flags a still player while the ball travels."""
    out = []
    T = play.duration
    if T < 2.5 or not play.ball:
        return out
    win = 2.0
    shots = [e['t0'] for e in play.events('shot', 'layup')]
    last_release = max(shots) if shots else T + 1.0
    for pid in play.tracks:
        t = 0.0
        flagged_until = -1
        while t + win <= T + 1e-9:
            if t >= last_release:
                break
            if t < flagged_until:
                t += 0.25
                continue
            a, b = play.p(pid, t), play.p(pid, t + win)
            path = sum(dist(play.p(pid, x), play.p(pid, x + 0.1)) for x in frange(t, t + win - 0.1, 0.1))
            if path < 0.25:
                ball_path, passes = 0.0, 0
                prev = play.ball_pos(t)
                for x in frange(t + 0.1, t + win, 0.1):
                    q = play.ball_pos(x)
                    if q and prev and x < last_release:
                        ball_path += dist(q, prev)       # only the ball moving in play (pass / drive), not a shot in flight
                    prev = q or prev
                passes = sum(1 for e in play.events('pass') if t <= e['t0'] <= t + win and e['t0'] < last_release)
                holder = any(play.holder(x) == pid for x in frange(t, t + win, 0.25))
                corner_ok = play.team.get(pid) == 'O' and _in_corner(a)
                if (ball_path >= 5.0 or passes) and not holder and not corner_ok:
                    # extend to the full still window
                    end = t + win
                    while end + 0.25 <= T and dist(play.p(pid, end), play.p(pid, end + 0.25)) < 0.04:
                        end += 0.25
                    out.append(Finding('FROZEN', play.name, pid, t, end, 'still (%.2f m in %.1f s) while the ball moves %.1f m / %d pass(es)' % (path, win, ball_path, passes)))
                    flagged_until = end
            t += 0.25
    # defenders: react to each completed pass near them
    for e in play.events('pass'):
        to, p1 = e.get('to'), e['t1']
        if to not in play.tracks or p1 + 0.8 > T:
            continue
        rp = play.p(to, p1)
        for x in play.X:
            if dist(play.p(x, p1), rp) > 5.0:
                continue
            moved = max(dist(play.p(x, e['t0']), play.p(x, y)) for y in frange(e['t0'], p1 + 0.8, 0.1))
            if moved < 0.15:
                out.append(Finding('DEF_NO_REACT', play.name, x, e['t0'], p1 + 0.8, 'moves %.2f m while the ball goes to %s %.1f m away' % (moved, to, dist(play.p(x, p1), rp))))
    return out


# ---------------------------------------------------------------- C. TACTICS
def _drives(play):
    """(player, t0, t1) dribbles that end >= 2.5 m closer to the rim"""
    out = []
    for e in play.events('hold'):
        pid = e.get('player')
        if not e.get('dribble') or pid not in play.tracks or e['to'] - e['from'] < 0.4:
            continue
        a, b = play.p(pid, e['from']), play.p(pid, e['to'])
        if dist(a, RIM) - dist(b, RIM) >= 2.5:
            out.append((pid, e['from'], e['to']))
    return out


def _halfcourt(play):
    return all(max(p[2] for p in tr) < 14.5 for tr in play.tracks.values())


def check_tactics(play, ctx_flags=None):
    ctx_flags = ctx_flags or {}
    out = []
    T = play.duration
    ts = frange(0, T, STEP)
    scr = play.screens()
    # paint crowd
    flags = [sum(1 for o in play.O if in_paint(play.p(o, t))) >= 3 for t in ts]
    for r in _runs(ts, flags, 0.4):
        out.append(Finding('PAINT_CROWD', play.name, None, r[0], r[1], '3+ attackers in the paint'))
    # same spot
    for i, a in enumerate(play.O):
        for b in play.O[i + 1:]:
            fl = []
            for t in ts:
                c = dist(play.p(a, t), play.p(b, t)) < 1.5
                if c and (any(s in (a, b) and s0 - 0.6 <= t <= s1 + 0.6 for s, s0, s1 in scr) or _pass_between(play, a, b, t)):
                    c = False
                fl.append(c)
            for r in _runs(ts, fl, 0.4):
                out.append(Finding('SAME_SPOT', play.name, '%s-%s' % (a, b), r[0], r[1], 'two attackers within 1.5 m'))
    hc = _halfcourt(play)
    corners = ctx_flags.get('corners', play.meta.get('rules', {}).get('corners') if isinstance(play.meta.get('rules'), dict) else None)
    for pid, d0, d1 in _drives(play):
        mid = 0.5 * (d0 + d1)
        if hc and corners != 'empty' and len(play.O) >= 4:
            if not any(_in_corner(play.p(o, mid)) for o in play.O if o != pid):
                out.append(Finding('CORNER_EMPTY', play.name, pid, d0, d1, 'drive with both corners empty (declare corners:"empty" for empty-corner actions)'))
        if len(play.X) >= 3:
            for t in frange(d0, d1, 0.1):
                if dist(play.ball_pos(t) or play.p(pid, t), RIM) > 4.0:
                    continue
                ballx = min(play.X, key=lambda x: dist(play.p(x, t), play.p(pid, t)))
                helpers = [x for x in play.X if x != ballx and dist(play.p(x, t), RIM) < 3.2]
                if not helpers:
                    out.append(Finding('NO_LOW_MAN', play.name, pid, t, d1, 'ball %.1f m from the rim, no help defender within 3.2 m of the rim' % dist(play.p(pid, t), RIM)))
                break
    for s, s0, s1 in scr:
        if play.team.get(s) != 'O':
            continue
        if not any(a.get('type') == 'screen' and a.get('from') == s0 for a in play.actions.get(s, [])):
            continue
        dmin = min(dist(play.p(s, t), play.p(x, t)) for t in frange(s0, min(T, s1 + 0.3), 0.05) for x in play.X) if play.X else 9
        if dmin > 1.6:
            out.append(Finding('SCREEN_NO_EFFECT', play.name, s, s0, s1, 'nearest defender %.1f m from the screener' % dmin))
    for x in play.X:
        fl = []
        for t in ts:
            p = play.p(x, t)
            far_o = all(dist(p, play.p(o, t)) > 4.5 for o in play.O) if play.O else False
            bp = play.ball_pos(t)
            fl.append(far_o and (bp is None or dist(p, bp) > 6.0) and dist(p, RIM) > 4.0)
        for r in _runs(ts, fl, 2.0):
            out.append(Finding('DEF_EMPTY_SPACE', play.name, x, r[0], r[1], '> 4.5 m from every attacker, far from ball and rim'))
    return out


ALL_PLAY_CHECKS = (check_ball_chain, check_dribble_hand, check_motion, check_frozen)


def run_play(play, ctx_flags=None):
    out = []
    for fn in ALL_PLAY_CHECKS:
        out += fn(play)
    out += check_tactics(play, ctx_flags)
    return out
