"""E2A QC regression battery, S2 additions (team H qa3): basketball QA (bb_checks.py), visual QA on MP4s (visual_qa.py),
audio hook (audio_hook.py). Same contract as cases.py: every case builds its own synthetic input and declares the check
that MUST fire with its class; clean controls (clean=True) declare that the named checks may NOT fire (`forbid`) and that
no ERROR at all may fire. Real cases (real=True) use the delivered masters (read only) and are skipped if absent.

  python3 -I tools/lab/qc/regressions/cases_qa3.py [--real]
"""
import json
import math
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
QC = os.path.dirname(HERE)
LAB = os.path.dirname(QC)
sys.path[:0] = [QC, LAB, HERE]
import bb_checks as BB  # noqa: E402
import visual_qa as VQ  # noqa: E402
from cases import write_mp4  # noqa: E402

FPS = 30
LM = '/mnt/project-files/tactical-studio/E2A_THE_LAST_MAN_DEFENSIVE_ROTATIONS'


# ------------------------------------------------------------------ basketball builders
def dump(paths, dur=4.0, holder=None, fl=None, ball=None, fps=FPS):
    """paths {id: f(t)->(x,y)}; holder f(t)->id|None; ball f(t)->(x,y,z) (default: at the holder)"""
    fr = []
    for i in range(int(round(dur * fps)) + 1):
        t = i / fps
        P = {}
        for pid, f in paths.items():
            x, y = f(t)
            x2, y2 = f(min(dur, t + 1 / fps))
            x1, y1 = f(max(0, t - 1 / fps))
            dt = (min(dur, t + 1 / fps) - max(0, t - 1 / fps)) or 1
            vx, vy = (x2 - x1) / dt, (y2 - y1) / dt
            h = math.atan2(vy, vx) if math.hypot(vx, vy) > 0.05 else 0.0
            P[pid] = [x, y, vx, vy, h, h]
        h = holder(t) if holder else None
        B = list(ball(t)) if ball else ([P[h][0], P[h][1], 1.0] if h else [0, 0, 1.0])
        fr.append({'t': round(t, 4), 'P': P, 'B': B, 'h': h, 'fl': fl(t) if fl else None})
    return {'play': 'synthetic', 'fps': fps, 'frames': fr}


def still(x, y):
    return lambda t: (x, y)


def lerp(p0, p1, t0, t1):
    def f(t):
        u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
    return f


def play(players, ball=(), marks=None, **kw):
    d = {'id': 'synthetic', 'duration': 4.0, 'players': [dict(id=p, team=p[0], **({'guards': g} if g else {}), role=r)
                                                         for p, g, r in players],
         'ball': list(ball), 'marks': marks or {}, 'claims': [], 'screens': []}
    d.update(kw)
    return d


def screen_case(screener_speed, declared=True, slip=False):
    """O1 dribbles right along y=9 (0->4.5 m in 0.5-3.5 s); X1 trails 0.6 m behind; O5 comes to the screen spot (2.6, 8.6).
    screener_speed 0: O5 arrives at 1.0 s and stands; > 0: O5 is still running through the spot when X1 meets him."""
    o1 = lerp((-1.5, 9.0), (4.5, 9.0), 0.5, 3.5)
    x1 = lambda t: (o1(t)[0] - 0.6, 8.7)
    if screener_speed == 0:
        o5 = lerp((2.6, 6.0), (2.6, 8.6), 0.0, 1.0)
    else:
        # O5 moves along y through the spot, passing it when X1 gets there (~2.3 s)
        o5 = lambda t: (2.6, 8.6 + screener_speed * (t - 2.3))
    marks = {'screenSet' if not slip else 'slipScreen': 2.3}
    P = play([('O1', None, 'Ball handler'), ('O5', None, 'Screener' + (': slips' if slip else '')), ('X1', 'O1', 'On the ball'),
              ('X5', 'O5', 'Screener defender: drops')], [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 4, 'dribble': True}],
             marks if declared else {})
    D = dump({'O1': o1, 'O5': o5, 'X1': x1, 'X5': still(1.0, 5.0)}, holder=lambda t: 'O1')
    return BB.screens(P, D)[0]


def bounds_case(kind):
    if kind == 'holder':
        P = play([('O1', None, 'Wing'), ('X1', 'O1', 'On ball')])
        D = dump({'O1': lerp((6.0, 5.0), (7.9, 5.0), 0.5, 1.5), 'X1': still(5.0, 5.5)}, holder=lambda t: 'O1')
    elif kind == 'inbound':
        P = play([('O4', None, 'Inbounder'), ('O1', None, 'Top'), ('X1', 'O1', 'On ball')], inbound={'player': 'O4', 'release': 1.0})
        D = dump({'O4': lambda t: (0.0, -0.8 if t <= 1.1 else 0.6), 'O1': still(0.0, 3.0), 'X1': still(0.5, 3.0)}, holder=lambda t: 'O4' if t <= 1.0 else 'O1')
    else:   # off-ball drift 0.8 m behind the baseline for 1 s
        P = play([('O1', None, 'Top'), ('O3', None, 'Baseline runner'), ('X1', 'O1', 'On ball')])
        D = dump({'O1': still(0, 8), 'O3': lambda t: (3.0, -0.8 if 1 <= t <= 2 else 1.0), 'X1': still(0.5, 7.5)}, holder=lambda t: 'O1')
    return BB.bounds(P, D)


def stacked_case(declared):
    P = play([('O2', None, 'Left corner'), ('O3', None, 'Left corner too'), ('O1', None, 'Top')],
             concept='stack inbound' if declared else 'five out')
    D = dump({'O2': still(6.5, 1.5), 'O3': still(6.9, 1.9), 'O1': still(0, 8)}, holder=lambda t: 'O1')
    return BB.stacked(P, D)


def formation_case(kind):
    pos = {'ok': (6.6, 1.4), 'off': (0.0, 8.5), 'side': (-6.6, 1.4)}[kind]
    P = play([('O4', None, 'Left corner: spacing'), ('O1', None, 'Top'), ('X4', 'O4', 'On O4')])
    D = dump({'O4': still(*pos), 'O1': still(0, 8.5), 'X4': still(pos[0] * 0.8, pos[1] + 1)}, holder=lambda t: 'O1')
    return BB.formation(P, D)[0]


def static_case(zone=False, stay=False):
    """O2 cuts 3 m from the wing to the corner while the ball is passed top -> right wing; X2 stands frozen"""
    role = 'Wing defender: stays home' if stay else 'Wing defender'
    P = play([('O1', None, 'Top'), ('O2', None, 'Left wing'), ('O3', None, 'Right wing'), ('X2', 'O2', role)],
             [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.5}, {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 1.5, 't1': 2.2},
              {'type': 'hold', 'player': 'O3', 'from': 2.2, 'to': 4}], **({'zone': {'type': '2-3'}} if zone else {}))
    o1, o3 = (0.0, 8.5), (-5.5, 5.5)

    def ball(t):
        if t < 1.5:
            return (o1[0], o1[1], 1.0)
        if t < 2.2:
            u = (t - 1.5) / 0.7
            return (o1[0] + (o3[0] - o1[0]) * u, o1[1] + (o3[1] - o1[1]) * u, 1.5)
        return (o3[0], o3[1], 1.0)
    D = dump({'O1': still(*o1), 'O2': lerp((5.5, 5.5), (6.5, 2.0), 0.8, 2.8), 'O3': still(*o3), 'X2': still(4.5, 5.0)},
             holder=lambda t: 'O1' if t < 1.5 else (None if t < 2.2 else 'O3'), ball=ball, fl=lambda t: 'pass' if 1.5 <= t < 2.2 else None)
    return BB.defender_static(P, D)[0]


def three_sec_case(secs, holder_shoots=False, edge=False):
    x = 2.35 if edge else 0.8
    dur = max(4.0, secs + 1.5)
    o5 = lambda t: (x, 3.0) if 0.5 <= t <= 0.5 + secs else (4.0, 7.0)
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': dur}]
    if holder_shoots:
        ball = [{'type': 'hold', 'player': 'O5', 'from': 0, 'to': 0.5 + secs}, {'type': 'shot', 'player': 'O5', 't0': 0.5 + secs, 't1': 1.0 + secs}]
    P = play([('O5', None, 'Post'), ('O1', None, 'Top'), ('X5', 'O5', 'Post defender')], ball, duration=dur)
    D = dump({'O5': o5, 'O1': still(0, 8.5), 'X5': still(1.5, 2.5)}, dur=dur,
             holder=(lambda t: 'O5' if t <= 0.5 + secs else None) if holder_shoots else (lambda t: 'O1'))
    return BB.three_seconds(P, D)


def backcourt_case(violation):
    path = lerp((0, 10.0), (0, 16.0), 1.0, 3.0) if violation else lerp((0, 20.0), (0, 10.0), 0.5, 3.0)
    P = play([('O1', None, 'Point guard'), ('X1', 'O1', 'On ball')], court='full')
    D = dump({'O1': path, 'X1': lambda t: (path(t)[0] + 0.8, path(t)[1] - 0.8)}, holder=lambda t: 'O1')
    return BB.backcourt(P, D)[0]


def narration_case(text, kind):
    """O1 at the top; pass to O4 (left corner) or O2 (top-left slot) at 1.0-1.6 s; O2 shoots at 2.5 s ('shot')"""
    words, t = [], 0.6
    for w in text.split():
        words.append({'text': w, 'type': 'word', 'start': round(t, 2), 'end': round(t + 0.25, 2)})
        t += 0.3
    to = 'O4' if kind in ('corner', 'shot') else 'O2'
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0}]
    if kind != 'nopass':
        ball += [{'type': 'pass', 'from': 'O1', 'to': to, 't0': 1.0, 't1': 1.6}, {'type': 'hold', 'player': to, 'from': 1.6, 'to': 2.5}]
    if kind == 'shot':
        ball[-1] = {'type': 'hold', 'player': 'O4', 'from': 1.6, 'to': 2.5}
        ball += [{'type': 'shot', 'player': 'O4', 't0': 2.5, 't1': 3.2}]
    P = play([('O1', None, 'Top'), ('O2', None, 'Slot'), ('O4', None, 'Left corner'), ('X1', 'O1', 'On ball')], ball)
    D = dump({'O1': still(0, 8.5), 'O2': still(2.0, 8.0), 'O4': still(6.6, 1.4), 'X1': still(0.5, 7.8)}, holder=lambda t: 'O1')
    return BB.narration_vs_play(P, D, words)[0]


def lm_narration():
    pp = os.path.join(LM, 'V002', 'project')
    P = json.load(open(os.path.join(pp, 'lm2-right.json')))
    with tempfile.TemporaryDirectory() as td:
        D = json.load(open(BB.dump_play(os.path.join(pp, 'lm2-right.json'), os.path.join(td, 'd.json'))))
    words = json.load(open(os.path.join(pp, 'words-stt-v2.json')))['words']
    mapper = BB.time_mapper(json.load(open(os.path.join(pp, 'plates-meta.json'))), 'R')
    F, info = BB.narration_vs_play(P, D, words, mapper)
    assert info['checked_assertions'] >= 4, info
    return F


def lm_narration_shifted():
    """same real words, but the edit map shifted by 3.5 s (narration laid on the wrong moment): must be caught"""
    pp = os.path.join(LM, 'V002', 'project')
    P = json.load(open(os.path.join(pp, 'lm2-right.json')))
    with tempfile.TemporaryDirectory() as td:
        D = json.load(open(BB.dump_play(os.path.join(pp, 'lm2-right.json'), os.path.join(td, 'd.json'))))
    words = json.load(open(os.path.join(pp, 'words-stt-v2.json')))['words']
    em = json.load(open(os.path.join(pp, 'plates-meta.json')))
    for s in em['map']:
        s['remap'] = [[u, p + 3.5] for u, p in s['remap']]
    return BB.narration_vs_play(P, D, words, BB.time_mapper(em, 'R'))[0]


# ------------------------------------------------------------------ visual builders (small frames; visual_qa scales to 540x960)
VW, VH = 108, 192


def scene(n, seed=2, blur=None, cut_at=None):
    """lit 'court': warm textured floor, dark stands, two moving blobs; blur=(f0,f1) box-blurs those frames"""
    rng = np.random.default_rng(seed)
    tex = rng.integers(80, 180, (VH, VW)).astype(np.float32)
    tex2 = np.random.default_rng(seed + 7).integers(30, 90, (VH, VW)).astype(np.float32)
    yy, xx = np.mgrid[0:VH, 0:VW]
    out = np.zeros((n, VH, VW, 3), np.uint8)
    for i in range(n):
        tx = tex2 if (cut_at is not None and i >= cut_at) else tex
        f = np.stack([tx * 1.05, tx * 0.75, tx * 0.45], -1)
        f[:VH // 6] = (30, 40, 70)
        for k in range(2):
            cx = VW / 2 + 30 * math.sin(0.06 * i + 2 * k)
            cy = VH * (0.5 + 0.15 * k)
            f[(xx - cx) ** 2 + (yy - cy) ** 2 < 36] = (25, 35, 110)
        if blur and blur[0] <= i < blur[1]:
            k = 5
            pad = np.pad(f, ((k, k), (k, k), (0, 0)), mode='edge')
            f = sum(pad[dy:dy + VH, dx:dx + VW] for dy in range(0, 2 * k + 1, 2) for dx in range(0, 2 * k + 1, 2)) / ((k + 1) ** 2)
        out[i] = np.clip(f, 0, 255)
    return out


def add_ring(v, on):
    yy, xx = np.mgrid[0:VH, 0:VW]
    q = ((xx - 54) / 22.0) ** 2 + ((yy - 120) / 13.0) ** 2
    m = (q >= 0.7) & (q <= 1.0)
    for i in range(len(v)):
        if on(i):
            v[i][m] = (250, 250, 250)
    return v


def add_text(v, f0, f1, y=140, h=8, x0=20, x1=88, colour=(255, 255, 255)):
    """'text' = a row of vertical strokes (glyph-like), h px tall (of 192 -> 10x at 1920)"""
    for i in range(f0, f1):
        for x in range(x0, x1, 3):
            v[i, y:y + h, x:x + 2] = colour
    return v


def vq(td, master, clean=None, srt=None, cuts=None):
    m = write_mp4(os.path.join(td, 'm.mp4'), master)
    c = write_mp4(os.path.join(td, 'c.mp4'), clean) if clean is not None else None
    s = None
    if srt:
        s = os.path.join(td, 's.srt')
        open(s, 'w').write(srt)
    return VQ.run(m, c, s, cuts)[0]


def text_case(td, f0, f1, **kw):
    base = scene(60)
    return vq(td, add_text(base.copy(), f0, f1, **kw), base)


# ------------------------------------------------------------------ the cases
def CASES():
    C = []

    def case(cid, lesson, expect, fn, clean=False, forbid=(), real=False):
        C.append({'id': cid, 'lesson': lesson, 'expect': expect, 'fn': fn, 'clean': clean, 'forbid': set(forbid), 'real': real})

    # --- 8.1 basketball
    case('Q01_moving_screen_declared', 'Screener still running 2 m/s into the defender at the declared screen', ('ERROR', 'MOVING_SCREEN'),
         lambda td: screen_case(2.0))
    case('Q02_moving_screen_inferred', 'Same contact, no screen mark: inference only', ('HEURISTIC', 'MOVING_SCREEN'),
         lambda td: screen_case(2.0, declared=False))
    case('K01_legal_screen', 'Control: screener set 1.3 s before contact', None, lambda td: screen_case(0), True, ['MOVING_SCREEN'])
    case('K02_slip_screen', 'Control: declared slip (moving on purpose)', None, lambda td: screen_case(2.0, slip=True), True, ['MOVING_SCREEN'])
    case('Q03_holder_out_of_bounds', 'Ball holder walks 0.4 m over the sideline', ('ERROR', 'OUT_OF_BOUNDS_HOLDER'), lambda td: bounds_case('holder'))
    case('Q04_offball_out_of_bounds', 'Off-ball player 0.8 m behind the baseline for 1 s', ('HEURISTIC', 'PLAYER_OUT_OF_BOUNDS'),
         lambda td: bounds_case('offball'))
    case('K03_inbound_passer', 'Control: inbound passer out of bounds before the release', None, lambda td: bounds_case('inbound'), True,
         ['OUT_OF_BOUNDS_HOLDER', 'PLAYER_OUT_OF_BOUNDS'])
    case('Q05_stacked_spots', 'Two shooters parked in the same corner', ('HEURISTIC', 'STACKED_SPOTS'), lambda td: stacked_case(False))
    case('K04_declared_stack', 'Control: same spots in a declared stack set', None, lambda td: stacked_case(True), True, ['STACKED_SPOTS'])
    case('Q06_formation_off', 'Role "Left corner" but the player stays at the top', ('HEURISTIC', 'FORMATION_OFF'), lambda td: formation_case('off'))
    case('Q07_formation_side', 'Role "Left corner" but the player is in the right corner', ('HEURISTIC', 'FORMATION_SIDE'),
         lambda td: formation_case('side'))
    case('K05_formation_ok', 'Control: left corner at (6.6, 1.4)', None, lambda td: formation_case('ok'), True, ['FORMATION_OFF', 'FORMATION_SIDE'])
    case('Q08_defender_static', 'Defender frozen while his man cuts 3.6 m and the ball is swung', ('HEURISTIC', 'DEFENDER_STATIC'),
         lambda td: static_case())
    case('K06_zone_static', 'Control: same frames in a 2-3 zone', None, lambda td: static_case(zone=True), True, ['DEFENDER_STATIC'])
    case('K07_stay_home', 'Control: role says "stays home"', None, lambda td: static_case(stay=True), True, ['DEFENDER_STATIC'])
    case('Q09_three_seconds', 'Post player 6 s deep in the lane', ('ERROR', 'THREE_SECONDS'), lambda td: three_sec_case(6.0))
    case('Q10_three_seconds_edge', 'Post player 3.6 s on the lane line', ('HEURISTIC', 'THREE_SECONDS'), lambda td: three_sec_case(3.6, edge=True))
    case('K08_two_seconds', 'Control: 2.5 s in the lane', None, lambda td: three_sec_case(2.5), True, ['THREE_SECONDS'])
    case('K09_holder_allowance', 'Control: holder 5.5 s in the lane then shoots (Art. 26.1.4): no ERROR', None,
         lambda td: three_sec_case(5.5, holder_shoots=True), True)
    case('Q11_backcourt', 'Ball taken back over half-court after frontcourt control', ('ERROR', 'BACKCOURT'), lambda td: backcourt_case(True))
    case('K10_bring_up', 'Control: ball brought from backcourt to frontcourt', None, lambda td: backcourt_case(False), True, ['BACKCOURT'])
    case('Q12_narration_no_pass', '"He passes to the corner." but nobody passes', ('HEURISTIC', 'NARRATION_EVENT_MISSING'),
         lambda td: narration_case('He passes to the corner.', 'nopass'))
    case('K11_narration_pass_ok', 'Control: same words, pass to the corner happens', None,
         lambda td: narration_case('He passes to the corner.', 'corner'), True, ['NARRATION_EVENT_MISSING', 'NARRATION_DEST_MISMATCH'])
    case('K12_narration_hypothetical', 'Control: "Make the corner pass difficult." (no pass expected)', None,
         lambda td: narration_case('Make the corner pass difficult.', 'nopass'), True, ['NARRATION_EVENT_MISSING'])
    case('Q13_narration_wrong_spot', '"Kick it to the corner." but the pass goes to the slot', ('HEURISTIC', 'NARRATION_DEST_MISMATCH'),
         lambda td: narration_case('Kick it to the corner.', 'slot'))
    case('Q14_narration_wrong_player', '"Two shoots it." but Four shoots', ('HEURISTIC', 'NARRATION_PLAYER_MISMATCH'),
         lambda td: narration_case('Two shoots it.', 'shot'))
    case('K13_narration_count_not_name', 'Control: "Two shooters, one defender." is a count, not a player', None,
         lambda td: narration_case('Two shooters, one defender, he shoots.', 'shot'), True, ['NARRATION_PLAYER_MISMATCH'])
    case('K14_real_lastman_narration', 'Control (REAL): THE LAST MAN V002 words vs lm2-right through the edit map', None,
         lambda td: lm_narration(), True, ['NARRATION_EVENT_MISSING', 'NARRATION_DEST_MISMATCH', 'NARRATION_PLAYER_MISMATCH'], real=True)
    case('Q15_real_lastman_shifted', 'REAL words laid 3.5 s off the play: events no longer under the words', ('HEURISTIC', 'NARRATION_EVENT_MISSING'),
         lambda td: lm_narration_shifted(), real=True)
    # --- 8.2 visual
    case('V01_ring_one_in_four', 'Ring drawn 1 frame in 4 for 2 s (V002 render-tab pattern), no track given', ('ERROR', 'LOCAL_BLINK'),
         lambda td: vq(td, add_ring(scene(90), lambda i: 20 <= i < 80 and i % 4 == 0 or not 20 <= i < 80)))
    case('K15_ring_steady', 'Control: ring drawn in every frame', None, lambda td: vq(td, add_ring(scene(90), lambda i: True)), True, ['LOCAL_BLINK'])
    case('V02_ring_dropout', 'Coral ring gone 6 frames mid-span (V002 w1 pattern)', ('HEURISTIC', 'LOCAL_DROPOUT'),
         lambda td: [f for f in vq(td, coral(scene(60), lambda i: not 25 <= i < 31)) if 0.75 <= f['t0'] <= 1.1])
    case('V03_glitch_frame', 'One flash frame from another shot', ('ERROR', 'GLITCH_FRAME'), lambda td: vq(td, glitch(scene(60), 30)))
    case('K16_hard_cut', 'Control: a planned hard cut is not a glitch', None, lambda td: vq(td, scene(60, cut_at=30), cuts=[1.0]), True,
         ['GLITCH_FRAME', 'UNPLANNED_CUT'])
    case('V04_unplanned_cut', 'A hard cut that the edit plan does not have', ('HEURISTIC', 'UNPLANNED_CUT'),
         lambda td: vq(td, scene(60, cut_at=30), cuts=[]))
    case('V05_soft_span', 'Two blurred seconds (over-zoomed plate)', ('HEURISTIC', 'SOFT_SPAN'), lambda td: vq(td, scene(150, blur=(60, 120))))
    case('V06_sub_too_short', 'Subtitle on screen 0.3 s', ('HEURISTIC', 'SUB_TOO_SHORT'), lambda td: text_case(td, 20, 29))
    case('V07_sub_too_small', 'Subtitle 2 px of 192 (20 px at 1920)', ('HEURISTIC', 'SUB_TOO_SMALL'), lambda td: text_case(td, 10, 50, h=2))
    case('V08_sub_cut', 'Subtitle running off the right edge', ('ERROR', 'SUB_CUT'), lambda td: text_case(td, 10, 50, x0=40, x1=108))
    case('V09_sub_safe_area', 'Subtitle in the bottom UI band', ('HEURISTIC', 'SUB_SAFE_AREA'), lambda td: text_case(td, 10, 50, y=176))
    case('V10_sub_low_contrast', 'Pale yellow text on the warm floor', ('HEURISTIC', 'SUB_CONTRAST'),
         lambda td: text_case(td, 10, 50, colour=(205, 170, 120)))
    case('K17_sub_clean', 'Control: 1.3 s, 8 px of 192, inside the safe area, white', None, lambda td: text_case(td, 10, 50), True,
         ['SUB_TOO_SHORT', 'SUB_TOO_SMALL', 'SUB_CUT', 'SUB_SAFE_AREA'])
    case('V11_srt_flash_cue', 'SRT cue of 0.4 s with 30 chars (75 chars/s)', ('HEURISTIC', 'SRT_READING_SPEED'),
         lambda td: vq(td, scene(30), srt='1\n00:00:00,100 --> 00:00:00,500\nthe low man leaves the corner\n\n'))
    case('V12_real_lastman_v002_blink', 'REAL: THE LAST MAN V002 master, O3 ring 1-of-4 in the hook (3.3-8.25 s): caught without a track',
         ('ERROR', 'LOCAL_BLINK'), lambda td: real_blink('V002', expect_window=(3.0, 8.6)), real=True)
    case('K18_real_lastman_v003', 'Control (REAL): THE LAST MAN V003 master (fixed): no period-locked blink', None,
         lambda td: [f for f in real_blink('V003') if f['check'] == 'LOCAL_BLINK'], True, ['LOCAL_BLINK_PERIODIC_ONLY'], real=True)
    # --- 8.3 audio hook
    case('A01_audio_hook_buried_voice', 'audio hook wires audio_qc2: music over the voice', ('ERROR', 'AUDIO_VMR'), lambda td: audio_case(td, 0.0))
    case('K19_audio_hook_clean', 'Control: music 20 dB under the voice through the hook', None, lambda td: audio_case(td, -20.0), True)
    return C


def coral(v, on):
    yy, xx = np.mgrid[0:VH, 0:VW]
    q = ((xx - 54) / 22.0) ** 2 + ((yy - 120) / 13.0) ** 2
    m = (q >= 0.6) & (q <= 1.0)
    for i in range(len(v)):
        if on(i):
            v[i][m] = (229, 72, 58)
    return v


def glitch(v, i):
    other = scene(1, seed=40, cut_at=0)[0]
    v[i] = other
    return v


_REAL = {}


def real_blink(ver, expect_window=None):
    if ver not in _REAL:
        d = os.path.join(LM, ver)
        F, meas = VQ.run(os.path.join(d, f'E2A_The_Last_Man_Defensive_Rotations_{ver}_CLEAN.mp4'))
        _REAL[ver] = F
    F = _REAL[ver]
    if expect_window:
        a, b = expect_window
        return [f for f in F if f['check'] == 'LOCAL_BLINK' and a <= f['t0'] <= b]
    # V003 control: period-locked blink would come back as ERROR LOCAL_BLINK
    return [dict(f, check='LOCAL_BLINK_PERIODIC_ONLY') if f['cls'] == 'ERROR' else f for f in F]


def audio_case(td, music_db):
    from cases import stems
    import audio_hook as AH
    v, m = stems(td, music_db)
    return AH.run({'voice': v, 'music': m})[0]


def run_case(c):
    with tempfile.TemporaryDirectory() as td:
        res = c['fn'](td)
    if c['clean']:
        bad = [r for r in res if r['cls'] == 'ERROR' or r['check'] in c['forbid']]
        return not bad, bad
    cls, chk = c['expect']
    hit = [r for r in res if r['check'] == chk and r['cls'] == cls]
    return bool(hit), hit or res


def main():
    real = '--real' in sys.argv
    ok_all = True
    print('| case | lesson | expected | result |')
    print('|---|---|---|---|')
    for c in CASES():
        if c['real'] and (not real or not os.path.isdir(LM)):
            print(f'| {c["id"]} | {c["lesson"]} | | SKIPPED (real; use --real) |')
            continue
        ok, ev = run_case(c)
        ok_all &= ok
        exp = 'no ERROR' + (f' / no {sorted(c["forbid"])}' if c['forbid'] else '') if c['clean'] else f'{c["expect"][0]} {c["expect"][1]}'
        detail = (ev[0]['note'][:80] if ev and ok and not c['clean'] else '' if ok else str([(e['cls'], e['check']) for e in ev][:4]))
        print(f'| {c["id"]} | {c["lesson"]} | {exp} | {"PASS" if ok else "MISSED"} {detail} |')
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    main()
