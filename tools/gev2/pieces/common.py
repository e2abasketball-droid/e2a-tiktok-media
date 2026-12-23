"""Helpers shared by the pieces of tools/gev2/pieces/: a play with its marks and events, time maps through musical beats, the camera solver, sheets.
Additive file: every piece may add a function here, nobody changes what another piece uses. Pure functions of the play files, no random numbers."""
import array
import base64
import functools
import json
import math
import os
import pathlib
import subprocess

R = pathlib.Path(__file__).resolve().parents[3]
PLAYS = R / 'template/tactical/plays'
MUSIC = R / 'music/cinematic/library.json'


class Play:
    """Play JSON + tactical intelligence. Everything a piece needs to know is asked here, never typed: events, marks, ball flights, positions."""

    def __init__(self, pid):
        self.id = pid
        self.raw = json.loads((PLAYS / f'{pid}.json').read_text())
        self.intel = json.loads((PLAYS / f'{pid}.intel.json').read_text())
        self.events = self.intel['events']
        self.marks = self.raw.get('marks', {})
        self.gev2 = self.raw.get('gev2', {})
        self.anim = f'gev2/anim/{pid}.anim.json'
        self.duration = self.raw['duration']
        self.flights = [{**b, 'from': b.get('from', b.get('player'))} for b in self.raw['ball'] if b['type'] in ('pass', 'shot', 'layup')]

    def event(self, eid):
        return next(e for e in self.events if e['id'] == eid)

    def at(self, pid, t):
        """authored position of a player at play second t (m)"""
        k = self.raw['tracks'][pid]
        i = max(0, min(len(k) - 2, sum(1 for q in k if q[0] <= t) - 1))
        a, b = k[i], k[i + 1]
        u = min(1.0, max(0.0, (t - a[0]) / max(1e-6, b[0] - a[0])))
        return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)

    def holder(self, t):
        """who has the ball at play second t (the passer while it is in the air)"""
        for b in self.raw['ball']:
            if b['type'] == 'hold' and t <= b['to']:
                return b['player']
            if b['type'] != 'hold' and t < b['t1']:
                return b.get('from', b.get('player'))
        return self.finish['from'] if self.finish else None

    def grounded(self, t):
        """t, or the moment before the pass that is in the air at t: a cut never hides a pass"""
        return next((round(f['t0'] - 0.03, 3) for f in self.flights if f['type'] == 'pass' and f['t0'] - 0.03 < t < f['t1'] + 0.02), t)

    def close(self, who, t, reach=7.0):
        """the first two players, and the others only while they stand within `reach` metres of them: one far player makes everybody small"""
        who = list(dict.fromkeys(x for x in who if x))
        return who[:2] + [x for x in who[2:] if all(math.dist(self.at(x, t), self.at(q, t)) <= reach for q in who[:2])]

    @property
    def finish(self):
        return next((f for f in reversed(self.flights) if f['type'] != 'pass'), None)

    @functools.cached_property
    def path(self):
        """(frames per second, height of the ball per frame) of the baked animation; None without an animation file"""
        f = pathlib.Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')) / f'{self.id}.anim.json'
        if not f.exists():
            return None
        d = json.loads(f.read_text())
        return d['fps'], array.array('f', base64.b64decode(d['ball']['pos']))[2::3]

    @functools.cached_property
    def made(self):
        """play second at which the last shot really falls through the ring in the baked animation (the ball work times a flight by its physics, up to 0.15 s off the mark of the
        play file); without an animation file: the mark"""
        m = self.marks.get('finish.make', self.marks.get('shot.make', self.finish['t1']))
        if not self.path:
            return m
        fps, q = self.path
        down = [i + (q[i] - 3.05) / (q[i] - q[i + 1]) for i in range(int((m - 0.3) * fps), min(len(q) - 1, int((m + 0.4) * fps))) if q[i] >= 3.05 > q[i + 1]]
        return round(down[0] / fps, 3) if down else m

    def arc(self, f):
        """`peak` for the pass arc of vfx, so that a flat pass is not drawn like a lob: the curve tops out where the ball really does. A pass the play itself calls overhead keeps the
        high arc of the effect ({}), as does a pass without an animation file"""
        if not f or f.get('style') == 'overhead' or not self.path:
            return {}
        fps, q = self.path
        top = max(q[int(f['t0'] * fps):int(f['t1'] * fps) + 1])
        return {'peak': round(max(0.2, 2 * (top - 1.65)), 2)}      # the curve of passArc (hands at 1.5 and 1.7 m) tops out at 1.65 m + peak / 2

    @functools.cached_property
    def ball(self):
        """(frames per second, x y z of the ball per frame) of the baked animation; None without an animation file"""
        f = pathlib.Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')) / f'{self.id}.anim.json'
        if not f.exists():
            return None
        d = json.loads(f.read_text())
        return d['fps'], array.array('f', base64.b64decode(d['ball']['pos']))

    def ball_at(self, t):
        """where the ball really is at play second t (m), None without an animation file"""
        if not self.ball:
            return None
        fps, q = self.ball
        x = max(0.0, min(len(q) / 3 - 1.001, t * fps))
        i, u = int(x), x - int(x)
        return [round(q[3 * i + k] + (q[3 * i + 3 + k] - q[3 * i + k]) * u, 3) for k in range(3)]

    def real_arc(self, f):
        """`from`, `to` and `peak` for the pass arc of vfx, so that the curve IS the way of the ball in the baked animation: point of release, point of the catch, height half way
        (a thrown ball flies a parabola, and so does the curve). {} without an animation file"""
        if not f or not self.ball:
            return {}
        a, m, b = (self.ball_at(t) for t in (f['t0'] + 0.02, (f['t0'] + f['t1']) / 2, f['t1'] - 0.02))
        return {'from': a, 'to': b, 'peak': round(2 * m[2] - (a[2] + b[2]) / 2 - max(a[2], b[2]), 3)}

    @property
    def last_pass(self):
        f = self.finish
        return next((p for p in reversed(self.flights) if p['type'] == 'pass' and (not f or p['t1'] <= f['t0'] + 0.01)), None)

    def decision(self):
        """the read of the piece: the last decision of the man who throws the last pass, else of the man who finishes"""
        p, f = self.last_pass, self.finish
        who = p['from'] if p else f['from']
        end = p['t0'] if p else f['t0']
        d = [e for e in self.events if e['type'] == 'decision' and e['players'][0] == who and e['t0'] < end + 0.05]
        return d[-1] if d else None

    def read(self):
        """`decision()`; when the intelligence names no decision of the passer (he throws before a second option is there), the pass itself: one option, the one he takes"""
        d, f = self.decision(), self.last_pass
        if d or not f:
            return d
        take = f"pass {f['to']}"
        return {'id': None, 'type': 'decision', 't0': round(f['t0'] - 0.1, 3), 't1': f['t0'], 'players': [f['from']], 'text': f"{f['from']} reads: {take}",
                'geometry': {'at': [round(v, 2) for v in self.at(f['from'], f['t0'])], 'taken': take, 'options': [{'option': take, 'value': 0.6, 'why': 'overhead pass' if f.get('style') == 'overhead' else 'pass'}]}}

    def option_name(self, d):
        """what the option he takes is called on the floor: the rule of `optionName` in vfx/catalogue.ts (where the pass is caught, never a guess)"""
        g, who = d['geometry'], d['players'][0]
        o = next(q for q in g['options'] if q['option'] == g['taken'])
        if not o['option'].startswith('pass '):
            return o['option'].upper()
        to = o['option'][5:]
        f = next((f for f in self.flights if f['type'] == 'pass' and f['from'] == who and f['to'] == to and f['t0'] >= d['t0'] - 0.1), None)
        x, y = self.at(to, f['t1'] if f else d['t0'])
        if math.hypot(x, y - 1.575) < 4.6 and abs(x) < 3.4:
            return 'LOB' if 'overhead' in o.get('why', '') else 'INSIDE'
        if abs(x) > 5.6 and y < 3.4:
            return 'CORNER'
        return 'WING' if abs(x) > 3.2 else 'TOP' if y > 7 else 'INSIDE'

    def options(self, d, most=3, real=0.25, reach=9.0):
        """the options of a decision worth a name on the floor: the one he takes, and the strongest others with a real chance. A receiver farther than `reach` metres from the
        rest of the picture would make everybody small, so he is left out. Returns (options for the effect, receivers in the picture)"""
        raw = sorted(d['geometry']['options'], key=lambda o: (o['option'] != d['geometry']['taken'], -o['value']))
        who, out, t = [d['players'][0]], [], d['t0']
        for o in raw:
            r = o['option'][5:] if o['option'].startswith('pass ') else None
            far = r and any(math.dist(self.at(r, t), self.at(w, t)) > reach for w in who)
            if out and (len(out) == most or o['value'] < real or far):
                continue
            out.append(o)
            who += [r] if r else []
        return out, who[1:]

    def special(self):
        """the contact the play is named after: the best screen that is not the first ball screen"""
        c = [e for e in self.events if e['type'] == 'screen_impact']
        return max(c, key=lambda e: (e.get('kind') not in ('ball', None), e['score'])) if c else None

    def causes(self, before, n=2, gap=0.45):
        """the n contacts and advantages that lead to the read, in play order: screens first, then who is beaten, then who helps"""
        w = {'screen_impact': 1.4, 'advantage': 1.0, 'help_commit': 0.9, 'superiority': 0.8, 'closeout': 0.75, 'double_team': 0.6}
        c = sorted((e for e in self.events if e['type'] in w and e['t0'] < before - 0.3), key=lambda e: -w[e['type']] * (0.5 + 0.5 * e['score']))
        when = lambda e: e['t0'] + (0.35 * (e['t1'] - e['t0']) if e['type'] == 'help_commit' else 0)   # a help is seen when the helper is on his way
        out = []
        for e in c:
            if len(out) < n and all(abs(when(e) - when(q)) >= gap for q in out):
                out.append(e)
        return sorted(out, key=lambda e: e['t0'])


def writes_at(e):
    """camera parameter for effects that write a word on the floor: that place has to stay in the picture ({} for all others)"""
    if e['type'] != 'superiority':
        return {}
    p = list(e['geometry']['attackers'].values())
    x, y = sum(q[0] for q in p) / len(p), min(11, max(q[1] for q in p) + 1.3)
    return {'points': [[round(x - 1.1, 2), round(y, 2), 0], [round(x + 1.1, 2), round(y, 2), 0]]}


def keys(*p):
    """time map through (clip second, play second) pairs; the renderer runs a smooth monotone curve through them"""
    return [[round(c, 3), round(t, 3)] for c, t in p]


def bpm_of(track):
    t = next(x for x in json.loads(MUSIC.read_text())['tracks'] if x['id'] == track)
    return t


def sound(name, at, under=-8.0, music=-14.0):
    """one sound of the E2A Sound Design Library as an audio track of an edit: its onset (or its peak, for a whoosh) falls on second `at`, its loudest 100 ms lie `under` dB
    below the music. Quiet on purpose, five in a reel at most, never two of a kind in a row that could sound like a dribble"""
    lib = json.loads((R / 'template/public/sfx/e2a/library.json').read_text())
    x = next(q for q in lib['sounds'] if q['id'] == name)
    lead = x['measured']['peak_at_s'] if x['default_anchor'] == 'peak' else 0.0
    return {'src': f"template/public/sfx/e2a/{x['file']}", 'from': 0, 'at': round(at - lead, 3), 'gainDb': round(music + under - x['measured']['k_loud_db'], 1), 'fadeIn': 0.002, 'fadeOut': 0.03}


def node(*args):
    """camera command line (template/scripts/gev2-cam.mts)"""
    r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts', *map(str, args)], cwd=R / 'template', capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': '1'})
    if r.returncode and args[0] != 'check':
        raise SystemExit(r.stderr[-3000:] or r.stdout[-3000:])
    return r.stdout


def write(piece, out):
    """plan with presets and effect names -> edit JSON with cameras and graphics (`gev2-cam.mts fill`), then the camera validator"""
    out = pathlib.Path(out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    plan = out.with_suffix('.plan.json')
    plan.write_text(json.dumps(piece))
    print(node('fill', plan, out).rstrip())
    return out


CLOCK = [(x, 0.9, z) for x in (-0.33, 0.33) for z in (4.17, 4.67)]      # corners of the shot clock over the basket (Arena.tsx)


def seen(rig, q, aspect=9 / 16):
    """where a point of the hall (m) lies in the picture of an orbit camera: shares from the left and from the top edge; None behind the camera"""
    yaw, pitch, half = math.radians(rig['yaw']), math.radians(rig['pitch']), math.tan(math.radians(rig['fov'] / 2))
    look = (math.sin(yaw) * math.sin(pitch), -math.cos(yaw) * math.sin(pitch), -math.cos(pitch))
    right = (look[1], -look[0], 0.0)
    n = math.hypot(*right)
    right = [c / n for c in right]
    up = (right[1] * look[2], -right[0] * look[2], right[0] * look[1] - right[1] * look[0])
    d = [a - b + rig['dist'] * c for a, b, c in zip(q, rig['target'], look)]
    deep, u, v = (sum(a * b for a, b in zip(d, e)) for e in (look, right, up))
    return None if deep < 0.1 else (0.5 + u / deep / half / aspect / 2, 0.5 - v / deep / half / 2)


def clock_whole(E, most=0.12):
    """a shot whose upper edge cuts through the shot clock from beginning to end looks like a mistake: the lens gets longer, 1 % at a time, until the clock is outside. The players get larger, the
    middle of the picture stays. Says what it changed"""
    said = []
    for i, s in enumerate(E['shots']):
        rigs = [k['rig'] for k in s.get('camera', []) if k['rig'].get('type') == 'orbit' and isinstance(k['rig']['target'], list)]

        def cut(k):
            """shares of the keys in which the edge goes through the clock, with a lens that is k longer"""
            n = 0
            for r in rigs:
                c = [seen({**r, 'fov': 2 * math.degrees(math.atan(math.tan(math.radians(r['fov'] / 2)) * (1 - k)))}, q) for q in CLOCK]
                if all(c) and max(x for x, _ in c) > 0 and min(x for x, _ in c) < 1:
                    n += min(y for _, y in c) < 0 < max(y for _, y in c)
            return n / max(1, len(rigs))
        if s.get('still') or cut(0) < 1:
            continue
        k = next((q / 100 for q in range(1, round(most * 100) + 1) if not cut(q / 100)), None)
        if k:
            for r in rigs:
                r['fov'] = round(2 * math.degrees(math.atan(math.tan(math.radians(r['fov'] / 2)) * (1 - k))), 3)
        said.append(f'shot {i}: the edge cut the shot clock, ' + (f'lens {k:.0%} longer' if k else f'more than {most:.0%} would be needed, left alone'))
    return said


def clock_lift(E, most=0.03, air=0.008, ease=0.5):
    """the other case: for a while the edge takes a thin slice (up to `most` of the height) off a clock that is whole before and after. The camera looks up by what is missing, eased over `ease`
    seconds, so nobody sees a correction. A clock that travels out of the picture is left alone. Says what it changed"""
    said = []
    for i, s in enumerate(E['shots']):
        ks = [k for k in s.get('camera', []) if k['rig'].get('type') == 'orbit' and isinstance(k['rig']['target'], list)]
        runs, need = [], [0.0] * len(ks)
        for j, k in enumerate(ks):
            c = [seen(k['rig'], q) for q in CLOCK]
            if all(c) and min(y for _, y in c) < 0 < max(y for _, y in c) and max(x for x, _ in c) > 0 and min(x for x, _ in c) < 1:
                edge = min(y for _, y in c), 0 <= min(x for x, _ in c) and max(x for x, _ in c) <= 1
                runs[-1].append((j, *edge)) if runs and runs[-1][-1][0] == j - 1 else runs.append([(j, *edge)])
        for run in runs:
            if len(run) < len(ks) and all(y > -most and whole for _, y, whole in run):
                for j, y, _ in run:
                    r = ks[j]['rig']
                    need[j] = (air - y) * 2 * r['dist'] * math.tan(math.radians(r['fov'] / 2)) / math.sin(math.radians(r['pitch']))
        if not any(need) or s.get('still'):
            continue
        at = [k['at'] for k in ks]
        wide = [max(n for n, u in zip(need, at) if abs(u - t) <= ease) for t in at]                                   # the largest one near by, then smoothed: never less than needed
        for k, t in zip(ks, at):
            w = [(0.5 + 0.5 * math.cos(math.pi * (u - t) / ease), n) for n, u in zip(wide, at) if abs(u - t) < ease]
            z = sum(a * n for a, n in w) / sum(a for a, _ in w)
            if z:
                k['rig']['target'] = [*k['rig']['target'][:2], round(k['rig']['target'][2] + z, 4)]
        said.append(f'shot {i}: the edge cut a slice of the shot clock, the camera looks up by {max(need):.2f} m')
    return said
