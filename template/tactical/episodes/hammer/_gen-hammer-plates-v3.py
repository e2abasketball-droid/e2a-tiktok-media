#!/usr/bin/env python3
"""E2A ORIGINALS EP03 - THE HAMMER ACTION V3 (owner V3 brief 2026-12-15 00:13Z): the 3D PLATES of the V3 edit (V1/V2 untouched).

ONE SCREEN. ONE FOCUS. Every shot is one full-frame camera (no Dual Sync window, no split). New in V3:
  * athleteLook 'premium' (satin jersey sheen, matte skin, per-player skin tone) + arenaLook 'spurs' (no crowd capsules, dark
    graphite stands, Spurs-silver basket) - both opt-in flags of the play (engine defaults unchanged);
  * designed cameras A-F (A tactical master, B baseline drive, C weak-side reveal, D screen detail, E passing lane; F corner
    finish = the real broadcast in the edit), players large in frame, no empty parquet;
  * Defensive Attention Shift = only the 3 defenders who react (Jackson, Jones, Adams), never all five, never "eye tracking";
  * Screen Contact = minimal wall bar + label off the feet + 'pathCut' (Durant's blocked route, cut at the screen);
  * Advantage Reveal = cinematic pause at the moment before the pass: open passing lane + corner window + Durant's trail;
    the only number (distance Durant-Green) is measured on the reconstruction coordinates (see ADV below);
  * premium ball trajectory = ballPath style 'tube' (drawn from the release up to the ball, never ahead of it).
Edit seconds = the V3 timeline (one Nathaniel take, E2A_Hammer_V3_Audio_Spec.json).

  python3 tactical/episodes/hammer/_gen-hammer-plates-v3.py --out /tmp/hm3/plates.json --meta-out /tmp/hm3/plates-meta.json [--clean] [--only a,b]
"""
import argparse, importlib.util, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('p2', os.path.join(HERE, '_gen-hammer-plates-v2.py'))
P2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(P2)
PL, M, r3, key = P2.PL, P2.M, P2.r3, P2.key
fixed, tmc, ring, route, pin, inv, pos = P2.fixed, P2.tmc, P2.ring, P2.route, P2.pin, P2.inv, P2.pos
GOLD, WHITE, SILVER = P2.GOLD, P2.WHITE, P2.SILVER
ALL, RIM3 = P2.ALL, P2.RIM3
BC = -90                                   # broadcast side (camera on Ginobili's side, weak side away)
SAFE = (0.06, 0.06, 0.2, 0.27)             # V3 grid: kicker band on top, subtitles from y 1450
SKIN = {'O1': '#D9A27A', 'O2': '#8D5A3B', 'O3': '#B57A52', 'O4': '#6B4630', 'O5': '#4E3122',
        'X1': '#5C3B28', 'X2': '#6B4630', 'X3': '#5C3B28', 'X4': '#4E3122', 'X5': '#C68E63'}
T_ADV = 3.12                               # the frozen moment of the Advantage Reveal (just before the release 3.156)


def adv_distance():
    """distance Durant (X2) -> Green (O2) at the release, reconstruction coordinates (metres, court units)"""
    a, b = pos('X2', M['hammer']), pos('O2', M['hammer'])
    return round(math.hypot(a[0] - b[0], a[1] - b[1]), 1)


def stag_min(p, vs, label, plant, fr, to, off, yaw=BC):
    return {'type': 'screenTag', 'player': p, 'vs': vs, 'n': 1, 'label': label, 'plantAt': r3(plant), 'yaw': yaw, 'labelOffset': list(off),
            'size': 0.34, 'minimal': True, 'from': r3(fr), 'to': r3(to)}


def vlite(d, man, fr, to, ln=2.2):
    return {'type': 'vision', 'player': d, 'man': man, 'len': ln, 'lite': True, 'from': r3(fr), 'to': r3(to)}


def build(clean=False):
    shots, MAP, cur = [], [], [0.0]
    H = PL['H']
    H['courtLook'] = {'paint': '#15161A', 'matte': 0.5}
    H['athleteLook'] = 'premium'
    H['arenaLook'] = 'spurs'
    for p in H['players']:
        p['skin'] = SKIN[p['id']]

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

    # ---- A0 15.30-16.45 "Watch closely." CAMERA A tactical master (broadcast side, high): the five Spurs, three names
    e0, e1 = 15.3, 16.45
    A_wide = fixed(ALL, [0.0], BC, 40, fov=40, dmin=5.0, safe=SAFE, extra=RIM3)
    A_in = fixed(ALL, [0.0, 0.45], BC, 42, fov=38, dmin=5.0, safe=(0.05, 0.05, 0.22, 0.27), extra=RIM3)
    add('a0', 'CAMERA A: tactical master, three names (Ginobili, Duncan, Green)', e0, e1, [[0, 0.0], [e1 - e0, 0.0]],
        [key(0, A_wide), key(e1 - e0, A_in, 'inOut')],
        [ring('O1', 0.15, e1 - e0, GOLD, 0.9), ring('O5', 0.3, e1 - e0, SILVER, 0.9), ring('O2', 0.45, e1 - e0, SILVER, 0.9)],
        scr=[pin('O1', 'GINÓBILI', 0.15, e1 - e0, size=28), pin('O5', 'DUNCAN', 0.3, e1 - e0, size=28), pin('O2', 'GREEN', 0.45, e1 - e0, size=28)])
    # ---- B 16.45-20.40 "Manu Ginobili attacks the baseline, forcing the defense to react." CAMERA B: low, from behind the
    #      baseline on the ball side (the drive comes at the lens); DEFENSIVE ATTENTION SHIFT = Jackson, Jones, Adams only
    e0, e1 = 16.45, 20.4
    rm = [[0, 0.0], [0.5, 0.3], [e1 - e0, 1.3]]
    cb = tmc(rm, 0, e1 - e0, ['O1', 'X1', 'X4'], -122, 72, fov=42, dmin=3.4, safe=SAFE, look=(0.0, 0.3))
    add('b', 'CAMERA B: baseline drive; attention shift on 3 defenders', e0, e1, rm, cb,
        [route('O1', M['drive'], 1.3, 0.0, e1 - e0, width=0.12), ring('O1', 0.0, e1 - e0, GOLD),
         ring('X1', 1.2, e1 - e0, WHITE, 0.85), vlite('X4', 'O4', 2.0, e1 - e0), vlite('X5', 'O5', 2.6, e1 - e0)], lo=0.25)
    # ---- C 20.40-25.20 "But while the defense shifts toward the ball, something happens on the opposite side." CAMERA C:
    #      crane from the ball side to the weak side (same broadcast orientation); the ball side dims; Duncan then Green lit
    e0, e1 = 20.4, 25.2
    rm = [[0, 1.3], [e1 - e0, 1.95]]
    c0 = fixed(['O1', 'X1', 'X4', 'X5', 'O5', 'X2'], [1.3], BC, 50, fov=42, dmin=5.0, safe=SAFE)
    c1 = fixed(['O5', 'X2', 'O2', 'X5'], [1.8, 1.95], -62, 52, fov=40, dmin=4.4, safe=SAFE)
    add('c', 'CAMERA C: weak-side reveal (crane), ball side dims, Duncan + Green rings', e0, e1, rm,
        [key(0, c0), key(1.0, c0), key(3.3, c1, 'inOut'), key(e1 - e0, c1)],
        [{'type': 'sideTint', 'side': -1, 'tint': 0.05, 'dim': 0.2, 'axis': False, 'color': GOLD, 'from': 1.0, 'to': e1 - e0},
         ring('O5', 2.2, e1 - e0, GOLD), ring('O2', 3.1, e1 - e0, GOLD)], lo=0.1)
    # ---- D 25.20-28.70 "Tim Duncan sets a back screen, blocking Danny Green's defender." CAMERA D: screen detail, low side-on
    #      view of the contact (legal stationary screen, no interpenetration: validated play); wall bar + label off the feet;
    #      pathCut = Durant's route, cut at the screen
    e0, e1 = 25.2, 28.7
    rm = [[0, 1.95], [e1 - e0, 2.85]]
    cd = fixed(['O5', 'X2'], [1.95, 2.85], -40, 70, fov=36, dmin=3.0, safe=(0.12, 0.12, 0.24, 0.3))
    cd2 = fixed(['O5', 'X2', 'O2'], [2.6, 2.85], -40, 66, fov=38, dmin=3.4, safe=SAFE)
    t_cut = 1.9
    add('d', 'CAMERA D: back screen contact, BACK SCREEN label off the feet, Durant route cut', e0, e1, rm,
        [key(0, cd), key(2.4, cd), key(e1 - e0, cd2, 'inOut')],
        [stag_min('O5', 'X2', 'BACK SCREEN', M['hscreen'], 0.4, e1 - e0, (0.0, 1.4)), ring('O5', 0.0, e1 - e0, GOLD),
         {'type': 'pathCut', 'at': [-2.85, 3.95], 'cut': [-3.38, 3.45], 'target': [-6.55, 1.25], 'color': '#E9ECEF', 'draw': 0.6, 'bar': 0.9,
          'from': t_cut, 'to': e1 - e0}], lo=0.2)
    # ---- G 28.70-30.70 "Green moves into the corner." follows Green to the corner (broadcast side, mid height)
    e0, e1 = 28.7, 30.7
    rm = [[0, 2.85], [e1 - e0, T_ADV]]
    cg = fixed(['O2', 'X2', 'O5', 'X5'], [2.85, T_ADV], BC, 56, fov=40, dmin=4.6, safe=SAFE, extra=[(-7.2, 0.4, 0.0)])
    add('g', 'Green fades into the corner (route)', e0, e1, rm, [key(0, cd2), key(0.9, cg, 'inOut'), key(e1 - e0, cg)],
        [route('O2', M['fade'], M['fade_end'], 0.0, e1 - e0, GOLD, False, 0.12), ring('O2', 0.0, e1 - e0, GOLD),
         stag_min('O5', 'X2', '', M['hscreen'], 0.0, e1 - e0, (0.0, 0.0))], lo=0.05)
    # ---- E 30.70-35.50 "Now look at the space. His defender is behind the play, and the passing lane is open." ADVANTAGE
    #      REVEAL: time stops at T_ADV, CAMERA E travels along the baseline from Ginobili's side (the passing lane), corner window,
    #      Durant's trail behind the play, then the open lane O1 -> O2
    e0, e1 = 30.7, 35.5
    ce0 = fixed(['O1', 'O2', 'X2', 'O5', 'X1', 'X4'], [T_ADV], BC, 62, fov=42, dmin=5.0, safe=SAFE)
    ce1 = fixed(['O1', 'O2', 'X2', 'X1'], [T_ADV], -100, 72, fov=40, dmin=5.0, safe=SAFE)
    add('e', 'CAMERA E: ADVANTAGE REVEAL (frozen): corner window, Durant behind the play, open passing lane', e0, e1, [[0, T_ADV], [e1 - e0, T_ADV]],
        [key(0, cg), key(1.0, ce0, 'inOut'), key(e1 - e0, ce1, 'inOut')],
        [{'type': 'shotWindow', 'shooter': 'O2', 't0': 3.0, 't1': M['shot'], 'defender': 'X2', 'from': 0.4, 'to': e1 - e0},
         route('X2', 1.9, T_ADV, 1.5, e1 - e0, '#E06C5A', True, 0.09, 3.0),
         ring('X2', 1.5, e1 - e0, '#E06C5A', 0.85),
         {'type': 'openLane', 'anchor': 'O1', 'target': 'O2', 'width': 0.9, 'color': GOLD, 'draw': 0.7, 'chevrons': True, 'from': 3.4, 'to': e1 - e0},
         ring('O2', 0.0, e1 - e0, GOLD), ring('O1', 3.4, e1 - e0, GOLD)])
    # ---- P 35.50-38.10 "Ginobili finds Green across the baseline." the pass in slow motion along the lane, premium trajectory;
    #      the shot ends with the ball in the air -> match cut to the real ball in the air (broadcast, rec 17.3 s)
    e0, e1 = 35.5, 38.1
    rm = [[0, T_ADV], [e1 - e0, 3.74]]
    t_rel = inv(rm, M['hammer'])
    add('p', 'THE PASS: premium ball trajectory (tube, behind the ball), match cut out on the ball in flight', e0, e1, rm,
        [key(0, ce1), key(e1 - e0, fixed(['O1', 'O2'], [3.4, 3.74], -100, 74, fov=38, dmin=4.6, safe=SAFE), 'inOut')],
        [{'type': 'ballPath', 'src': 'O1', 'dst': 'O2', 'color': GOLD, 'follow': True, 'style': 'tube', 'tail': 0.7, 'from': r3(t_rel - 0.05), 'to': e1 - e0},
         ring('O2', 0.0, e1 - e0, GOLD)], lo=0.2)
    # ---- S 49.40-52.60 "That's the genius of the Hammer Action." CAMERA A overhead: the five routes (cause -> effect), Duncan lit
    e0, e1 = 49.4, 52.6
    rm = [[0, 1.6], [e1 - e0, 4.3]]
    cs = fixed(['O1', 'O2', 'O5', 'X2', 'X1', 'X4', 'X5'], [2.0, 3.8], BC, 50, fov=38, dmin=4.0, safe=(0.05, 0.05, 0.2, 0.27))
    add('s', 'FIVE AS ONE: overhead, every Spur route, Duncan lit, band links the five', e0, e1, rm, [key(0, cs), key(e1 - e0, cs)],
        [route('O1', M['drive'], 2.4, 0.0, e1 - e0, GOLD, False, 0.1, 3.0), route('O5', 1.6, 3.0, 0.0, e1 - e0, WHITE, False, 0.11, 3.0),
         route('O2', M['fade'], M['fade_end'], 0.0, e1 - e0, GOLD, False, 0.1, 3.0),
         {'type': 'spot', 'player': 'O5', 'color': WHITE, 'r': 0.95, 'strength': 0.55, 'beam': False, 'from': 0.1, 'to': e1 - e0},
         {'type': 'groupBand', 'ids': ['O1', 'O3', 'O4', 'O5', 'O2'], 'color': GOLD, 'w': 0.09, 'opacity': 0.45, 'from': 2.2, 'to': e1 - e0}], lo=0.3)
    # ---- HB (hook B test only) 0.00-8.75: the drive and the defensive collapse reconstructed, CAMERA B, no Duncan screen yet
    e0, e1 = 0.0, 8.75
    rm = [[0, 0.15], [6.2, 1.62], [e1 - e0, 1.62]]
    hb = tmc([[0, 0.15], [6.2, 1.62]], 0, 6.2, ['O1', 'X1', 'X4'], -122, 72, fov=42, dmin=3.2, safe=SAFE, look=(0.0, 0.3))
    add('hb', 'HOOK B: 3D drive + defensive collapse (no screen revealed), freeze at "the secret"', e0, e1, rm,
        hb + [key(e1 - e0, fixed(['O1', 'X1', 'X4', 'X5'], [1.62], -112, 66, fov=40, dmin=4.0, safe=SAFE), 'inOut')],
        [ring('O1', 0.3, 6.2, GOLD), ring('X1', 2.4, 6.2, WHITE, 0.85), ring('X4', 3.2, 6.2, WHITE, 0.85), ring('X5', 4.0, 6.2, WHITE, 0.85)], lo=0.2)
    dur = r3(cur[0])
    ep = {'id': 'e2a-originals-ep03-hammer-plates-v3', 'title': 'E2A ORIGINALS EP03 THE HAMMER ACTION V3 (3D plates)', 'fps': 30,
          'voice': 'hammer/silence.wav', 'tail': 0.0, 'autoSfx': False, 'pinV2': True, 'env': 'arena', 'athleteRenderer': 'v33', 'subtitleStyle': 'white', 'noSubtitles': True,
          'words': [{'text': '', 'start': 0.0, 'end': dur}], 'subtitleGroups': [1], 'subtitleHide': [[0.0, dur]], 'keywords': [], 'gradeBottom': 0.05, 'shots': shots, 'plays': PL}
    return {'episode': ep}, {'duration': dur, 'map': MAP, 'adv_distance_m': adv_distance()}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--only', help='comma list of shot ids (lab tests)')
    a = ap.parse_args()
    props, meta = build(a.clean)
    if a.only:
        keep = a.only.split(',')
        sh = [s for s in props['episode']['shots'] if s['id'] in keep]
        mp = [m for m in meta['map'] if m['id'] in keep]
        c = 0.0
        for s, m in zip(sh, mp):
            d = m['edit'][1] - m['edit'][0]
            s['at'] = r3(c); m['plate'] = r3(c); c += d
        props['episode']['shots'] = sh; meta = {**meta, 'duration': r3(c), 'map': mp}
        props['episode']['words'] = [{'text': '', 'start': 0.0, 'end': r3(c)}]; props['episode']['subtitleHide'] = [[0.0, r3(c)]]
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], meta['adv_distance_m'], [(m['id'], m['edit'], m['plate']) for m in meta['map']])
