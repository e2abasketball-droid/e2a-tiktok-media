#!/usr/bin/env python3
"""E2A ORIGINALS - THE PLAYS THAT CHANGED BASKETBALL - EP01 "THE WARRIORS' ELEVATOR SCREEN" (owner brief 2026-12-13 15:51Z).
Cinematic documentary 9:16 reel (1080x1920, 30 fps, ~63.9 s), MUSIC-FIRST: the owner's track is never edited except for the
leading digital silence (edit_offset 3.404 s), so every cut below is placed on the voice (one Nathaniel take placed in 13 chunks,
tactical/episodes/elevcurry/E2A_Elevator_Audio_Spec.json) and on the music events (analysis: tools/cinematic/music_event_mapper.py).

Play: tactical/plays/elevcurry.json (tactical/specs/_gen-elevcurry.py; scripts/test-play.mts 23/23; tools/elevcurry_validate.py 22/22).
The play is a REPRESENTATIVE 3D RECONSTRUCTION of the Warriors' elevator doors action for Curry, not a specific possession.

Acts (edit seconds): I HOOK 0-5.4 | title 5.4-6.38 | II STORY 6.38-20.72 | III 3D REVEAL 20.72-34.35 | crane 34.35-38.47
IV/V EXECUTION 38.47-50.6 (REAL-CLIP SLOT: 3D broadcast stand-in until a licensed clip exists) | VI SHOT 50.6-55.0 (make on the
54.04 s music accent) | VII LEGACY 55.0-63.9 (visual CTA, not spoken; no logo screen).

Colours (owner): gold = Curry + screens, yellow/gold = offensive path, dashed white = pass, green = opportunity, cyan = defence.

  python3 tactical/episodes/elevcurry/_gen-elevcurry-reel.py --audio elevcurry/mix_B.wav --out /tmp/elev/props.json [--nographics]
"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))   # template/
PLAY = json.load(open(os.path.join(T, 'tactical', 'plays', 'elevcurry.json')))
PL = {'E': PLAY}
M = PLAY['marks']
EL = PLAY['elevator']
SPEC = json.load(open(os.path.join(D, 'E2A_Elevator_Audio_Spec.json')))
WORDS_TAKE = json.load(open(os.path.join(D, 'voice', 'elevcurry-main.words.json')))
GOLD, WHITE, CYAN, GREEN = '#C9A24D', '#FFFFFF', '#5CC8FF', '#3DDC84'
TITLE_Y, CHIP_Y, SUB_Y = 230, 360, 1590
DURATION = SPEC['duration']
MAKE_EDIT = 54.04                       # strongest early climax accent of the track (edit time)

sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402

r3 = lambda x: round(x, 3)
orb = lambda tg, dist, pitch, yaw=0, fov=60: {'type': 'orbit', 'target': tg, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ASPECT = 1080 / 1920
SAFE = (0.06, 0.06, 0.19, 0.22)
RIM3 = [(0.0, 1.575, 3.05), (0.3, 1.575, 3.2), (-0.3, 1.575, 3.2), (0.0, 1.2, 3.6)]
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']


# ------------------------------------------------------------------------------------------------------------ voice words
def edit_words():
    """take-time words -> edit-time words with the chunk offsets of the audio spec (the music director's placement)."""
    out = []
    for w in WORDS_TAKE:
        mid = 0.5 * (w['start'] + w['end'])
        off = None
        for a, b, o in SPEC['voice']['chunks']:
            if a - 1e-6 <= mid <= b + 1e-6:
                off = o
                break
        assert off is not None, w
        out.append({'text': w['text'], 'start': r3(w['start'] + off), 'end': r3(w['end'] + off)})
    for a, b in zip(out, out[1:]):
        assert b['start'] >= a['start'], (a, b)
    return out


def phrase_groups(words, cap=7):
    """clauses (punctuation or a > 0.45 s pause), long clauses split into balanced 1-2 line groups"""
    clauses, n = [], 0
    for i, w in enumerate(words):
        n += 1
        last = i == len(words) - 1
        if last or w['text'].endswith(('.', '?', ',')) or words[i + 1]['start'] - w['end'] > 0.45:
            clauses.append(n); n = 0
    groups = []
    for n in clauses:
        k = -(-n // cap)
        base, extra = divmod(n, k)
        groups += [base + (1 if j < extra else 0) for j in range(k)]
    return groups


# ------------------------------------------------------------------------------------------------------------ play helpers
def pos(pid, t):
    w = PLAY['tracks'][pid]
    t = min(PLAY['duration'], max(0.0, t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def pts_at(ids, pt, extra=()):
    out = []
    for i in ids:
        out += body_pts(pos(i, pt))
    return out + list(extra)


def remap_at(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def inv(rm, pt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    return None


def tmc(rm, t0, t1, ids_fn, yaw, pitch, fov=50, safe=SAFE, step=0.2, look=(0.0, 0.3, 0.6), widen_only=True, dmin=5.0,
        max_speed=1.6, max_zoom=0.12, z=0.6):
    """E2A Tactical Master Camera (scripts/tactical_framing.py): keys solved from the projected bodies with look-ahead + damping."""
    samples, lt = [], t0
    while lt <= t1 + 1e-6:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            ids, extra = ids_fn(pt + la)
            P += pts_at(ids, pt + la, extra)
        samples.append((r3(lt), fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin, z=z)))
        if lt >= t1 - 1e-6:
            break
        lt = min(t1, lt + step)
    return master_keys(samples, max_speed=max_speed, max_zoom=max_zoom, widen_only=widen_only)


def lock_dist(keys, d=None):
    dm = d if d is not None else max(k['rig']['dist'] for k in keys)
    for k in keys:
        k['rig']['dist'] = r3(dm)
    return keys


# ------------------------------------------------------------------------------------------------------------ graphics
def doors3(fr, to, clear=0.5):
    return {'type': 'elevatorDoors', 'v': 3, 'doors': EL['doors'], 'cutter': 'O2', 'axis': EL['axis'], 'shutAt': r3(M['shut']), 'len': 1.5,
            'clearAfter': clear, 'from': r3(fr), 'to': r3(to)}


def lring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def yel(p, t0, t1, fr, to, decay=1.0, width=0.13):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': GOLD, 'dashed': False, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def dcy(p, t0, t1, fr, to, decay=0.9):      # defence = cyan dashed (owner colour code)
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': CYAN, 'dashed': True, 'trail': True, 'width': 0.1,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def lane(a, b, fr, to):
    return {'type': 'passLane', 'src': a, 'dst': b, 'color': WHITE, 'w': 1.0, 'from': r3(fr), 'to': r3(to)}


def lab(text, fr, to, size=52, tone='gold', y=CHIP_Y):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'look': 'editorial', 'from': r3(fr), 'to': r3(to), 'y': y}


def small(text, fr, to, y=118, size=26):
    return {'type': 'chip', 'text': text, 'tone': 'white', 'align': 'center', 'size': size, 'look': 'editorial', 'from': r3(fr), 'to': r3(to), 'y': y}


def title(lines, gold, fr, to, y=TITLE_Y, size=100, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


freeze = lambda fr, to, label='': {'type': 'freeze', 'label': label, 'from': r3(fr), 'to': r3(to)}
focus = lambda p, fr, to, r=400, s=0.38: {'type': 'focus', 'player': p, 'from': r3(fr), 'to': r3(to), 'r': r, 'strength': s}


def window(fr, to, at_pt):
    o2 = pos('O2', at_pt)
    return {'type': 'openSpace', 'at': [r3(o2[0]), r3(o2[1])], 'r': 1.1, 'color': GREEN, 'from': r3(fr), 'to': r3(to)}


def defsep(fr, to, ref, until, yaw):
    return {'type': 'defSep', 'a': 'O2', 'b': 'X2', 'ref': r3(ref), 'until': r3(until), 'labelYaw': yaw, 'from': r3(fr), 'to': r3(to)}


# ------------------------------------------------------------------------------------------------------------ build
REAL_SLOTS = []      # [edit_from, edit_to, what] -> REAL_TO_3D map + compose script


def build(audio, stand_in_label=True):
    words = edit_words()
    W = lambda txt, n=0: [w for w in words if w['text'].lower().strip('.,?’\'').startswith(txt.lower())][n]
    shots, SP = [], {}

    def add(sid, name, at, to, rm, cam, ov3, scr, lo=0.1, hi=1.3, **extra):
        d = to - at
        sp = []
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or lo <= s <= hi, ('speed', sid, round(s, 3))
            sp.append(round(s, 2))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        SP[sid] = sp
        shots.append({'id': sid, 'name': name, 'at': r3(at), 'play': 'E', 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': scr, 'sfx': [], **extra})

    # ============================================================ ACT I HOOK
    # h1 0-2.65 "One of the deadliest plays in basketball?" : low cinematic, Curry bursting AT the camera between the screeners
    a, b = 0.0, 2.65
    rm = [[0, 2.45], [b - a, 3.45]]
    cam = tmc(rm, 0, b - a, lambda pt: (['O2', 'O4', 'O5'], []), 0, 72, fov=44, safe=(0.08, 0.08, 0.2, 0.2), dmin=4.2, look=(0.0, 0.25))
    add('h1', 'I HOOK 1: low cinematic, Curry bursts between the screeners (slow motion)', a, b, rm, cam,
        [lring('O2', 0.0, b - a, GOLD, 1.0)], [], lo=0.3)
    # h2 2.65-5.40 "The Warriors' Elevator Screen for Curry." : pull back to reveal the doors closing and the chaser
    a, b = 2.65, 5.40
    rm = [[0, 3.2], [b - a, 4.25]]
    cam = tmc(rm, 0, b - a, lambda pt: (['O2', 'O4', 'O5', 'X2'], []), 12, 58, fov=46, dmin=5.0, widen_only=True)
    add('h2', 'I HOOK 2: pull back, the doors close behind Curry, X2 hits the wall', a, b, rm, cam,
        [doors3(0.0, b - a), lring('O2', 0.0, b - a), lring('X2', inv(rm, M['shut']) or 0.8, b - a, CYAN, 0.9)], [], lo=0.3)
    # tt 5.40-6.38 title on the music TITLE_REVEAL accent (5.52)
    a, b = 5.40, 6.38
    rm = [[0, 4.25], [b - a, 4.42]]
    cam_t = fit_orbit(pts_at(['O2', 'O4', 'O5', 'X2', 'O1'], 4.3), 8, 40, 50, ASPECT, safe=(0.08, 0.08, 0.34, 0.2))
    add('tt', 'TITLE: THE ELEVATOR SCREEN (music title accent 5.52)', a, b, rm, [key(0, {'type': 'orbit', **cam_t}), key(b - a, {'type': 'orbit', **cam_t})],
        [doors3(0.0, b - a)],
        [title(['THE ELEVATOR', 'SCREEN'], [1], 0.1, b - a + 0.25, size=112),
         small('E2A ORIGINALS · THE PLAYS THAT CHANGED BASKETBALL · EP01', 0.12, b - a, y=500, size=24)], lo=0.1)

    # ============================================================ ACT II STORY
    # s1 6.38-10.40 "Golden State understood ..." : wide slow orbit of the set (formation), 3D reconstruction label
    a, b = 6.38, 10.40
    rm = [[0, 0.0], [b - a, 1.6]]
    c0 = fit_orbit(pts_at(ALL, 0.0) + pts_at(ALL, 1.6), 34, 46, 50, ASPECT, safe=SAFE)
    c1 = fit_orbit(pts_at(ALL, 0.0) + pts_at(ALL, 1.6), 10, 44, 50, ASPECT, safe=SAFE)
    add('s1', 'II STORY 1: wide slow orbit of the set (Curry on the baseline)', a, b, rm,
        [key(0, {'type': 'orbit', **c0}), key(b - a, {'type': 'orbit', **c1}, 'inOut')],
        [lring('O2', 0.4, b - a)], [small('3D RECONSTRUCTION', 0.2, b - a)], lo=0.3)
    # s2 10.40-14.60 "He didn't need much space. He just needed a moment." : Curry close, jog -> plant
    a, b = 10.40, 14.60
    rm = [[0, 0.55], [b - a, 2.27]]
    cam = tmc(rm, 0, b - a, lambda pt: (['O2', 'X2'], []), -24, 60, fov=42, safe=(0.12, 0.12, 0.22, 0.24), dmin=5.0, look=(0.0, 0.3))
    add('s2', 'II STORY 2: Curry close-up, baseline jog to the plant (X2 attached)', a, b, rm, cam,
        [lring('O2', 0.0, b - a), lring('X2', 0.0, b - a, CYAN, 0.9)], [], lo=0.3)
    # s3 14.60-20.72 "And sometimes, ... before he even touched the ball." : follow the burst; ends BEFORE the catch
    a, b = 14.60, 20.72
    rm = [[0, 2.27], [b - a, 4.40]]
    cam = tmc(rm, 0, b - a, lambda pt: (['O2', 'O4', 'O5', 'X2'] + (['O1'] if pt > M['shut'] else []), []), 18, 60, fov=46, dmin=5.0)
    t_ball = inv(rm, M['pass'])
    add('s3', 'II STORY 3: the burst through the gap, the pass is in the air when we cut (before the catch)', a, b, rm, cam,
        [lring('O2', 0.0, b - a), lring('X2', 0.0, b - a, CYAN, 0.9), doors3(inv(rm, M['gapIn']) - 0.6, b - a),
         lane('O1', 'O2', t_ball - 0.2, b - a)], [], lo=0.3)

    # ============================================================ ACT III 3D REVEAL (overhead, tactical)
    YAW_T, PITCH_T = 0, 18
    # t1 20.72-24.90 "Watch closely. Two teammates, one narrow gap."
    a, b = 20.72, 24.90
    rm = [[0, 0.9], [b - a, 1.75]]
    cam = lock_dist(tmc(rm, 0, b - a, lambda pt: (['O2', 'O4', 'O5', 'X2', 'O1'], []), YAW_T, PITCH_T, fov=50, dmin=7.0))
    t_two, t_gap = W('two')['start'] - a, W('gap')['start'] - a
    add('t1', 'III REVEAL 1: overhead, two teammates open a narrow gap', a, b, rm, cam,
        [lring('O4', t_two - 0.1, b - a, GOLD, 0.9), lring('O5', t_two - 0.1, b - a, GOLD, 0.9), doors3(t_gap - 0.3, b - a),
         lring('O2', 0.3, b - a)],
        [small('3D RECONSTRUCTION', 0.0, b - a), lab('GAP OPEN', t_gap - 0.1, b - a)], lo=0.2)
    # t2 24.90-30.70 "Curry cuts between them. The screens close the gap behind him, forcing his defender to go around."
    a, b = 24.90, 30.70
    rm = [[0, 2.1], [b - a, 4.3]]
    cam = lock_dist(tmc(rm, 0, b - a, lambda pt: (['O2', 'O4', 'O5', 'X2'], []), YAW_T, PITCH_T, fov=50, dmin=7.0))
    t_th, t_c0, t_st = inv(rm, M['through']), inv(rm, M['close0']), inv(rm, M['x2stop'])
    add('t2', 'III REVEAL 2: THE CUT -> CLOSE THE GAP -> DEFENDER REDIRECTS', a, b, rm, cam,
        [doors3(0.0, b - a), lring('O2', 0.0, b - a), lring('X2', 0.0, b - a, CYAN, 0.9),
         yel('O2', M['plant'] - 0.3, M['o2top'], 0.0, b - a, 0.9), dcy('X2', M['x2read'], M['x2late'], inv(rm, M['x2read']) or 0.5, b - a, 0.9)],
        [title(['THE CUT'], [0], 0.0, t_th + 0.15, size=92), title(['CLOSE THE GAP'], [0], t_c0 - 0.05, t_st + 0.1, size=92),
         lab('DEFENDER REDIRECTS', t_st + 0.1, b - a, 48, 'white')], lo=0.2)
    # t3 30.70-34.35 "That's the Elevator Screen." + ELEVATOR_REVEAL music lift : oblique hold on the closed doors
    a, b = 30.70, 34.35
    rm = [[0, 3.82], [b - a, 4.36]]
    c0 = fit_orbit(pts_at(['O2', 'O4', 'O5', 'X2'], 3.85), 36, 44, 48, ASPECT, safe=(0.1, 0.1, 0.26, 0.22), dmin=5.0)
    c1 = fit_orbit(pts_at(['O2', 'O4', 'O5', 'X2'], 4.3), 24, 48, 46, ASPECT, safe=(0.1, 0.1, 0.26, 0.22), dmin=5.0)
    add('t3', 'III REVEAL 3: oblique on the shut doors, X2 redirected (title ELEVATOR SCREEN)', a, b, rm,
        [key(0, {'type': 'orbit', **c0}), key(b - a, {'type': 'orbit', **c1}, 'inOut')],
        [doors3(0.0, b - a, 0.8), lring('O4', 0.0, b - a, GOLD, 0.9), lring('O5', 0.0, b - a, GOLD, 0.9), lring('X2', 0.0, b - a, CYAN, 0.9),
         lring('O2', 0.0, b - a)],
        [title(['ELEVATOR', 'SCREEN'], [1], W('elevator', 1)['start'] - a - 0.15, b - a, size=104)], lo=0.1)
    # t4 34.35-38.47 "Now watch the Warriors bring it to life." : crane from the tactical top view to the broadcast angle (set reset)
    a, b = 34.35, 38.47
    rm = [[0, 0.0], [b - a, 0.0]]
    top = fit_orbit(pts_at(ALL, 0.0), 0, 16, 50, ASPECT, safe=SAFE)
    YAW_B, PITCH_B, FOV_B = 38, 58, 40     # 'broadcast-like' high angle, turned so the court depth runs vertically in 9:16
    brd = fit_orbit(pts_at(ALL, 0.0) + RIM3, YAW_B, PITCH_B, FOV_B, ASPECT, safe=SAFE)
    add('t4', 'III -> IV crane: 3D tactical top view -> broadcast angle (FROM THEORY TO REALITY)', a, b, rm,
        [key(0, {'type': 'orbit', **top}), key(1.0, {'type': 'orbit', **top}), key(b - a, {'type': 'orbit', **brd}, 'inOut')],
        [], [title(['FROM THEORY', 'TO REALITY'], [1], W('now')['start'] - a + 0.3, b - a, size=96)], lo=0.0)

    # ============================================================ ACT IV-VI EXECUTION (REAL-CLIP SLOT, 3D broadcast stand-in)
    A0 = 38.47
    RM = [[0.0, 0.0], [40.74 - A0, M['cut']], [42.88 - A0, 3.34], [44.08 - A0, 3.82], [45.58 - A0, 3.90], [45.68 - A0, M['pass']],
          [47.55 - A0, M['catch']], [48.95 - A0, M['catch'] + 0.03], [50.58 - A0, M['release']], [MAKE_EDIT - A0, M['make']],
          [55.0 - A0, 6.62]]

    def sub(e0, e1):
        """slice of the continuous ACT V remap, re-based to the shot's local clock"""
        l0, l1 = e0 - A0, e1 - A0
        pts = [[0.0, remap_at(RM, l0)]] + [[r3(x - l0), p] for x, p in RM if l0 + 1e-6 < x < l1 - 1e-6] + [[r3(l1 - l0), remap_at(RM, l1)]]
        return pts

    def ids_b(pt):
        if pt < M['plant']:
            return (['O1', 'O2', 'O4', 'O5', 'X2'], RIM3[:1])
        if pt < M['pass']:
            return (['O1', 'O2', 'O4', 'O5', 'X2'], [])
        if pt < M['catch'] - 0.2:
            return (['O2', 'O4', 'O5', 'X2'], [])
        return (['O2', 'X2'], RIM3)
    lab_slot = [small('3D STAND-IN · REAL GAME CLIP SLOT', 0.0, 99.0)] if stand_in_label else []
    REAL_SLOTS.append([A0, 55.0, 'REAL POSSESSION: Warriors elevator doors for Curry, start of the set -> made three (broadcast angle)'])
    # v1 38.47-44.08 "The movement, the timing," : broadcast, real time -> slow motion into the doors
    a, b = A0, 44.08
    rm = sub(a, b)
    camv = tmc(rm, 0, b - a, ids_b, YAW_B, PITCH_B, fov=FOV_B, dmin=5.5, max_speed=1.2, widen_only=False)
    camv[0] = key(0, {'type': 'orbit', **brd})
    add('v1', 'V EXECUTION 1 (real-clip slot): set -> cut -> doors, real time then slow motion', a, b, rm, camv,
        [lring('O2', 0.0, b - a)], lab_slot, lo=0.3, hi=1.05)
    # vs 44.08-45.58 "the precision." : split, top = broadcast (real clip later), bottom = the same frame in the 3D tactical view
    a, b = 44.08, 45.58
    rm = sub(a, b)
    camT = lock_dist(tmc(rm, 0, b - a, lambda pt: (['O2', 'O4', 'O5', 'X2'], []), 0, 18, fov=50, safe=(0.06, 0.06, 0.12, 0.1),
                         dmin=6.0), None)
    camS = tmc(rm, 0, b - a, ids_b, YAW_B, PITCH_B, fov=FOV_B, dmin=5.5, max_speed=1.2, widen_only=False)
    REAL_SLOTS.append([a, b, 'SPLIT TOP HALF: the same real possession (doors closing)'])
    add('vs', 'V SPLIT (1.5 s): top broadcast / bottom 3D tactical, CLOSE THE GAP', a, b, rm, camS,
        [lring('O2', 0.0, b - a)], [lab('CLOSE THE GAP', 0.05, b - a, 44, 'gold', 1000)] + lab_slot, lo=0.03,
        split={'play': 'E', 'remap': [[r3(x), r3(y)] for x, y in rm], 'camera': camT, 'ratio': 0.5, 'seam': 'brand',
               'ov3': [doors3(0.0, b - a), lring('O2', 0.0, b - a), lring('X2', 0.0, b - a, CYAN, 0.9)]})
    # v2 45.58-47.55 "The defender is still recovering," : pass in the air, X2 going around
    a, b = 45.58, 47.55
    rm = sub(a, b)
    cam = tmc(rm, 0, b - a, ids_b, YAW_B, PITCH_B, fov=FOV_B, dmin=5.5, max_speed=1.2, widen_only=False)
    t_pa = inv(rm, M['pass']) or 0.0
    add('v2', 'V EXECUTION 2: pass, X2 still going around the door', a, b, rm, cam,
        [lring('O2', 0.0, b - a), lring('X2', 0.0, b - a, CYAN, 0.9), lane('O1', 'O2', max(0.0, t_pa - 0.1), b - a),
         dcy('X2', M['x2stop'], M['x2late'], 0.0, b - a, 0.9)], lab_slot, lo=0.1)
    # vf 47.55-48.95 "and Curry already has everything he needs" : SHOOTING WINDOW freeze on the catch
    a, b = 47.55, 48.95
    rm = sub(a, b)
    SHOTCAM = fit_orbit(pts_at(['O2', 'X2'], M['catch']) + pts_at(['O2', 'X2'], M['make']) + RIM3, YAW_B, PITCH_B, FOV_B, ASPECT,
                        safe=(0.08, 0.08, 0.24, 0.24), dmin=5.0)
    cam = [key(0, {'type': 'orbit', **SHOTCAM}), key(b - a, {'type': 'orbit', **SHOTCAM})]
    add('vf', 'VI SHOOTING WINDOW freeze at the catch (live separation in metres)', a, b, rm, cam,
        [window(0.0, b - a, M['catch']), lring('O2', 0.0, b - a), lring('X2', 0.0, b - a, CYAN, 0.9),
         defsep(0.05, b - a, M['through'] - 0.2, M['catch'] + 0.05, YAW_B)],
        [freeze(0.0, b - a), title(['SHOOTING', 'WINDOW'], [1], 0.0, b - a, size=96)], lo=0.0)
    # vx 48.95-55.00 release -> made three on the 54.04 accent (SHOT_CRESCENDO -> MADE_SHOT_CLIMAX)
    a, b = 48.95, 55.0
    rm = sub(a, b)
    cam = [key(0, {'type': 'orbit', **SHOTCAM}), key(b - a, {'type': 'orbit', **SHOTCAM})]
    t_mk = inv(rm, M['make'])
    add('vx', 'VI THE SHOT: release, flight, swish on the music accent 54.04', a, b, rm, cam,
        [lring('O2', 0.0, b - a), lring('X2', 0.0, t_mk, CYAN, 0.9),
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(t_mk + 0.02), 'to': r3(b - a)}], lab_slot, lo=0.1)

    # ============================================================ ACT VII LEGACY
    # r1 55.00-58.20 "Two screens, a split second of space." : top recap, rings on the screens then the green window
    a, b = 55.0, 58.20
    rm = [[0, 3.55], [b - a, 4.55]]
    cam = lock_dist(tmc(rm, 0, b - a, lambda pt: (['O2', 'O4', 'O5', 'X2', 'O1'], []), 0, 24, fov=50, dmin=7.0))
    t_sc, t_sp = W('two', 1)['start'] - a, W('split')['start'] - a
    add('r1', 'VII RECAP: two screens -> a split second of space', a, b, rm, cam,
        [doors3(0.0, b - a, 0.8), lring('O4', t_sc - 0.1, b - a, GOLD, 0.9), lring('O5', t_sc - 0.1, b - a, GOLD, 0.9),
         lring('O2', 0.0, b - a), lring('X2', 0.0, b - a, CYAN, 0.9), window(t_sp - 0.1, b - a, 4.5)], [], lo=0.2)
    # r2 58.20-61.40 "That's all it takes when you're Stephen Curry." : low cinematic on Curry after the make
    a, b = 58.20, 61.40
    rm = [[0, 6.15], [b - a, PLAY['duration']]]
    cam = tmc(rm, 0, b - a, lambda pt: (['O2'], []), float(os.environ.get('R2_YAW', '200')), 64, fov=40, safe=(0.2, 0.2, 0.26, 0.26), dmin=4.6, look=(0.0,))
    add('r2', 'VII LEGACY: low cinematic on Curry after the make', a, b, rm, cam, [lring('O2', 0.0, b - a)], [], lo=0.3)
    # cta 61.40-63.90 FINAL_MUSIC_LIFT : visual CTA (not spoken), wide frame, small logo, no logo screen
    a, b = 61.40, DURATION
    rm = [[0, PLAY['duration']], [b - a, PLAY['duration']]]
    cc = fit_orbit(pts_at(ALL, PLAY['duration']) + RIM3, 0, 40, 50, ASPECT, safe=SAFE)
    add('cta', 'CTA (visual only): FOLLOW FOR MORE EUROPEAN BASKETBALL', a, b, rm, [key(0, {'type': 'orbit', **cc}), key(b - a, {'type': 'orbit', **cc})], [],
        [{'type': 'scrim', 'opacity': 0.55, 'from': 0.0, 'to': r3(b - a)},
         title(['FOLLOW FOR MORE', 'EUROPEAN BASKETBALL'], [1], 0.1, b - a, y=760, size=84),
         {'type': 'logo', 'big': False, 'y': 1180, 'from': 0.2, 'to': r3(b - a)}], lo=0.0)

    # subtitles: real word timestamps, natural phrase groups, hidden in music-only gaps and under the big titles
    hide = []
    for w0, w1 in zip(words, words[1:]):
        if w1['start'] - w0['end'] > 1.0:
            hide.append([r3(w0['end'] + 0.3), r3(w1['start'] - 0.05)])
    hide.append([r3(words[-1]['end'] + 0.3), r3(DURATION)])
    ep = {'id': 'e2a-originals-ep01-elevator', 'title': "E2A ORIGINALS EP01 THE WARRIORS' ELEVATOR SCREEN", 'fps': 30, 'voice': audio,
          'tail': r3(DURATION - words[-1]['end']), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'subtitleStyle': 'white', 'words': words, 'subtitleGroups': phrase_groups(words), 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 46, 'subtitleHide': hide, 'keywords': [], 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    meta = {'duration': DURATION, 'shots': [[s['id'], s['at']] for s in shots], 'speeds': SP, 'realSlots': REAL_SLOTS,
            'groups': ep['subtitleGroups'], 'hide': hide}
    return {'episode': ep}, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--audio', default='elevcurry/mix_B.wav')
    ap.add_argument('--out', required=True)
    ap.add_argument('--nographics', action='store_true')
    ap.add_argument('--nosubs', action='store_true')
    ap.add_argument('--clean', action='store_true', help='clean 3D reconstruction: no graphics, no subtitles, no stand-in label')
    ap.add_argument('--noscreen', action='store_true', help='V2 plates: keep the 3D world graphics (doors, rings, trails), drop every screen item (titles, chips, freeze labels, stand-in label) and the subtitles; typography is added by the E2ACinematic layer')
    ap.add_argument('--meta-out')
    a = ap.parse_args()
    props, meta = build(a.audio, stand_in_label=not a.clean)
    ep = props['episode']
    if a.nosubs or a.clean:
        ep['noSubtitles'] = True
    if a.noscreen:
        ep['noSubtitles'] = True
        for s in ep['shots']:
            s['screen'] = []
    if a.nographics or a.clean:
        for s in ep['shots']:
            s['ov3'], s['screen'] = [], [x for x in s['screen'] if x['type'] == 'freeze'] if not a.clean else []
            if 'split' in s:
                s['split']['ov3'] = []
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(json.dumps({k: meta[k] for k in ('duration', 'shots', 'speeds')}))
