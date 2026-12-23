#!/usr/bin/env python3
"""E2A Lab / Project 05 Cinematic Engine: SMART CAMERA (solver + verifier) for Tactical3D-style episode shots.

Problem it automates (Lab D02, 19 Dec): in 9:16 a push-in lost the kick-out shooter, a static wide made the players tiny,
the fix was a hand-made pan. This tool finds that kind of camera from the play itself.

Reuses (does not re-implement) the Tactical Master Camera maths of template/scripts/tactical_framing.py (Box Elevator V3,
branch claude/project-thread-ovsgl7, copied unchanged): orbit -> pos/up exactly as src/t3d/camera3d.ts `toCam`, three.js
lookAt + vertical-fov perspective (`project`), the smallest-distance safe-box fit (`fit_orbit`), key blending (`cam_at`)
and shot remap (`remap_pt`). Candidate families follow the Mobile-First camera of v2_lib.mcam (VISUAL SYSTEM V2): measure
player px, prefer basket-at-top. What is new here:
  * subjects by ROLE, resolved from the play + engine frame dump (ball, handler = current holder, receiver = every pass
    target in the range, shooter, screener, rim, or explicit ids), required for the WHOLE range (the receiver is framed
    before the pass, which is exactly what the push-in missed);
  * per-keyframe solve of target/dist for each candidate (yaw, pitch, fov) of a family, fov and yaw/pitch fixed inside a
    shot (no digital zoom, no swings), distance rate-limited in log space with anticipation (widen early, tighten slowly),
    target speed-limited, a repair loop that widens any key whose segment fails, and key simplification;
  * time-varying 9:16 safe area (IG right rail, caption zone, optional title band for the first seconds);
  * a VERIFIER that re-projects every output frame through the blended camera and reports % frames with any required
    subject outside the safe area / outside the frame, player px, fill, camera speed, angular speed and zoom rate.

CLI
  solve : python3 -I tools/lab/camera/smart_camera.py solve --play horns-rp-a-help --t0 2.2 --t1 10.3 --dur 8.6 \
              --aspect 9:16 --action kickout --subjects ball,handler,receiver,rim,O5 --title-until 3.9 --out keys.json
  verify: python3 -I tools/lab/camera/smart_camera.py verify --props props.json [--shot s0] --subjects ... [--json out]
"""
import argparse, json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'template', 'scripts'))
from tactical_framing import body_pts, cam_at, cam_of, fit_orbit, project, remap_pt  # noqa: E402

RIM = (0.0, 1.575, 3.05)
RIM_PTS = [(0.0, 1.575, 3.05), (0.23, 1.575, 3.05), (-0.23, 1.575, 3.05), (0.0, 1.805, 3.05), (0.0, 1.345, 3.05)]  # ring (r 0.23)
W_PX, H_PX = 1080, 1920
ASPECTS = {'9:16': 1080 / 1920, '16:9': 1920 / 1080}
# (left, right, top, bottom) margins as fractions of the frame. 9:16 = SAFE2 of v2_lib (IG action rail right, one title
# line top, caption/subtitle zone bottom); 16:9 = YouTube/Learn lower-third + title.
SAFE = {'9:16': (0.04, 0.10, 0.17, 0.19), '16:9': (0.05, 0.05, 0.10, 0.14)}
# 16:9 for E2A Learn / YouTube: 5 % title-safe sides; top 10 % = YouTube title/channel overlay while paused or hovered; bottom
# 14 % = player controls + progress bar + closed captions. Frame height per aspect (player px / height % are measured on it).
FRAME_H = {'9:16': 1920, '16:9': 1080}
# cine2 v2 (size-aware): RELAXED margins a context subject (rim, screener, far receiver) may use when the strict safe area would
# make the key players smaller than the target. Still clear of the IG rail / YouTube controls, never outside the frame.
SAFE_RELAXED = {'9:16': (0.02, 0.08, 0.10, 0.12), '16:9': (0.02, 0.02, 0.05, 0.09)}
# camera families: (yaws, pitches, fovs). Approved = elevated tactical + player-height (06-cameras.md / visual standard v1);
# the rest are experiments, only searched with --experiments.
FAMILIES = {
    'elevated': {'approved': True, 'yaws': (0, -8, 8), 'pitches': (44, 50, 56), 'fovs': (40, 44)},
    'player': {'approved': True, 'yaws': (0, -8, 8), 'pitches': (74, 78), 'fovs': (44, 50)},
    'overhead': {'approved': False, 'yaws': (0,), 'pitches': (24, 32), 'fovs': (40, 44)},
    'diagonal': {'approved': False, 'yaws': (-35, 35), 'pitches': (44, 52), 'fovs': (44,)},
}
# action type -> default subjects (when --subjects is not given) and preferred family order
ACTIONS = {
    'kickout': ('ball,handler,receiver,rim', ('elevated', 'player')),
    'pnr': ('ball,handler,screener,rim', ('elevated', 'player')),
    'drive': ('ball,handler,rim', ('player', 'elevated')),
    'shot': ('ball,shooter,rim', ('player', 'elevated')),
    'set': ('ball,handler,receiver,screener', ('elevated', 'player')),
}


# --------------------------------------------------------------------------------------------- data
def load_play(play):
    p = play if os.path.isabs(play) or play.endswith('.json') else os.path.join(ROOT, 'template/tactical/plays', play + '.json')
    return json.load(open(p)), p


def dump_frames(play_path, hz=30, cache_dir='/tmp/lab/camera'):
    """engine frame dump (template/scripts/dump-play-frames.mts): exact sampler positions, ball 3D, holder, in-flight"""
    os.makedirs(cache_dir, exist_ok=True)
    st = os.stat(play_path)
    out = os.path.join(cache_dir, f"{os.path.basename(play_path)[:-5]}.{hz}.{int(st.st_mtime)}.dump.json")
    if not os.path.exists(out):
        subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', play_path, out, str(hz)],
                       cwd=os.path.join(ROOT, 'template'), check=True, capture_output=True)
    return json.load(open(out))


class Track:
    """linear interpolation over the dump frames"""
    def __init__(self, dump):
        self.f = dump['frames']; self.dt = 1.0 / dump['fps']; self.heights = dump.get('heights', {})

    def _ij(self, t):
        x = max(0.0, t / self.dt); i = min(len(self.f) - 1, int(x)); j = min(len(self.f) - 1, i + 1)
        return i, j, x - i if j != i else 0.0

    def pos(self, pid, t):
        i, j, u = self._ij(t); a, b = self.f[i]['P'][pid], self.f[j]['P'][pid]
        return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

    def ball(self, t):
        i, j, u = self._ij(t); a, b = self.f[i]['B'], self.f[j]['B']
        return tuple(a[k] + (b[k] - a[k]) * u for k in range(3))

    def holder(self, t, keep=0.25):
        """current holder; while the ball is in flight the passer/shooter stays required for `keep` s after the release
        (06-cameras: hold the angle until release + ~6 frames), then only the receiver / ball matter"""
        i = i0 = self._ij(t)[0]
        while i >= 0 and not self.f[i].get('h'):
            i -= 1
        if i < 0 or (i0 - i) * self.dt > keep:
            return None
        return self.f[i].get('h')


def roles(play, t0, t1, action_screens=False):
    """role -> player ids that are required for the whole range (from the play's own actions).
    action_screens (cine2, opt-in): screeners also from per-player actions of type 'screen' overlapping the range."""
    r = {'receiver': [], 'shooter': [], 'screener': [], 'passer': []}
    if action_screens:
        for pid, acts in sorted((play.get('actions') or {}).items()):
            if any(a.get('type') == 'screen' and a.get('to', 0) >= t0 and a.get('from', 0) <= t1 for a in acts):
                r['screener'].append(pid)
    for a in play.get('ball', []):
        if a.get('type') == 'pass' and a['t1'] >= t0 and a['t0'] <= t1:
            r['receiver'].append(a['to']); r['passer'].append(a['from'])
        if a.get('type') in (('shot', 'layup') if action_screens else ('shot',)) and a['t1'] >= t0 and a['t0'] <= t1:
            r['shooter'].append(a['player'])
    for s in play.get('screens', []) or []:
        r['screener'] += [x for x in s.get('screeners', []) if x]
    return {k: list(dict.fromkeys(v)) for k, v in r.items()}


def subject_points(spec, trk, rl, pt, t0):
    """[(name, [points])] for play time pt. spec items: ball, handler, receiver, shooter, screener, passer, rim, <player id>"""
    out = []
    for s in spec:
        if s == 'ball':
            b = trk.ball(pt); out.append(('ball', [b, (b[0], b[1], b[2] + 0.12), (b[0], b[1], max(0.0, b[2] - 0.12))]))
        elif s == 'rim':
            out.append(('rim', list(RIM_PTS)))
        elif s == 'live':
            # cine2 v2 core: players a pass/shot is about to reach or has just reached (receiver from release-1.0 s to catch+0.3 s,
            # shooter from release-0.8 s to the end of the flight); the rest of the range they are context, not core
            for pid in live_players(trk.play, pt) if getattr(trk, 'play', None) else []:
                out.append(('live:' + pid, body_pts(trk.pos(pid, pt), trk.heights.get(pid, 1.95))))
        elif s == 'handler':
            h = trk.holder(max(pt, t0))
            if h:
                out.append(('handler:' + h, body_pts(trk.pos(h, pt), trk.heights.get(h, 1.95))))
        elif '@' in s:
            # Wave E integ3 (opt-in syntax, used by cut_planner vi_subjects): 'X4@2.10-3.40' = player X4 required only while
            # play time is inside [2.10, 3.40]; outside the window the item is simply absent. Plain ids are unchanged.
            pid, win = s.split('@', 1)
            w0, w1 = (float(x) for x in win.split('-', 1))
            if w0 - 1e-9 <= pt <= w1 + 1e-9:
                out.append((s, body_pts(trk.pos(pid, pt), trk.heights.get(pid, 1.95))))
        elif s in rl:
            for pid in rl[s]:
                out.append((f'{s}:{pid}', body_pts(trk.pos(pid, pt), trk.heights.get(pid, 1.95))))
        else:
            out.append((s, body_pts(trk.pos(s, pt), trk.heights.get(s, 1.95))))
    # one subject per player: drop duplicates (handler == receiver after the catch) keeping the first name
    seen, res = set(), []
    for name, pts in out:
        pid = name.split(':')[-1].split('@')[0]
        if pid in seen and pid not in ('ball', 'rim'):
            continue
        seen.add(pid); res.append((name, pts))
    return res


def live_players(play, pt):
    ids = []
    for a in play.get('ball', []):
        if a.get('type') == 'pass' and a['t0'] - 1.0 <= pt <= a['t1'] + 0.3:
            ids.append(a['to'])
        if a.get('type') in ('shot', 'layup') and a['t0'] - 0.8 <= pt <= a['t1']:
            ids.append(a['player'])
    return list(dict.fromkeys(ids))


def player_h(o, spec_pts, aspect):
    """on-screen height (fraction of frame height) of each player subject: (head - feet) / 2 in ndc"""
    out = []
    for name, pts in spec_pts:
        if name in ('ball', 'rim') or len(pts) < 2:
            continue
        a, b = project(o, pts[0], aspect), project(o, pts[1], aspect)
        if a[2] > 0 and b[2] > 0:
            out.append(abs(b[1] - a[1]) / 2)
    return out


def safe_fn(aspect_key, title_until=0.0, title_top=0.25, safe=None):
    base = tuple(safe) if safe else SAFE[aspect_key]
    def f(lt):
        if lt < title_until:
            return (base[0], base[1], max(base[2], title_top), base[3])
        return base
    return f


# --------------------------------------------------------------------------------------------- verifier
def _ndc_box(safe):
    l, r, t, b = safe
    return -1 + 2 * l, 1 - 2 * r, -1 + 2 * b, 1 - 2 * t


def verify(keys, remap, dur, trk, play, spec, aspect_key='9:16', safe_at=None, fps=30, t0=None, core=None, action_screens=False):
    """re-project every output frame through the blended camera (same blend as camera3d.ts camera3At).
    core (cine2, optional): subject spec that must stay in the strict safe area (reported as pct_core_out_safe)."""
    aspect = ASPECTS[aspect_key]
    HF = FRAME_H.get(aspect_key, H_PX)
    hpct, hmin, core_out = [], [], 0
    safe_at = safe_at or safe_fn(aspect_key)
    rl = roles(play, remap[0][1], remap[-1][1], action_screens)
    t0 = remap[0][1] if t0 is None else t0
    n = int(round(dur * fps))
    out_safe = out_frame = occluded = 0
    zmin = 1e9
    per, perf = {}, {}
    px, fills, rim_vis = [], [], 0
    prev = None
    vmax = wmax = zmax = 0.0
    fovs = set()
    for f in range(n):
        lt = f / fps
        pt = remap_pt(remap, lt)
        o = cam_at(play, keys, lt, pt)
        fovs.add(round(o['fov'], 3))
        x0, x1, y0, y1 = _ndc_box(safe_at(lt))
        bad_s = bad_f = False
        allp, boxes = [], []
        for name, pts in subject_points(spec, trk, rl, pt, t0):
            pr = [project(o, p, aspect) for p in pts]
            allp += pr
            s_out = any(q[2] <= 0 or q[0] < x0 or q[0] > x1 or q[1] < y0 or q[1] > y1 for q in pr)
            f_out = any(q[2] <= 0 or abs(q[0]) > 1 or abs(q[1]) > 1 for q in pr)
            if s_out:
                per.setdefault(name, 0); per[name] += 1; bad_s = True
            bad_f |= f_out
            if f_out:
                perf.setdefault(name, 0); perf[name] += 1
            if name == 'rim' and not f_out:
                rim_vis += 1
            if name not in ('ball', 'rim') and len(pr) >= 2:
                px.append(abs(pr[1][1] - pr[0][1]) / 2 * HF)
                boxes.append((min(q[0] for q in pr), max(q[0] for q in pr), min(q[1] for q in pr), max(q[1] for q in pr)))
        # occlusion: two required players whose screen boxes overlap > 40 % of the smaller one
        occ = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                iw = min(a[1], b[1]) - max(a[0], b[0]); ih = min(a[3], b[3]) - max(a[2], b[2])
                if iw > 0 and ih > 0 and iw * ih > 0.4 * min((a[1] - a[0]) * (a[3] - a[2]), (b[1] - b[0]) * (b[3] - b[2])):
                    occ = True
        occluded += occ
        out_safe += bad_s; out_frame += bad_f
        sp = subject_points(spec, trk, rl, pt, t0)
        hs = player_h(o, sp, aspect)
        if hs:
            hpct += hs; hmin.append(min(hs))
        if core:
            for name, pts in subject_points(core, trk, rl, pt, t0):
                if any((q := project(o, p, aspect))[2] <= 0 or q[0] < x0 or q[0] > x1 or q[1] < y0 or q[1] > y1 for p in pts):
                    core_out += 1; break
        if allp:
            bw = (max(q[0] for q in allp) - min(q[0] for q in allp)) / max(1e-6, x1 - x0)
            bh = (max(q[1] for q in allp) - min(q[1] for q in allp)) / max(1e-6, y1 - y0)
            fills.append(min(1.0, bw) * min(1.0, bh))
        pos, tgt, _ = cam_of(o)
        zmin = min(zmin, pos[2])
        fw = [tgt[i] - pos[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in fw)); fw = [v / L for v in fw]
        if prev is not None:
            v = math.dist(pos, prev[0]) * fps
            w = math.degrees(math.acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(fw, prev[1])))))) * fps
            z = abs(math.log(o['dist'] / prev[2])) * fps
            vmax, wmax, zmax = max(vmax, v), max(wmax, w), max(zmax, z)
        prev = (pos, fw, o['dist'])
    px.sort()
    return {'frames': n, 'pct_out_safe': round(100.0 * out_safe / max(1, n), 2), 'pct_out_frame': round(100.0 * out_frame / max(1, n), 2),
            'per_subject_out_safe_frames': per, 'per_subject_out_frame_frames': perf, 'rim_visible_pct': round(100.0 * rim_vis / max(1, n), 1) if 'rim' in spec else None,
            'player_px_mean': round(sum(px) / max(1, len(px)), 1), 'player_px_p10': round(px[len(px) // 10], 1) if px else 0,
            'fill_mean': round(sum(fills) / max(1, len(fills)), 3), 'pct_occluded': round(100.0 * occluded / max(1, n), 1),
            'cam_height_min_m': round(zmin, 2),
            'cam_speed_max_mps': round(vmax, 2), 'ang_speed_max_dps': round(wmax, 1), 'zoom_rate_max_per_s': round(zmax, 3),
            'fov_values': sorted(fovs), 'digital_zoom': len(fovs) > 1,
            'player_h_pct_median': round(100 * sorted(hpct)[len(hpct) // 2], 2) if hpct else 0,
            'player_h_pct_min_p10': round(100 * sorted(hmin)[len(hmin) // 10], 2) if hmin else 0,
            'pct_core_out_safe': round(100.0 * core_out / max(1, n), 2) if core else None}


# --------------------------------------------------------------------------------------------- solver
def _lip_envelope(vals, dts, rate):
    """smallest sequence >= vals (log space) whose step never exceeds rate*dt: widen early, tighten slowly"""
    lv = [math.log(v) for v in vals]
    for i in range(1, len(lv)):
        lv[i] = max(lv[i], lv[i - 1] - rate * dts[i - 1])
    for i in range(len(lv) - 2, -1, -1):
        lv[i] = max(lv[i], lv[i + 1] - rate * dts[i])
    return [math.exp(v) for v in lv]


def _speed_cap(xs, ys, dts, vmax):
    """target path: centred moving average, then a forward and a backward speed cap averaged (no lag one way)"""
    def sm(v):
        return [sum(v[max(0, i - 1):i + 2]) / len(v[max(0, i - 1):i + 2]) for i in range(len(v))]
    xs, ys = sm(xs), sm(ys)
    def cap(order):
        px, py = list(xs), list(ys)
        idx = list(range(len(xs))) if order > 0 else list(range(len(xs) - 1, -1, -1))
        for a, b in zip(idx, idx[1:]):
            dt = dts[min(a, b)]
            dx, dy = px[b] - px[a], py[b] - py[a]; L = math.hypot(dx, dy)
            if L > vmax * dt:
                px[b], py[b] = px[a] + dx * vmax * dt / L, py[a] + dy * vmax * dt / L
        return px, py
    fx, fy = cap(1); bx, by = cap(-1)
    return [(a + b) / 2 for a, b in zip(fx, bx)], [(a + b) / 2 for a, b in zip(fy, by)]


def _simplify(keys, tol_m=0.06, tol_d=0.015):
    """drop keys that linear interpolation of their neighbours reproduces (greedy, keeps first/last)"""
    if len(keys) <= 2:
        return keys
    out = [keys[0]]
    i = 0
    while i < len(keys) - 1:
        j = i + 1
        while j + 1 < len(keys):
            a, c = keys[i], keys[j + 1]
            ok = True
            for k in range(i + 1, j + 1):
                u = (keys[k]['at'] - a['at']) / max(1e-6, c['at'] - a['at'])
                ra, rc, rk = a['rig'], c['rig'], keys[k]['rig']
                ex = ra['target'][0] + (rc['target'][0] - ra['target'][0]) * u - rk['target'][0]
                ey = ra['target'][1] + (rc['target'][1] - ra['target'][1]) * u - rk['target'][1]
                ed = math.exp(math.log(ra['dist']) + (math.log(rc['dist']) - math.log(ra['dist'])) * u) / rk['dist'] - 1
                if math.hypot(ex, ey) > tol_m or abs(ed) > tol_d:
                    ok = False; break
            if not ok:
                break
            j += 1
        out.append(keys[j]); i = j
    return out


def solve_candidate(trk, play, spec, remap, dur, yaw, pitch, fov, aspect_key, safe_at, key_dt=0.5, vmax=1.2, zoom_rate=0.10,
                    fps=30, max_iter=10, dmax=40.0, size_target=None, core=None, action_screens=False):
    """size_target=None: v1 (every subject in the strict safe area, distance as small as that allows).
    size_target=0.06 (cine2 v2, size-aware): per key, if the smallest key player would be < size_target of the frame height, first
    allow the RELAXED margins, then keep only `core` subjects strict and stop widening at the distance that gives size_target
    (never closer than what holds the core). The repair loop then guards the core only."""
    aspect = ASPECTS[aspect_key]
    rl = roles(play, remap[0][1], remap[-1][1], action_screens)
    guard = core if size_target else spec
    t0 = remap[0][1]
    nk = max(1, int(math.ceil(dur / key_dt)))
    lts = [min(dur, i * dur / nk) for i in range(nk + 1)]
    ideal = []
    for i, lk in enumerate(lts):
        a, b = lts[max(0, i - 1)], lts[min(nk, i + 1)]
        pts = []
        tt = a
        while tt <= b + 1e-9:
            pts += [p for _, ps in subject_points(spec, trk, rl, remap_pt(remap, tt), t0) for p in ps]
            tt += 0.1
        # safe area of the strictest moment of the window (title band)
        sa = max((safe_at(a), safe_at(lk), safe_at(b)), key=lambda s: s[2])
        o = fit_orbit(pts, yaw, pitch, fov, aspect, safe=sa, z=0.6, dmin=5.0, dmax=dmax)
        if size_target:
            o = _size_aware(o, trk, play, spec, core, rl, remap, t0, a, lk, b, yaw, pitch, fov, aspect, aspect_key, sa, size_target, dmax)
        ideal.append(o)
    dts = [lts[i + 1] - lts[i] for i in range(nk)]
    bump = [1.0] * len(lts)
    for it in range(max_iter):
        d = _lip_envelope([o['dist'] * bump[i] for i, o in enumerate(ideal)], dts, zoom_rate)
        xs, ys = _speed_cap([o['target'][0] for o in ideal], [o['target'][1] for o in ideal], dts, vmax)
        dense = [{'at': round(lts[i], 3), 'rig': {'type': 'orbit', 'target': [round(xs[i], 3), round(ys[i], 3), 0.6], 'dist': round(d[i], 3),
                                                 'pitch': pitch, 'yaw': yaw, 'fov': fov}, 'ease': 'linear'} for i in range(len(lts))]
        dense[0].pop('ease')
        keys = _simplify(dense)
        if len(keys) > 1:
            keys[0].pop('ease', None)
        rep = verify(keys, remap, dur, trk, play, spec, aspect_key, safe_at, fps, core=core if size_target else None,
                     action_screens=action_screens)
        gate = rep['pct_core_out_safe'] if size_target else rep['pct_out_safe']
        if gate == 0 or it == max_iter - 1:
            return keys, rep, it + 1
        # repair: widen the keys around every failing frame (find them cheaply at 10 Hz)
        hit = set()
        for f in range(int(dur * 10)):
            lt = f / 10.0
            pt = remap_pt(remap, lt)
            o = cam_at(play, keys, lt, pt)
            x0, x1, y0, y1 = _ndc_box(safe_at(lt))
            for _, ps in subject_points(guard, trk, rl, pt, t0):
                if any((q := project(o, p, aspect))[2] <= 0 or q[0] < x0 or q[0] > x1 or q[1] < y0 or q[1] > y1 for p in ps):
                    k = min(nk - 1, int(lt / (dur / nk))); hit.update((k, k + 1)); break
        for k in hit or range(len(lts)):
            bump[k] *= 1.05
    return keys, rep, max_iter


def _size_aware(o, trk, play, spec, core, rl, remap, t0, a, lk, b, yaw, pitch, fov, aspect, aspect_key, sa, target, dmax):
    pt = remap_pt(remap, lk)
    hs = player_h(o, subject_points(spec, trk, rl, pt, t0), aspect)
    if not hs or min(hs) >= target:
        return o
    d_target = o['dist'] * min(hs) / target          # on-screen height ~ 1 / distance
    win = []
    tt = a
    while tt <= b + 1e-9:
        win.append(remap_pt(remap, tt)); tt += 0.1
    allp = [p for q in win for _, ps in subject_points(spec, trk, rl, q, t0) for p in ps]
    rx = SAFE_RELAXED[aspect_key]
    rel = (rx[0], rx[1], max(rx[2], sa[2] - (SAFE[aspect_key][2] - rx[2])), rx[3])  # a title band stays a band
    o_rel = fit_orbit(allp, yaw, pitch, fov, aspect, safe=rel, z=0.6, dmin=5.0, dmax=dmax)
    if o_rel['dist'] <= d_target:
        return o_rel
    corep = [p for q in win for _, ps in subject_points(core, trk, rl, q, t0) for p in ps]
    if not corep:
        return o_rel
    o_core = fit_orbit(corep, yaw, pitch, fov, aspect, safe=sa, z=0.6, dmin=5.0, dmax=dmax)
    D = min(o_rel['dist'], max(o_core['dist'], d_target))
    # prefer the target centred on everything (smooth path, context as visible as possible) when the core still fits there
    o_all = fit_orbit(allp, yaw, pitch, fov, aspect, safe=rel, z=0.6, dmin=D, dmax=D + 1e-6)
    x0, x1, y0, y1 = _ndc_box(sa)
    if all((q := project(o_all, p, aspect))[2] > 0 and x0 <= q[0] <= x1 and y0 <= q[1] <= y1 for p in corep):
        return o_all
    return fit_orbit(corep, yaw, pitch, fov, aspect, safe=sa, z=0.6, dmin=D, dmax=D + 1e-6)


def score(rep, family, prefer):
    """readability first (player px, fill), then calm (speed, zoom); hard gate = 0 % frames out of the safe area"""
    s = rep['player_px_mean'] * (0.6 + 0.4 * rep['fill_mean']) - 4.0 * rep['cam_speed_max_mps'] - 40 * rep['zoom_rate_max_per_s']
    s -= 1000.0 * rep['pct_out_safe'] + 0.5 * rep['pct_occluded']
    if rep['cam_height_min_m'] < 0.8:
        s -= 500.0
    return round(s, 2)


def solve(play, t0, t1, dur=None, aspect='9:16', action='kickout', subjects=None, families=None, experiments=False,
          title_until=0.0, title_top=0.25, safe=None, key_dt=0.5, vmax=1.2, zoom_rate=0.10, fps=30, verbose=False, pick='family',
          size_target=None, core='ball,handler,live', remap=None, yaws=None, action_screens=False):
    """cine2 opt-in extras (defaults = v1 behaviour): size_target (v2 size-aware, fraction of frame height for the smallest key
    player), core (subjects that stay strict in v2), remap (non-linear [[lt, pt], ...]), yaws (override the family's yaws, e.g. for
    the 180-degree rule), action_screens (screeners from per-player 'screen' actions)."""
    pj, ppath = load_play(play) if isinstance(play, str) else (play, None)
    if ppath is None:
        raise ValueError('pass a play id or path (the engine dump needs the file)')
    trk = Track(dump_frames(ppath))
    trk.play = pj
    if remap:
        dur = remap[-1][0]; t0, t1 = remap[0][1], remap[-1][1]
    dur = dur or (t1 - t0)
    remap = remap or [[0, t0], [dur, t1]]
    spec = (subjects or ACTIONS[action][0]).split(',') if isinstance(subjects or '', str) else subjects
    core_l = core.split(',') if isinstance(core, str) else core
    prefer = list(ACTIONS.get(action, ACTIONS['kickout'])[1])
    fams = families or [k for k, v in FAMILIES.items() if v['approved'] or experiments]
    safe_at = safe_fn(aspect, title_until, title_top, safe)
    table = []
    best = None
    for fam in fams:
        F = FAMILIES[fam]
        for yaw in (yaws if yaws is not None else F['yaws']):
            for pitch in F['pitches']:
                for fov in F['fovs']:
                    keys, rep, its = solve_candidate(trk, pj, spec, remap, dur, yaw, pitch, fov, aspect, safe_at, key_dt, vmax, zoom_rate, fps,
                                                     size_target=size_target, core=core_l, action_screens=action_screens)
                    if size_target:
                        # v2 never does worse than v1 of the same candidate: when the strict (v1) camera already scores better
                        # under the v2 objective (e.g. the core itself forces the width), keep it
                        k1, r1, i1 = solve_candidate(trk, pj, spec, remap, dur, yaw, pitch, fov, aspect, safe_at, key_dt, vmax, zoom_rate, fps,
                                                     action_screens=action_screens)
                        r1 = verify(k1, remap, dur, trk, pj, spec, aspect, safe_at, fps, core=core_l, action_screens=action_screens)
                        if score_v2(r1, size_target) > score_v2(rep, size_target):
                            keys, rep, its = k1, r1, i1
                    sc = score(rep, fam, prefer) if not size_target else score_v2(rep, size_target)
                    # family rule: the action's preferred approved family wins unless it cannot hold the subjects
                    # (pick='best' compares across families on the score alone)
                    gate = rep['pct_core_out_safe'] == 0 if size_target else rep['pct_out_safe'] == 0
                    rank = (gate, (len(prefer) - prefer.index(fam)) if (pick == 'family' and fam in prefer) else 0, sc)
                    row = {'mode': 'v2' if size_target else 'v1', 'family': fam, 'approved': F['approved'], 'yaw': yaw, 'pitch': pitch, 'fov': fov, 'keys': len(keys), 'iters': its,
                           'score': sc, **{k: rep[k] for k in ('pct_out_safe', 'player_px_mean', 'fill_mean', 'pct_occluded', 'cam_height_min_m', 'cam_speed_max_mps', 'zoom_rate_max_per_s', 'player_h_pct_median', 'player_h_pct_min_p10', 'pct_core_out_safe')}}
                    table.append(row)
                    if verbose:
                        print(json.dumps(row))
                    if best is None or rank > best[0]:
                        best = (rank, keys, rep, row)
    return {'keys': best[1], 'report': best[2], 'chosen': best[3], 'candidates': sorted(table, key=lambda r: -r['score']),
            'subjects': spec, 'core': core_l if size_target else None, 'roles': roles(pj, t0, t1, action_screens), 'remap': remap, 'dur': dur, 'aspect': aspect, 'action': action}


def score_v2(rep, target):
    """v2: core strict is the gate; then the smallest key player against the target, then how many frames the context leaves the
    strict safe area, then calm"""
    short = max(0.0, 100 * target - rep['player_h_pct_min_p10'])
    s = 10 * rep['player_h_pct_median'] - 40 * short - 0.6 * rep['pct_out_safe'] - 2.0 * rep['cam_speed_max_mps'] - 40 * rep['zoom_rate_max_per_s']
    s -= 1000.0 * (rep['pct_core_out_safe'] or 0) + 0.5 * rep['pct_occluded'] + 5.0 * rep['pct_out_frame']
    if rep['cam_height_min_m'] < 0.8:
        s -= 500.0
    return round(s, 2)


# --------------------------------------------------------------------------------------------- CLI
def _verify_props(a):
    P = json.load(open(a.props)); ep = P['episode']
    shot = next(s for s in ep['shots'] if s['id'] == (a.shot or ep['shots'][0]['id']))
    play = ep['plays'][shot['play']]
    pid = play['id']
    trk = Track(dump_frames(load_play(pid)[1]))
    dur = shot['remap'][-1][0]
    rep = verify(shot['camera'], shot['remap'], dur, trk, play, a.subjects.split(','), a.aspect,
                 safe_fn(a.aspect, a.title_until, a.title_top), ep.get('fps', 30))
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('solve'); s.add_argument('--play', required=True); s.add_argument('--t0', type=float, required=True)
    s.add_argument('--t1', type=float, required=True); s.add_argument('--dur', type=float); s.add_argument('--aspect', default='9:16', choices=list(ASPECTS))
    s.add_argument('--action', default='kickout', choices=list(ACTIONS)); s.add_argument('--subjects')
    s.add_argument('--families'); s.add_argument('--experiments', action='store_true')
    s.add_argument('--title-until', type=float, default=0.0); s.add_argument('--title-top', type=float, default=0.25)
    s.add_argument('--vmax', type=float, default=1.2, help='max target speed m/s'); s.add_argument('--zoom-rate', type=float, default=0.10, help='max |dlog dist|/s')
    s.add_argument('--pick', default='family', choices=['family', 'best'], help="family: action's preferred family first; best: score only")
    s.add_argument('--size-target', type=float, help='cine2 v2: min key-player height as a fraction of frame height (e.g. 0.06)')
    s.add_argument('--core', default='ball,handler,live', help='v2: subjects that stay in the strict safe area')
    s.add_argument('--out'); s.add_argument('-v', action='store_true')
    v = sub.add_parser('verify'); v.add_argument('--props', required=True); v.add_argument('--shot'); v.add_argument('--subjects', default='ball,handler,receiver,rim')
    v.add_argument('--aspect', default='9:16', choices=list(ASPECTS)); v.add_argument('--title-until', type=float, default=0.0)
    v.add_argument('--title-top', type=float, default=0.25); v.add_argument('--json')
    a = ap.parse_args()
    if a.cmd == 'solve':
        r = solve(a.play, a.t0, a.t1, a.dur, a.aspect, a.action, a.subjects, a.families.split(',') if a.families else None, a.experiments,
                  a.title_until, a.title_top, None, vmax=a.vmax, zoom_rate=a.zoom_rate, verbose=a.v, pick=a.pick,
                  size_target=a.size_target, core=a.core)
        print('chosen', json.dumps(r['chosen'])); print('verify', json.dumps(r['report']))
        if a.size_target:
            if a.out:
                json.dump(r, open(a.out, 'w'), indent=1)
            sys.exit(0 if r['report']['pct_core_out_safe'] == 0 else 1)
        if a.out:
            json.dump(r, open(a.out, 'w'), indent=1)
        sys.exit(0 if r['report']['pct_out_safe'] == 0 else 1)
    rep = _verify_props(a)
    print(json.dumps(rep, indent=1))
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    sys.exit(0 if rep['pct_out_safe'] == 0 else 1)


if __name__ == '__main__':
    main()
