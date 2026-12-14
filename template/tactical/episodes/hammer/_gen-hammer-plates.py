#!/usr/bin/env python3
"""E2A ORIGINALS EP03 - THE HAMMER ACTION (owner brief 2026-12-14 18:37Z). The 3D PLATES of the cinematic edit.

Same method as EP02 (_gen-ivcut-plates-v3.py): one Tactical3D episode whose shots run back to back (plate time), each mapped
to its EDIT window (edit seconds = the music + voice timeline of E2A_Hammer_Audio_Spec.json, anchored to the REAL STT words).
The plates keep the 3D WORLD graphics only (vision lines = defensive attention, weak-side tint, floor trails, the baseline
pass path, the corner shooting window, the Duncan spotlight, the five-player band); every screen title / subtitle is drawn
by E2ACinematic. --clean = no graphics at all (the "3D reconstruction without graphics" deliverable + motion QC).

Play: tactical/plays/hammer-hero.json (plays_hammer.py; validate_man 12/12, validate 9/9, test-play 17/17). Legal stationary
back screen by Duncan (O5 #21) on Durant (X2 #35); Green (O2 #4) fades to the opposite corner; Ginobili (O1 #20) drives the
baseline, is trapped by Jackson (X1 #15) + Jones (X4 #3) and throws the left-handed baseline pass; catch and shoot.
Tactical overhead = yaw -90: the baseline runs DOWN the 9:16 frame (Ginobili's corner on top, Green's corner at the bottom),
so the full-width baseline pass uses the long side of the phone screen.

  python3 tactical/episodes/hammer/_gen-hammer-plates.py --out /tmp/hm/plates.json --meta-out /tmp/hm/plates-meta.json [--clean]
"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))   # template/
PL = {'H': json.load(open(os.path.join(T, 'tactical', 'plays', 'hammer-hero.json')))}
M = PL['H']['marks']
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, master_keys, body_pts  # noqa: E402

GOLD, WHITE, SILVER, CYAN = '#C9A24D', '#FFFFFF', '#C9CED4', '#8FD3FF'
r3 = lambda x: round(x, 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ASPECT = 1080 / 1920
SAFE = (0.07, 0.07, 0.24, 0.26)          # top band free for the editorial titles (200-480 px), bottom for the subtitles
RIM3 = [(0.0, 1.575, 3.05), (0.3, 1.575, 3.2), (-0.3, 1.575, 3.2), (0.0, 1.2, 3.6)]
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
OVS = (0.05, 0.05, 0.2, 0.2)       # overhead safe box: titles above, subtitles below
YT = -90                                  # tactical overhead: baseline vertical on the phone
WEAK = 40                                 # camera from the top of the key towards the weak-side corner (Duncan / Durant / Green)


def pos(pid, t):
    w = PL['H']['tracks'][pid]
    t = min(PL['H']['duration'], max(0.0, t))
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


def tmc(rm, t0, t1, ids, yaw, pitch, fov=50, safe=SAFE, step=0.2, look=(0.0, 0.3, 0.6), dmin=5.0, max_speed=1.4, max_zoom=0.1, extra=()):
    """E2A Tactical Master Camera (scripts/tactical_framing.py): keys solved from the projected bodies, look-ahead + damping"""
    samples, lt = [], t0
    while lt <= t1 + 1e-6:
        pt = remap_at(rm, lt)
        P = []
        for la in look:
            P += pts_at(ids, pt + la, extra)
        samples.append((r3(lt), fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)))
        if lt >= t1 - 1e-6:
            break
        lt = min(t1, lt + step)
    return master_keys(samples, max_speed=max_speed, max_zoom=max_zoom, widen_only=True)


def lock_dist(keys):
    dm = max(k['rig']['dist'] for k in keys)
    for k in keys:
        k['rig']['dist'] = r3(dm)
    return keys


def fixed(ids, pts, yaw, pitch, fov=50, safe=SAFE, dmin=6.0, extra=()):
    P = []
    for pt in pts:
        P += pts_at(ids, pt, extra)
    return {'type': 'orbit', **fit_orbit(P, yaw, pitch, fov, ASPECT, safe=safe, dmin=dmin)}


# ------------------------------------------------------------------------------------------------------------ world graphics
def ring(p, fr, to, color=None, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': True, 'size': size, **({'color': color} if color else {}), 'from': r3(fr), 'to': r3(to)}


def route(p, t0, t1, fr, to, color=GOLD, dashed=False, width=0.13, decay=1.2):
    """progressive floor trail anchored to the court (drawn as the player runs; perspective-correct)"""
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed, 'trail': True, 'width': width,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def vision(d, man, fr, to, ln=2.4):
    """DEFENSIVE ATTENTION MAP (not eye tracking): defender -> ball (white) and defender -> his man (coral), arc = the split"""
    return {'type': 'vision', 'player': d, 'man': man, 'len': ln, 'from': r3(fr), 'to': r3(to)}


focus = lambda p, fr, to, r=440, s=0.3: {'type': 'focus', 'player': p, 'from': r3(fr), 'to': r3(to), 'r': r, 'strength': s}
pin = lambda p, text, fr, to, dy=-40, size=30, tone='mark': {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


def stag(p, vs, n, label, plant, fr, to, yaw=YT, off=(0.0, 0.0)):
    return {'type': 'screenTag', 'player': p, 'vs': vs, 'n': n, 'label': label, 'plantAt': r3(plant), 'yaw': yaw, 'labelOffset': list(off),
            'size': 0.4, 'from': r3(fr), 'to': r3(to)}


# ------------------------------------------------------------------------------------------------------------ build
def build(clean=False):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, rm, cam, ov3, lo=0.1, hi=1.31, scr=()):
        d = e1 - e0
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or lo <= s <= hi, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': 'H', 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'remap': rm})
        cur[0] += d

    DEFS = [('X1', 'O1'), ('X4', 'O4'), ('X5', 'O5'), ('X3', 'O3'), ('X2', 'O2')]
    # ---- h0 0.00-3.42 HOOK option B (3D): overhead, every defender's attention bends to the ball
    e0, e1 = 0.0, 3.42
    rm = [[0, 0.2], [e1 - e0, 2.35]]
    cam = lock_dist(tmc(rm, 0, e1 - e0, ALL, YT, 18, fov=40, dmin=5.0, safe=OVS))
    add('h0', 'HOOK B: overhead, all eyes on the ball (attention map)', e0, e1, rm, cam,
        [vision(d, m, 0.5 + 0.25 * i, e1 - e0) for i, (d, m) in enumerate(DEFS)] + [ring('O2', 2.6, e1 - e0, GOLD)])
    # ---- t1 5.55-7.60 teaser "already creating their next three-pointer": weak side, Green fades to the corner (gold trail)
    e0, e1 = 5.55, 7.6
    rm = [[0, M['fade'] - 0.1], [e1 - e0, M['fade_end'] + 0.15]]
    cam = tmc(rm, 0, e1 - e0, ['O2', 'O5', 'X2'], WEAK, 58, fov=44, dmin=5.5, safe=(0.1, 0.1, 0.2, 0.24))
    add('t1', 'TEASER: the weak side, Green fades to the corner behind Duncan', e0, e1, rm, cam,
        [route('O2', M['fade'], M['fade_end'], 0.0, e1 - e0, width=0.15), ring('O2', 0.2, e1 - e0, GOLD)], lo=0.3)
    # ---- f1 15.60-19.56 THE HAMMER ACTION title (in the edit) over the formation; ID pins after the title
    e0, e1 = 15.6, 19.56
    rm = [[0, 0.0], [e1 - e0, 0.5]]
    cam = fixed(ALL, [0.0, 0.5], YT, 22, fov=40, dmin=5.0, safe=OVS)
    add('f1', 'FORMATION: overhead, the five Spurs (title in the edit, then ID pins)', e0, e1, rm, [key(0, cam), key(e1 - e0, cam)],
        [ring('O1', 2.6, e1 - e0, GOLD, 0.9), ring('O5', 2.75, e1 - e0, GOLD, 0.9), ring('O2', 2.9, e1 - e0, GOLD, 0.9)],
        scr=[pin('O1', 'GINÓBILI · 20', 2.6, e1 - e0), pin('O5', 'DUNCAN · 21', 2.75, e1 - e0), pin('O2', 'GREEN · 4', 2.9, e1 - e0)])
    # ---- d1 19.56-22.10 "Watch Manu Ginobili attack the baseline."
    e0, e1 = 19.56, 22.1
    rm = [[0, 0.5], [e1 - e0, 1.55]]
    cam = fixed(ALL, [0.5, 1.55], YT, 22, fov=40, dmin=5.0, safe=OVS)
    add('d1', 'THE DRIVE: Ginobili attacks the baseline (gold trail)', e0, e1, rm, [key(0, cam), key(e1 - e0, cam)],
        [route('O1', M['drive'], 2.4, 0.0, e1 - e0, width=0.15), ring('O1', 0.0, e1 - e0, GOLD)],
        scr=[pin('O1', 'GINÓBILI', 0.0, 1.1)])
    # ---- d2 22.10-24.60 "The defense shifts toward the ball.": attention map (vision) on the four ball-side defenders
    e0, e1 = 22.1, 24.6
    rm = [[0, 1.55], [e1 - e0, 2.35]]
    cam = fixed(ALL, [1.55, 2.35], YT, 22, fov=40, dmin=5.0, safe=OVS)
    add('d2', 'THE SHIFT: defensive attention map, every defender looks at the ball', e0, e1, rm, [key(0, cam), key(e1 - e0, cam)],
        [route('O1', M['drive'], 2.4, 0.0, e1 - e0, width=0.15)] + [vision(d, m, 0.15 + 0.2 * i, e1 - e0) for i, (d, m) in enumerate(DEFS[:4])], lo=0.3)
    # ---- w1 24.60-29.10 "But the most important action is happening on the other side of the court.": REWIND + camera change
    #      (camera crosses to the weak side; yaw convention: +90 = camera on the weak-side / Green's corner side), weak side lit, Durant's attention split (ball vs Green)
    e0, e1 = 24.6, 29.1
    rm = [[0, 1.3], [e1 - e0, 2.45]]
    cam = tmc(rm, 0, e1 - e0, ['O2', 'O5', 'X2', 'X5'], 90, 42, fov=48, dmin=7.0, safe=(0.08, 0.08, 0.22, 0.24))
    add('w1', 'WEAK SIDE REVEAL: rewind, camera change to the weak side, weak side lit, Durant split', e0, e1, rm, cam,
        [{'type': 'sideTint', 'side': 1, 'tint': 0.08, 'dim': 0.22, 'axis': False, 'color': GOLD, 'from': 0.2, 'to': e1 - e0},
         vision('X2', 'O2', 0.9, e1 - e0, 2.8), ring('O5', 1.4, e1 - e0, GOLD), ring('O2', 1.7, e1 - e0, GOLD)], lo=0.2)
    # ---- s1 29.10-33.90 "Tim Duncan sets a back screen, freeing Danny Green in the opposite corner.": low camera, the screen
    e0, e1 = 29.1, 33.9
    rm = [[0, 2.1], [e1 - e0, 3.85]]
    cam = tmc(rm, 0, e1 - e0, ['O2', 'O5', 'X2'], WEAK, 62, fov=42, dmin=5.0, safe=(0.12, 0.12, 0.24, 0.26), look=(0.0, 0.3))
    t_hit = inv(rm, M['hscreen_hit'])
    add('s1', 'THE SCREEN: low camera, Duncan back-screens Durant, Green fades to the corner', e0, e1, rm, cam,
        [stag('O5', 'X2', 1, 'BACK SCREEN', M['hscreen'], 0.2, e1 - e0, yaw=WEAK), ring('O5', 0.0, e1 - e0, GOLD),
         route('O2', M['fade'], M['fade_end'], 0.0, e1 - e0, width=0.15), ring('O2', t_hit, e1 - e0, GOLD)], lo=0.3,
        scr=[pin('O5', 'DUNCAN', 0.2, 1.7), pin('O2', 'GREEN', t_hit + 0.2, e1 - e0 - 0.2)])
    # ---- p1 33.90-36.40 "Ginobili delivers the pass along the baseline.": overhead, the baseline pass path + the corner window
    e0, e1 = 33.9, 36.4
    rm = [[0, 2.95], [e1 - e0, M['hammer_c'] + 0.05]]
    cam = fixed(ALL, [2.95, M['hammer_c']], YT, 26, fov=40, dmin=5.0, safe=OVS)
    t_rel = inv(rm, M['hammer'])
    add('p1', 'THE PASS: baseline pass path drawn, corner shooting window', e0, e1, rm, [key(0, cam), key(e1 - e0, cam)],
        [{'type': 'ballPath', 'src': 'O1', 'dst': 'O2', 'color': GOLD, 'draw': 0.9, 'from': r3(t_rel - 0.05), 'to': e1 - e0},
         {'type': 'shotWindow', 'shooter': 'O2', 't0': r3(M['hammer']), 't1': r3(M['shot']), 'defender': 'X2', 'from': r3(t_rel + 0.3), 'to': e1 - e0},
         ring('O2', 0.0, e1 - e0, GOLD)], lo=0.3)
    # ---- k1 36.40-38.00 catch and rise, graphics OFF, low cinematic behind the shooter (cut on the release -> real game)
    e0, e1 = 36.4, 38.0
    rm = [[0, M['hammer_c'] + 0.05], [e1 - e0, M['shot'] + 0.12]]
    cam = fixed(['O2', 'X2'], [M['hammer_c'], M['shot']], 90, 70, fov=40, dmin=4.2, extra=RIM3, safe=(0.1, 0.1, 0.18, 0.24))
    add('k1', 'CATCH AND SHOOT: graphics off, low behind Green, cut on the release', e0, e1, rm, [key(0, cam), key(e1 - e0, cam)], [], lo=0.25)
    # ---- r3 50.10-54.00 "It's the movement of a player who never touches the ball.": INVISIBLE PLAYER SPOTLIGHT on Duncan
    e0, e1 = 50.1, 54.0
    rm = [[0, 2.0], [e1 - e0, 3.4]]
    cam = tmc(rm, 0, e1 - e0, ['O5', 'X2', 'O2'], WEAK, 64, fov=40, dmin=4.6, safe=(0.12, 0.12, 0.24, 0.26), look=(0.0, 0.3))
    add('r3', 'INVISIBLE PLAYER: spotlight on Duncan, the screen without the ball', e0, e1, rm, cam,
        [{'type': 'spot', 'player': 'O5', 'color': WHITE, 'r': 0.9, 'strength': 0.8, 'beam': True, 'from': 0.1, 'to': e1 - e0},
         route('O5', 1.9, M['hscreen'] + 0.05, 0.0, e1 - e0, SILVER, False, 0.12, 1.6)], lo=0.25,
        scr=[focus('O5', 0.0, e1 - e0, 420, 0.38)])
    # ---- e1 57.00-59.95 "Five players. Thinking as one.": overhead, the band that links the five Spurs, ball through the rim
    e0, e1 = 57.0, 59.95
    rm = [[0, M['hammer_c'] - 0.2], [e1 - e0, M['shot_in'] + 0.2]]
    cam = fixed(ALL, [M['hammer_c'], M['shot_in']], YT, 24, fov=40, dmin=5.0, safe=OVS)
    add('e1', 'FIVE AS ONE: overhead, the five Spurs linked by one band', e0, e1, rm, [key(0, cam), key(e1 - e0, cam)],
        [{'type': 'groupBand', 'ids': ['O1', 'O3', 'O4', 'O5', 'O2'], 'color': GOLD, 'w': 0.14, 'opacity': 0.5, 'from': 0.4, 'to': e1 - e0},
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(inv(rm, M['shot_in']) + 0.03), 'to': e1 - e0}], lo=0.3)
    dur = r3(cur[0])
    ep = {'id': 'e2a-originals-ep03-hammer-plates', 'title': 'E2A ORIGINALS EP03 THE HAMMER ACTION (3D plates)', 'fps': 30,
          'voice': 'hammer/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'game', 'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True,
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
