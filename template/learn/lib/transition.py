#!/usr/bin/env python3
"""E2A LEARN - TRANSITION DEFENSE KIT (reusable, 2026-12-10, pilot E2AL-038 "Transition Defense").

Additive on manpress.MPPlay (full court, computed defence, pursuit controller with reaction lag, speed and acceleration
limits): fullcourt.py / manpress.py / playkit.py are unchanged.

Frame (fullcourt.py): the team that GAINS the ball (O1-O5, "the attack") attacks the y = 0 basket. The team that LOSES it
(X1-X5, "the defense", labels D1-D5) was attacking the far basket (y = 26.4) and must get back. The engine shoots only at
the y = 0 basket, so every play starts AT the change of possession: a rebound already in the attack's hands, a steal, or a
quick throw-in from behind the far endline after a made basket.

Speeds (no unrealistic recovery): both teams share the same ceilings. Sprint 6.0 m/s (attack and defence), a ball handler
pushing the ball <= 5.4 m/s; defenders accelerate <= 7 m/s2 (manpress controller). A defender only gets back by being
closer (floor balance) or by reacting sooner (recognition), never by running faster.

Transition defensive rules (modes on top of manpress 'man' / 'onball' / 'spot' / 'hold'):
  recognize(t, lag)   nobody moves before the change of possession + a reaction lag (0.25 s alert, 0.6-1.0 s watching)
  rim     'protect the basket': on the line rim -> ball, d m from the rim (default 2.6 m, never below y = 1.2)
  stop    'stop or delay the ball': in front of the ball handler, `front` m towards the rim, retreating (no reach, no chase)
  top     tandem top (3 v 2): stops the ball no deeper than the free-throw line (y >= ymin)
  man     half-court man-to-man: on the ball / gap help (manpress rules, the backcourt safety rule switched off)
  track   follows the authored track (the defence while it was still on offence, before the change)

  P = setup_tr('e2al38-x', 'title', off={...}, deff={...}, ball='O5')
  P.recognize(0.0, {'X1': 0.25, 'X2': 0.3, ...})            # reaction to the change
  P.rim('X2', 0.3); P.stop('X1', 0.3, 'O1'); P.spot('X3', 0.4, (-2, 4), vmax=6)
  P.guard('X3', 'O3', 3.1)                                    # match up
  P.drive('O1', 0.4, [(0, 14), (1, 8)])                       # ball handler pushes (burst, <= 5.4 m/s)
  P.write()
"""
import json, math

from playkit import r3, R4, catmull, arclen
from fullcourt import L_COURT
from manpress import MPPlay, OFF, DEF, _u, _d, _cl

RIM = (0.0, 1.575)
V_SPRINT, V_PUSH = 5.6, 5.2
V_DEF = 5.5          # defenders' controller ceiling: with the controller's smoothing they stay <= 6.0 m/s


class TRPlay(MPPlay):
    def __init__(self, pid, title, concept='e2a-learn-transition'):
        super().__init__(pid, title, concept=concept)
        for x in DEF:                       # transition: help, not denial, by default
            self.plan[x] = [(0.0, {'mode': 'hold', 'man': 'O' + x[1], 'deny': 0})]
        self.secure_catch = 0.3
        self.tr = {'change': None, 'type': None, 'react': {}, 'claims': [], 'jobs': []}
        self.script = {}

    # ------------------------------------------------------------------ possession change + reactions
    def change(self, t, kind, by=None):
        """the moment the ball changes hands (validator: no defender reacts before it + 0.2 s)"""
        self.tr['change'], self.tr['type'] = r3(t), kind
        self.mark('change', t)
        self.events.append({'type': 'change', 't': r3(t), 'kind': kind, 'by': by})

    def recognize(self, t, lags):
        """each defender keeps doing what he was doing (hold / track) until t + lag, then his next rule starts"""
        for x, lg in lags.items():
            self.tr['react'][x] = r3(t + lg)

    def at(self, x):
        """the time x starts reacting (recognize)"""
        return self.tr['react'].get(x, (self.tr['change'] or 0.0) + 0.3)

    def rim(self, x, t, d=2.6, vmax=V_DEF):
        self.mode(x, 'rim', t, d=d, vmax=vmax, tau=0.3)
        self.tr['jobs'].append({'t': r3(t), 'x': x, 'job': 'basket'})

    def stop(self, x, t, ball, front=1.7, vmax=V_DEF, up=0.8):
        """up = how far (m, up the court) he may step TOWARDS the ball: a retreating defender meets the ball, he does not
        run into it (up=9 = a committed defender, chapter 4 mistake)"""
        self.mode(x, 'onball', t, man=ball, front=front, trail=False, shade=0.0, vmax=vmax, up=up)
        self.tr['jobs'].append({'t': r3(t), 'x': x, 'job': 'ball', 'on': ball})

    def top(self, x, t, ball, front=1.5, ymin=5.6, up=0.4):
        self.mode(x, 'top', t, man=ball, front=front, ymin=ymin, vmax=V_DEF, up=up)
        self.tr['jobs'].append({'t': r3(t), 'x': x, 'job': 'top', 'on': ball})

    def guard(self, x, o, t, mode='man', **kw):
        kw.setdefault('deny', 0)
        super().guard(x, o, t, mode, **kw)
        self.tr['jobs'].append({'t': r3(t), 'x': x, 'job': 'match', 'on': o})

    def sprint(self, x, t, at, vmax=V_DEF):
        self.mode(x, 'spot', t, at=tuple(at), vmax=vmax, tau=0.3, ff=0.0)
        self.tr['jobs'].append({'t': r3(t), 'x': x, 'job': 'sprint', 'to': [r3(at[0]), r3(at[1])]})

    def track(self, x, t=0.0):
        self.mode(x, 'track', t, tau=0.12, vmax=6.5)

    def claim_n(self, t, label, att, dfn):
        """numbers claim at play time t: `att` attackers ahead of the ball line vs `dfn` defenders between them and the
        basket (validator recomputes it)"""
        self.tr['claims'].append({'t': r3(t), 'label': label, 'att': att, 'def': dfn})
        self.mark('n_' + label.replace(' ', ''), t)

    # ------------------------------------------------------------------ attack helpers
    def drive(self, pid, t0, pts, vmax=V_PUSH, kind='run', mark=None):
        """the ball handler pushes the ball (live dribble, burst profile capped at vmax): returns the end time"""
        assert pid == self.holder, (pid, self.holder)
        t0 = max(t0, self.m[pid].t + 0.02)
        self._hold_to(t0)
        P = [tuple(p) for p in pts]
        end = self.m[pid].go(t0, P, kind, vmax=vmax, tag='push')
        self.ball.append({'type': 'hold', 'player': pid, 'from': r3(t0), 'to': r3(end), 'dribble': True})
        self.tb = end
        self.dribbles.append((pid, r3(t0), r3(end)))
        if mark:
            self.mark(mark, t0)
        return end

    def inbound(self, inb, rec, t0, style='chest', step_in=None, **kw):
        """quick throw-in after a made basket (fullcourt.FCPlay rule; no man-press reaction)"""
        from fullcourt import FCPlay
        return FCPlay.inbound(self, inb, rec, t0, style=style, step_in=step_in, **kw)

    def run(self, pid, t0, pts, vmax=V_SPRINT, kind='sprint', tag=None):
        return self.move(pid, t0, pts, kind, vmax=vmax, tag=tag)

    # ------------------------------------------------------------------ the defence
    def _target(self, x, t, deepest):
        st = self._state(x, t)
        if t < self.tr['react'].get(x, -1):
            # before his reaction: keep doing what he was doing (his authored track) or stand
            if x in self.script:
                return self._scripted(x, t), {'mode': 'track', 'tau': 0.12, 'vmax': 6.5}
            return None, {'mode': 'hold'}
        mode = st['mode']
        if mode == 'track':
            return self._scripted(x, t), st
        bxy = self.ball_xy(t)
        if mode == 'rim':
            b = bxy or (0.0, 14.0)
            ux, uy = _u(b[0] - RIM[0], b[1] - RIM[1])
            d = min(st.get('d', 2.6), max(1.0, _d(b, RIM) - 1.2))
            return _cl((RIM[0] + ux * d, max(1.2, RIM[1] + uy * d))), st
        if mode == 'top':
            po = self.pos(st['man'], max(0.0, t - self._lag(x, t)))
            ux, uy = _u(RIM[0] - po[0], RIM[1] - po[1])
            p = (po[0] + ux * st.get('front', 1.5), po[1] + uy * st.get('front', 1.5))
            if p[1] < st.get('ymin', 5.6):
                p = (p[0] * 0.7, st.get('ymin', 5.6))
            return self._noup(x, _cl(p), st), st
        if mode == 'man':
            tg, st2 = super()._target(x, t, None)          # no backcourt safety rule in transition
            # never run up the court into an attacker who is sprinting at you: hold the line and retreat with him
            o = st.get('man')
            me = self._cur.get(x)
            b = self.ball_xy(t)
            hb, _ = self.holder_at(t)
            if tg is not None and o and b is not None and hb != o and _d(self.pos(o, t), b) < 7.5 and self.pos(o, t)[1] < 14:
                # one pass away in the half court: GAP position (E2AL-009 helpkit philosophy), off the passing line
                # towards the basket, so a completed pass never goes through him
                ux, uy = _u(RIM[0] - tg[0], RIM[1] - tg[1])
                tg = _cl((tg[0] + ux * 0.9, tg[1] + uy * 0.9))
            if tg is not None and o and me is not None:
                a, b = self.pos(o, max(0.0, t - 0.1)), self.pos(o, t)
                if (b[1] - a[1]) / 0.1 < -1.5 and tg[1] > me[1]:
                    tg = (tg[0], me[1] - 0.2)
            return tg, st2
        tg, st2 = super()._target(x, t, deepest)
        if mode == 'onball' and tg is not None and 'up' in st:
            tg = self._noup(x, tg, st)
        return tg, st2

    def _noup(self, x, tg, st):
        """a retreating defender never runs up the court into the ball: at most st['up'] m above where he is (the limit
        follows him smoothly, he meets the ball instead of crashing into it)"""
        me = self._cur.get(x)
        if me is None:
            return tg
        if '_y0' not in st:
            st['_y0'] = me[1]                     # anchored where the rule started (no creeping up the court)
        lim = min(st['_y0'], me[1]) + st.get('up', 0.8)
        if tg[1] > lim:
            return (tg[0], lim)
        return tg

    def _scripted(self, x, t):
        w = self.script[x]
        if t <= w[0][0]:
            return (w[0][1], w[0][2])
        for a, b in zip(w, w[1:]):
            if a[0] <= t <= b[0]:
                f = (t - a[0]) / max(1e-9, b[0] - a[0])
                return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
        return (w[-1][1], w[-1][2])

    def defend(self, dt=0.02, amax=7.0):
        self.step_cap = 5.6
        self.script = {x: [list(w) for w in self.m[x].wp] for x in DEF if len(self.m[x].wp) > 1}
        super().defend(dt, amax)
        # facing: a defender sprinting back towards his basket with the ball behind him runs facing the run (no look
        # target: v33 heads along the velocity), turning to the ball for the last 0.35 s (E2AL-026 retreat lesson)
        for x in DEF:
            for m in self.m[x].moves:
                p0, p1 = self.m[x].at(m['t0']), self.m[x].at(m['t1'])
                if p0[1] - p1[1] < 2.5 or m['t1'] - m['t0'] < 0.8:
                    continue
                bx = self.ball_xy((m['t0'] + m['t1']) / 2)
                if bx is None or bx[1] < (p0[1] + p1[1]) / 2 - 1.0:
                    continue
                self.act(x, {'type': 'face', 'from': r3(m['t0'] + 0.12), 'to': r3(m['t1'] - 0.35)})

    def write(self, out_dir=None):
        """playkit.write + speed cap after the shared ball rules (clear_lanes steps an on-ball / lane defender out of a
        pass lane; on a defender already sprinting at the cap that step must not make him faster than the attack)"""
        import os
        from playkit import ball_rules, SECURE_CATCH, PLAYS_DIR
        if not getattr(self, 'defended', False):
            if not hasattr(self, 'END'):
                self.finish()
            self.defend()
        d = self.to_dict()
        ball_rules(d, getattr(self, 'secure_catch', SECURE_CATCH))
        cap = self.step_cap + 0.25
        for x in DEF:
            k = d['tracks'][x]
            for j in range(1, len(k)):
                st_ = k[j][0] - k[j - 1][0]
                sx_, sy_ = k[j][1] - k[j - 1][1], k[j][2] - k[j - 1][2]
                sl_ = math.hypot(sx_, sy_)
                if st_ > 0 and sl_ > cap * st_:
                    f_ = cap * st_ / sl_
                    k[j] = [k[j][0], round(k[j - 1][1] + sx_ * f_, 4), round(k[j - 1][2] + sy_ * f_, 4)]
        json.dump(d, open(os.path.join(out_dir or PLAYS_DIR, self.pid + '.json'), 'w'), indent=1)
        return d

    def holder_at(self, t):
        for e in self.ball:
            if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
                return e['player'], e
            if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
                return e['to'], e
        return None, None

    def ball_xy(self, t):
        for e in self.ball:
            if e['type'] == 'hold' and e['from'] - 1e-6 <= t <= e['to'] + 1e-6:
                return self.pos(e['player'], t)
            if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
                a, b = self.pos(e['from'], e['t0']), self.pos(e['to'], e['t1'])
                f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
                return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
            if e['type'] in ('layup', 'shot') and e['t0'] <= t <= e['t1'] + 1.5:
                return RIM
        return None

    def to_dict(self):
        d = super().to_dict()
        d.pop('press', None)
        d['transition'] = {'side': 'defence', **self.tr}
        d['source'] = 'E2A Learn original teaching play (learn/lib/transition.py on manpress.py); transition defense, FIBA full court.'
        for p in d['players']:
            if p['team'] == 'X':
                p['role'] = 'D%s' % p['id'][1]
                mans = [s.get('man') for _, s in self.plan[p['id']] if s.get('man')]
                p['guards'] = mans[-1] if mans else 'O' + p['id'][1]     # final assignment (matches change in transition)
        # speed dribbles in transition: ONE protecting hand, no crossover at full speed (a crossover at 5 m/s snapped the
        # ball > 15 m/s in test-play); the hand away from the nearest defender over the dribble
        from playkit import dribble_hand
        for h in d['ball']:
            if h['type'] == 'hold' and h.get('dribble') and h['to'] - h['from'] > 0.8 and not h.get('handSet'):
                hd = dribble_hand(d, h)
                h['handSet'] = True
                if hd == -1:
                    h['hand'] = -1
        d.pop('inbound', None) if not any(e['type'] == 'throw-in' for e in self.events) else None
        return d


def setup_tr(pid, title, off, deff, ball):
    p = TRPlay(pid, title)
    p.start(off, deff, ball=ball)
    return p
