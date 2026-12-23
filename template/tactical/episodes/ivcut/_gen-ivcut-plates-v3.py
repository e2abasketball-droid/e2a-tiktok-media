#!/usr/bin/env python3
"""E2A ORIGINALS EP02 - THE IVERSON CUT **V3** (14 Dec brief: env game = calmer broadcast parquet, camera roles MASTER / SCREEN DETAIL /
PASSING WINDOW / FINISH with tighter framing, E2A Premium Player Identification pins tone 'mark', white receiving window + pass lane,
no CUTTER pin under the c1 titles). Copied from _gen-ivcut-plates-v2.py. The 3D PLATES of the cinematic edit (Tactical3D episode, 9:16, 30 fps).

The reel itself is the E2ACinematic composition (photos, typography, subtitles, the real-clip slot); every 3D moment is a
"plate" rendered here: one Tactical3D episode whose shots run back to back (plate time), each mapped to its EDIT window
(EDIT seconds come from the music-first timeline: tactical/episodes/ivcut/E2A_Iverson_Audio_Spec.json + the real Nathaniel
word timestamps). The plates keep the 3D WORLD graphics (rings, floor trails, pass lanes, focus, hoop glow); every screen
item (titles, chips, subtitles) is drawn by the E2ACinematic layer. --clean = no graphics at all (the "3D reconstruction
without graphics" deliverable / tactical QC test).

Plays (validated: validate_man 14/14, validate_iverson 6/6, test-play 15/15 + 19/19): tactical/plays/ivcut-classic.json
(LAYER A) and ivcut-variant.json (LAYER B, the owner's attached variation). Jersey numbers follow the reference: cutter 3,
first screener 5 (opens up), second screener 4 (cuts to the rim), corner 2.
Tactical overhead = yaw -90: basket on the LEFT, the cut runs top -> bottom of the 9:16 frame (as in the reference), so the
horizontal cut uses the long side of the phone screen and the players stay big.

  python3 tactical/episodes/ivcut/_gen-ivcut-plates.py --out /tmp/iv/plates.json --meta-out /tmp/iv/plates-meta.json [--clean]
"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))   # template/
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'ivcut-{n}.json'))) for k, n in (('C', 'classic'), ('V', 'variant'))}
MC, MV = PL['C']['marks'], PL['V']['marks']
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402

GOLD, WHITE, CYAN, GREEN, RED = '#C9A24D', '#FFFFFF', '#5CC8FF', '#3DDC84', '#E03A3E'
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ASPECT = 1080 / 1920
SAFE = (0.06, 0.06, 0.16, 0.24)
RIM3 = [(0.0, 1.575, 3.05), (0.3, 1.575, 3.2), (-0.3, 1.575, 3.2), (0.0, 1.2, 3.6)]
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
YT, PT = -90, 22          # tactical overhead: basket left, cut runs down the screen


def pos(pk, pid, t):
    w = PL[pk]['tracks'][pid]
    t = min(PL[pk]['duration'], max(0.0, t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def pts_at(pk, ids, pt, extra=()):
    out = []
    for i in ids:
        out += body_pts(pos(pk, i, pt))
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


def tmc(pk, rm, t0, t1, ids_fn, yaw, pitch, fov=50, safe=SAFE, step=0.2, look=(0.0, 0.3, 0.6), widen_only=True, dmin=5.0,
        max_speed=1.6, max_zoom=0.12, z=0.6):
    """E2A Tactical Master Camera (scripts/tactical_framing.py): keys solved from the projected bodies, look-ahead + damping"""
    samples, lt = [], t0
    while lt <= t1 + 1e-6:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            ids, extra = ids_fn(pt + la)
            P += pts_at(pk, ids, pt + la, extra)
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


def fixed(pk, ids, pts, yaw, pitch, fov=50, safe=SAFE, dmin=6.0, extra=()):
    P = []
    for pt in pts:
        P += pts_at(pk, ids, pt, extra)
    return {'type': 'orbit', **fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)}


# ------------------------------------------------------------------------------------------------------------ world graphics
def ring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def route(p, t0, t1, fr, to, color=GOLD, dashed=False, width=0.13, decay=1.0):
    """progressive floor trail anchored to the court (drawn as the player runs; perspective-correct, never floating)"""
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def dpath(p, t0, t1, fr, to):          # defence = cyan dashed (E2A colour code)
    return route(p, t0, t1, fr, to, CYAN, True, 0.1, 0.9)


def lane(a, b, fr, to, color=WHITE):
    return {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'w': 1.0, 'from': r3(fr), 'to': r3(to)}


def window(pk, p, at_pt, fr, to, r=1.1):
    q = pos(pk, p, at_pt)
    return {'type': 'openSpace', 'at': [r3(q[0]), r3(q[1])], 'r': r, 'color': WHITE, 'from': r3(fr), 'to': r3(to)}


focus = lambda p, fr, to, r=420, s=0.34: {'type': 'focus', 'player': p, 'from': r3(fr), 'to': r3(to), 'r': r, 'strength': s}   # SCREEN item (V1 bug: was put in ov3, ignored)
pin = lambda p, text, fr, to, dy=-40, size=30, tone='mark': {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


def stag(p, vs, n, label, plant, fr, to, yaw=YT, off=(0.0, 0.0)):
    """E2A Double Screen Reveal: floor stencil under the screener from the plant (play time), numbered, court-anchored"""
    return {'type': 'screenTag', 'player': p, 'vs': vs, 'n': n, 'label': label, 'plantAt': r3(plant), 'yaw': yaw, 'labelOffset': list(off),
            'size': 0.4, 'from': r3(fr), 'to': r3(to)}


def gap(pk, a, b, t):
    pa, pb = pos(pk, a, t), pos(pk, b, t)
    return ((pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2) ** 0.5


# ------------------------------------------------------------------------------------------------------------ build
def build(clean=False):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, lo=0.1, hi=1.31, scr=()):
        d = e1 - e0
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or lo <= s <= hi, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'play': pk, 'name': name})
        cur[0] += d

    cutter = ['O2', 'O4', 'O5', 'X2']
    # ---- p0 6.00-8.45 HOOK PREVIEW (classic): overhead, the trail is drawn across the composition -> THE IVERSON CUT title
    e0, e1 = 6.0, 8.45
    rm = [[0, 1.6], [e1 - e0, MC['arrive'] + 0.12]]
    cam = fixed('C', cutter, [1.8, 3.0, MC['arrive']], YT, 16, fov=44, safe=(0.05, 0.05, 0.12, 0.12), dmin=5.0)
    add('p0', 'HOOK PREVIEW: overhead, the cut trail draws itself (title on top)', e0, e1, 'C', rm, [key(0, cam), key(e1 - e0, cam)],
        [route('O2', MC['go'] - 0.2, MC['arrive'], 0, e1 - e0, width=0.16), ring('O4', 0, e1 - e0, GOLD, 0.9), ring('O5', 0, e1 - e0, GOLD, 0.9)])
    # ---- s1 20.60-22.60 "before he even touches it": low cinematic on the cutter's preparation step (slow motion)
    e0, e1 = 20.6, 22.6
    rm = [[0, 0.1], [e1 - e0, MC['go'] + 0.15]]
    cam = tmc('C', rm, 0, e1 - e0, lambda pt: (['O2', 'X2'], []), -140, 70, fov=40, safe=(0.14, 0.14, 0.22, 0.26), dmin=4.4, look=(0.0, 0.3))
    add('s1', 'BEFORE THE BALL: low cinematic, the cutter prepares his defender (sell step, plant)', e0, e1, 'C', rm, cam,
        [ring('O2', 0.2, e1 - e0, GOLD)], lo=0.3)
    # ---- c1 22.60-25.10 "Two screens. One explosive cut.": overhead, SCREEN 1 / SCREEN 2 pulse, the cut starts
    e0, e1 = 22.6, 25.1
    rm = [[0, 0.3], [1.4, 1.3], [e1 - e0, 2.4]]
    cam = lock_dist(tmc('C', rm, 0, e1 - e0, lambda pt: (cutter + ['O1'], []), YT, PT, fov=48, dmin=8.0))
    add('c1', 'THE CLASSIC 1: overhead, two screens (pulse), one explosive cut', e0, e1, 'C', rm, cam,
        [stag('O4', 'X2', 1, 'SCREEN 1', remap_at(rm, 0.12), 0, e1 - e0, off=(0.0, 1.3)), stag('O5', 'X2', 2, 'SCREEN 2', remap_at(rm, 0.62), 0, e1 - e0, off=(0.0, 1.3)),
         ring('O2', 1.2, e1 - e0),
         route('O2', MC['go'] - 0.1, MC['arrive'], inv(rm, MC['go']) - 0.05, e1 - e0, width=0.15)], lo=0.3,
        scr=[])   # V3: no CUTTER pin here (title zone); the gold ring + trail identify the cutter
    # ---- c2 25.10-30.40 "The guard moves across the top of the key, using both teammates to escape his defender.": elevated
    #      follow, offensive trail (gold) vs the defender's longer path (cyan dashed), real time -> slow motion at the screens
    e0, e1 = 25.1, 30.4
    rm = [[0, 2.4], [1.2, 2.95], [3.6, 3.95], [e1 - e0, MC['p_wing_c']]]
    cam = tmc('C', rm, 0, e1 - e0, lambda pt: (cutter + (['O1'] if pt > MC['p_wing'] - 0.3 else []), []), -62, 40, fov=46, dmin=6.5, max_speed=1.3)
    add('c2', 'THE CLASSIC 2: across the top, X2 trails into both screens (two contacts)', e0, e1, 'C', rm, cam,
        [route('O2', MC['go'] - 0.1, MC['arrive'], 0, e1 - e0, width=0.15), dpath('X2', MC['go'], MC['arrive'] + 0.2, 0, e1 - e0),
         ring('O2', 0, e1 - e0), ring('X2', 0, e1 - e0, CYAN, 0.9), lane('O1', 'O2', inv(rm, MC['p_wing']) - 0.1, e1 - e0)], lo=0.3,
        scr=[pin('O2', 'CUTTER', 0.1, 1.6, size=32), pin('X2', 'DEFENDER', 1.7, 3.6, size=32, tone='markCyan'), focus('O2', 0.0, e1 - e0, 520, 0.22)])
    WIN_R = r3(max(0.5, min(1.1, 0.4 * gap('C', 'O2', 'X2', MC['p_wing_c']))))   # window sized from the MEASURED cutter-defender gap
    print('receiving window: gap O2-X2 at catch %.2f m -> r %.2f m' % (gap('C', 'O2', 'X2', MC['p_wing_c']), WIN_R))
    # ---- c3 30.40-34.80 "That's the Iverson Cut." + breath: overhead hold, receiving window at the catch
    e0, e1 = 30.4, 34.8
    rm = [[0, MC['p_wing_c']], [e1 - e0, PL['C']['duration'] - 0.1]]
    cam0 = fixed('C', ['O1', 'O2', 'X2', 'X1'], [MC['p_wing_c']], YT, 24, fov=42, dmin=6.0, safe=(0.08, 0.08, 0.2, 0.26))
    cam1 = fixed('C', ['O1', 'O2', 'X2'], [MC['p_wing_c']], YT, 30, fov=40, dmin=5.5, safe=(0.1, 0.1, 0.22, 0.28))
    add('c3', 'THE CLASSIC 3: overhead hold, the full cut + receiving window (title in the edit)', e0, e1, 'C', rm,
        [key(0, cam0), key(e1 - e0, cam1, 'inOut')],
        [route('O2', MC['go'] - 0.1, MC['arrive'], 0, e1 - e0, width=0.15), dpath('X2', MC['go'], MC['arrive'] + 0.2, 0, e1 - e0),
         window('C', 'O2', MC['p_wing_c'], 0.2, e1 - e0, r=WIN_R), lane('O1', 'O2', 0.0, e1 - e0), ring('O2', 0, e1 - e0), ring('X2', 0, e1 - e0, CYAN, 0.9)], lo=0.2)
    # ---- v1 34.80-37.60 "But here's what makes it even smarter.": CAMERA CHANGE (low, behind the screeners), cutter in focus
    e0, e1 = 34.8, 37.6
    rm = [[0, 1.6], [e1 - e0, 3.1]]
    cam = tmc('V', rm, 0, e1 - e0, lambda pt: (['O2', 'O4', 'O5', 'X2'], []), -24, 58, fov=36, safe=(0.06, 0.06, 0.12, 0.16), dmin=3.8, look=(0.0, 0.3))
    add('v1', 'SECOND HOOK: camera change, low behind the screens, the cutter in focus', e0, e1, 'V', rm, cam,
        [ring('O2', 0, e1 - e0)], lo=0.3, scr=[focus('O2', 0.0, e1 - e0, 460, 0.3)])
    # ---- v2 37.60-41.45 "The player making the cut doesn't always need to receive the ball.": overhead, the cutter's ring fades,
    #      the ball stays out of his hands
    e0, e1 = 37.6, 41.45
    rm = [[0, 2.75], [e1 - e0, MV['arrive'] + 0.05]]
    cam = lock_dist(tmc('V', rm, 0, e1 - e0, lambda pt: (['O1', 'O2', 'O4', 'O5', 'X2', 'X4', 'X5'], []), YT, 20, fov=44, dmin=7.0))
    add('v2', 'FOCUS SHIFT 1: overhead, the cutter arrives without the ball (his highlight fades)', e0, e1, 'V', rm, cam,
        [ring('O2', 0, 2.3), route('O2', MV['go'] - 0.1, MV['arrive'], 0, e1 - e0, width=0.13, decay=0.6),
         ring('O4', 2.4, e1 - e0, GOLD, 0.9), ring('O5', 2.7, e1 - e0, GOLD, 0.9)], lo=0.2,
        scr=[focus('O2', 0.0, 2.2, 480, 0.3), pin('O2', 'NO BALL NEEDED', 0.6, 2.2, size=32)])
    # ---- v3 41.45-46.20 "As the defense shifts, one screener opens up, while the other cuts to the basket.": REPLAY from the
    #      oblique angle (music recovery accent 41.31), focus on X5 -> O4 -> O5, pass lanes
    e0, e1 = 41.45, 46.2
    rm = [[0, 2.6], [0.95, 3.2], [1.75, 3.6], [2.55, 4.5], [3.15, MV['p_pop_c']], [3.85, 5.5], [e1 - e0, MV['p_cut_c']]]
    cam = tmc('V', rm, 0, e1 - e0, lambda pt: (['O1', 'O4', 'O5', 'X4', 'X5', 'O2'], RIM3[:1]), -64, 44, fov=48, dmin=7.0, max_speed=1.2)
    t_pop, t_c5 = inv(rm, MV['pop']), inv(rm, MV['cut5'])
    add('v3', 'THE VARIATION: X5 shows on the cutter, O4 (5) opens up, O1 -> 5, O5 (4) cuts, 5 -> 4', e0, e1, 'V', rm, cam,
        [ring('X5', 0.2, 1.9, CYAN, 0.9), ring('O4', 0.9, e1 - e0, GOLD, 0.95), route('O4', MV['pop'], MV['pop'] + 1.1, t_pop - 0.1, e1 - e0, WHITE, False, 0.11),
         lane('O1', 'O4', inv(rm, MV['p_pop']) - 0.25, inv(rm, MV['p_pop_c']) + 0.1), ring('O5', t_c5 - 0.6, e1 - e0, GOLD, 1.0),
         route('O5', MV['cut5'], MV['p_cut_c'], t_c5 - 0.05, e1 - e0, width=0.15),
         lane('O4', 'O5', inv(rm, MV['p_cut']) - 0.3, e1 - e0)], lo=0.3, hi=1.2,
        scr=[focus('O4', t_pop - 0.2, t_c5 - 0.5, 440, 0.28), pin('O4', 'OPENS UP', t_pop, t_c5 - 0.5, size=32),
             focus('O5', t_c5 - 0.45, e1 - e0, 460, 0.28), pin('O5', 'CUTS TO THE RIM', t_c5 - 0.4, inv(rm, MV['p_cut']) - 0.1, size=32)])
    # ---- v4 46.20-48.40 the finish (ball through the rim on the 47.32 accent): graphics OFF, low cinematic at the rim
    e0, e1 = 46.2, 48.4
    rm = [[0, MV['p_cut_c']], [47.32 - e0, MV['layup_in']], [e1 - e0, MV['layup_in'] + 0.65]]
    cam = fixed('V', ['O5', 'X3', 'X5'], [MV['p_cut_c'], MV['layup']], 120, 72, fov=42, safe=(0.12, 0.12, 0.2, 0.26), dmin=4.6, extra=RIM3)
    add('v4', 'THE FINISH: graphics off, low cinematic at the rim (late help from the corner)', e0, e1, 'V', rm, [key(0, cam), key(e1 - e0, cam)],
        [{'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(47.32 - e0 + 0.03), 'to': r3(e1 - e0)}], lo=0.3)
    # ---- v5 48.40-51.10 "One movement creates another opportunity.": overhead recap, the whole action at once
    e0, e1 = 48.4, 51.1
    rm = [[0, MV['layup_in'] + 0.4], [e1 - e0, PL['V']['duration']]]
    cam = fixed('V', ['O1', 'O2', 'O4', 'O5'], [MV['layup_in'] + 0.4], YT, 24, fov=40, dmin=6.0, extra=RIM3[:1], safe=(0.06, 0.06, 0.14, 0.2))
    add('v5', 'RECAP: overhead, one movement -> another opportunity (cut, pop, dive drawn)', e0, e1, 'V', rm, [key(0, cam), key(e1 - e0, cam)],
        [route('O2', MV['go'] - 0.1, MV['arrive'], 0.0, e1 - e0, width=0.13), route('O4', MV['pop'], MV['pop'] + 1.1, 0.35, e1 - e0, WHITE, False, 0.11),
         route('O5', MV['cut5'], MV['layup'], 0.7, e1 - e0, width=0.15)], lo=0.1)
    # ---- r1 51.10-54.75 REAL GAME CLIP SLOT: 3D broadcast-angle stand-in of the classic cut (to swap for a licensed possession)
    e0, e1 = 51.1, 54.75
    rm = [[0, 1.4], [e1 - e0, MC['p_wing_c'] + 0.35]]
    brd = fixed('C', ALL, [1.4, 3.2, MC['p_wing_c']], 180 + 32, 58, fov=40, dmin=8.0, extra=RIM3)
    add('r1', 'REAL GAME CLIP SLOT: 3D broadcast-angle stand-in (classic cut)', e0, e1, 'C', rm, [key(0, brd), key(e1 - e0, brd)],
        [ring('O2', 0, e1 - e0)], lo=0.3)
    dur = r3(cur[0])
    ep = {'id': 'e2a-originals-ep02-ivcut-plates-v3', 'title': 'E2A ORIGINALS EP02 THE IVERSON CUT (3D plates)', 'fps': 30,
          'voice': 'ivcut/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'game', 'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True,
          'words': [{'text': '', 'start': 0.0, 'end': dur}], 'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.1, 'shots': shots, 'plays': PL}
    return {'episode': ep}, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    a = ap.parse_args()
    props, meta = build(a.clean)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit'], m['plate']) for m in meta['map']])
