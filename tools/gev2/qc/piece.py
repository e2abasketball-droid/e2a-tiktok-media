"""E2A Graphics Engine V2 / QC: a spec or an edit, read once for all judges (tools/gev2/qc/run.py).

Piece.shots[i]: spec, play (dict), intel, anim (Anim), start (second of the piece), seconds;
seen(play id, play second) -> the first (shot, clip second) that shows that moment, or None; geo = scripts/gev2-cam.mts geo (camera, ball,
bodies, floor words, when overlays are on)."""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TPL = os.path.join(REPO, 'template')
GEV2 = os.path.join(REPO, 'tools', 'gev2')
ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
EDIT = os.environ.get('GEV2_EDIT', os.path.join(TPL, 'src', 'gev2', 'edit'))       # editing layer: length of its transitions, its own rules
for p in (os.path.join(GEV2, 'tactics'), os.path.join(GEV2, 'motion'), GEV2, os.path.dirname(GEV2)):       # the last one: package gev2.ball
    if p not in sys.path:
        sys.path.append(p)
from anim import Anim  # noqa: E402

NODE = ['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts']
LEVELS = ('INFO', 'WARN', 'FAIL')


def find(cat, level, code, text, t=None, t1=None, shot=None, play_t=None, value=None):
    """one finding: category, INFO | WARN | FAIL, code, reason; t, t1 = seconds of the piece, play_t = second of the play"""
    r = {'cat': cat, 'level': level, 'code': code, 'text': text}
    for k, v in (('t', t), ('t1', t1), ('shot', shot), ('play_t', play_t), ('value', value)):
        if v is not None:
            r[k] = round(float(v), 3) if k != 'shot' else int(v)
    return r


def node(*a, ok=(0,)):
    r = subprocess.run(NODE + [str(x) for x in a], cwd=TPL, capture_output=True, text=True)
    if r.returncode not in ok:
        raise RuntimeError('gev2-cam.mts ' + str(a[0]) + ': ' + (r.stderr or r.stdout).strip()[-700:])
    return r.stdout


def runs(mask):
    """[(first, last + 1)] of the True stretches"""
    out, a = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and a is None:
            a = i
        elif not m and a is not None:
            out.append((a, i))
            a = None
    return out


def transition_frames():
    """frames of every transition of the editing layer when the cut does not say it"""
    f = os.path.join(EDIT, 'transitions.ts')
    return {k: int(v) for k, v in re.findall(r'^\s*(\w+): \{frames: (\d+)', open(f).read(), re.M)} if os.path.exists(f) else {}


def intel_of(pid, play):
    """events of a play. The same id can have a later version in a folder of its own (plays/v3): the events must be those of the file with these movements"""
    home, last = os.path.join(TPL, 'tactical', 'plays'), None
    for f in [os.path.join(home, pid + '.json'), *sorted(glob.glob(os.path.join(home, '*', pid + '.json')))]:
        g = f[:-5] + '.intel.json'
        if not os.path.exists(f) or not os.path.exists(g):
            continue
        last = last or g
        if play and json.load(open(f)).get('tracks') == play.get('tracks'):
            last = g
            break
    return json.load(open(last)) if last else None


class Shot:
    def __init__(self, i, spec, start):
        self.i, self.spec, self.start, self.still = i, spec, start, bool(spec.get('still'))       # still = a picture instead of the 3D render
        self.seconds = float(spec.get('duration') or 5)
        p = spec.get('play')
        if isinstance(p, str):
            p = json.load(open(next(f for f in (p, os.path.join(TPL, 'public', p), os.path.join(TPL, p)) if os.path.exists(f))))
        a = spec.get('anim') if isinstance(spec.get('anim'), str) else ''
        self.id = (p or {}).get('id') or os.path.basename(a).split('.')[0]
        own = os.path.join(TPL, 'tactical', 'plays', self.id)
        self.play = p or (json.load(open(own + '.json')) if os.path.exists(own + '.json') else None)
        self.intel = spec.get('intel') or intel_of(self.id, self.play)
        self.anim_path = next((f for f in (a, os.path.join(TPL, 'public', a), os.path.join(ANIM, os.path.basename(a)), os.path.join(ANIM, self.id + '.anim.json')) if f and os.path.isfile(f)), None)


class Piece:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        d = json.load(open(path))
        self.raw = d
        specs = d.get('shots') or [d.get('spec') or d]
        self.fps = float(d.get('fps') or specs[0].get('fps') or 30)
        self.cuts, self.layers, self.edit = d.get('cuts') or [], d.get('layers') or [], 'shots' in d
        # as edit/timeline.ts layout(): whole frames, a transition lets the next shot start before the end of this one
        std = transition_frames() if self.cuts else {}
        over = {c['after']: 0 if c.get('type', 'cut') in ('cut', 'hard') else int(c.get('frames') or std.get(c['type'], 12)) for c in self.cuts}
        for c in self.cuts:
            c['frames'] = over[c['after']]
        self.shots, at = [], 0
        for i, s in enumerate(specs):
            sh = Shot(i, s, at / self.fps)
            self.shots.append(sh)
            at += max(1, round(sh.seconds * self.fps)) - (over.get(i, 0) if i + 1 < len(specs) else 0)
        self.seconds = at / self.fps
        self._anim, self._geo = {}, None

    def anim(self, sh):
        if sh.anim_path is None:
            return None
        if sh.anim_path not in self._anim:
            self._anim[sh.anim_path] = Anim.load(sh.anim_path)
        return self._anim[sh.anim_path]

    def plays(self):
        """one shot per play / animation"""
        out = {}
        for s in self.shots:
            if not s.still:
                out.setdefault((s.id, s.anim_path), s)
        return list(out.values())

    @property
    def geo(self):
        if self._geo is None:
            f = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
            try:
                node('geo', self.path, f)
                self._geo = json.load(open(f))
            finally:
                os.unlink(f)
        return self._geo

    def shot_at(self, t):
        """(shot, clip second) that is on the screen at second t of the piece"""
        for s in reversed(self.shots):
            if t >= s.start - 1e-6:
                return s, t - s.start
        return self.shots[0], t

    def seen(self, play_id, a, b=None):
        """first (shot, clip) that shows play second a..b of that play, or None"""
        b = a if b is None else b
        for g, s in zip(self.geo, self.shots):
            if s.id != play_id or s.still:
                continue
            for f in g['frames']:
                if a - 0.02 <= f['t'] <= b + 0.02:
                    return s, f['c']
        return None

    def on_screen(self, r, play_id, b=None):
        """put a finding about a play second on the clock of the piece; what no shot shows cannot fail the piece"""
        if 'play_t' not in r:
            return r
        w = self.seen(play_id, r['play_t'], b)
        if w:
            r['shot'], r['t'] = w[0].i + 1, round(w[0].start + w[1], 3)
        elif r['level'] == 'FAIL':
            r['level'], r['text'] = 'WARN', r['text'] + ' (not shown in this piece)'
        return r
