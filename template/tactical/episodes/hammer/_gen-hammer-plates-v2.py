#!/usr/bin/env python3
"""E2A ORIGINALS EP03 - THE HAMMER ACTION V2 (owner V2 brief 2026-12-14 20:15Z). The 3D PLATES of the V2 edit (V1 file untouched).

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
OVS = (0.05, 0.05, 0.2, 0.2)
OVS2 = (0.05, 0.05, 0.15, 0.28)      # V2: overhead content ends above the subtitle zone (y 1450)       # overhead safe box: titles above, subtitles below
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
# ============================================================================================================ V2 (owner brief 20:15Z)
# Changes vs V1 (owner notes sec. 14-21): env 'arena' (brighter satin maple, natural contact shadows) + black Spurs paint; EVERY camera
# in the yaw -90 family = the broadcast side (Ginobili's side, basket screen-left, weak side away from camera), so the rim, the strong
# side and the weak side never swap (V1 flipped to yaw +90 at 24.6 s); attention lines = broadcast-lite (one thin line + small arc,
# no wedges hiding players); ONE continuous play time from 13.3 s to the catch (no rewind before the pass: the pass is never shown
# twice); Dual Action Sync = two windows rendered from the SAME remap; back screen = minimal wall bar + leader, label off the feet;
# ball path drawn behind the real ball (release -> catch); title painted on the court; catch & shoot from the broadcast side.
SPLIT_A = (0.07, 0.07, 0.30, 0.30)        # Dual Sync top window: content inside plate y ~580-1340 (window shows 515-1405)
SPLIT_B = (0.07, 0.07, 0.29, 0.36)        # bottom window: a bit higher (platform caption zone)
BCAST = -90                               # broadcast side


def vlite(d, man, fr, to, ln=2.4):
    return {**vision(d, man, fr, to, ln), 'lite': True}


def stag_min(p, vs, label, plant, fr, to, off, yaw=BCAST):
    return {**stag(p, vs, 1, label, plant, fr, to, yaw=yaw, off=off), 'minimal': True, 'size': 0.36}


def build_v2(clean=False):
    shots, MAP, cur = [], [], [0.0]
    PL['H']['courtLook'] = {'paint': '#15161A', 'matte': 0.5}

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
    TITLE_AT = (-5.3, 8.4)
    OVH = fixed(ALL, [0.0, 0.5], YT, 22, fov=40, dmin=5.0, safe=OVS2, extra=[(TITLE_AT[0], 6.9, 0.0), (TITLE_AT[0], 14.4, 0.0)] + RIM3)
    OVH2 = fixed(ALL, [0.5, 2.3], YT, 22, fov=40, dmin=5.0, safe=OVS2)
    # ---- c0 13.30-19.56 COLLECTIVE -> THE HAMMER ACTION: overhead, five Spurs linked, then the title painted on the court
    e0, e1 = 13.3, 19.56
    rm = [[0, 0.0], [2.6, 0.0], [e1 - e0, 0.5]]
    add('c0', 'COLLECTIVE: five Spurs linked; THE HAMMER ACTION painted on the court; ID rings', e0, e1, rm, [key(0, OVH), key(e1 - e0, OVH)],
        [{'type': 'groupBand', 'ids': ['O1', 'O3', 'O4', 'O5', 'O2'], 'color': GOLD, 'w': 0.1, 'opacity': 0.45, 'from': 0.35, 'to': 2.9},
         {'type': 'floorText', 'text': 'THE HAMMER ACTION', 'at': list(TITLE_AT), 'yaw': YT, 'size': 0.72, 'color': '#F2F2F0', 'from': 2.45, 'to': 5.0},
         ring('O1', 4.5, e1 - e0, GOLD, 0.9), ring('O5', 4.65, e1 - e0, GOLD, 0.9), ring('O2', 4.8, e1 - e0, GOLD, 0.9)],
        scr=[pin('O1', 'GINÓBILI · 20', 4.5, e1 - e0), pin('O5', 'DUNCAN · 21', 4.65, e1 - e0), pin('O2', 'GREEN · 4', 4.8, e1 - e0)])
    # ---- d1 19.56-22.10 "Watch Manu Ginobili attack the baseline." same overhead family (continuity)
    e0, e1 = 19.56, 22.1
    rm = [[0, 0.5], [e1 - e0, 1.2]]
    add('d1', 'THE DRIVE: Ginobili attacks the baseline (trail behind him)', e0, e1, rm, [key(0, OVH2), key(e1 - e0, OVH2)],
        [route('O1', M['drive'], 2.4, 0.0, e1 - e0, width=0.12), ring('O1', 0.0, e1 - e0, GOLD)], lo=0.25)
    # ---- d2 22.10-24.60 "The defense shifts toward the ball.": broadcast-lite attention lines (4 ball-side defenders)
    e0, e1 = 22.1, 24.6
    rm = [[0, 1.2], [e1 - e0, 1.7]]
    add('d2', 'THE SHIFT: thin attention lines, every defender turns to the ball', e0, e1, rm, [key(0, OVH2), key(e1 - e0, OVH2)],
        [route('O1', M['drive'], 2.4, 0.0, e1 - e0, width=0.12)] + [vlite(d, m, 0.15 + 0.2 * i, e1 - e0) for i, (d, m) in enumerate(DEFS[:4])], lo=0.15)
    # ---- w1 24.60-29.10 WEAK-SIDE SPOTLIGHT: time almost stops, the camera rises from the overhead to the broadcast side and looks
    #      across to the weak side (same orientation), the ball side dims a little, Duncan then Green get their rings, Durant's split
    e0, e1 = 24.6, 29.1
    rm = [[0, 1.7], [e1 - e0, 2.2]]
    wk = fixed(['O5', 'O2', 'X2', 'X5', 'O1', 'X1'], [1.7, 2.2], BCAST, 46, fov=44, dmin=6.0, safe=(0.08, 0.08, 0.17, 0.31))
    add('w1', 'WEAK-SIDE SPOTLIGHT: crane from overhead to the broadcast side, weak side lit, Duncan + Green rings', e0, e1, rm,
        [key(0, OVH2), key(1.7, wk, 'inOut'), key(e1 - e0, wk)],
        [{'type': 'sideTint', 'side': -1, 'tint': 0.06, 'dim': 0.18, 'axis': False, 'color': GOLD, 'from': 1.2, 'to': e1 - e0},
         vlite('X2', 'O2', 0.4, e1 - e0, 2.6), ring('O5', 2.0, e1 - e0, GOLD), ring('O2', 2.5, e1 - e0, GOLD)], lo=0.1)
    # ---- dual 29.10-31.90 E2A DUAL ACTION SYNC: two windows, ONE remap (A ball side / B weak side)
    e0, e1 = 29.1, 31.9
    rm = [[0, 2.2], [e1 - e0, 2.85]]
    ca = tmc(rm, 0, e1 - e0, ['O1', 'X1', 'X4'], BCAST, 44, fov=42, dmin=3.8, safe=SPLIT_A, extra=RIM3, look=(0.0, 0.3))
    cb = tmc(rm, 0, e1 - e0, ['O5', 'X2', 'O2'], BCAST, 50, fov=42, dmin=3.8, safe=SPLIT_B, look=(0.0, 0.3))
    add('dA', 'DUAL SYNC A: ball side (Ginobili trapped on the baseline)', e0, e1, rm, ca,
        [route('O1', M['drive'], 2.85, 0.0, e1 - e0, width=0.1), ring('O1', 0.0, e1 - e0, GOLD)], lo=0.2)
    MAP[-1]['dual'] = 'A'
    cur[0] -= 0  # (each window is its own plate range)
    add('dB', 'DUAL SYNC B: weak side (Duncan back-screens Durant, Green fades)', e0, e1, rm, cb,
        [stag_min('O5', 'X2', 'BACK SCREEN', M['hscreen'], 0.0, e1 - e0, (-0.3, 1.5)), ring('O5', 0.0, e1 - e0, GOLD),
         route('O2', M['fade'], M['fade_end'], 0.0, e1 - e0, width=0.12), ring('O2', 0.0, e1 - e0, GOLD)], lo=0.2)
    MAP[-1]['dual'] = 'B'
    # ---- s1 31.90-33.90 "...freeing Danny Green in the opposite corner.": weak side full frame, same side, stops BEFORE the release
    e0, e1 = 31.9, 33.9
    rm = [[0, 2.85], [e1 - e0, 3.12]]
    cs = tmc(rm, 0, e1 - e0, ['O5', 'X2', 'O2'], BCAST, 50, fov=42, dmin=3.8, safe=(0.1, 0.1, 0.22, 0.3), look=(0.0, 0.3))
    add('s1', 'FREE IN THE CORNER: Green arrives, Durant caught on the screen (bar only: the label was read in the Dual Sync)', e0, e1, rm, cs,
        [stag_min('O5', 'X2', '', M['hscreen'], 0.0, e1 - e0, (0.0, 0.0)), route('O2', M['fade'], M['fade_end'], 0.0, e1 - e0, width=0.12),
         ring('O2', 0.0, e1 - e0, GOLD)], lo=0.1)
    # ---- p1 33.90-36.40 "Ginobili delivers the pass along the baseline.": overhead (continuity), path drawn BEHIND the ball
    e0, e1 = 33.9, 36.4
    rm = [[0, 3.12], [e1 - e0, M['hammer_c'] + 0.05]]
    cp = fixed(ALL, [3.12, M['hammer_c']], YT, 24, fov=40, dmin=5.0, safe=OVS2)
    t_rel = inv(rm, M['hammer'])
    add('p1', 'THE PASS: baseline pass traced behind the ball, corner window after the catch', e0, e1, rm, [key(0, cp), key(e1 - e0, cp)],
        [{'type': 'ballPath', 'src': 'O1', 'dst': 'O2', 'color': GOLD, 'follow': True, 'from': r3(t_rel - 0.05), 'to': e1 - e0},
         {'type': 'shotWindow', 'shooter': 'O2', 't0': r3(M['hammer']), 't1': r3(M['shot']), 'defender': 'X2', 'from': r3(inv(rm, M['hammer_c']) - 0.25), 'to': e1 - e0},
         ring('O2', 0.0, e1 - e0, GOLD)], lo=0.3)
    # ---- k1 36.40-38.00 catch and shoot from the broadcast side (graphics off; same side as the real game that follows)
    e0, e1 = 36.4, 38.0
    rm = [[0, M['hammer_c'] + 0.05], [e1 - e0, M['shot'] + 0.12]]
    ck = fixed(['O2', 'X2'], [M['hammer_c'], M['shot']], BCAST, 34, fov=38, dmin=4.6, extra=RIM3, safe=(0.12, 0.12, 0.2, 0.28))
    add('k1', 'CATCH AND SHOOT: broadcast side, graphics off', e0, e1, rm, [key(0, ck), key(e1 - e0, ck)], [], lo=0.25)
    # ---- r3 50.10-54.00 INVISIBLE PLAYER (3D): Duncan lit, his path without the ball (after the real replay; broadcast side)
    e0, e1 = 50.1, 54.0
    rm = [[0, 2.0], [e1 - e0, 3.4]]
    cr = tmc(rm, 0, e1 - e0, ['O5', 'X2', 'O2'], BCAST, 48, fov=40, dmin=4.6, safe=(0.12, 0.12, 0.24, 0.28), look=(0.0, 0.3))
    add('r3', 'INVISIBLE PLAYER: Duncan lit, his off-ball path', e0, e1, rm, cr,
        [{'type': 'spot', 'player': 'O5', 'color': WHITE, 'r': 0.9, 'strength': 0.6, 'beam': False, 'from': 0.1, 'to': e1 - e0},
         route('O5', 1.9, M['hscreen'] + 0.05, 0.0, e1 - e0, SILVER, False, 0.1, 1.6),
         stag_min('O5', 'X2', '', M['hscreen'], 0.3, e1 - e0, (0.0, 0.0))], lo=0.25,
        scr=[focus('O5', 0.0, e1 - e0, 460, 0.22)])
    # ---- e1 57.00-59.95 "Five players. Thinking as one.": overhead, the band that links the five Spurs, ball through the rim
    e0, e1 = 57.0, 59.95
    rm = [[0, M['hammer_c'] - 0.2], [e1 - e0, M['shot_in'] + 0.2]]
    ce = fixed(ALL, [M['hammer_c'], M['shot_in']], YT, 24, fov=40, dmin=5.0, safe=OVS2)
    add('e1', 'FIVE AS ONE: overhead, one band links the five Spurs', e0, e1, rm, [key(0, ce), key(e1 - e0, ce)],
        [{'type': 'groupBand', 'ids': ['O1', 'O3', 'O4', 'O5', 'O2'], 'color': GOLD, 'w': 0.1, 'opacity': 0.5, 'from': 0.3, 'to': e1 - e0},
         {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': GOLD, 'from': r3(inv(rm, M['shot_in']) + 0.03), 'to': e1 - e0}], lo=0.3)
    dur = r3(cur[0])
    ep = {'id': 'e2a-originals-ep03-hammer-plates-v2', 'title': 'E2A ORIGINALS EP03 THE HAMMER ACTION V2 (3D plates)', 'fps': 30,
          'voice': 'hammer/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'arena', 'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True,
          'words': [{'text': '', 'start': 0.0, 'end': dur}], 'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.06, 'shots': shots, 'plays': PL}
    return {'episode': ep}, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--only', help='comma list of shot ids (lab tests)')
    a = ap.parse_args()
    props, meta = build_v2(a.clean)
    if a.only:
        keep = set(a.only.split(','))
        sh = [s for s in props['episode']['shots'] if s['id'] in keep]
        mp = [m for m in meta['map'] if m['id'] in keep]
        c = 0.0
        for s, m in zip(sh, mp):
            d = m['edit'][1] - m['edit'][0]
            s['at'] = r3(c); m['plate'] = r3(c); c += d
        props['episode']['shots'] = sh; meta = {'duration': r3(c), 'map': mp}
        props['episode']['words'] = [{'text': '', 'start': 0.0, 'end': r3(c)}]; props['episode']['subtitleHide'] = [[0.0, r3(c)]]
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit'], m['plate']) for m in meta['map']])
