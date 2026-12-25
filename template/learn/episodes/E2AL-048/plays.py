#!/usr/bin/env python3
"""E2A LEARN 048 - DEFENSIVE DENIAL AND TOP LOCK: every play of the lesson (game speed; the edit remaps time).

Reuses the off-ball screen defense kit (learn/lib/screenkit.py: route() = defenders as physical bodies that run a schedule
of targets around screeners and bodies) and, unchanged, the E2AL-022 pindown / top-lock geometry and plays
(learn/episodes/E2AL-022/plays.py: toplock(), chase_var()). New here: the reusable DENIAL helpers of
learn/lib/denial.py (stance spots: standard / gap / deny / overplay / top lock, weak-side help spots, backdoor help) and
the plays of the lesson.

Coach frame: sx metres to the right of the basket line seen from half court, y metres from the baseline, rim (0, 1.575).

THE DENIAL ALIGNMENT (chapters 1, 2, 6-10): one-man side on the right. O1 with the ball at the top, O2 (the scorer) on
the right wing, O3 left wing, O4 left corner, O5 left dunker spot (the big). The right side is empty, so the backdoor
lane is real, and X5 is the help at the rim.

  python3 learn/episodes/E2AL-048/plays.py   -> template/tactical/plays/e2al48-*.json (+ plays-index.json)
"""
import importlib.util, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4, RIM, ball_rules  # noqa: E402
from helpkit import smooth_tracks  # noqa: E402
from spacing import man_spot, unit  # noqa: E402
import denial as DN  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')

# the E2AL-022 plays module (pindown / top-lock geometry and plays), loaded as is
_spec = importlib.util.spec_from_file_location('e2al22_plays', os.path.join(HERE, '..', 'E2AL-022', 'plays.py'))
P22 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P22)

TOP = (-0.45, 8.85)
RW = (5.25, 6.35)
LW = (-5.05, 6.55)
LC = (-6.95, 1.4)                   # V3 (gev2 remake): corner feet behind the line (V1/V2 (-6.6, 1.55) = ON the corner line)
LD = (-3.0, 1.1)
ROLES = {'O1': 'Ball handler', 'O2': 'Scorer', 'O3': 'Left wing', 'O4': 'Left corner', 'O5': 'Big'}


def mirror_dict(d):
    for k, tr in d['tracks'].items():
        d['tracks'][k] = [[w[0], R4(-w[1]) + 0.0, w[2]] for w in tr]
    for e in d['ball']:
        if 'hitLat' in e:
            e['hitLat'] = -e['hitLat']
        if 'hand' in e:
            e['hand'] = -e['hand']
    d.setdefault('coords', {})['mirrored'] = True


def reg(p, end=None, mirror=False, **meta):
    p.finish(end=end)
    d = p.to_dict()
    lay = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, win=0.16, keep=['O1', 'O2', 'O3', 'O4', 'O5'] + lay)
    if mirror:
        mirror_dict(d)
    ball_rules(d, p.secure_catch)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': p.calls, 'mirror': mirror, **meta}
    return p


def take22(fn, *a, **kw):
    """run an E2AL-022 play builder (unchanged) under a 048 id and register it here"""
    p = fn(*a, **kw)
    ALL[p.pid] = dict(P22.ALL[p.pid], reused_from='E2AL-022')
    d = json.load(open(os.path.join(PLAYS, p.pid + '.json')))
    d.setdefault('learnMeta', {})['denial'] = []
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def place(p, pid, pt):
    mv = p.m[pid]
    mv.wp = [[0.0, R4(pt[0]), R4(pt[1])]]
    mv.pos = tuple(pt)


def new(pid, title, off=None, roles=None, ball='O1'):
    r = dict(ROLES)
    r.update(roles or {})
    off = off or {'O1': TOP, 'O2': RW, 'O3': LW, 'O4': LC, 'O5': LD}
    p = DN.DNPlay(pid, title, {'name': 'denial', 'ball': ball, 'off': off}, roles=r)
    return p


def AV(x, *extra):
    """every other body on the floor (weak-side helpers never walk into a teammate or an attacker)"""
    return [q for q in ('O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5') if q != x]


def stance(p, t, x, kind):
    p.denial.append({'t': r3(t), 'player': x, 'stance': kind})


def help_side(p, t_end, skip=(), ball_at=None, t0=0.0):
    """X1 on the ball, X3 / X4 / X5 in their pack-line help spots for the ball at the top (or ball_at)"""
    b = ball_at or TOP
    if 'X1' not in skip:
        p.route('X1', t0, t_end, [(t0, ('man', 'O1', 'onball'))], avoid=['O1'], name='on the ball')
    for x, o in (('X3', 'O3'), ('X4', 'O4'), ('X5', 'O5')):
        if x not in skip:
            p.route(x, t0, t_end, [(t0, ('man', o, 'sag'))], avoid=AV(x), name='help side')


def setup(p, x2='pistol'):
    place(p, 'X1', DN.onball_spot(TOP))
    place(p, 'X2', DN.spot(x2, RW, TOP))
    for x, o in (('X3', LW), ('X4', LC), ('X5', LD)):
        place(p, x, man_spot(o, TOP, sag=0.5))


# ================================================================================================ 1 the three stances
def stances(pid='e2al48-stances'):
    p = new(pid, 'E2AL-048 three off-ball positions on the wing: standard, gap, aggressive denial')
    setup(p)
    T = [0.0, 3.4, 6.8, 10.4]
    gap, deny = DN.spot('gap', RW, TOP), DN.spot('deny', RW, TOP)
    p.route('X2', 0.0, T[3], [(T[0], ('man', 'O2', 'pistol', 0.2)), (T[1], ('pt', gap)), (T[2], ('pt', deny))], avoid=['O2'],
            name='standard -> gap -> deny', k=20.0, vmax=3.2)
    for t, k in zip(T[:3], ('standard', 'gap', 'deny')):
        stance(p, t, 'X2', k)
        p.mark(k, t)
    p.dribble_to(T[3] - 0.4, hand='engine')
    help_side(p, T[3])
    p.hold_to(T[3])
    return reg(p, end=T[3])


# ================================================================================================ 2 aggressive denial (V-cut)
def deny(pid='e2al48-deny', game=False, mirror=False):
    """X2 denies the wing: hand and foot in the lane on the V-cut; no entry, the ball is reversed to the left."""
    T0 = 1.5 if game else 0.0
    off = {'O1': (1.6, 9.9) if game else TOP, 'O2': RW, 'O3': LW, 'O4': LC, 'O5': LD}
    p = new(pid, ('E2AL-048 game 1: ' if game else 'E2AL-048 ') + 'aggressive denial on the wing, no entry, ball reversed', off)
    setup(p, 'deny')
    if game:
        place(p, 'X1', DN.onball_spot((1.6, 9.9)))
        p.dribble('O1', 0.2, T0, [TOP], 'jog', mark='entry')
    ins = (4.45, 4.95)
    outs = (5.7, 7.15)
    t = p.walk('O2', T0 + 0.3, [ins], tag='walks his man in')
    t = p.plant('O2', t)
    p.mark('vcut', t)
    t = p.cut('O2', t, [outs], 'cut', name='V-cut', tag='V-cut to the wing')
    p.mark('denied', t - 0.3)
    if game:
        t = p.walk('O2', t + 0.3, [(4.6, 5.3)], tag='second try')
        t = p.plant('O2', t)
        t = p.cut('O2', t, [(5.4, 6.8)], 'cut', name='V-cut', tag='V-cut again')
        p.mark('denied2', t - 0.3)
    p.route('X2', 0.0, t + 0.4, [(0.0, ('man', 'O2', 'deny', 0.12))], avoid=['O2'], name='deny: hand and foot in the lane',
            k=46.0, vmax=6.0, amax=9.0, keep=0.85)
    stance(p, 0.0, 'X2', 'deny')
    trev = r3(t + 0.2)
    p.dribble_to(trev - 0.35, hand=(-1 if game else 'engine'))
    c = p.pass_('O1', 'O3', trev, style='chest', mark='reverse')
    p.mark('reverse_c', c)
    # after the reversal: X2 jumps to the help side (one pass away -> two passes away), X3 closes out
    p.route('X2', t + 0.4, c + 2.6, [(t + 0.4, ('man', 'O2', 'deny', 0.12)), (trev + 0.15, ('man', 'O2', 'sag'))], avoid=['O2'],
            name='jumps to the ball: help side', k=30.0)
    p.route('X1', 0.0, c + 2.6, [(0.0, ('man', 'O1', 'onball')), (trev + 0.2, ('man', 'O1', 'sag'))], avoid=['O1'], name='on the ball, then help')
    p.route('X3', 0.0, c + 2.6, [(0.0, ('man', 'O3', 'sag')), (trev, ('toward', 'O3', 1.1))], avoid=AV('X3'), name='closeout', brake='O3', stop_at=1.0)
    p.route('X4', 0.0, c + 2.6, [(0.0, ('man', 'O4', 'sag'))], avoid=AV('X4'), name='help side')
    p.route('X5', 0.0, c + 2.6, [(0.0, ('man', 'O5', 'sag'))], avoid=AV('X5'), name='help: rim')
    if game:
        # the clock keeps running: O3 swings to the corner, a contested late look
        p.hold_to(c + 1.2)
        c2 = p.pass_('O3', 'O4', c + 1.2, style='chest', mark='swing')
        p.route('X4', c + 1.0, c2 + 2.2, [(c + 1.0, ('toward', 'O4', 1.0))], avoid=AV('X4'), name='closeout', brake='O4', stop_at=1.0)
        p.route('X3', c + 2.6, c2 + 2.2, [(c + 2.6, ('man', 'O3', 'deny'))], avoid=AV('X3'), name='deny the return pass')
        for x, o in (('X1', 'O1'), ('X2', 'O2'), ('X5', 'O5')):
            p.route(x, c + 2.6, c2 + 2.2, [(c + 2.6, ('man', o, 'sag'))], avoid=AV(x), name='help side')
        p.hold_to(c2 + 2.0)
        return reg(p, end=c2 + 2.2, mirror=mirror)
    p.hold_to(c + 2.4)
    return reg(p, end=c + 2.6, mirror=mirror)


# ================================================================================================ 3 gap defense
def gap(pid='e2al48-gap'):
    """X2 in the gap: the catch is allowed, the drive is not (short controlled closeout, stays in front, ball back out)."""
    p = new(pid, 'E2AL-048 gap defense: the pass is allowed, the drive is not')
    setup(p, 'gap')
    stance(p, 0.0, 'X2', 'gap')
    c = p.lead_pass('O1', 'O2', 1.4, style='chest', mark='entry')
    p.mark('catch', c)
    p.route('X2', 0.0, c - 0.25, [(0.0, ('pt', DN.spot('gap', RW, TOP)))], avoid=['O2'], name='in the gap')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.2), 'to': r3(c + 0.9)})
    td = r3(c + 0.95)
    tde = p.drive('O2', td, [(3.95, 5.35)], t1=td + 0.9)
    p.mark('drive', td)
    p.route('X2', c - 0.25, tde + 2.4, [(c - 0.25, ('toward', 'O2', 1.15)), (td, ('man', 'O2', 'onball', 0.05))], avoid=['O2'],
            name='short closeout, stays in front', k=34.0, brake='O2', stop_at=0.95)
    p.mark('stopped', tde)
    p.hold_to(tde + 0.3)
    c2 = p.pass_('O2', 'O1', tde + 0.35, style='chest', mark='back')
    p.route('X1', 0.0, tde + 2.4, [(0.0, ('man', 'O1', 'onball')), (c, ('man', 'O1', 'sag')), (tde + 0.3, ('toward', 'O1', 1.1))], avoid=['O1'], name='on the ball, gap, back')
    for x, o in (('X3', 'O3'), ('X4', 'O4'), ('X5', 'O5')):
        p.route(x, 0.0, tde + 2.4, [(0.0, ('man', o, 'sag'))], avoid=AV(x), name='help side')
    p.hold_to(c2 + 1.6)
    return reg(p, end=tde + 2.4)


# ================================================================================================ 4 the backdoor
def x1(p, t_end, T0):
    """X1 on the ball, shaded away from the backdoor bounce pass (the lane to the cutter stays clean: only the
    denier and the help decide the play)"""
    sp = P22.x1_spot(p, 'O1', d=1.15, rot=34.0, away=(1.6, 2.6))
    sch = ([(0.0, ('man', 'O1', 'onball'))] if T0 > 0 else []) + [(max(0.0, T0 - 0.3), ('pt', sp))]
    p.route('X1', 0.0, t_end, sch, avoid=['O1'], name='on the ball (shaded)')


def backdoor(pid, mode='help', mirror=False, game=False):
    """O2 sells the V-cut high, X2 denies (mode 'late': overplays up the line), O2 cuts backdoor.
       help    X5 (the big) steps into the lane and calls it, no pass, X2 turns and recovers, O2 clears to the corner
       steal   same help, O1 throws the bounce pass anyway: X5 deflects / steals it
       late    X2 overplays, the help comes late: bounce pass, layup
       bigout  O5 flashes high, X5 follows him out of the paint: nobody home, layup"""
    T0 = 1.4 if game else 0.0
    off = {'O1': (1.4, 9.8) if game else TOP, 'O2': RW, 'O3': LW, 'O4': LC, 'O5': LD}
    title = {'help': 'backdoor: the big steps in and calls it, the denier recovers',
             'steal': 'backdoor: the big steps in, the bounce pass is deflected',
             'late': 'MISTAKE: overplaying the lane, help late, backdoor layup',
             'bigout': 'MISTAKE: poor interior help, the big follows his man out, backdoor layup'}[mode]
    p = new(pid, ('E2AL-048 game 3: ' if game else 'E2AL-048 ') + title, off)
    setup(p, 'deny')
    if game:
        place(p, 'X1', DN.onball_spot((1.4, 9.8)))
        p.dribble('O1', 0.2, T0, [TOP], 'jog', mark='entry')
    over = mode == 'late'
    st = 'overplay' if over else 'deny'
    place(p, 'X2', DN.spot(st, RW, TOP))
    stance(p, 0.0, 'X2', st)
    t = p.walk('O2', T0 + 0.35, [(5.55, 7.05)], tag='sells the V-cut high')
    tb = p.plant('O2', t, 0.16)
    p.mark('hips', tb - 0.1)
    corner = (6.95, 1.45)               # V3: behind the corner line (V2 (6.55, 1.75) stood on it)
    if mode in ('help', 'steal'):
        path = [(4.85, 5.3), (3.45, 3.6), (2.35, 2.8)]
    else:
        path = [(4.85, 5.3), (3.45, 3.45), (2.05, 2.25), (1.15, 1.85)]
    arr = p.cut('O2', tb, path, 'cut', name='backdoor', tag='backdoor cut')
    p.mark('backdoor', tb)
    # X2: denial, then beaten by the cut (trails on the hip, turns and sprints)
    p.route('X2', 0.0, tb, [(0.0, ('man', 'O2', st, 0.12) if not over else ('pt', DN.spot('overplay', RW, TOP)))] if not over else
            [(0.0, ('pt', DN.spot('overplay', RW, TOP))), (T0 + 0.5, ('man', 'O2', 'overplay', 0.15))],
            avoid=['O2'], name='overplays the lane' if over else 'denies the wing', k=44.0, keep=0.85)
    lag = 0.42 if over else 0.3
    b5 = DN.big_help_spot(mode)
    if mode in ('help', 'steal'):
        p.route('X5', 0.0, tb + 0.1, [(0.0, ('man', 'O5', 'sag'))], avoid=AV('X5'), name='in the paint')
        p.route('X5', tb + 0.1, arr + 0.5, [(tb + 0.1, ('pt', b5))], avoid=['O2', 'O5', 'X2'], name='steps into the backdoor', brake='O2', stop_at=1.0, k=40)
        p.call(tb + 0.2, 'X5', 'BACKDOOR!')
        p.mark('help', tb + 0.2)
        p.route('X2', tb, arr + 0.3, [(tb, ('hip', 'O2', lag, 0.0))], avoid=['O2', 'X5'], name='turns and sprints', vmax=6.4, brake='O2', stop_at=1.1)
        if mode == 'steal':
            # O1 throws the bounce pass into the lane anyway: X5 is in the window
            rel = r3(tb + 0.85)
            p.dribble_to(rel - 0.4, hand='engine') if not game else p.hold_to(rel - 0.05)
            p.hold_to(rel)
            c = p.pass_('O1', 'X5', rel, style='bounce', mark='p_bd')
            p.ball[-1]['intercept'] = True
            p.mark('steal', c)
            tcl = p.lmove('O2', arr + 0.1, [(3.6, 2.6)], 'jog', tag='stops')
            p.route('X5', arr + 0.5, c + 2.4, [(arr + 0.5, ('pt', (b5[0] - 0.35, b5[1] + 0.25)))], avoid=['O2', 'O5', 'X2'], name='secures the ball')
            p.route('X2', arr + 0.3, c + 2.4, [(arr + 0.3, ('man', 'O2', 'straight'))], avoid=['O2', 'X5'], name='recovers to his man', brake='O2', stop_at=1.0)
            p.mark('recover', arr + 0.3)
            x1(p, c + 2.4, T0)
            for x, o in (('X3', 'O3'), ('X4', 'O4')):
                p.route(x, 0.0, c + 2.4, [(0.0, ('man', o, 'sag'))], avoid=AV(x), name='help side')
            return reg(p, end=c + 2.4, mirror=mirror)
        # no pass: the cutter has nothing and clears to the corner
        tcl = p.lmove('O2', arr + 0.15, [(3.2, 1.35), corner], 'jog', tag='clears to the corner')
        p.mark('clear', arr + 0.15)
        p.route('X5', arr + 0.5, tcl + 1.6, [(arr + 0.5, ('man', 'O5', 'sag'))], avoid=['O2', 'O5', 'X2'], name='back to his man')
        p.route('X2', arr + 0.3, tcl + 1.6, [(arr + 0.3, ('man', 'O2', 'straight'))], avoid=['O2', 'X5'], name='recovers to his man', brake='O2', stop_at=1.0)
        p.mark('recover', arr + 0.3)
        p.dribble_to(tcl + 1.4, hand='engine') if not game else p.hold_to(tcl + 1.4)
        x1(p, tcl + 1.6, T0)
        for x, o in (('X3', 'O3'), ('X4', 'O4')):
            p.route(x, 0.0, tcl + 1.6, [(0.0, ('man', o, 'sag'))], avoid=AV(x), name='help side')
        return reg(p, end=tcl + 1.6, mirror=mirror)
    # late / bigout: layup
    if mode == 'bigout':
        tf = p.lmove('O5', T0 + 0.4, [(-2.75, 5.35)], 'run', tag='flashes high')
        p.mark('flash', T0 + 0.4)
        p.route('X5', 0.0, tb + 3.5, [(0.0, ('man', 'O5', 'sag')), (T0 + 0.5, ('man', 'O5', 'straight'))], avoid=['O5'], name='follows his man out')
    else:
        p.route('X5', 0.0, tb + 0.55, [(0.0, ('man', 'O5', 'sag'))], avoid=AV('X5'), name='watches the ball')
        p.route('X5', tb + 0.55, tb + 3.5, [(tb + 0.55, ('pt', b5))], avoid=['O2', 'O5', 'X2'], name='help: late', vmax=3.6, k=22)
        p.mark('help', tb + 0.55)
    p.route('X2', tb, tb + 3.5, [(tb, ('hip', 'O2', lag + 0.1, 0.0))], avoid=['O2', 'X5'], name='beaten backdoor', vmax=5.6, brake='O2', stop_at=1.3)
    fin = (0.55, 1.6)
    tcatch = p.catch_on_run('O2', tb + 0.3, fin, 2.3)
    c = p.lead_pass('O1', 'O2', tcatch, style='bounce', mark='p_bd')
    p.layup('O2', c, finish=fin)
    p.claim(type='open', player='O2', at='p_bd_c', min=1.3, says='backdoor layup')
    x1(p, c + 2.4, T0)
    for x, o in (('X3', 'O3'), ('X4', 'O4')):
        p.route(x, 0.0, c + 2.4, [(0.0, ('man', o, 'sag'))], avoid=AV(x), name='help side')
    return reg(p, end=c + 2.4, mirror=mirror)


# ================================================================================================ 5 top lock against the stagger
def stagger_lock(pid, game=False, mirror=False):
    """stagger for O2 (low screen O5, high screen O4) toward the right wing; X2 top-locks the first screen (TOP! TOP!),
    X5 stays low for the curl, X4 is ready to show; O2 curls into the paint, meets X5, and resets far out on the left.
    game: the reset ends in a late, contested shot."""
    # V2 (3 s, C-048-1): same fix as E2AL-022 V2 (C-022-2): the low screen is outside the lane (V1 at(2.45, -0.15) =
    # (1.93, 3.09), inside), the high screen moves up the same line, and O2 starts on the block OUTSIDE the lane
    # (V1 (0.75, 1.8), under the rim). He only enters the paint on the curl, and the reset leaves it well before 2.8 s.
    S1, S2 = P22.S1, P22.S2
    O2S = (2.8, 1.4)
    off = {'O1': P22.TOP, 'O2': O2S, 'O3': LC, 'O4': P22.O4_FROM, 'O5': (1.55, 6.55)}
    p = new(pid, ('E2AL-048 game 2: ' if game else 'E2AL-048 ') + 'top lock against the stagger: no route, curl met low, reset far out', off,
            roles={'O2': 'Shooter', 'O3': 'Left corner', 'O4': 'High screener', 'O5': 'Low screener'})
    place(p, 'X1', DN.onball_spot(P22.TOP))
    place(p, 'X2', DN.spot('toplock', O2S, P22.TOP, toward=S1))
    place(p, 'X4', P22.at(-0.9, 0.35, P22.O4_FROM))
    place(p, 'X5', P22.at(-0.95, -0.2, (1.55, 6.55)))
    place(p, 'X3', man_spot(LC, P22.TOP, sag=0.5))
    t1 = p.set_screen('O5', S1, 0.2, 'X2', 3.6, kind='stagger low', cutter='O2', label='stagger1')
    t2 = p.set_screen('O4', S2, 0.35, 'X2', 3.8, kind='stagger high', cutter='O2', label='stagger2')
    stance(p, 0.0, 'X2', 'toplock')
    p.call(0.55, 'X2', 'TOP! TOP!')
    p.mark('lock', 0.6)
    # O2 shows the route up, finds X2 on top, curls into the paint, meets X5 and bails out to the left wing
    t = p.walk('O2', 0.5, [(2.75, 2.3)], tag='looks for the screen')      # V2: stays outside the lane (V1 (1.05, 2.25))
    t = p.plant('O2', max(t, t1 + 0.1))
    p.mark('curl', t)
    curl = [(1.75, 3.05), (0.35, 3.55), (-0.3, 3.8)]                      # V2: from outside, under the low screen, into the paint
    tc = p.cut('O2', t, curl, 'cut', name='curl', tag='curls into the paint')
    p.mark('met', tc - 0.15)
    out = (-4.75, 7.0)                  # V3: reset / late three behind the arc (V2 (-4.5, 6.75) = feet on the line)
    tout = p.cut('O2', tc + 0.12, [(-1.6, 4.55), out], 'cut', name='reset', tag='resets far out')
    p.mark('reset', tc + 0.12)
    p.lmove('O5', 3.7, [(2.75, 1.45)], 'jog', tag='steps down to the block')
    p.lmove('O4', 3.9, [(5.05, 6.85)], 'jog', tag='spaces to the wing')
    # X2: top lock (high side of his man toward the first screen), then trails the curl and the reset
    p.route('X2', 0.0, t, [(0.0, ('man', 'O2', 'toplock', 0.12, S1))], avoid=['O2', 'O5'], name='top lock', k=40.0)
    p.route('X2', t, tout + 0.3, [(t, ('hip', 'O2', 0.22, 0.25)), (tc + 0.2, ('man', 'O2', 'straight', 0.3))], avoid=['O2', 'O5', 'X5'],
            name='trails the curl, denies the reset', vmax=6.2, brake='O2', stop_at=1.05, k=40.0)
    low = P22.at(-0.55, 1.15, S1)
    meet = (0.3, 4.2)                     # V2: the curl comes in a step higher (V1 (0.35, 3.85))
    p.route('X5', 0.0, t, [(0.0, ('man', 'O5', 'straight')), (t1 - 0.3, ('pt', low))], avoid=['O5', 'O2', 'X2'], name='stays low')
    p.mark('low', t1)
    p.route('X5', t, tout + 0.4, [(t, ('pt', meet)), (tc + 0.6, ('man', 'O5', 'straight'))], avoid=['O5', 'O2', 'X2'],
            name='meets the curl, back to his man', brake='O2', stop_at=1.05, k=40.0)
    p.route('X4', 0.0, tout + 0.4, [(0.0, ('man', 'O4', 'straight')), (t2 - 0.2, ('pt', P22.at(-1.0, 0.45, S2))), (tc + 0.4, ('man', 'O4', 'straight'))],
            avoid=['O4', 'O2', 'X2', 'X5'], name='ready to show')
    p.mark('ready', t2)
    p.route('X3', 0.0, tout + 0.4, [(0.0, ('pt', man_spot(LC, P22.TOP, sag=0.5)))], avoid=AV('X3'), name='weak side sinks')
    p.mark('sink', 1.2)
    c = p.lead_pass('O1', 'O2', tout + 0.05, style='chest', mark='p_reset')
    p.mark('catch', c)
    p.route('X1', 0.0, c + 0.2, [(0.0, ('man', 'O1', 'onball'))], avoid=['O1'], name='on the ball')
    end_t = c + 2.6
    if game:
        p.route('X2', tout + 0.3, c + 3.6, [(tout + 0.3, ('toward', 'O2', 0.95))], avoid=['O2'], name='contests', k=30.0, brake='O2', stop_at=0.9)
        p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.2), 'to': r3(c + 1.6)})
        p.hold_to(c + 1.6)
        p.shot('O2', r3(c + 1.6), three=True)
        p.ball[-1]['contested'] = True
        p.mark('late_shot', c + 1.6)
        end_t = c + 3.6
    else:
        p.route('X2', tout + 0.3, end_t, [(tout + 0.3, ('toward', 'O2', 1.05))], avoid=['O2'], name='on the ball', k=30.0, brake='O2', stop_at=0.95)
        p.hold_to(c + 2.3)
    p.route('X1', c + 0.2, end_t, [(c + 0.2, ('man', 'O1', 'sag'))], avoid=['O1'], name='help')
    for x, o in (('X3', 'O3'), ('X4', 'O4'), ('X5', 'O5')):
        p.route(x, tout + 0.4, end_t, [(tout + 0.4, ('man', o, 'sag'))], avoid=AV(x), name='help side')
    return reg(p, end=end_t, mirror=mirror)


# ================================================================================================ 6 illegal contact
def foul(pid='e2al48-foul'):
    """MISTAKE: X2 grabs and pushes the cutter off his V-cut: whistle, foul."""
    p = new(pid, 'E2AL-048 MISTAKE: illegal contact, the denier grabs and pushes the cutter')
    setup(p, 'deny')
    stance(p, 0.0, 'X2', 'deny')
    t = p.walk('O2', 0.3, [(4.45, 4.95)], tag='walks his man in')
    t = p.plant('O2', t)
    p.mark('vcut', t)
    # the cut is held up: he only gets 1.3 m before the grab stops him (pushed off his path)
    t2 = p.cut('O2', t, [(4.95, 5.55), (5.1, 5.7)], 'cut', name='V-cut (held)', tag='V-cut, grabbed')
    p.route('X2', 0.0, t + 0.1, [(0.0, ('man', 'O2', 'deny', 0.12))], avoid=['O2'], name='denies', k=44.0, keep=0.85)
    p.route('X2', t + 0.1, t2 + 2.2, [(t + 0.1, ('man', 'O2', 'deny', 0.0))], avoid=['O2'], name='grabs and pushes', k=60.0, vmax=6.0, keep=0.7)
    tf = r3(t + 0.45)
    p.mark('foul', tf)
    p.act('O2', {'type': 'bump', 'from': r3(tf), 'to': r3(tf + 0.45)})
    p.dribble_to(tf + 0.3, hand='engine')
    p.hold_to(t2 + 2.2)
    help_side(p, t2 + 2.2)
    return reg(p, end=t2 + 2.2)


# ================================================================================================ 7 the drive past a denier
def drive_by(pid, who='X2'):
    """MISTAKE: who='X2' stares at his man (no gap help) - O1 drives right, layup.
               who='X3' denies a weak shooter on the left wing - the left gap is empty, O1 drives left, layup."""
    right = who == 'X2'
    title = 'MISTAKE: losing the ball, the denier stares at his man, the drive goes past him' if right else \
        'MISTAKE: denying the wrong player, the gap is empty for the drive'
    p = new(pid, 'E2AL-048 ' + title, roles={'O3': 'Weak shooter'} if not right else None)
    setup(p, 'deny')
    if not right:
        place(p, 'X3', DN.spot('deny', LW, TOP))
        place(p, 'X2', DN.spot('pistol', RW, TOP))
    stance(p, 0.0, 'X2' if right else 'X3', 'deny')
    td = 0.9
    s = 1 if right else -1
    pts = [(s * 1.35, 6.75), (s * 1.45, 4.6)]
    p.dribble_to(td - 0.05, hand=(-1 if right else 1))
    te = p.drive('O1', td, pts)
    p.mark('drive', td)
    fin = (s * 0.55, 1.65)
    mk = p.layup('O1', te, finish=fin)
    p.claim(type='open', player='O1', at='gather', min=1.1, says='no gap help: layup')
    p.route('X1', 0.0, td + 0.15, [(0.0, ('man', 'O1', 'onball'))], avoid=['O1'], name='on the ball')
    p.route('X1', td + 0.15, mk + 1.6, [(td + 0.15, ('hip', 'O1', 0.5, 0.0))], avoid=['O1'], name='beaten', vmax=4.6, brake='O1', stop_at=1.2)
    if right:
        p.route('X2', 0.0, mk + 1.6, [(0.0, ('man', 'O2', 'deny', 0.1))], avoid=['O2'], name='stares at his man (no help)', keep=0.85)
        p.route('X3', 0.0, mk + 1.6, [(0.0, ('man', 'O3', 'sag'))], avoid=AV('X3'), name='help side')
    else:
        p.route('X3', 0.0, mk + 1.6, [(0.0, ('man', 'O3', 'deny', 0.1))], avoid=['O3'], name='denies a weak shooter (no help)', keep=0.85)
        p.route('X2', 0.0, mk + 1.6, [(0.0, ('man', 'O2', 'sag'))], avoid=['O2'], name='help side')
    p.route('X4', 0.0, mk + 1.6, [(0.0, ('man', 'O4', 'sag'))], avoid=AV('X4'), name='help side')
    hl = (-0.45, 2.3) if right else (-2.15, 2.4)
    p.route('X5', 0.0, te + 0.3, [(0.0, ('man', 'O5', 'sag'))], avoid=AV('X5'), name='help side')
    p.route('X5', te + 0.3, mk + 1.6, [(te + 0.3, ('pt', hl))], avoid=['O5', 'O1', 'X1'], name='help: late', vmax=3.2, k=20)
    return reg(p, end=mk + 1.6)


if __name__ == '__main__':
    stances()
    deny()
    gap()
    backdoor('e2al48-bd', 'help')
    backdoor('e2al48-bd-late', 'late')
    backdoor('e2al48-bd-bigout', 'bigout')
    take22(P22.toplock, 'e2al48-tl-pd', 'E2AL-048 top lock against a pin-down, help home on the backdoor (from Defending Off-Ball Screens)', True)
    take22(P22.toplock, 'e2al48-tl-nohelp', 'E2AL-048 MISTAKE: uncontested backdoor, top lock with no help (from Defending Off-Ball Screens)', False)
    take22(P22.chase_var, 'e2al48-nocomm', 'E2AL-048 MISTAKE: no call, the lock comes too late, open three (from Defending Off-Ball Screens)', 'blind')
    stagger_lock('e2al48-stag')
    foul()
    drive_by('e2al48-ballwatch', 'X2')
    drive_by('e2al48-overdeny', 'X3')
    deny('e2al48-g1', game=True, mirror=True)
    stagger_lock('e2al48-g2', game=True, mirror=True)
    backdoor('e2al48-g3-bad', 'late', mirror=True, game=True)
    backdoor('e2al48-g3', 'steal', mirror=True, game=True)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print('\n'.join(f"{k}: {v['duration']:.2f} s" for k, v in ALL.items()))
