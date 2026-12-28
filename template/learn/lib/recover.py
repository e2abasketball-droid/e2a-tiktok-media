#!/usr/bin/env python3
"""E2A LEARN - PRESS RECOVERY KIT (reusable, 2026-12-10, pilot E2AL-059 "The 1-2-1-1 Press Into Half-Court Defense").

Additive on transition.TRPlay (computed defence: reaction lag, 6.0 m/s, 7 m/s2) + the E2AL-005 diamond press rules
(press.py PRESS_R / JOBS): fullcourt.py / press.py / transition.py / playkit.py are unchanged.

Frame (fullcourt.py): offense inbounds from behind y = 28 after a made basket and attacks the y = 0 basket. Defense
X1-X5 = D1-D5 with the diamond roles (D1 inbound / first trapper, D2 right wing, D3 left wing, D4 middle interceptor,
D5 safety). Before the press ends the defenders follow AUTHORED press moves (press(): the E2AL-005 states); from the
recovery trigger on, every defender is COMPUTED (transition.py rules: rim / stop / sprint / man) after his reaction lag.

E2A recovery rules (one system for the lesson):
  trigger   the press ends on one of five triggers: 'penetration' (ball past the trap, moving forward), 'beyond' (a pass
            beyond the last line of the press), 'spot' (the ball reaches the planned spot, half court), 'support' (the trap
            has nobody behind it), 'call' (the coach's call). planned = chosen spot / call, emergency = beaten early.
  order     1 basket (deepest defender to the paint), 2 ball (one defender in front, retreating), 3 threats (rim runner,
            then shooters), 4 useful spots in straight lines (never to the ball), 5 talk.
  2-3 fill  from the basket out: the deepest defender = middle of the back line; the next back = ball-side low; the last
            back = weak-side low; the two nearest the ball = the top (first on the ball, second the other guard spot).
            Spots are filled by whoever is closest, never by the press number.
  man       inside out: basket, ball, nearest open man. Cross-matches are kept while the ball attacks; when the ball stops
            the two defenders call the switch and trade back (both talk before either leaves).

  P = setup_rec('e2al59-x', 'title')                        # diamond SET vs the E2AL-005 offense (O4 inbounds)
  P.press(1.15, 'CORNER', 1)                                # authored press phase (press.py spots)
  P.trigger(3.2, 'spot', planned=True)                      # the press ends (= transition change of possession)
  P.recognize(3.2, {...}); P.rim('X5', 3.4); P.stop('X3', 3.3, 'O4')
  P.zone23(4.6, 'L_SLOT', {'TL': 'X3', 'TR': 'X1', 'LL': 'X4', 'LR': 'X2', 'M': 'X5'})
  P.call(4.0, 'X5', 'ZONE!')
"""
import math

from playkit import r3, REACT, zone_spots
from press import press_spots, PRESS_R, JOBS
from transition import TRPlay, V_DEF

TRIGGERS = ('penetration', 'beyond', 'spot', 'support', 'call')
# playkit 2-3 numbering: X1 top-left, X2 top-right, X3 low-left, X4 low-right, X5 middle
ZROLE = {'TL': 'X1', 'TR': 'X2', 'LL': 'X3', 'LR': 'X4', 'M': 'X5'}
OFF_SET = {'O4': (1.35, 28.75), 'O1': (3.6, 23.4), 'O2': (-3.6, 23.4), 'O3': (0.3, 18.3), 'O5': (-1.6, 11.6)}
BALL_CORNER = (5.7, 25.3)


class RecPlay(TRPlay):
    def __init__(self, pid, title, concept='e2a-learn-press-recovery'):
        super().__init__(pid, title, concept=concept)
        self.rec = {'trigger': None, 'zone': [], 'calls': [], 'press': [], 'system': None}

    # ------------------------------------------------------------------ press phase (authored, press.py spots)
    def press(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, vmax=None):
        spots = press_spots(state, side)
        spots.update(over or {})
        ends = {}
        for x in ['X1', 'X2', 'X3', 'X4', 'X5']:
            if (only is not None and x not in only) or x not in spots:
                continue
            tgt, cur = spots[x], self.m[x].pos
            L = math.hypot(tgt[0] - cur[0], tgt[1] - cur[1])
            if L < 0.12:
                continue
            k = (kinds or {}).get(x) or ('adjust' if L < 0.8 else 'shuffle' if L < 2.2 else 'sprint' if L > 6 else 'run')
            st = max(t_rel + (react or {}).get(x, REACT[x]), self.m[x].t + 0.02)
            vm = (vmax or {}).get(x) or (5.6 if k == 'sprint' else 4.4 if k == 'run' else None)   # gentle braking (computed tracking adds lag)
            ends[x] = self.m[x].go(st, [tgt], k, tag='press:' + state, vmax=vm)
        self.rec['press'].append({'t': r3(t_rel), 'state': state, 'side': side})
        return ends

    def first_trap(self, cut0=0.5, t_in=1.15, o3=(5.2, 19.2), o2=(0.0, 20.6), o4=(0.9, 26.9), o5=(2.6, 12.4), hold=2.4):
        """E2AL-005 core action: O1 to the right corner, inbound, D1 + D2 trap, D3 middle, D4 up the line, D5 deep"""
        self.move('O1', cut0, [(4.4, 24.6), BALL_CORNER], 'cut', tag='to the corner')
        self.move('X2', cut0 + 0.12, [press_spots('CORNER')['X2']], 'run', tag='shadow inside / up-court')
        c = self.inbound('O4', 'O1', t_in, style='bounce', step_in=o4)
        if o3:
            self.move('O3', t_in + 0.1, [o3], 'run', tag='up the line')
        if o2:
            self.move('O2', t_in + 0.25, [o2], 'cut', tag='flash middle')
        if o5:
            self.move('O5', t_in + 0.4, [o5], 'jog', tag='ball side')
        self.press(t_in, 'CORNER', 1, kinds={'X1': 'run'})
        self.trap(c, 'O1', 'X1', 'X2', until=c + hold, settle=0.7)
        self.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.1), 'to': r3(c + min(hold, 2.6))})
        return c

    # ------------------------------------------------------------------ the end of the press
    def trigger(self, t, kind, planned=False, by=None):
        assert kind in TRIGGERS, kind
        self.rec['trigger'] = {'t': r3(t), 'kind': kind, 'planned': bool(planned)}
        self.change(t, 'press ends: ' + kind, by=by)
        self.mark('trigger', t)

    def call(self, t, x, text):
        """a defensive call (on-screen pin in the edit; the validator checks the caller is a defender)"""
        self.rec['calls'].append({'t': r3(t), 'by': x, 'text': text})

    # ------------------------------------------------------------------ 2-3 zone fill / shifts
    def zone23(self, t, key, assign, vmax=V_DEF, over=None, mark=None):
        """from t the five defenders sprint (computed spot pursuit) to the 2-3 spots of ball location `key`
        (playkit.zone_spots) with roles assign = {'TL','TR','LL','LR','M': defender}. Returns {defender: spot}."""
        src = zone_spots(key)
        spots = {}
        for role, x in assign.items():
            spots[x] = tuple((over or {}).get(x, src[ZROLE[role]]))
            self.sprint(x, t, spots[x], vmax=vmax)
        self.rec['system'] = '2-3'
        self.rec['zone'].append({'t': r3(t), 'key': key, 'assign': dict(assign), 'spots': {k: [r3(v[0]), r3(v[1])] for k, v in spots.items()}})
        if mark:
            self.mark(mark, t)
        return spots

    def to_dict(self):
        if not getattr(self, '_drive_face', False):
            # a ball handler pushing the ball faces the rim he attacks (the default 'face ball' = his own ball made the
            # handed-dribble spot swing: 34 m/s ball snaps in test-play)
            self._drive_face = True
            B = self.ball
            for i, h in enumerate(B):
                if h['type'] == 'hold' and h.get('dribble') and h['player'][0] == 'O' and h['to'] - h['from'] > 0.5:
                    a = h['from']
                    if i > 0 and B[i - 1]['type'] == 'hold' and B[i - 1]['player'] == h['player'] and abs(B[i - 1]['to'] - a) < 0.05:
                        a = B[i - 1]['from'] + 0.06          # the catch hold before the first dribble
                    nxt = next((e for e in B[i + 1:] if e['type'] != 'hold' or e['player'] != h['player']), None)
                    b = h['to'] + 0.1
                    if nxt is not None and nxt['type'] == 'pass' and nxt['t0'] - h['to'] < 0.6:
                        b = min(b, nxt['t0'] - 0.34)
                    self.act(h['player'], {'type': 'face', 'face': 'rim', 'from': r3(a), 'to': r3(b)})
        d = super().to_dict()
        d['recovery'] = dict(self.rec)
        d['source'] = 'E2A Learn original teaching play (learn/lib/recover.py on transition.py); diamond press into half-court defense, FIBA full court.'
        if self.rec['system'] == '2-3':
            # half-court zone after the recovery: test-play.mts reads an area defence (no man match-up requirement)
            names = {'TL': 'top left (2-3)', 'TR': 'top right (2-3)', 'LL': 'low left (2-3)', 'LR': 'low right (2-3)', 'M': 'middle of the back line (2-3)'}
            last = self.rec['zone'][-1]['assign']
            d['zone'] = {'type': '2-3 zone (after the 1-2-1-1 press)', 'side': 'defence',
                         'areas': {x: names[r] for r, x in last.items()}}
        return d


    def write(self, out_dir=None):
        """transition.write + a light clean-up of the COMPUTED defender tracks: keys closer than 12 ms merged and five
        [1/4 1/2 1/4] passes over the 40 ms grid (test-play samples at 120 Hz: a 2 ms duplicate key or a one-sample
        controller wobble read as a 25-50 m/s2 jerk). Moves < 3 cm; contacts and lanes were solved before."""
        import json, os
        from playkit import PLAYS_DIR
        d = super().write(out_dir)
        for x in ['X1', 'X2', 'X3', 'X4', 'X5']:
            k = d['tracks'][x]

            def at(t):
                if t <= k[0][0]:
                    return k[0][1], k[0][2]
                for a_, b_ in zip(k, k[1:]):
                    if a_[0] <= t <= b_[0]:
                        f_ = (t - a_[0]) / max(1e-9, b_[0] - a_[0])
                        return a_[1] + f_ * (b_[1] - a_[1]), a_[2] + f_ * (b_[2] - a_[2])
                return k[-1][1], k[-1][2]
            n = int(k[-1][0] / 0.04)
            out = [[r3(i * 0.04), *[round(v, 4) for v in at(i * 0.04)]] for i in range(n + 1)]
            if k[-1][0] - out[-1][0] > 1e-6:
                out.append(list(k[-1]))
            others = [d['tracks'][o] for o in d['tracks'] if o != x]

            def gap(w):
                g = 99.0
                for o in others:
                    j = min(range(len(o)), key=lambda q: abs(o[q][0] - w[0]))
                    g = min(g, math.hypot(o[j][1] - w[1], o[j][2] - w[2]))
                return g
            for _ in range(5):
                nk = [out[0]]
                for i in range(1, len(out) - 1):
                    a, b, c = out[i - 1], out[i], out[i + 1]
                    sm = [b[0], round(0.25 * a[1] + 0.5 * b[1] + 0.25 * c[1], 4), round(0.25 * a[2] + 0.5 * b[2] + 0.25 * c[2], 4)]
                    nk.append(sm if c[0] - a[0] < 0.1 and (gap(sm) >= 0.7 or gap(sm) >= gap(b)) else b)
                nk.append(out[-1])
                out = nk
            d['tracks'][x] = out
        json.dump(d, open(os.path.join(out_dir or PLAYS_DIR, self.pid + '.json'), 'w'), indent=1)
        return d


def setup_rec(pid, title, off=None, deff=None, ball='O4'):
    p = RecPlay(pid, title)
    o = dict(OFF_SET)
    o.update(off or {})
    dd = press_spots('SET', 1)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
