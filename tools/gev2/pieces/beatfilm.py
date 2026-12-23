"""E2A Graphics Engine V2 · pieces that are cut on the music. Everything is written in BEATS of the film; frames, clip seconds, overlaps of transitions, the
stems of the music and the camera keys come out of it.

  F = Film(bpm=126, music=('music/cinematic/cine-10.mp3', [(8, 24), (32, 64), ...]))     # beats of the track that are played one after the other
  F.shot('drive', 0, 8, play='gev2-iso', time=[(0, 'drive.start'), (8, 'beat+0.3')], cam=Look(...), style='cinematic3d')
  F.layer('chapter', 0.5, 4, n='01', title='Players')
  F.write('edit.json')

A play second is a number, a mark of the play ('beat+0.3') or an event of its intelligence file ('decision-10.t0+0.1'). A camera (`Look`) says what must be in the
picture (joints of the DRAWN bodies, ball, rim, points), from which angle and how large; distance and position are solved for every frame and then averaged, so the
camera is calm and nobody types a coordinate. One segment can be shown in several worlds (`worlds=[('signatureV2', 0), ('nightGlass', 1), ...]`): play time and camera
run through all of them without a break.
"""
import json
import math
import os
import pathlib
import re
import subprocess
import sys

import numpy as np

R = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'tools/gev2'))
from anim import Anim  # noqa: E402

ANIM = pathlib.Path('/tmp/gev2/anim')
RIM = np.array([0, 1.575, 3.05])
BODY = ('head', 'top', 'toeL', 'toeR', 'heelL', 'heelR', 'wrL', 'wrR', 'elL', 'elR', 'shL', 'shR', 'knL', 'knR')
PARTS = {'body': BODY, 'core': ('top', 'toeL', 'toeR', 'heelL', 'heelR', 'shL', 'shR', 'knL', 'knR'), 'upper': ('top', 'shL', 'shR', 'elL', 'elR', 'pelvis'), 'bust': ('top', 'shL', 'shR', 'chest'), 'face': ('top', 'neck'),
         'legs': ('knL', 'knR', 'toeL', 'toeR', 'heelL', 'heelR'), 'feet': ('anL', 'anR', 'toeL', 'toeR', 'heelL', 'heelR'), 'handR': ('wrR', 'palmR'), 'handL': ('wrL', 'palmL'), 'hips': ('pelvis',), 'chest': ('chest', 'shL', 'shR')}


class Stage:
    """play, events and drawn bodies of one play"""
    _all = {}

    def __init__(self, pid, anim=None, plays=None):
        folders = [pathlib.Path(q) for q in ([plays] if plays else [R / 'template/tactical/plays', *filter(None, os.environ.get('GEV2_PLAYS', '').split(':'))])]
        plays = next((q for q in folders if (q / f'{pid}.json').exists()), folders[0])       # GEV2_PLAYS: more folders with plays (work of other branches)
        self.id = pid
        self.play = json.loads((plays / f'{pid}.json').read_text())
        f = plays / f'{pid}.intel.json'
        self.intel = json.loads(f.read_text()) if f.exists() else None
        self.file = pathlib.Path(anim or ANIM / f'{pid}.anim.json')
        self.A = Anim.load(str(self.file))
        self._j = {}

    @classmethod
    def get(cls, pid, **k):
        if pid not in cls._all:
            cls._all[pid] = cls(pid, **k)
        return cls._all[pid]

    def t(self, x):
        """number, 'mark+0.2', 'event-id.t0-0.1' -> play second"""
        if isinstance(x, (int, float)):
            return float(x)
        m = re.fullmatch(r'(.+?)\s*(?:([+-])\s*(\d*\.?\d+))?', x.strip())
        name, add = m[1], (float(m[3]) * (1 if m[2] == '+' else -1) if m[3] else 0.0)
        marks = self.play.get('marks') or {}
        if name in marks:
            return marks[name] + add
        for e in (self.intel or {}).get('events', []):
            if name in (e['id'], f"{e['id']}.t0"):
                return e['t0'] + add
            if name == f"{e['id']}.t1":
                return e['t1'] + add
        # '-' can be part of a name (screen_impact-5): try the whole text as a name with no offset
        for e in (self.intel or {}).get('events', []):
            if x.strip() in (e['id'], f"{e['id']}.t0"):
                return e['t0']
        raise KeyError(f'{self.id}: no mark or event "{x}" (marks: {", ".join(marks)})')

    def joints(self, pid):
        if pid not in self._j:
            J = self.A.joints(pid)
            up = J['head'] - J['neck']
            J['top'] = J['head'] + up / np.maximum(1e-6, np.linalg.norm(up, axis=-1, keepdims=True)) * 0.21
            self._j[pid] = J
        return self._j[pid]

    def at(self, a, t):
        """row(s) of a baked array at play seconds t (vector), linear between frames"""
        f = np.clip(np.asarray(t, float) * self.A.fps, 0, self.A.n - 1)
        i = np.minimum(f.astype(int), self.A.n - 2)
        u = (f - i)[:, None]
        return a[i] * (1 - u) + a[i + 1] * u

    def points(self, what, t):
        """what: ['O1', 'O1:face', 'ball', 'rim', [x, y, z]] -> array (frames, points, 3)"""
        out = []
        for w in what:
            if isinstance(w, str) and w == 'ball':
                out += [self.at(self.A.ball.pos, t) + np.array(d) for d in ([0.09, 0.09, 0], [-0.09, -0.09, 0], [0, 0, 0.12], [0, 0, -0.12])]
            elif isinstance(w, str) and w == 'rim':
                out += [np.tile(RIM + d, (len(t), 1)) for d in ([0.23, 0, 0], [-0.23, 0, 0])]
            elif isinstance(w, str) and w == 'board':
                out += [np.tile(np.array(d, float), (len(t), 1)) for d in ([0.9, 1.2, 2.9], [-0.9, 1.2, 2.9], [0.9, 1.2, 3.95], [-0.9, 1.2, 3.95])]
            elif isinstance(w, str):
                pid, _, part = w.partition(':')
                J = self.joints(pid)
                out += [self.at(J[j], t) for j in (PARTS.get(part or 'body') or (part,))]
            else:
                out.append(np.tile(np.array(w, float), (len(t), 1)))
        return np.stack(out, 1)


# ------------------------------------------------------------------------------------------------------------------ camera
def axes(yaw, pitch):
    y, p = np.radians(yaw), np.radians(pitch)
    b = np.stack([-np.sin(y), np.cos(y)], -1)
    d = np.stack([np.sin(p) * b[..., 0], np.sin(p) * b[..., 1], np.cos(p)], -1)
    u = np.stack([-np.cos(p) * b[..., 0], -np.cos(p) * b[..., 1], np.sin(p)], -1)
    return np.cross(-d, u), u, d        # right, up, from the target to the camera


def ease(kind, x):
    x = np.clip(x, 0, 1)
    return {'linear': x, 'inOut': np.where(x < 0.5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2), 'out': 1 - (1 - x) ** 3, 'in': x ** 3, 'soft': x * x * (3 - 2 * x)}[kind]


class Look:
    """what: essential points of the picture. yaw / pitch / fov: a number, or [(share of the segment, value), ...] (soft between them). tall / wide: share of the frame
    height / width the points may fill (the tighter one decides). at: where their middle stands (x, y of the frame, 0..1, y down). calm: seconds of the average.
    push: distance factor at the start and at the end. low: the camera stays above this height (m). hold: 0..1, how much the picture stays where it was at the start
    (1 = still camera, framed for the whole segment)."""

    def __init__(self, what, yaw=0, pitch=78, fov=34, tall=0.62, wide=0.8, at=(0.5, 0.5), calm=0.7, push=(1, 1), low=0.12, hold=0.0, roll=0, ease='linear', shake=0.0, lead=0.0):
        self.__dict__.update({k: v for k, v in locals().items() if k != 'self'})

    @staticmethod
    def _curve(v, x):
        if isinstance(v, (int, float)):
            return np.full(len(x), float(v))
        if isinstance(v, tuple) and len(v) == 2 and not isinstance(v[0], (tuple, list)):
            return v[0] + (v[1] - v[0]) * x
        k = np.array([p[0] for p in v], float)
        y = np.array([p[1] for p in v], float)
        i = np.clip(np.searchsorted(k, x, 'right') - 1, 0, len(k) - 2)
        return y[i] + (y[i + 1] - y[i]) * ease('inOut', (x - k[i]) / np.maximum(1e-6, k[i + 1] - k[i]))

    def solve(self, S, sec, t_of, asp=9 / 16):
        """sec: film seconds of the frames wanted; t_of(film seconds) -> play seconds. Returns one orbit per frame"""
        dt, pad = 1 / 30, max(0.0, self.calm)
        n0 = int(math.ceil(pad / dt))
        s = np.concatenate([sec[0] - dt * np.arange(n0, 0, -1), sec, sec[-1] + dt * np.arange(1, n0 + 1)])
        x = (s - sec[0]) / max(1e-6, sec[-1] - sec[0])
        xe = np.clip(x, 0, 1) if self.ease == 'linear' else ease(self.ease, x)
        what = self.what if isinstance(self.what, list) else [self.what]
        P = S.points(what, np.clip(t_of(s + self.lead), 0, S.A.duration))
        yaw, pitch, fov = (self._curve(v, xe if self.ease != 'linear' else x) for v in (self.yaw, self.pitch, self.fov))
        if self.hold:
            m = (s >= sec[0] - 1e-6) & (s <= sec[-1] + 1e-6)
            Q = P[m][:: max(1, m.sum() // 12)].reshape(1, -1, 3)
            still = np.repeat(Q, len(s), 0)
        T, tx, ty = np.tan(np.radians(fov) / 2), self._curve(self.at[0], x), self._curve(self.at[1], x)

        def fit(P):
            """smallest distance at which all points fit, their middle standing at `at`"""
            r, u, d = axes(yaw, pitch)
            c0 = P.mean(1)

            def place(dist):
                tgt = c0.copy()
                for _ in range(7):
                    v = P - (tgt + dist[:, None] * d)[:, None]
                    z = -(v * d[:, None]).sum(-1)
                    ok = z.min(1) > 0.45
                    zz = np.maximum(0.45, z)
                    X, Y = (v * r[:, None]).sum(-1) / (zz * (T * asp)[:, None]), (v * u[:, None]).sum(-1) / (zz * T[:, None])
                    cx, cy = (X.max(1) + X.min(1)) / 2 - (2 * tx - 1), (Y.max(1) + Y.min(1)) / 2 - (1 - 2 * ty)
                    zc = 1 / (0.5 / np.take_along_axis(zz, X.argmax(1)[:, None], 1)[:, 0] + 0.5 / np.take_along_axis(zz, X.argmin(1)[:, None], 1)[:, 0])
                    zd = 1 / (0.5 / np.take_along_axis(zz, Y.argmax(1)[:, None], 1)[:, 0] + 0.5 / np.take_along_axis(zz, Y.argmin(1)[:, None], 1)[:, 0])
                    tgt = tgt + r * (cx * zc * T * asp)[:, None] + u * (cy * zd * T)[:, None]
                k = np.maximum((Y.max(1) - Y.min(1)) / 2 / self.tall, (X.max(1) - X.min(1)) / 2 / self.wide)
                return tgt, np.where(ok, k, 99.0)
            lo, hi = np.full(len(s), 0.3), np.full(len(s), 45.0)
            for _ in range(26):
                m = np.sqrt(lo * hi)
                _, k = place(m)
                lo, hi = np.where(k > 1, m, lo), np.where(k > 1, hi, m)
            return place(hi)[0], hi
        tgt, dist = fit(P)
        if self.hold:
            a, b = fit(still)
            tgt, dist = tgt * (1 - self.hold) + a * self.hold, dist * (1 - self.hold) + b * self.hold
        if n0:
            w = np.hanning(2 * n0 + 1)
            w /= w.sum()
            tgt = np.stack([np.convolve(tgt[:, i], w, 'same') for i in range(3)], 1)
            dist = np.exp(np.convolve(np.log(dist), w, 'same'))
        dist = dist * self._curve(tuple(self.push), x)
        tgt, dist, yaw, pitch, fov = (q[n0:len(s) - n0] for q in (tgt, dist, yaw, pitch, fov))
        if self.shake:                      # the hand of an operator: hundredths of a degree, a pure function of time
            q = sec * 2 * np.pi
            yaw = yaw + self.shake * (0.11 * np.sin(0.83 * q + 0.4) + 0.05 * np.sin(1.9 * q + 1.7))
            pitch = pitch + self.shake * (0.08 * np.sin(0.61 * q + 2.1) + 0.04 * np.sin(1.63 * q))
        _, _, d = axes(yaw, pitch)
        z = tgt[:, 2] + dist * d[:, 2]
        lift = np.maximum(0, self.low - z)  # never under the floor
        tgt = tgt + np.stack([0 * lift, 0 * lift, lift], 1)
        return [{'type': 'orbit', 'target': [round(float(q), 4) for q in a], 'dist': round(float(b), 4), 'pitch': round(float(p), 3), 'yaw': round(float(y), 3), 'fov': round(float(f), 3),
                 **({'roll': round(float(self.roll), 3)} if self.roll else {})} for a, b, p, y, f in zip(tgt, dist, pitch, yaw, fov)]


def blend(a, b, b0, b1, bpm=126):
    """camera a until film beat b0, camera b from beat b1, a soft hand-over between them (one move, no cut); a and b can be blends themselves"""
    def cam(S, sec, t_of):
        A, B = (q.solve(S, sec, t_of) if isinstance(q, Look) else q(S, sec, t_of) for q in (a, b))
        out = []
        for s, p, q in zip(sec, A, B):
            u = min(1.0, max(0.0, (s * bpm / 60 - b0) / (b1 - b0)))
            u = u * u * u * (u * (6 * u - 15) + 10)
            out.append({'type': 'orbit', 'target': [round(x + (y - x) * u, 4) for x, y in zip(p['target'], q['target'])], 'dist': round(p['dist'] * (q['dist'] / p['dist']) ** u, 4), **{k: round(p[k] + (q[k] - p[k]) * u, 3) for k in ('pitch', 'yaw', 'fov')}})
        return out
    return cam


def look_from(pos, target, fov):
    """camera place and point it looks at -> orbit"""
    v = np.asarray(pos, float) - np.asarray(target, float)
    d = float(np.linalg.norm(v))
    return {'type': 'orbit', 'target': [round(float(q), 4) for q in target], 'dist': round(d, 4), 'pitch': round(math.degrees(math.acos(v[2] / d)), 3), 'yaw': round(math.degrees(math.atan2(-v[0], v[1])), 3), 'fov': fov}


def ride(to, back=2.0, side=0.9, up=0.35, ahead=0.55, fov=50, calm=0.25):
    """the camera flies WITH a pass: `back` metres behind the ball, `side` beside its line, looking past the ball at the receiver (`ahead`: 0 = ball, 1 = his chest)"""
    def cam(S, sec, t_of):
        pad = int(round(calm * 30))
        s = np.concatenate([sec[0] - np.arange(pad, 0, -1) / 30, sec, sec[-1] + np.arange(1, pad + 1) / 30])
        t = np.clip(t_of(s), 0, S.A.duration)
        ball, chest = S.at(S.A.ball.pos, t), S.points([f'{to}:chest'], t).mean(1)
        way = np.array([*(ball[-pad - 1] - ball[pad])[:2], 0.0])
        way /= max(1e-6, np.linalg.norm(way))
        k = np.hanning(2 * pad + 1) / np.hanning(2 * pad + 1).sum()
        calmed = np.stack([np.convolve(np.pad(q, pad, 'edge'), k, 'valid') for q in ball.T], 1)
        pos = calmed - way * back + np.array([-way[1], way[0], 0]) * side + np.array([0, 0, up])
        aim = calmed + (chest - calmed) * ahead
        return [look_from(a, b, fov) for a, b in list(zip(pos, aim))[pad:len(s) - pad]]
    return cam


def project(o, p, asp=9 / 16):
    """orbit + point -> (x, y, depth), 0..1 of the frame, y down"""
    r, u, d = axes(np.float64(o['yaw']), np.float64(o['pitch']))
    v = np.asarray(p, float) - (np.array(o['target']) + o['dist'] * d)
    z, T = -(v @ d), math.tan(math.radians(o['fov']) / 2)
    return 0.5 + (v @ r) / (z * T * asp) / 2, 0.5 - (v @ u) / (z * T) / 2, z


# ------------------------------------------------------------------------------------------------------------------ film
class Film:
    def __init__(self, bpm=120, fps=30, music=None, tail=1.2, fmt='reel', tier='PRODUCTION'):
        self.bpm, self.fps, self.music, self.tail, self.fmt, self.tier = bpm, fps, music, tail, fmt, tier
        self.segs, self.layers, self.stems, self.fx_requests = [], [], [], []

    def f(self, beat):
        return int(round(beat * 60 / self.bpm * self.fps))

    def s(self, beat):
        return beat * 60 / self.bpm

    def shot(self, name, b0, b1, play=None, time=None, cam=None, cut=None, worlds=None, effects=(), still=None, **spec):
        """cut: transition INTO this segment: 'goldSweep' or {'type', 'frames', 'args'}; its middle lies on beat b0"""
        self.segs.append(dict(name=name, b0=b0, b1=b1, play=play, time=time, cam=cam, cut=cut, worlds=worlds, effects=list(effects), still=still, spec=spec))
        return self.segs[-1]

    def layer(self, type_, b0, b1=None, shot=None, **args):
        self.layers.append((type_, b0, b1, shot, args))

    def sound(self, src, beat, gain, anchor='peak', **k):
        """effect of the library (template/public/sfx/e2a): its loudest moment falls on the beat ('peak'), or second `anchor` of the file, or its end ('end')"""
        f = R / 'template/public/sfx/e2a' / src
        if isinstance(anchor, str):
            x = np.abs(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32))
            e = np.convolve(x, np.ones(80) / 80, 'same')
            anchor = float(np.argmax(e)) / 8000 if anchor == 'peak' else len(x) / 8000
        self.stems.append({'src': str(f.relative_to(R)), 'at': round(max(0.0, self.s(beat) - anchor), 4), 'from': round(max(0.0, anchor - self.s(beat)), 4), 'gainDb': gain, 'fadeIn': 0.0, 'fadeOut': 0.02, 'loop': False, **k})

    def _time(self, S, seg):
        keys = [(self.s(b), S.t(t)) for b, t in seg['time']]
        xs, ys = np.array([k[0] for k in keys]), np.array([k[1] for k in keys])

        def g(s):
            s = np.asarray(s, float)
            y = np.array([pchip(xs, ys, v) for v in s])
            return y
        return keys, g

    def build(self):
        shots, cuts, info = [], [], []
        order = sorted(self.segs, key=lambda q: q['b0'])
        parts = []                      # (segment, style or None, beat in, beat out, transition into it)
        for g in order:
            w = g['worlds'] or [(None, 0)]
            for i, (st, b) in enumerate(w):
                parts.append([g, st, g['b0'] + b, g['b0'] + w[i + 1][1] if i + 1 < len(w) else g['b1'], g['cut'] if i == 0 else None, i])
        end = max(p[3] for p in parts)
        for a, b in zip(parts, parts[1:]):
            if abs(a[3] - b[2]) > 1e-6:
                raise ValueError(f"hole or overlap between {a[0]['name']} (ends at beat {a[3]}) and {b[0]['name']} (starts at {b[2]})")
        frames = json.loads(json.dumps(TRANSITION_FRAMES))
        names = {}
        for i, (g, st, b0, b1, cut, k) in enumerate(parts):
            nxt = parts[i + 1][4] if i + 1 < len(parts) else None
            trans = lambda c: 0 if not c or c == 'cut' else (c.get('frames') if isinstance(c, dict) and c.get('frames') else frames[c if isinstance(c, str) else c['type']])
            n0, n1 = trans(cut), trans(nxt)
            f0, f1 = self.f(b0) - n0 // 2, self.f(b1) + (n1 - n1 // 2)
            if i == 0:
                f0 = 0
            if i + 1 == len(parts):
                f1 = self.f(end) + int(round(self.tail * self.fps))
            spec = {'duration': round((f1 - f0) / self.fps, 6)}
            if g['play']:
                S = Stage.get(g['play'])
                keys, t_of = self._time(S, g)
                sec = np.arange(f0, f1 + 1) / self.fps
                seg_sec = np.arange(self.f(g['b0']), self.f(g['b1']) + 1) / self.fps
                full = np.concatenate([np.arange(f0, seg_sec[0] * self.fps - 0.5) / self.fps, seg_sec, np.arange(seg_sec[-1] * self.fps + 1, f1 + 0.5) / self.fps]) if (f0 / self.fps < seg_sec[0] or f1 / self.fps > seg_sec[-1]) else seg_sec
                full = np.unique(np.round(full * self.fps).astype(int)) / self.fps
                if isinstance(g['cam'], dict):          # finished camera keys: {'keys': [...], 'zero': film second of their second 0}
                    spec['camera'] = [{**q, 'at': round(q['at'] + g['cam']['zero'] - f0 / self.fps, 5)} for q in g['cam']['keys']]
                elif g['cam'] is not None:
                    if 'orbits' not in g or g['orbits'][0][0] > sec[0] + 1e-6 or g['orbits'][0][-1] < sec[-1] - 1e-6:
                        g['orbits'] = (full, g['cam'].solve(S, full, t_of) if isinstance(g['cam'], Look) else g['cam'](S, full, t_of))
                    at = {int(round(q * self.fps)): o for q, o in zip(*g['orbits'])}
                    spec['camera'] = [{'at': round((fr - f0) / self.fps, 5), 'ease': 'linear', 'rig': at[fr]} for fr in range(f0, f1 + 1)]
                # the time map in seconds of this shot; the curve is sampled, because its keys can lie outside of the shot
                tk = np.unique(np.concatenate([np.linspace(f0, f1, max(2, int((f1 - f0) / 4) + 1)), [q * self.fps for q, _ in keys if f0 < q * self.fps < f1]]))
                spec['time'] = [[round((x - f0) / self.fps, 5), round(float(y), 5)] for x, y in zip(tk, t_of(tk / self.fps))]
                for j in range(1, len(spec['time'])):
                    spec['time'][j][1] = max(spec['time'][j][1], spec['time'][j - 1][1])
                spec.update(anim=f'gev2/anim/{S.file.name}', play=S.play, **({'intel': S.intel} if S.intel else {}))
                info.append((g, f0, f1, S, t_of))
            else:
                spec.update(anim='gev2/anim/gev2-spain.anim.json', camera=[{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 5, 1], 'dist': 14, 'pitch': 60, 'yaw': 0, 'fov': 40}}])
                info.append((g, f0, f1, None, None))
            add = json.loads(json.dumps(g['spec']))
            if 'judge' in add:                      # what the camera checker has to know about this shot (cam/check.ts: role, why, essential, allow)
                add['cam'] = add.pop('judge')
            over = add.pop('per_world', {}).get(st) if st else None
            spec.update(add)
            if st:
                spec['style'] = st
            if over:
                spec['overrides'] = merge(spec.get('overrides') or {}, over)
            if g['still']:
                spec['still'] = g['still'] if isinstance(g['still'], str) else g['still']['src']
                if isinstance(g['still'], dict):
                    spec.update({q: v for q, v in g['still'].items() if q != 'src'})
            conv = lambda b, f0=f0: round(self.s(b) - f0 / self.fps, 4)
            for key in ('house', 'focus'):          # `at` is written in beats of the film
                if isinstance(spec.get(key), list):
                    spec[key] = [{**q, 'at': conv(g['b0'] + q['at'])} for q in spec[key]]
            for key in ('floor', 'fx', 'labels', 'calm'):
                L = []
                for q in spec.get(key) or []:
                    q = dict(q)
                    if 'beats' in q:
                        q['clip'] = [conv(g['b0'] + q['beats'][0]), conv(g['b0'] + q['beats'][1])]
                        del q['beats']
                    a = q.get('args')
                    if a and 'fromBeat' in a:
                        a['from'] = conv(g['b0'] + a.pop('fromBeat'))
                    if a and 'toBeat' in a:
                        a['to'] = conv(g['b0'] + a.pop('toBeat'))
                    if a and 'everyBeat' in a:
                        a['every'] = round(self.s(a.pop('everyBeat')), 4)
                    if a and 'gleamBeat' in a:
                        a['gleamAt'] = conv(g['b0'] + a.pop('gleamBeat'))
                    L.append(q)
                if L:
                    spec[key] = L
            for e in g['effects']:
                b = e['beats']
                self.fx_requests.append({'shot': len(shots), 'play': g['play'], 'effect': e['effect'], 'event': e.get('event'), 'clip': [max(0.0, conv(g['b0'] + b[0])), conv(g['b0'] + b[1])], 'frozen': bool(e.get('frozen')), 'words': e.get('words', True),
                                         **({'args': e['args']} if 'args' in e else {}), **({'calm': e['calm']} if 'calm' in e else {})})
            spec['id'] = g['name'] + (f'-{st}' if st else '')
            if cut and cut != 'cut' and i:
                c = {'type': cut} if isinstance(cut, str) else dict(cut)
                cuts.append({'after': i - 1, **c, 'frames': n0})
            names.setdefault(g['name'], len(shots))
            shots.append(spec)
        self._effects(shots)
        L = []
        for type_, b0, b1, shot, a in self.layers:
            a = json.loads(json.dumps(a))
            for q in a.get('cues', []):
                if 'b0' in q:
                    q['t0'], q['t1'] = round(self.s(q.pop('b0')), 3), round(self.s(q.pop('b1')), 3)
            L.append({'type': type_, 't0': round(self.s(b0), 4), **({'t1': round(self.s(b1), 4)} if b1 is not None else {}), **({'shot': names[shot]} if shot else {}), 'args': a})
        total = self.f(end) + int(round(self.tail * self.fps))
        E = {'format': self.fmt, 'fps': self.fps, 'tier': self.tier, 'shots': shots, 'cuts': cuts, 'layers': L}
        if self.music:
            E['audio'] = self._music(total / self.fps) + self.stems
        self.info = info
        return E

    def _music(self, total):
        """bars of the track one after the other; a join lies 8 ms before the beat, so the stroke of the next bar covers it"""
        src, parts = self.music[0], self.music[1]
        gain, out, at = (self.music[2] if len(self.music) > 2 else 0), [], 0.0
        for i, (a, b) in enumerate(parts):
            pre, last = (0.008 if i else 0.0), i + 1 == len(parts)
            out.append({'src': src, 'from': round(self.s(a) - pre, 4), 'at': round(at - pre, 4), 'gainDb': gain, 'fadeIn': 0.006 if i else 0.02, **({'fadeOut': 0.35} if last else {'dur': round(self.s(b - a) + pre + 0.004, 4), 'fadeOut': 0.010})})
            at += self.s(b - a)
        return out

    def _effects(self, shots):
        """effects of the catalogue, built from the events of the intelligence file (vfx/catalogue.ts)"""
        if not self.fx_requests:
            return
        need = sorted({q['play'] for q in self.fx_requests})
        job = {'plays': {p: {'play': Stage.get(p).play, 'intel': Stage.get(p).intel} for p in need}, 'ask': self.fx_requests}
        r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', '../tools/gev2/pieces/effects.mts'], input=json.dumps(job), cwd=R / 'template', capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr[-3000:])
        for q, items in zip(self.fx_requests, json.loads(r.stdout)):
            for k, v in items.items():
                if v:
                    shots[q['shot']].setdefault(k, []).extend(v)

    def write(self, path):
        E = self.build()
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(path).write_text(json.dumps(E))
        n = self.f(max(g['b1'] for g in self.segs)) + int(round(self.tail * self.fps))
        print(f"{path}: {len(E['shots'])} shots, {n} frames, {n / self.fps:.2f} s, {len(E['layers'])} layers")
        return E


def merge(a, b):
    o = dict(a)
    for k, v in b.items():
        o[k] = merge(o[k], v) if isinstance(v, dict) and isinstance(o.get(k), dict) else v
    return o


def pchip(xs, ys, x):
    """monotone cubic through the keys (the curve of timeAt() in World.ts), straight on beyond the ends"""
    n = len(xs)
    if n == 1:
        return ys[0] + (x - xs[0])
    d = np.diff(ys) / np.maximum(1e-9, np.diff(xs))
    if x <= xs[0]:
        return ys[0] + (x - xs[0]) * d[0]
    if x >= xs[-1]:
        return ys[-1] + (x - xs[-1]) * d[-1]
    m = np.empty(n)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        m[i] = 0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    i = int(np.searchsorted(xs, x, 'right') - 1)
    i = min(i, n - 2)
    h = xs[i + 1] - xs[i]
    u = (x - xs[i]) / h
    return ys[i] * (2 * u ** 3 - 3 * u ** 2 + 1) + m[i] * h * (u ** 3 - 2 * u ** 2 + u) + ys[i + 1] * (3 * u ** 2 - 2 * u ** 3) + m[i + 1] * h * (u ** 3 - u ** 2)


TRANSITION_FRAMES = {m[1]: int(m[2]) for m in re.finditer(r'^  (\w+): \{frames: (\d+)', (R / 'template/src/gev2/edit/transitions.ts').read_text(), re.M)}
