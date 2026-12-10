#!/usr/bin/env python3
"""E2A SPACE REVEAL (reusable, 2026-11-30, 3-2 zone V6 brief part 5).

When a defender commits to help, show the space he leaves, in six steps, every one driven by the SIMULATION
(dump-play-frames.mts output at 120 fps, engine coordinates) and by the measured events of the play validator:
  1. red tracking ring on the helper          (lockRing)   from the measured commit onset
  2. red ghost at his ORIGINAL spot            (ghost)      short-lived, linked to where he is now; not a second player
  3. gold floor highlight on the vacated space (openSpace)  centre = the point of the cutter's own path CLOSEST to the
                                                            helper's original spot among the points that stay >= min_clear
                                                            m from every defender during the whole highlight
  4. gold cutter trajectory                    (route)      the cutter's simulated path, cut onset -> catch
  5. pass lane                                 (passLane)   only from the measured PASSING_LANE_OPEN, to the real catch
  6. everything off at the payoff              (to = catch) the catch and the finish stay clean

Usage (inside an episode generator):
    from _e2a_space_reveal import SpaceReveal
    sr = SpaceReveal(frames_json, events_engine, helper="X5", cutter="O4", passer="O5")
    items = sr.items(to_shot)        # to_shot(play_t) -> shot time; returns Ov3 dicts
    sr.report                        # what was measured (space centre, clearances) for the QA docs
All times in the PLAY (engine) clock. Colours: E2A gold #C9A24D, restrained red #E5483A.
"""
import json, math

GOLD, RED = "#C9A24D", "#E5483A"


class SpaceReveal:
    def __init__(self, frames_path, ev, helper, cutter, passer, min_clear=1.5, r=1.1):
        d = json.load(open(frames_path))
        self.F = d["frames"]
        self.fps = d.get("fps", 120)
        self.helper, self.cutter, self.passer = helper, cutter, passer
        self.ev = ev                    # engine-time events: DEFENDER_HELP_COMMIT, BASELINE_CUT_START, PASSING_LANE_OPEN, HIGH_LOW_PASS_RELEASE, CUTTER_CATCH
        self.r = r
        self.defs = [k for k in self.F[0]["P"] if k.startswith("X")]
        t_on, t_cut, t_c = ev["DEFENDER_HELP_COMMIT"], ev["BASELINE_CUT_START"], ev["CUTTER_CATCH"]
        self.t_on = t_on
        self.ghost_at = self.pos(helper, t_on)
        # the space appears once the helper has really moved (>= 0.3 m from his origin)
        self.t_space = next(f["t"] for f in self.F if f["t"] >= t_on and math.dist(self.pos(helper, f["t"]), self.ghost_at) >= 0.3)
        cand = [self.pos(cutter, f["t"]) for f in self.F if t_cut <= f["t"] <= t_c]
        # the VACATED space: among the cutter's own path points that stay >= min_clear from every defender from the moment
        # the highlight appears to the catch, the one CLOSEST to the helper's original spot (where he left from)
        ok = []
        for p in cand[::3]:
            dmin = min(self.clear(p, t) for t in self.times(self.t_space, t_c))
            if dmin >= min_clear:
                ok.append((math.dist(p, self.ghost_at), dmin, p))
        assert ok, f"no point of the cutter's path keeps {min_clear} m from every defender"
        _, bestd, best = min(ok)
        self.space = [round(best[0], 3), round(best[1], 3)]
        self.report = {"helper": helper, "cutter": cutter, "commit_onset": round(t_on, 3), "ghost_at": [round(x, 3) for x in self.ghost_at],
                       "space_visible_from": round(self.t_space, 3), "space_centre": self.space, "space_radius_m": r,
                       "space_min_clearance_m": round(bestd, 2), "lane_open": ev["PASSING_LANE_OPEN"], "catch": t_c,
                       "rule": "space centre = point of the cutter's simulated path closest to the helper's original spot that keeps >= min_clear m from every defender from the moment it is shown to the catch"}

    def pos(self, pid, t):
        i = min(len(self.F) - 1, max(0, int(round(t * self.fps))))
        p = self.F[i]["P"][pid]
        return (p[0], p[1])

    def times(self, a, b):
        return [f["t"] for f in self.F if a <= f["t"] <= b][::2]

    def clear(self, p, t):
        return min(math.dist(p, self.pos(x, t)) for x in self.defs)

    def items(self, to_shot, show_ring=True, show_ghost=True, ghost_s=1.2, cutter_from=None):
        ev, t_c = self.ev, self.ev["CUTTER_CATCH"]
        s = lambda t: round(to_shot(t), 3)
        out = []
        if show_ring:
            out.append({"type": "lockRing", "player": self.helper, "color": RED, "size": 0.9, "from": s(self.t_on), "to": s(ev["HIGH_LOW_PASS_RELEASE"] + 0.25)})
        if show_ghost:
            g0 = s(self.t_space)
            out.append({"type": "ghost", "at": [round(self.ghost_at[0], 3), round(self.ghost_at[1], 3)], "player": self.helper, "link": True,
                        "color": RED, "from": g0, "to": round(g0 + ghost_s, 3)})
        out.append({"type": "openSpace", "at": self.space, "r": self.r, "color": GOLD, "from": s(self.t_space), "to": s(t_c)})
        out.append({"type": "route", "player": self.cutter, "t0": round(ev["BASELINE_CUT_START"], 3), "t1": round(t_c, 3), "color": GOLD,
                    "draw": 0.9, "width": 0.16, "consume": False, "from": s(cutter_from if cutter_from is not None else ev["BASELINE_CUT_START"]), "to": s(t_c)})
        out.append({"type": "passLane", "src": self.passer, "dst": self.cutter, "dstAt": round(t_c, 3), "color": GOLD, "w": 1.5,
                    "from": s(ev["PASSING_LANE_OPEN"]), "to": s(t_c)})
        return out
