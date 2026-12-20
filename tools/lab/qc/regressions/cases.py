"""E2A QC V2 regression battery: one deterministic case per error the owner has actually hit
(docs/e2a-video-memory/12-lessons-rejected.md, project memory notes, Lab A2 fixtures). Each case builds its own synthetic
input (play dump, solved-skeleton dump, tiny MP4, WAV or props) in a temp dir and declares which qc2 check MUST fire, with
which class. Clean controls declare that NO ERROR may fire (a QC that cries wolf is as useless as one that misses).

  python3 -I tools/lab/qc/regressions/cases.py            # runs the battery, prints a table, exit 1 on any miss
Used by tools/tests/test_lab_qc2.py.
"""
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
QC = os.path.dirname(HERE)
LAB = os.path.dirname(QC)
sys.path[:0] = [QC, LAB]
import motion_checks as MC  # noqa: E402
import video_checks as VC  # noqa: E402
import ball_fixtures as BF  # noqa: E402
import qc2  # noqa: E402

FPS = 60


# ------------------------------------------------------------------ builders
def play_dump(paths, dur=3.0, fps=FPS, heading=None):
    """paths: {id: f(t)->(x,y)}; heading: {id: f(t)->rad} (default = travel direction)"""
    fr = []
    n = int(round(dur * fps))
    for i in range(n + 1):
        t = i / fps
        P = {}
        for pid, f in paths.items():
            x, y = f(t)
            x2, y2 = f(min(dur, t + 1 / fps))
            x1, y1 = f(max(0, t - 1 / fps))
            vx, vy = (x2 - x1) * fps / 2, (y2 - y1) * fps / 2
            h = heading[pid](t) if heading and pid in heading else (math.atan2(vy, vx) if math.hypot(vx, vy) > 0.05 else 0.0)
            P[pid] = [x, y, vx, vy, h, h]
        fr.append({'t': round(t, 4), 'P': P, 'B': [0, 0, 1.0], 'h': None, 'fl': None})
    return {'play': 'synthetic', 'fps': fps, 'frames': fr}


def still(x, y):
    return lambda t: (x, y)


def walk(x0, y0, vx, vy):
    return lambda t: (x0 + vx * t, y0 + vy * t)


def min_jerk(x0, y0, x1, y1, t0, t1):
    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0)))
        s = 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5
        return (x0 + (x1 - x0) * s, y0 + (y1 - y0) * s)
    return f


def skeleton(n=60, hz=30, slide=None, geom_slide=False, ball_gap=None):
    """two standing players far apart; slide=(pid, side, m_per_frame) moves a planted ground anchor; geom_slide makes the
    drawn toe skate on the floor with the engine flag off; ball_gap holds a ball that far from O1's palms"""
    P = {}
    for pid, (x, y) in {'O1': (0.0, 6.0), 'X1': (3.0, 6.0)}.items():
        frs = []
        for i in range(n):
            t = i / hz
            off = {'L': 0.0, 'R': 0.0}
            if slide and slide[0] == pid:
                off[slide[1]] = slide[2] * i
            gs = geom_slide and pid == 'O1'
            J = {'pelvis': [x, y, 0.95], 'neck': [x, y, 1.45], 'chest': [x, y, 1.25], 'head': [x, y, 1.6],
                 'palmL': [x - 0.25, y + 0.2, 1.0], 'palmR': [x + 0.25, y + 0.2, 1.0]}
            for s, dx in (('L', -0.12), ('R', 0.12)):
                ex = off[s] + (0.05 * i if gs and s == 'R' else 0.0)
                J['heel' + s] = [x + dx + ex, y - 0.1, 0.0]
                J['toe' + s] = [x + dx + ex, y + 0.12, 0.0]
                J['an' + s] = [x + dx + ex, y - 0.05, 0.09]
            feet = [{'planted': not gs, 'support': 1.0, 'g': [x - 0.12 + off['L'], y, 0]},
                    {'planted': not gs, 'support': 1.0, 'g': [x + 0.12 + off['R'], y, 0]}]
            frs.append({'t': round(t, 4), 'root': [x, y], 'v': [0, 0], 'J': J, 'feet': feet, 'st': 'HOLD'})
        P[pid] = {'team': pid[0], 'frames': frs}
    ball = []
    for i in range(n):
        if ball_gap is not None:
            ball.append({'t': round(i / hz, 4), 'p': [0.25 + ball_gap + 0.121, 6.2, 1.0], 'holder': 'O1', 'inFlight': False})
        else:
            ball.append({'t': round(i / hz, 4), 'p': [0.25, 6.2 + 0.121, 1.0], 'holder': 'O1', 'inFlight': False})
    return {'play': 'synthetic', 'hz': hz, 'players': P, 'ball': ball}


def dribble_skeleton(mode, n=60, hz=30):
    """playfix (2026-12-20) BALL_PALM_GAP vs dribble. One handler O1 (V3.3 state `st` = None, as the dump writes it for a
    'legacy-fallback' player: the real cause of the false positive) with the palm over the ball's xy.
      legal_drib      live pound dribble (floor 0.12 m <-> hand 1.0 m, 2 bounces/s) flagged by the dump's per-frame `drib`
      legal_old_dump  same bounce, OLD dump without `drib`: the gate must come from the play's ball events (returned play)
      float_hold      no dribble: the ball hangs 0.3 m off the palm at 1.0 m (true float, must be an ERROR)
      float_drib      dribble flag, but the ball floats 0.8 m beside the hand at waist height (must still be caught)
      end_frame       ball in the hand, except the dump's last sample at t = duration (never rendered) floats
    -> (mdump, play_or_None)"""
    fr, ball = [], []
    for i in range(n):
        t = i / hz
        J = {'pelvis': [0.0, 6.0, 0.95], 'neck': [0.0, 6.0, 1.45], 'chest': [0.0, 6.0, 1.25], 'head': [0.0, 6.0, 1.6],
             'palmL': [-0.25, 6.2, 1.0], 'palmR': [0.25, 6.2, 1.12]}
        for s_, dx in (('L', -0.12), ('R', 0.12)):
            J['heel' + s_] = [dx, 5.9, 0.0]; J['toe' + s_] = [dx, 6.12, 0.0]; J['an' + s_] = [dx, 5.95, 0.09]
        feet = [{'planted': True, 'support': 1.0, 'g': [-0.12, 6.0, 0]}, {'planted': True, 'support': 1.0, 'g': [0.12, 6.0, 0]}]
        fr.append({'t': round(t, 4), 'root': [0.0, 6.0], 'v': [0, 0], 'J': J, 'feet': feet, 'st': None, 'src': 'legacy-fallback'})
        bounce = 0.12 + (1.0 - 0.12) * abs(math.cos(math.pi * 2.0 * t))
        drib = mode in ('legal_drib', 'legal_old_dump', 'float_drib')
        if mode in ('legal_drib', 'legal_old_dump'):
            p = [0.25, 6.2, bounce]
        elif mode == 'float_drib':
            p = [1.05, 6.2, 0.95]
        elif mode == 'float_hold':
            p = [0.25 + 0.3 + 0.121, 6.2, 1.12]
        else:
            p = [0.25, 6.2, 1.0] if i < n - 1 else [0.25, 6.2, 0.2]
        b = {'t': round(t, 4), 'p': p, 'holder': 'O1', 'inFlight': False, 'owner': 'O1'}
        if mode != 'legal_old_dump':
            b['drib'] = 'O1' if drib else None
        ball.append(b)
    dur = round((n - 1) / hz, 4)
    md = {'play': 'synthetic-drib', 'hz': hz, 'duration': dur if mode == 'end_frame' else round(n / hz, 4),
          'players': {'O1': {'team': 'O', 'frames': fr}}, 'ball': ball}
    play = {'ball': [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': round(n / hz, 4), 'dribble': True}]} if mode == 'legal_old_dump' else None
    return md, play


def write_mp4(path, frames, fps=30):
    n, h, w = frames.shape[:3]
    rgb = frames if frames.ndim == 4 else np.repeat(frames[..., None], 3, axis=3)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
                    '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '0', '-pix_fmt', 'yuv444p', path],
                   input=np.ascontiguousarray(rgb, dtype=np.uint8).tobytes(), check=True)
    return path


def court_video(n=150, w=180, h=320, seed=1, phase=0):
    """a lit 'court' scene: textured floor band + moving blobs (players) + top band; every frame different"""
    rng = np.random.default_rng(seed)
    tex = rng.integers(90, 170, (h, w), dtype=np.int32)
    out = np.zeros((n, h, w, 3), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    for i in range(n):
        f = np.zeros((h, w, 3), np.int32)
        f[..., 0], f[..., 1], f[..., 2] = tex * 1.1, tex * 0.8, tex * 0.5          # wood
        f[: h // 5] = (40, 50, 80)                                                 # stands
        for k in range(4):
            cx = int(w / 2 + 50 * math.sin(0.07 * (i + phase) + k * 1.7))
            cy = int(h * (0.4 + 0.1 * k) + 15 * math.cos(0.05 * (i + phase) + k))
            m = (xx - cx) ** 2 + (yy - cy) ** 2 < 64
            f[m] = (20, 30, 120) if k % 2 else (230, 230, 240)
        out[i] = np.clip(f, 0, 255)
    return out


def tone(path, dur, sr=48000, end_pad=0.5, hard_cut_at=None, gap=None, level=0.3):
    t = np.arange(int(sr * dur)) / sr
    x = level * np.sin(2 * np.pi * 220 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    x[: int(0.3 * sr)] = 0
    if end_pad:
        x[-int(end_pad * sr):] = 0
    if hard_cut_at:
        x[int(hard_cut_at * sr):int((hard_cut_at + 0.5) * sr)] = 0
    if gap:
        x[int(gap[0] * sr):int(gap[1] * sr)] = 0
    pcm = (x * 32767).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-', path], input=pcm, check=True)
    return path


def fixture(fid_prefix, td):
    """write one Lab A2 fixture (tools/lab/ball_fixtures.py) as play + dump files"""
    import json
    for fid, play, dump, _ in BF.fixtures():
        if fid.startswith(fid_prefix):
            p, d = os.path.join(td, f'{fid}.play.json'), os.path.join(td, f'{fid}.dump.json')
            json.dump(play, open(p, 'w'))
            json.dump(dump, open(d, 'w'))
            return p, d
    raise KeyError(fid_prefix)


def ball_findings(prefix, td, override=None):
    import json
    if override:
        base = next(x for x in BF.fixtures() if x[0].startswith('F01'))
        fid, play, dump, _ = BF.build('R_' + prefix, 'regression', ['O1', 'O2', 'X1', 'X2'], *_f01_paths(), 3.5, {}, ball_override=override)
        p, d = os.path.join(td, 'r.play.json'), os.path.join(td, 'r.dump.json')
        json.dump(play, open(p, 'w')); json.dump(dump, open(d, 'w'))
    else:
        p, d = fixture(prefix, td)
    return qc2.existing_ball(p, d)[0]


def _f01_paths():
    """re-create F01's paths and ball (ball_fixtures keeps them local to fixtures())"""
    DOWN = -math.pi / 2
    S = BF.S
    HOOP = BF.HOOP
    p = {'O1': S((0, 0, 9, DOWN), (1.5, 0, 7.2, DOWN), (1.8, 0, 7.2, math.atan2(-3.2, 3.0)), (2.4, 0, 7.2, math.atan2(-3.2, 3.0))),
         'O2': S((0, 3.0, 4.0, math.atan2(HOOP[1] - 4.0, -3.0)), (3.0, 3.0, 4.0, math.atan2(HOOP[1] - 4.0, -3.0))),
         'X1': S((0, 0.5, 7.6, math.pi / 2)), 'X2': S((0, 5.0, 6.0, math.pi / 2))}
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.9, 'dribble': True},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.9, 't1': 2.4, 'style': 'chest'},
            {'type': 'hold', 'player': 'O2', 'from': 2.4, 'to': 2.7},
            {'type': 'layup', 'player': 'O2', 't0': 2.7, 't1': 3.1, 'make': True}]
    return p, ball


# ------------------------------------------------------------------ integration wave builders
LM_FIX = os.path.join(os.path.dirname(LAB), 'tests', 'fixtures', 'lastman_overlay')


def lm_props(v, stable=False):
    import json
    P = json.load(open(os.path.join(LM_FIX, f'{v}-shots.json')))
    if stable:
        P['episode']['stableOverlays'] = True
    return P


def lm_defect(v, shot, player):
    """only the OVERLAY_KEY_REUSE findings of one measured Last Man defect (shot + ringed player)"""
    return [f for f in qc2.existing_overlay_keys(lm_props(v))[0] if f'shot {shot} ' in f['note'] and f['player'] == player]


RW, RH, RCX, RCY, RRX, RRY = 160, 120, 80.0, 66.0, 26.0, 16.0


def ring_video(td, drawn):
    """small wood frame with a white floor ring drawn when drawn(k); + its expected track (overlay-ring-track format)"""
    import json
    n = len(drawn)
    yy, xx = np.mgrid[0:RH, 0:RW]
    q = ((xx - RCX) / RRX) ** 2 + ((yy - RCY) / RRY) ** 2
    m = (q >= 0.82 ** 2) & (q <= 1.0)
    v = np.empty((n, RH, RW, 3), np.uint8)
    v[:] = (196, 140, 90)
    for k in range(n):
        if drawn[k]:
            v[k][m] = (250, 250, 250)
    p = write_mp4(os.path.join(td, 'ring.mp4'), v)
    tr = {'frames': [{'f': k, 'shot': 's2', 'rings': [{'player': 'O3', 'color': '#FFFFFF', 'alpha': 0.95, 'cx': RCX, 'cy': RCY, 'rx': RRX, 'ry': RRY}]}
                     for k in range(n)]}
    t = os.path.join(td, 'track.json')
    json.dump(tr, open(t, 'w'))
    return p, t


def ball_state_findings(fid, td):
    import json
    sys.path.insert(0, os.path.join(LAB, 'ball'))
    import fixtures_v2 as FV
    for x in FV.fixtures():
        if x[0].startswith(fid):
            p, d = os.path.join(td, 'p.json'), os.path.join(td, 'd.json')
            json.dump(x[1], open(p, 'w')); json.dump(x[2], open(d, 'w'))
            f = None
            if x[3] is not None:
                f = os.path.join(td, 'f.json'); json.dump(x[3], open(f, 'w'))
            return qc2.existing_ball_state(p, d, f)[0]
    raise KeyError(fid)


def stems(td, music_db):
    """voice = 700 Hz syllables (speech band) with pauses; music = steady broadband noise music_db relative to the voice"""
    sr = 48000
    t = np.arange(int(sr * 6.0)) / sr
    env = ((np.sin(2 * np.pi * 2.5 * t) > -0.2) & ((t % 2.0) < 1.6)).astype(float)
    env[: int(0.4 * sr)] = 0; env[-int(0.6 * sr):] = 0
    voice = 0.25 * np.sin(2 * np.pi * 700 * t) * env
    rng = np.random.default_rng(3)
    music = rng.standard_normal(len(t)) * 0.25 * 10 ** (music_db / 20)
    out = []
    for name, x in (('voice', voice), ('music', music)):
        path = os.path.join(td, name + '.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-', path],
                       input=(np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes(), check=True)
        out.append(path)
    return out


# ------------------------------------------------------------------ the cases
def CASES():
    C = []

    def case(cid, lesson, expect, fn, forbid_error=False):
        C.append({'id': cid, 'lesson': lesson, 'expect': expect, 'fn': fn, 'clean': forbid_error})

    # --- motion (root dump)
    case('R01_position_jump', 'Ball/players jump on a frame (stateOf cache fix, 12-lessons §2)', ('ERROR', 'POS_JUMP'),
         lambda td: MC.kinematics(play_dump({'O1': lambda t: (0.0 if t < 1.5 else 0.6, 6.0), 'X1': still(3, 6)})))
    case('R02_impossible_speed', 'Track keyed too far apart: a player covers 11 m/s', ('ERROR', 'SPEED'),
         lambda td: MC.kinematics(play_dump({'O1': walk(-7, 2, 11.0, 0.0), 'X1': still(3, 6)}, dur=1.2)))
    case('R03_impossible_accel', 'Robotic start/stop: 0 -> 4.7 m/s in 0.18 s (closeouts, run->stop)', ('ERROR', 'ACCEL'),
         lambda td: MC.kinematics(play_dump({'O1': min_jerk(0, 2, 0.9, 2, 1.0, 1.36), 'X1': still(3, 6)})))
    case('R04_spin_on_the_spot', 'Players turning around on themselves ("giran sobre si mismos", E2AL-006)', ('ERROR', 'BODY_YAW_RATE'),
         lambda td: MC.kinematics(play_dump({'O1': still(0, 6), 'X1': still(3, 6)}, heading={'O1': lambda t: 25.0 * t})))
    case('R05_backwards_sprint', 'Body facing backwards at sprint speed (backwards pass / run look)', ('ERROR', 'FACING_TRAVEL'),
         lambda td: MC.kinematics(play_dump({'O1': walk(-6, 2, 7.0, 0.0), 'X1': still(3, 6)}, dur=1.5, heading={'O1': lambda t: math.pi})))
    case('R06_body_overlap_at_screen', 'Body overlap at screens (pins collide, stacked players)', ('ERROR', 'BODY_INTERPENETRATION'),
         lambda td: MC.bodies(play_dump({'O5': still(1.0, 6.0), 'X1': still(1.25, 6.1)}, dur=1.0)))
    case('R07_creeping_feet_proxy', 'Skating feet seen from the root only (no skeleton)', ('HEURISTIC', 'FOOT_SKATE_PROXY'),
         lambda td: MC.kinematics(play_dump({'O1': walk(0, 6, 0.3, 0.0), 'X1': still(3, 6)}, dur=2.0)))
    # --- solved skeleton
    case('R08_skating_feet', 'Foot slide 125-167 mm/frame (18 Nov) / Last Man SKATE micro-slides', ('ERROR', 'FOOT_SKATE'),
         lambda td: MC.feet(skeleton(slide=('O1', 'L', 0.05))))
    case('R09_skating_feet_stance', 'Slow slide that adds up over one stance (8 cm)', ('ERROR', 'FOOT_SKATE'),
         lambda td: MC.feet(skeleton(slide=('X1', 'R', 0.006))))
    case('R10_drawn_foot_skates', 'Drawn foot skates on the floor while the solver calls it free (leg_audit33 SLIDE)',
         ('HEURISTIC', 'FOOT_SLIDE_GEOM'), lambda td: MC.feet(skeleton(geom_slide=True)))
    case('R11_ball_floating_in_hand', 'Ball floating / glued to nothing (ball_state_audit33 PALM)', ('ERROR', 'BALL_PALM_GAP'),
         lambda td: MC.feet(skeleton(ball_gap=0.3)))
    # --- existing ball validators through the qc2 adapter
    case('R12_pocket_carry', 'Pocket carry: dribble flag but ball never reaches the floor', ('ERROR', 'DRIBBLE_POCKET'),
         lambda td: ball_findings('F03', td))
    case('R13_too_few_bounces', 'Too few bounces: one floor contact in a 1.9 s moving dribble', ('ERROR', 'DRIBBLE_POCKET'),
         lambda td: ball_findings('few', td, override=lambda t, P, B, h, fl: (([B[0], B[1], 0.12] if 0.1 <= t < 0.15 else [B[0], B[1], 0.95]) if h == 'O1' else B, h, fl)))
    case('R14_pass_through_body', 'Passes through bodies', ('ERROR', 'PASS_LANE_CLEAR'), lambda td: ball_findings('F05', td))
    case('R15_ball_floating_holder', 'Ball floating away from the holder', ('ERROR', 'HOLDER_DISTANCE'), lambda td: ball_findings('F12', td))
    case('R16_travel_carry', 'Runs 4 m holding the ball', ('ERROR', 'NO_TRAVEL'), lambda td: ball_findings('F02', td))
    # --- rendered video
    def vid(td, mod=None, n=150):
        v = court_video(n)
        if mod:
            v = mod(v)
        return write_mp4(os.path.join(td, 'v.mp4'), v)

    def black_mid(v):
        v = v.copy(); v[70:73] = 0; return v

    def frozen_mid(v):
        v = v.copy(); v[40:80] = v[40]; return v

    def disc(v):
        v = v.copy(); yy, xx = np.mgrid[0:v.shape[1], 0:v.shape[2]]
        m = (xx - 90) ** 2 + (yy - 40) ** 2 < 28 ** 2
        v[:, m] = 250; return v

    def black_floor(v):
        v = v.copy(); v[:, 96:224] = 8; return v

    def inside_board(v):
        v = v.copy(); v[60:75] = (200, 205, 210); return v

    def G(p):
        return VC.frames(p), VC.probe(p)['fps']
    case('R17_black_frames', 'Tiled/black frames from parallel renders', ('ERROR', 'BLACK_FRAMES'),
         lambda td: VC.black(*G(vid(td, black_mid))))
    case('R18_frozen_render', 'Stuck render / unplanned freeze', ('HEURISTIC', 'FROZEN_FRAMES'),
         lambda td: VC.frozen(*G(vid(td, frozen_mid))))
    case('R19_double_loop_deliverable', 'Double-loop file delivered as FINAL (owner rule 17 Dec)', ('ERROR', 'DOUBLE_LOOP'),
         lambda td: VC.repeats(*G(vid(td, lambda v: np.concatenate([v, v])))))
    case('R20_duration_off_brief', 'Duration outside the brief (Last Man V002 45.8 s vs 46-50)', ('ERROR', 'DURATION'),
         lambda td: VC.duration(VC.probe(vid(td)), rng=(46, 50)))
    case('R21_ceiling_disc', 'Ceiling light disc artefact in the top band', ('HEURISTIC', 'BRIGHT_DISC'),
         lambda td: VC.render_artifacts(VC.frames(vid(td, disc), 90, 160, 'rgb24'), 30))
    case('R22_black_floor', 'Black floor (court texture missing)', ('HEURISTIC', 'DARK_FLOOR'),
         lambda td: VC.render_artifacts(VC.frames(vid(td, black_floor), 90, 160, 'rgb24'), 30))
    case('R23_camera_through_backboard', 'Camera through the backboard (Stagger V2): frame filled by a flat object', ('HEURISTIC', 'FLAT_OCCLUDER'),
         lambda td: VC.render_artifacts(VC.frames(vid(td, inside_board), 90, 160, 'rgb24'), 30))
    # --- props / audio
    case('R24_title_in_top_band', 'Titles clipped in the top band (16 Nov: title y >= 252)', ('HEURISTIC', 'SAFE_AREA'),
         lambda td: VC.safe_area({'titles': [{'from': 0, 'to': 3, 'lines': ['BASKETBALL', 'IQ TEST'], 'y': 120, 'size': 124}]}))
    case('R25_clipped_last_word', 'Clipped words: the voice runs into the end of the file', ('ERROR', 'VOICE_TAIL'),
         lambda td: VC.voice(tone(os.path.join(td, 'v.wav'), 4.0, end_pad=0)))
    case('R26_word_cut_by_splice', 'Word cut by a splice (stranded word at a splice, S-SPLICE)', ('HEURISTIC', 'VOICE_HARD_CUT'),
         lambda td: VC.voice(tone(os.path.join(td, 'v.wav'), 4.0, hard_cut_at=2.0)))
    case('R27_long_silence', 'Silence > 2.9 s inside the narration (visual standard)', ('HEURISTIC', 'VOICE_SILENCE'),
         lambda td: VC.voice(tone(os.path.join(td, 'v.wav'), 8.0, gap=(2.0, 5.5))))
    case('R28_loudness_off', 'Loudness not at -14 LUFS (owner rule 10)', ('ERROR', 'LOUDNESS'),
         lambda td: VC.loudness(tone(os.path.join(td, 'v.wav'), 6.0, level=0.02))[0])
    # --- integration wave: THE LAST MAN ring flicker (4 measured defects, docs/innovation-lab/overlay-stability) + Wave A tools
    case('R29_lm_v001_s2_O3', 'THE LAST MAN V001 s2: O3 white ring drawn 1 frame in 4 (index-keyed reuse of a route)', ('ERROR', 'OVERLAY_KEY_REUSE'),
         lambda td: lm_defect('v1', 's2', 'O3'))
    case('R30_lm_v002_h1_O3', 'THE LAST MAN V002 hook h1: O3 ring missing 39 % of steady frames for 5 s', ('ERROR', 'OVERLAY_KEY_REUSE'),
         lambda td: lm_defect('v2', 'h1', 'O3'))
    case('R31_lm_v002_s2_O3', 'THE LAST MAN V002 s2: O3 ring 1 frame in 4', ('ERROR', 'OVERLAY_KEY_REUSE'),
         lambda td: lm_defect('v2', 's2', 'O3'))
    case('R32_lm_v002_w1_X3', 'THE LAST MAN V002 w1: X3 coral ring gone in every tab for 0.23 s', ('ERROR', 'OVERLAY_KEY_REUSE'),
         lambda td: lm_defect('v2', 'w1', 'X3'))
    case('R33_ring_one_in_four_video', 'Measured pattern in the video: ring drawn in 1 of every 4 frames (4 render tabs)', ('ERROR', 'OVERLAY_BLINK'),
         lambda td: qc2.existing_overlay_flicker(*ring_video(td, [k < 20 or k % 4 == 3 for k in range(80)]))[0])
    case('R34_ring_dropout_video', 'Measured pattern in the video: ring gone 7 frames mid-span (V002 w1)', ('ERROR', 'OVERLAY_DROPOUT'),
         lambda td: qc2.existing_overlay_flicker(*ring_video(td, [not (30 <= k < 37) for k in range(70)]))[0])
    case('R35_double_dribble_state', 'Double dribble (ball state machine, FIBA 24.1.3)', ('ERROR', 'BALL_DOUBLE_DRIBBLE'),
         lambda td: ball_state_findings('FX10', td))
    case('R36_travel_feet', 'Pivot foot walks away after a standing catch (fiba_travel, V3.3 feet)', ('ERROR', 'BALL_TRAVEL'),
         lambda td: ball_state_findings('FX09', td))
    case('R37_floor_bad_frames', 'Dark / tiled frames (qc-floor-flicker production gate)', ('ERROR', 'FLOOR_BAD_FRAMES'),
         lambda td: qc2.existing_floor_flicker(vid(td, black_mid), None, td)[0])
    case('R38_voice_buried', 'Music competes with the voice (audio_qc2 voice-over-music margin)', ('ERROR', 'AUDIO_VMR'),
         lambda td: qc2.existing_audio_qc2(*stems(td, 0.0))[0])
    case('C06_lm_v002_stable', 'Control: THE LAST MAN V002 edit with episode.stableOverlays = true', None,
         lambda td: qc2.existing_overlay_keys(lm_props('v2', stable=True))[0], True)
    case('C07_steady_ring_video', 'Control: ring drawn in every frame', None,
         lambda td: qc2.existing_overlay_flicker(*ring_video(td, [True] * 60))[0], True)
    case('C08_clean_ball_state', 'Control: standing pound dribble, squared pass, catch (FX01)', None,
         lambda td: ball_state_findings('FX01', td), True)
    case('C09_clean_floor', 'Control: moving lit court through qc-floor-flicker', None,
         lambda td: qc2.existing_floor_flicker(vid(td), None, td)[0], True)
    case('C10_voice_over_music', 'Control: music 20 dB under the voice', None,
         lambda td: qc2.existing_audio_qc2(*stems(td, -20.0))[0], True)
    # --- playfix (2026-12-20): BALL_PALM_GAP false positive on legacy-fallback dribbles (dump st = null)
    case('R39_float_hold_legacy', 'Held ball floating 0.3 m off the palm, legacy-fallback handler (st = null): still caught',
         ('ERROR', 'BALL_PALM_GAP'), lambda td: MC.feet(*dribble_skeleton('float_hold')))
    case('R40_float_under_dribble_flag', 'Ball floating 0.8 m beside the hand while the dribble flag is on',
         ('ERROR', 'DRIBBLE_DETACHED'), lambda td: MC.feet(*dribble_skeleton('float_drib')))
    case('C11_legal_dribble_legacy', 'Control: live pound dribble of a legacy-fallback handler (onemore-b-commit false positive)', None,
         lambda td: MC.feet(*dribble_skeleton('legal_drib')), True)
    case('C12_legal_dribble_old_dump', 'Control: same dribble from an old dump without `drib`, gated by the play events', None,
         lambda td: MC.feet(*dribble_skeleton('legal_old_dump')), True)
    case('C13_end_frame_not_rendered', 'Control: only the sample at t = duration (never rendered) is off the hand', None,
         lambda td: MC.feet(*dribble_skeleton('end_frame')), True)
    # --- clean controls: no ERROR allowed
    case('C01_clean_motion', 'Control: 5 m minimum-jerk run in 1.8 s (peak 8.9 m/s^2) + walking defender', None,
         lambda td: MC.kinematics(play_dump({'O1': min_jerk(0, 2, 5, 2, 0.5, 2.3), 'X1': walk(3, 6, 1.0, 0.0)})) +
         MC.bodies(play_dump({'O1': min_jerk(0, 2, 5, 2, 0.5, 2.3), 'X1': walk(3, 6, 1.0, 0.0)})), True)
    case('C02_clean_skeleton', 'Control: planted feet that do not move, ball in the palm', None, lambda td: MC.feet(skeleton()), True)
    case('C03_clean_video', 'Control: a moving lit court, single cycle', None,
         lambda td: (lambda p: VC.black(*G(p)) + VC.repeats(*G(p)) + VC.render_artifacts(VC.frames(p, 90, 160, 'rgb24'), 30))(vid(td)), True)
    case('C04_clean_voice', 'Control: voice ends 0.5 s before the end', None, lambda td: VC.voice(tone(os.path.join(td, 'v.wav'), 4.0)), True)
    case('C05_clean_ball_fixture', 'Control: Lab A2 clean fixture F01', None, lambda td: ball_findings('F01', td), True)
    return C


def run_case(c):
    with tempfile.TemporaryDirectory() as td:
        res = c['fn'](td)
    if c['clean']:
        errs = [r for r in res if r['cls'] == 'ERROR']
        return not errs, errs
    cls, chk = c['expect']
    hit = [r for r in res if r['check'] == chk and r['cls'] == cls]
    return bool(hit), hit or res


def main():
    ok_all = True
    print('| case | lesson | expected | result |')
    print('|---|---|---|---|')
    for c in CASES():
        ok, ev = run_case(c)
        ok_all &= ok
        exp = 'no ERROR' if c['clean'] else f'{c["expect"][0]} {c["expect"][1]}'
        detail = (ev[0]['note'][:70] if ev and ok and not c['clean'] else '' if ok else str([(e['cls'], e['check']) for e in ev][:4]))
        print(f'| {c["id"]} | {c["lesson"]} | {exp} | {"PASS" if ok else "MISSED"} {detail} |')
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    main()
