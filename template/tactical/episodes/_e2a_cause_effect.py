#!/usr/bin/env python3
"""E2A_CAUSE_AND_EFFECT (reusable, owner brief 2026-11-30 17:19Z, P6): DEFENDER MOVES -> SPACE OPENS -> OFFENSE ATTACKS.

Every time and every place comes from the SIMULATION (dump-play-frames.mts, 120 fps, engine coordinates), never typed:
  1. MOVES   the first frame at or after `search_from` where the defender's speed passes 0.6 m/s. Shown as a short red
             trail of his real path (route, defender colour) + a red ghost at the spot he left (linked to him).
  2. OPENS   the first frame after MOVES where the SPACE POINT is >= min_clear m from every defender AND the defender is
             >= 0.5 m from where he started. The space point is the attacker's position at the catch unless given.
             Shown as a gold floor highlight until the catch.
  3. ATTACKS the pass release (from the ball events). Shown as the gold pass lane to the real catch spot.
The effect asserts the order MOVES < OPENS <= ATTACKS: if the simulation does not show the cause before the effect, the
generator fails instead of drawing a claim that is not true.
Screen text (optional): three short chips, one per step, each on only while its step is the latest.

    from _e2a_cause_effect import CauseEffect
    ce = CauseEffect(frames, helper="X3", attacker="O4", passer="O2", search_from=t, release=t_rel, catch=t_c,
                     labels=("MIDDLE DROPS", "HIGH POST", "HIT IT"))
    ov3 = ce.items(to_shot)          # Ov3 dicts (shot time); ce.chips(to_shot, y) -> screen chips; ce.report for QA
"""
import json, math

GOLD, RED = "#C9A24D", "#E5483A"


class CauseEffect:
    def __init__(self, frames_path, helper, attacker, passer, search_from, release, catch, space=None, min_clear=1.5, r=1.0,
                 labels=("DEFENDER MOVES", "SPACE OPENS", "ATTACK"), require_open_before_release=True):
        d = json.load(open(frames_path))
        self.F, self.fps = d["frames"], d.get("fps", 120)
        self.helper, self.attacker, self.passer, self.labels, self.r = helper, attacker, passer, labels, r
        self.release, self.catch = release, catch
        self.defs = [k for k in self.F[0]["P"] if k.startswith("X")]
        sp = lambda f: math.hypot(f["P"][helper][2], f["P"][helper][3])
        self.t_move = next(f["t"] for f in self.F if f["t"] >= search_from and sp(f) >= 0.6)
        self.origin = self.pos(helper, self.t_move)
        self.space = list(space) if space else [round(x, 3) for x in self.pos(attacker, catch)]
        self.t_open = next((f["t"] for f in self.F if f["t"] > self.t_move and self.clear(self.space, f["t"]) >= min_clear
                            and math.dist(self.pos(helper, f["t"]), self.origin) >= 0.5), None)
        assert self.t_open is not None, f"{helper}: the space never opens"
        if require_open_before_release:
            assert self.t_move < self.t_open <= release + 1e-6, (f"cause/effect order broken for {helper}", self.t_move, self.t_open, release)
        self.report = {"helper": helper, "attacker": attacker, "passer": passer, "moves_engine_s": round(self.t_move, 3),
                       "origin": [round(x, 3) for x in self.origin], "space": self.space, "space_min_clear_m": min_clear,
                       "opens_engine_s": round(self.t_open, 3), "attack_release_engine_s": round(release, 3), "catch_engine_s": round(catch, 3),
                       "clear_at_catch_m": round(self.clear(self.space, catch), 2), "labels": list(labels)}

    def pos(self, pid, t):
        i = min(len(self.F) - 1, max(0, int(round(t * self.fps))))
        p = self.F[i]["P"][pid]
        return (p[0], p[1])

    def clear(self, p, t):
        return min(math.dist(p, self.pos(x, t)) for x in self.defs)

    def items(self, to_shot, ghost_s=1.0, lane_lead=0.15):
        s = lambda t: round(to_shot(t), 3)
        t_trail_end = min(self.release, self.t_open + 0.6)
        return [
            {"type": "lockRing", "player": self.helper, "color": RED, "size": 0.85, "from": s(self.t_move), "to": s(self.t_open + 0.5)},
            {"type": "ghost", "at": [round(self.origin[0], 3), round(self.origin[1], 3)], "player": self.helper, "link": True, "color": RED,
             "from": s(self.t_move + 0.12), "to": round(s(self.t_move + 0.12) + ghost_s, 3)},
            {"type": "route", "player": self.helper, "t0": round(self.t_move, 3), "t1": round(t_trail_end, 3), "color": RED, "draw": 0.8, "width": 0.11, "trail": True,
             "consume": False, "from": s(self.t_move), "to": s(t_trail_end + 0.3)},
            {"type": "openSpace", "at": self.space, "r": self.r, "color": GOLD, "from": s(self.t_open), "to": s(self.catch)},
            {"type": "passLane", "src": self.passer, "dst": self.attacker, "dstAt": round(self.catch, 3), "color": GOLD, "w": 1.6,
             "from": s(self.release - lane_lead), "to": s(self.catch + 0.1)},
        ]

    def chips(self, to_shot, y=330, size=64, end=None):
        s = lambda t: round(to_shot(t), 3)
        a, b, c = s(self.t_move), s(self.t_open), s(self.release)
        e = s(end if end is not None else self.catch + 0.35)
        mk = lambda text, fr, to, tone: {"type": "chip", "text": text, "tone": tone, "align": "center", "size": size, "from": fr, "to": to, "y": y}
        return [mk(self.labels[0], a, max(a + 0.45, b), "red"), mk(self.labels[1], max(a + 0.45, b), max(a + 0.9, c), "gold"),
                mk(self.labels[2], max(a + 0.9, c), e, "gold")]
