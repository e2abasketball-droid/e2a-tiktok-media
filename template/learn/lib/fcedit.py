#!/usr/bin/env python3
"""E2A LEARN - reusable FULL-COURT edit kit (2026-12-08, E2AL-005; meant for E2AL-006 "Breaking the press" too).

  Edit(PL).clip(...)   audio-first shot builder (same remap rules as the half-court Learn episodes: playback speed capped at
                       maxv, the play lags rather than speeds up, play time clamped -> freeze on the last frame)
  CAMS                 side-camera rigs (fullcourt.fc_cam, yaw 90: offense inbounds on the LEFT, attacks to the RIGHT,
                       the right sideline sx > 0 nearest the camera) for full court, backcourt, corner traps, half court,
                       frontcourt; *_L / *_R variants leave room for a Learn panel on the left / right
  overlays             markers, ring, route, line (lit court line), dash (pass), space (area ellipse), trap_area
                       (fullcourt.TRAP_AREAS), lane (passing lane), deny (wedge), ftext (floor label), cov (link), pin
  job_pins(state)      pins with the press job of each defender (press.JOBS: ball / middle / nearest pass / basket / recover)

Coordinates are COACH frame (sx metres to the right of the attacked basket, y metres from the attacked baseline);
engine x = -sx. Only the props JSON is produced here: nothing in src/ changes.
"""
import re
from fullcourt import fc_cam, TRAP_AREAS, FULL
from press import jobs

GOLD, WHITE, RED, NAVY = '#C9A24D', '#FFFFFF', '#E5483A', '#0B1C3D'
OFF, DEF = ['O1', 'O2', 'O3', 'O4', 'O5'], ['X1', 'X2', 'X3', 'X4', 'X5']
r3 = lambda x: round(float(x), 3)
norm = lambda s: re.sub('[^a-z0-9]', '', s.lower())
E = lambda x, y: [r3(-x), r3(y)]

# ------------------------------------------------------------------------------------------------------------ cameras
PANEL_L, PANEL_R = (0.36, 0.03, 0.12, 0.09), (0.03, 0.36, 0.12, 0.09)
R_BACK = (-7.6, 7.6, 12.6, 29.3)          # backcourt + half-court line (where the press lives)
R_CORNER = (0.6, 7.6, 20.0, 29.2)          # right-corner trap (inbound side +1)
R_HALF = (-7.6, 7.6, 7.0, 21.5)            # half-court traps, crossing
R_FRONT = (-7.6, 7.6, -0.3, 16.0)          # press broken / long pass: the attacked basket
CAMS = {
    # full court + a panel: wider lens instead of a longer distance (the cinema fog starts at 22 m and closes at 58 m)
    'FULL': fc_cam(FULL), 'FULL_L': fc_cam(FULL, safe=PANEL_L, fov=48), 'FULL_R': fc_cam(FULL, safe=PANEL_R, fov=48),
    'SUM': fc_cam(FULL, safe=(0.50, 0.03, 0.14, 0.10), fov=56),
    'BACK': fc_cam(R_BACK), 'BACK_L': fc_cam(R_BACK, safe=PANEL_L), 'BACK_R': fc_cam(R_BACK, safe=PANEL_R),
    'CORNER': fc_cam(R_CORNER), 'CORNER_L': fc_cam((2.6, 7.6, 21.5, 28.6), safe=PANEL_L),
    'HALF': fc_cam(R_HALF), 'HALF_L': fc_cam(R_HALF, safe=PANEL_L),
    'FRONT': fc_cam(R_FRONT), 'FRONT_L': fc_cam(R_FRONT, safe=PANEL_L),
}
CAMS['INTRO'] = {**CAMS['FULL'], 'yaw': 66, 'pitch': 44, 'dist': r3(CAMS['FULL']['dist'] * 0.9)}
key = lambda at, rig, ease='inOut': {'at': r3(at), 'rig': rig, 'ease': ease}


def push(c, k=0.94):
    return {**c, 'dist': r3(c['dist'] * k)}


def cam_of(region, panel=None):
    return fc_cam(region, safe={'L': PANEL_L, 'R': PANEL_R}.get(panel, (0.03, 0.03, 0.12, 0.09)))


# ------------------------------------------------------------------------------------------------------------ overlays
def markers(fr, to, ids=OFF + DEF):
    return [{'type': 'marker', 'player': p, 'from': fr, 'to': to} for p in ids]


ring = lambda p, fr, to, color=GOLD, size=0.95, pulse=False: {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': fr, 'to': to}
route = lambda p, t0, t1, fr, to, color=GOLD, dashed=False: {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': dashed,
                                                             'consume': True, 'from': fr, 'to': to}
line = lambda pts, fr, to, color=GOLD: {'type': 'route', 'player': 'X5', 't0': 0, 't1': 0.01, 'pts': [E(*p) for p in pts], 'noHead': True,
                                        'color': color, 'from': fr, 'to': to}
dash = lambda a, b, t0, t1, fr, to, color=WHITE: {'type': 'passDash', 'src': a, 'dst': b, 't0': r3(t0), 't1': r3(t1), 'hold': 0.5, 'color': color, 'from': fr, 'to': to}
space = lambda x, y, fr, to, r=0.9, rx=None, ang=0.0, color=GOLD: {'type': 'openSpace', 'at': E(x, y), 'r': r, **({'rx': rx, 'angle': ang} if rx else {}),
                                                                   'color': color, 'from': fr, 'to': to}
ftext = lambda text, x, y, fr, to, size=0.9, color=WHITE, yaw=90: {'type': 'floorText', 'text': text, 'at': E(x, y), 'yaw': yaw, 'size': size, 'color': color,
                                                                    'plate': True, 'from': fr, 'to': to}
cov = lambda a, b, fr, to, color=WHITE: {'type': 'covLink', 'a': a, 'b': b, 'color': color, 'from': fr, 'to': to}
pin = lambda p, text, fr, to, tone='white', size=26: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'size': size, 'from': fr, 'to': to}
deny = lambda p, toward, fr, to, color=RED: {'type': 'deny', 'player': p, 'toward': E(*toward), 'color': color, 'from': fr, 'to': to}
lane = lambda a, b, fr, to, color=RED: {'type': 'passLane', 'src': a, 'dst': b, 'color': color, 'from': fr, 'to': to}


def trap_area(name, fr, to, color=GOLD):
    (x, y), a, b, _ = TRAP_AREAS[name]
    return space(x, y, fr, to, r=b, rx=a, color=color)


JOB_TXT = {'ball': 'BALL', 'middle': 'MIDDLE', 'nearest': 'NEAREST PASS', 'basket': 'BASKET', 'recover': 'RECOVERS'}


def job_pins(state, side, fr, to, size=24):
    """one pin per defender with his job in this press state (press.JOBS, mirrored for side -1)"""
    lab = {}
    for job, who in jobs(state, side).items():
        for w in (who if isinstance(who, list) else [who]):
            for x in re.findall(r'X\d', w):
                lab.setdefault(x, []).append(JOB_TXT[job] if 'trap' not in w else 'TRAP')
    return [pin(x, ' · '.join(dict.fromkeys(v)), fr, to, 'gold' if v[0] in ('BALL', 'TRAP') else 'white', size) for x, v in sorted(lab.items())]


# ---------------------------------------------------------------------------------------------------------- the edit
class Edit:
    def __init__(self, plays):
        self.PL = plays
        self.DUR = {k: p['duration'] for k, p in plays.items()}
        self.shots, self.learn, self.speeds = [], [], {}

    def passes(self, k, t_lo=0, t_hi=99, fr=None, to=None, color=WHITE):
        return [dash(e['from'], e['to'], e['t0'], e['t1'], fr, to, color) for e in self.PL[k]['ball']
                if e['type'] == 'pass' and t_lo - 1e-6 <= e['t0'] <= t_hi + 1e-6]

    def item(self, type_, fr, to, **kw):
        self.learn.append({'type': type_, 'from': r3(fr), 'to': r3(to), **kw})

    def clip(self, sid, t0, t1, play, anchors, cams=None, ov=(), scr=(), maxv=1.0):
        """global [t0, t1] shows `play`; anchors = [(global, play t), ...]. Playback speed is capped at maxv (the play lags
        rather than speeds up), play time is clamped to the play (freeze on the last frame). Overlays may carry
        pfrom / pto (PLAY times) instead of from / to."""
        DUR = self.DUR
        if anchors[0][0] > t0 + 1e-6:
            anchors = [(t0, anchors[0][1])] + list(anchors)
        rm = []
        for g, p in anchors:
            g = min(max(g, t0), t1)
            p = min(max(p, 0.0), DUR[play])
            if rm:
                if g <= rm[-1][0] + 1e-3:
                    continue
                p = max(p, rm[-1][1])
                p = min(p, rm[-1][1] + maxv * (g - rm[-1][0]))
                if p <= rm[-1][1]:
                    p = rm[-1][1] + 0.0001 * (g - rm[-1][0])
            rm.append([g, p])
        if rm[-1][0] < t1 - 1e-3:
            rm.append([t1, min(DUR[play], rm[-1][1] + 0.0001)])

        def p2g(pt):
            for (a, pa), (b, pb) in zip(rm, rm[1:]):
                if pa - 1e-6 <= pt <= pb + 1e-6 and pb - pa > 1e-4:
                    return a + (b - a) * (pt - pa) / (pb - pa)
            return t0 if pt <= rm[0][1] else t1

        loc = lambda g: r3(g - t0)
        sp = []
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            v = (pb - pa) / (b - a)
            assert -1e-6 <= v <= 1.12, (sid, v)
            sp.append(round(v, 2))
        self.speeds[sid] = sp

        def conv(items, clamp_window):
            out = []
            for o in items:
                o = dict(o)
                if 'pfrom' in o:
                    o['from'] = max(t0, p2g(o.pop('pfrom')))
                if 'pto' in o:
                    o['to'] = min(t1, p2g(o.pop('pto')))
                fr = o['from'] if o.get('from') is not None else t0
                to = o['to'] if o.get('to') is not None else t1
                fr, to = max(fr, t0), min(to, t1)
                if to <= fr + 0.05:
                    continue
                o['from'], o['to'] = loc(fr), loc(to)
                out.append(o)
            return out

        cams = cams or [key(t0, CAMS['FULL']), key(t1, CAMS['FULL'])]
        self.shots.append({'id': sid, 'name': sid, 'at': r3(t0), 'play': play, 'remap': [[loc(a), r3(b)] for a, b in rm],
                           'camera': [{**c, 'at': loc(min(max(c['at'], t0), t1))} for c in cams], 'ov3': conv(ov, True), 'screen': conv(scr, True), 'sfx': []})
        return p2g
