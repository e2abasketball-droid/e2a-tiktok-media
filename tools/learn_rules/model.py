"""Shared data model of the E2A Learn rules engine (MASTER PROMPT v2, 28 Dec 2026).

Reads the two formats every E2A Learn line writes, whatever the renderer (legacy v33 or Graphics Engine V3 bridge):
  * play JSON  (template/tactical/plays/<id>.json): players, tracks [[t, x, y]...], ball events, actions, marks
  * props JSON (template/learn/episodes/<ID>/props.json): episode.shots (play, at, remap, ov3, screen),
    episode.words (fitted narration), episode.plays (embedded plays) and the `learn` graphic items.

Coordinates: engine frame, metres, rim at (0, 1.575), y grows away from the baseline. Time in seconds of the play.
Nothing here edits a file.
"""
import json
import math

RIM = (0.0, 1.575)
LANE_HALF, LANE_TOP = 2.45, 5.8          # FIBA paint, engine frame
COURT_HALF_W, COURT_LEN = 7.5, 28.0


def load(path):
    with open(path) as f:
        return json.load(f)


def pos(track, t):
    """linear position of a track [[t, x, y], ...] at time t (clamped)"""
    if not track:
        return (0.0, 0.0)
    if t <= track[0][0]:
        return (track[0][1], track[0][2])
    lo, hi = 0, len(track) - 1
    if t >= track[hi][0]:
        return (track[hi][1], track[hi][2])
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if track[mid][0] <= t:
            lo = mid
        else:
            hi = mid
    a, b = track[lo], track[hi]
    u = 0.0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
    return (a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2]))


def vel(track, t, h=0.1):
    a, b = pos(track, t - h), pos(track, t + h)
    return ((b[0] - a[0]) / (2 * h), (b[1] - a[1]) / (2 * h))


def speed(track, t, h=0.1):
    return math.hypot(*vel(track, t, h))


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def seg_point_dist(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 < 1e-12:
        return dist(p, a), 0.0
    u = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    q = (ax + u * dx, ay + u * dy)
    return dist(p, q), u


def in_paint(p):
    return abs(p[0]) <= LANE_HALF and p[1] <= LANE_TOP


def frange(t0, t1, step):
    n = max(0, int(math.floor((t1 - t0) / step + 1e-9)))
    return [t0 + i * step for i in range(n + 1)]


class Play:
    """a play JSON with helpers"""

    def __init__(self, data, name=None):
        self.d = data
        self.id = data.get('id') or name or '?'
        self.name = name or self.id
        self.duration = float(data.get('duration') or 0.0)
        self.tracks = data.get('tracks') or {}
        self.players = [p for p in data.get('players', []) if p.get('id') in self.tracks]
        self.team = {p['id']: p.get('team') for p in self.players}
        self.O = [p['id'] for p in self.players if p.get('team') == 'O']
        self.X = [p['id'] for p in self.players if p.get('team') == 'X']
        ball = data.get('ball')
        self.ball = ball if isinstance(ball, list) else []
        self.actions = data.get('actions') or {}
        self.meta = data.get('learnMeta') or {}
        if not self.duration and self.tracks:
            self.duration = max(tr[-1][0] for tr in self.tracks.values() if tr)

    def p(self, pid, t):
        return pos(self.tracks[pid], t)

    def speed(self, pid, t):
        return speed(self.tracks[pid], t)

    def events(self, *types):
        return [e for e in self.ball if e.get('type') in types]

    def acts(self, pid, *types):
        return [a for a in self.actions.get(pid, []) if not types or a.get('type') in types]

    def screens(self):
        """(screener, t0, t1) from the actions plus the play's `screens` list"""
        out = []
        for pid, acts in self.actions.items():
            for a in acts:
                if a.get('type') in ('screen', 'bump', 'seal', 'boxout') and 'from' in a and 'to' in a:
                    out.append((pid, float(a['from']), float(a['to'])))
        for s in self.d.get('screens') or []:
            if isinstance(s, dict) and s.get('screener') and 't0' in s:
                out.append((s['screener'], float(s['t0']), float(s.get('t1', s['t0'] + 1.0))))
        return out

    def ball_window(self):
        """(t0, t1) covered by ball events"""
        ts = []
        for e in self.ball:
            if e.get('type') == 'hold':
                ts += [e['from'], e['to']]
            elif 't0' in e:
                ts += [e['t0'], e.get('t1', e['t0'])]
        return (min(ts), max(ts)) if ts else (0.0, 0.0)

    def holder(self, t):
        """player holding the ball at t (hold events), else None"""
        for e in self.ball:
            if e.get('type') == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
                return e.get('player')
        return None

    def ball_pos(self, t):
        """approximate ball ground position (holder position or linear flight)"""
        for e in self.ball:
            ty = e.get('type')
            if ty == 'hold' and e['from'] <= t <= e['to'] and e.get('player') in self.tracks:
                return self.p(e['player'], t)
            if ty == 'pass' and e['t0'] <= t <= e['t1'] and e.get('from') in self.tracks and e.get('to') in self.tracks:
                a, b = self.p(e['from'], e['t0']), self.p(e['to'], e['t1'])
                u = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
                return (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]))
            if ty in ('shot', 'layup') and e['t0'] <= t <= e['t1'] and e.get('player') in self.tracks:
                a = self.p(e['player'], e['t0'])
                u = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
                return (a[0] + u * (RIM[0] - a[0]), a[1] + u * (RIM[1] - a[1]))
        return None


class Episode:
    """props.json of a Learn episode: shots -> plays, master time <-> play time, words, graphic items"""

    def __init__(self, props, plays_dir=None, name=None):
        self.props = props
        self.ep = props.get('episode', {})
        self.items = props.get('learn', []) or []
        self.words = self.ep.get('words', []) or []
        self.shots = self.ep.get('shots', []) or []
        self.name = name or self.ep.get('id', '?')
        self.plays = {}
        for key, data in (self.ep.get('plays') or {}).items():
            if isinstance(data, dict) and data.get('tracks'):
                self.plays[key] = Play(data, name=key)
        self.plays_dir = plays_dir
        self.end = 0.0
        for s in self.shots:
            rm = s.get('remap') or [[0, 0]]
            self.end = max(self.end, float(s.get('at', 0)) + float(rm[-1][0]))
        for it in self.items:
            self.end = max(self.end, float(it.get('to', 0) or 0))

    def play_of(self, shot):
        key = shot.get('play')
        if key in self.plays:
            return self.plays[key]
        return None

    @staticmethod
    def local_to_play(shot, local):
        rm = shot.get('remap') or [[0, 0]]
        if local <= rm[0][0]:
            return rm[0][1]
        for a, b in zip(rm, rm[1:]):
            if a[0] <= local <= b[0]:
                u = 0.0 if b[0] == a[0] else (local - a[0]) / (b[0] - a[0])
                return a[1] + u * (b[1] - a[1])
        return rm[-1][1]

    @staticmethod
    def play_to_master(shot, tplay):
        """first master time at which the shot shows play time tplay (None if the shot never shows it)"""
        rm = shot.get('remap') or [[0, 0]]
        at = float(shot.get('at', 0))
        for a, b in zip(rm, rm[1:]):
            lo, hi = min(a[1], b[1]), max(a[1], b[1])
            if lo - 1e-6 <= tplay <= hi + 1e-6:
                if b[1] == a[1]:
                    return at + a[0]
                u = (tplay - a[1]) / (b[1] - a[1])
                return at + a[0] + u * (b[0] - a[0])
        if len(rm) == 1 and abs(rm[0][1] - tplay) < 1e-6:
            return at + rm[0][0]
        return None

    def shot_span(self, shot):
        rm = shot.get('remap') or [[0, 0]]
        at = float(shot.get('at', 0))
        return at, at + float(rm[-1][0])

    def shot_at(self, t):
        cur = None
        for s in self.shots:
            if float(s.get('at', 0)) <= t + 1e-6:
                cur = s
        return cur

    def words_in(self, t0, t1):
        return [w for w in self.words if w.get('start', 0) >= t0 - 1e-6 and w.get('start', 0) <= t1 + 1e-6]

    def text_items(self):
        """all on-screen texts: (master t0, t1, text, kind)"""
        out = []
        for it in self.items:
            for k in ('title', 'text', 'label', 'heading', 'sub', 'kicker'):
                v = it.get(k)
                if isinstance(v, str) and v.strip():
                    out.append((it.get('from', 0), it.get('to', 0), v, it.get('type')))
                elif isinstance(v, list):
                    out.append((it.get('from', 0), it.get('to', 0), ' '.join(str(x) for x in v), it.get('type')))
            for x in it.get('items') or []:
                if isinstance(x, dict) and x.get('text'):
                    out.append((x.get('at', it.get('from', 0)), it.get('to', 0), x['text'], it.get('type')))
        for s in self.shots:
            at = float(s.get('at', 0))
            for sc in s.get('screen') or []:
                if sc.get('text'):
                    out.append((at + sc.get('from', 0), at + sc.get('to', 0), sc['text'], 'pin'))
        return out
