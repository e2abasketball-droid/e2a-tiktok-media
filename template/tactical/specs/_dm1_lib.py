#!/usr/bin/env python3
"""E2A DEFENSIVE MASTERCLASS - 1v1 choreography toolkit (2026-12-01, Part 1).

Authored footwork on top of src/t3d/choreo.ts (the Cylinder Principle system): every foot is planted at its own spot
(it cannot slide), the pelvis follows keys, hips / chest / head turn separately. This module adds what a technique
series needs and the rules episode did not:
  * Actor: pelvis / body / look / hand keys + footsteps whose spots are SOLVED from the pelvis and heading at landing
    (side offset in the body frame), so a slide, a push step, a drop step or a chop step is written as timing + intent;
  * the engine's Catmull-Rom Hermite re-implemented here (same tangents) to place the feet where the engine will put
    the pelvis;
  * two-hand dribble with explicit floor beats and crossovers (choreo.ts opt-in dribble.floor / dribble.side);
  * a world transform (rotation about the basket) so the same local scene can be staged at the top or on a wing;
  * qc(): reach, stance width, feet crossing during a slide, body overlap between players, pelvis acceleration.
Coordinates: metres, basket at (0, 1.575); the attacker faces -y at the top of the key (heading -pi/2, his right = -x),
the defender faces +y (heading +pi/2, his right = +x). Foot 0 = left, 1 = right."""
import math

PI = math.pi
BASKET = (0.0, 1.575)
r4 = lambda v: round(v, 4)
HEIGHT = {"O1": 1.88, "X1": 1.91, "O2": 1.98, "X2": 1.99}


def dims(pid):
    k = HEIGHT.get(pid, 2.0) / 2.0
    return {"thigh": 0.5 * k, "shin": 0.49 * k, "ankleH": 0.085 * k, "hipW": 0.105 * k}


def hermite(keys, t):
    n = len(keys)
    if t <= keys[0][0]:
        return list(keys[0][1:])
    if t >= keys[-1][0]:
        return list(keys[-1][1:])
    i = 0
    while i < n - 2 and t > keys[i + 1][0]:
        i += 1
    a, b = keys[i], keys[i + 1]
    h = b[0] - a[0]
    u = (t - a[0]) / h

    def tan(k, d):
        if k == 0 or k == n - 1:
            return 0.0
        return (keys[k + 1][d] - keys[k - 1][d]) / (keys[k + 1][0] - keys[k - 1][0])

    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return [h00 * a[d] + h10 * h * tan(i, d) + h01 * b[d] + h11 * h * tan(i + 1, d) for d in range(1, len(a))]


fwd = lambda h: (math.cos(h), math.sin(h))
right = lambda h: (math.sin(h), -math.cos(h))


class Actor:
    def __init__(self, pid, team, x, y, heading, z, lean=0.25, width=0.25, toe=0.12):
        self.pid, self.team = pid, team
        self.pel = [[0.0, x, y, z]]
        self.bod = [[0.0, heading, 0.0, 0.0, lean, 0.0]]
        R = right(heading)
        self.feet0 = [[r4(x - R[0] * width), r4(y - R[1] * width), r4(heading + toe)],
                      [r4(x + R[0] * width), r4(y + R[1] * width), r4(heading - toe)]]
        self.steps, self.look, self.hands = [], [], {}
        self.ev, self.extra = {}, {}

    # ---- keys ----
    def p(self, t, x, y, z):
        self.pel.append([r4(t), r4(x), r4(y), r4(z)])
        return self

    def b(self, t, heading, hipOff=0.0, chestOff=0.0, lean=0.25, roll=0.0):
        self.bod.append([r4(t), r4(heading), r4(hipOff), r4(chestOff), r4(lean), r4(roll)])
        return self

    def lk(self, t, x, y, z):
        self.look.append([r4(t), r4(x), r4(y), r4(z)])
        return self

    def hand(self, side, t, out, f, up, w):
        self.hands.setdefault(str(side), []).append([r4(t), r4(out), r4(f), r4(up), r4(w)])
        return self

    def pos(self, t):
        return hermite(sorted(self.pel), t)

    def head(self, t):
        return hermite(sorted(self.bod), t)[0]

    # ---- footsteps ----
    def st(self, foot, lift, land, w=0.25, f=0.0, yaw=None, toe=0.12, dx=0.0, dy=0.0, at=None, **k):
        """foot lands at the pelvis position at `land` + w to its side (body frame) + f forward (+dx, dy world);
        `at` overrides with an absolute spot"""
        if at is None:
            px, py, _ = self.pos(land)
            h = self.head(land)
            R, F = right(h), fwd(h)
            s = -1 if foot == 0 else 1
            at = (px + R[0] * s * w + F[0] * f + dx, py + R[1] * s * w + F[1] * f + dy)
        h = self.head(land)
        yw = yaw if yaw is not None else h + (toe if foot == 0 else -toe)
        self.steps.append({"foot": foot, "lift": r4(lift), "land": r4(land), "at": [r4(at[0]), r4(at[1])], "yaw": r4(yw), **k})
        return self

    def run(self, t1, t2, cad=0.22, w=0.13, air=0.3):
        """keep running along the pelvis path: alternating steps landing every `cad` s after the last authored one"""
        last = max(self.steps, key=lambda q: q["land"]) if self.steps else None
        foot = 1 - last["foot"] if last else 0
        t = (last["land"] if last else t1) + cad
        while t <= t2 + 1e-6:
            self.st(foot, round(t - air, 4), round(t, 4), w=w, f=0.12, toe=0.05)
            foot = 1 - foot
            t += cad
        return self

    def choreo(self, arms):
        c = {"feet0": self.feet0, "steps": sorted(self.steps, key=lambda s: (s["land"], s["foot"])), "pelvis": sorted(self.pel),
             "body": sorted(self.bod), "look": sorted(self.look) or [[0, 0, 1.575, 1.2]], "arms": arms, "ev": self.ev}
        if self.hands:
            c["hands"] = {k: sorted(v) for k, v in self.hands.items()}
        c.update(self.extra)
        return c


# ---------------------------------------------------------------- world transform (rotation about the basket)
def rot_xy(x, y, th):
    dx, dy = x - BASKET[0], y - BASKET[1]
    c, s = math.cos(th), math.sin(th)
    return BASKET[0] + c * dx - s * dy, BASKET[1] + s * dx + c * dy


def rotate_choreo(c, th):
    if abs(th) < 1e-9:
        return c
    c = dict(c)
    c["feet0"] = [[*map(r4, rot_xy(f[0], f[1], th)), r4(f[2] + th)] for f in c["feet0"]]
    c["steps"] = [{**s, "at": list(map(r4, rot_xy(*s["at"], th))), "yaw": r4(s["yaw"] + th)} for s in c["steps"]]
    c["pelvis"] = [[k[0], *map(r4, rot_xy(k[1], k[2], th)), k[3]] for k in c["pelvis"]]
    c["body"] = [[k[0], r4(k[1] + th), *k[2:]] for k in c["body"]]
    c["look"] = [[k[0], *map(r4, rot_xy(k[1], k[2], th)), k[3]] for k in c["look"]]
    if "flight" in c:
        fl = dict(c["flight"])
        for key in ("rim", "glass"):
            if key in fl:
                fl[key] = [*map(r4, rot_xy(fl[key][0], fl[key][1], th)), fl[key][2]]
        if "miss" in fl:
            m = dict(fl["miss"])
            m["out"] = [*map(r4, rot_xy(m["out"][0], m["out"][1], th)), m["out"][2]]
            fl["miss"] = m
        c["flight"] = fl
    return c


def tracks(ch, dur):
    out = {}
    for pid, c in ch.items():
        out[pid] = []
        t = 0.0
        while t <= dur + 1e-9:
            p = hermite(c["pelvis"], t)
            out[pid].append([r4(t), r4(p[0]), r4(p[1])])
            t = round(t + 0.1, 4)
    return out


# ---------------------------------------------------------------- QC
def foot_at(c, i, t):
    px, py = c["feet0"][i][0], c["feet0"][i][1]
    for s in c["steps"]:
        if s["foot"] != i:
            continue
        if t < s["lift"]:
            return (px, py), True
        if t < s["land"]:
            u = (t - s["lift"]) / (s["land"] - s["lift"])
            e = u * u * u * (u * (u * 6 - 15) + 10)
            return (px + (s["at"][0] - px) * e, py + (s["at"][1] - py) * e), False
        px, py = s["at"]
    return (px, py), True


def qc(play, slide_ids=("X1",), dt=1 / 30):
    """returns a list of issues; empty = pass"""
    ch, dur = play["choreo"], play["duration"]
    issues = []
    stats = {}
    for pid, c in ch.items():
        d = dims(pid)
        L = (d["thigh"] + d["shin"]) * 0.975
        worst_reach, worst_acc, min_w, max_w, t_acc = 0, 0, 9, 0, 0
        prev_v = None
        t = 0.0
        while t <= dur + 1e-9:
            p = hermite(c["pelvis"], t)
            h = hermite(c["body"], t)[0] + hermite(c["body"], t)[1]
            for i in (0, 1):
                (fx, fy), planted = foot_at(c, i, t)
                if not planted:
                    continue
                s = -1 if i == 0 else 1
                R = right(h)
                hx, hy = p[0] + R[0] * s * d["hipW"], p[1] + R[1] * s * d["hipW"]
                horiz = math.hypot(hx - fx, hy - fy)
                vert = p[2] - d["ankleH"]
                need = math.hypot(horiz, vert) / L
                worst_reach = max(worst_reach, need)
                if need > 1.0:
                    issues.append(f"{pid} t={t:.2f} foot {i} out of reach ({need:.2f} of the leg): pelvis would drop")
            (a, pa_), (b, pb_) = foot_at(c, 0, t), foot_at(c, 1, t)
            wv = math.hypot(a[0] - b[0], a[1] - b[1])
            min_w, max_w = min(min_w, wv), max(max_w, wv)
            if wv < 0.16 and pa_ and pb_:
                issues.append(f"{pid} t={t:.2f} planted feet {wv:.2f} m apart (overlap)")
            stance = abs(((hermite(c["body"], t)[0] - c["body"][0][1]) + PI) % (2 * PI) - PI) < 1.0 and hermite(c["body"], t)[3] >= 0.28
            if pid in slide_ids and pa_ and pb_ and stance:
                hh = hermite(c["body"], t)[0]
                R = right(hh)
                side = (b[0] - a[0]) * R[0] + (b[1] - a[1]) * R[1]
                if side < 0.04:
                    issues.append(f"{pid} t={t:.2f} feet crossed / closed in the stance (right-left = {side:.2f} m)")
            q = hermite(c["pelvis"], t + dt)
            v = ((q[0] - p[0]) / dt, (q[1] - p[1]) / dt, (q[2] - p[2]) / dt)
            if prev_v:
                acc = math.hypot(*[(v[j] - prev_v[j]) / dt for j in range(3)])
                if acc > worst_acc:
                    worst_acc, t_acc = acc, t
            prev_v = v
            t = round(t + dt, 6)
        stats[pid] = {"reach_max": round(worst_reach, 3), "pelvis_acc_max": round(worst_acc, 1), "feet_w": [round(min_w, 2), round(max_w, 2)]}
        if worst_acc > 25:
            issues.append(f"{pid} pelvis acceleration peak {worst_acc:.1f} m/s^2 (> 25) at t={t_acc:.2f}")
    # body overlap between players (pelvis circles 0.19 m each, feet 0.07 m)
    ids = list(ch)
    t = 0.0
    min_gap = 9
    while t <= dur + 1e-9:
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ch[ids[i]], ch[ids[j]]
                pa, pb = hermite(a["pelvis"], t), hermite(b["pelvis"], t)
                g = math.hypot(pa[0] - pb[0], pa[1] - pb[1]) - 0.38
                min_gap = min(min_gap, g)
                if g < 0:
                    issues.append(f"{ids[i]}-{ids[j]} t={t:.2f} bodies overlap ({g:.2f} m)")
                for fi in (0, 1):
                    for fj in (0, 1):
                        (fa, pa_), (fb, pb_) = foot_at(a, fi, t), foot_at(b, fj, t)
                        if pa_ and pb_ and math.hypot(fa[0] - fb[0], fa[1] - fb[1]) < 0.16:
                            issues.append(f"{ids[i]}.{fi}-{ids[j]}.{fj} t={t:.2f} feet overlap")
        t = round(t + dt, 6)
    stats["min_body_gap"] = round(min_gap, 3)
    # de-duplicate consecutive frames of the same issue
    seen, out = set(), []
    for s in issues:
        key = s.split(" t=")[0] + (s.split(")")[-1] if ")" in s else "")
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out, stats


# ---------------------------------------------------------------- V2 (2026-12-02): deterministic body separation
def separate(ch, dur, dmin=0.86, dt=0.05, win=0.2):
    """Capsule-aware spacing between players, applied to the CHOREOGRAPHY (no runtime physics, same result every render).
    The V3.2 mesh is bulky (torso capsule r 0.15 m, upper arms swinging up to ~0.3 m outside it): a pelvis-to-pelvis
    distance under ~0.85 m on a drive-by puts an arm or a shoulder inside the other body (qc-dm-collide.mts).
    For every pair the deficit (dmin - distance) is computed on a dt grid, widened by a max filter (+-win s) and smoothed
    (so the push eases in and out, no pop), and each player is moved half of it along the line between the pelvises.
    The pelvis keys are resampled on the dt grid (Catmull-Rom of the original curve, same shape where untouched); planted
    feet move with the offset at their landing time (the leg IK absorbs the small change while planted).
    dmin may be a function of t (a 'too close' teaching shot keeps a smaller distance in its set-up)."""
    ids = list(ch)
    dur = max([dur] + [c["pelvis"][-1][0] for c in ch.values()])  # keep keys authored past the clip end
    n = int(round(dur / dt)) + 1
    ts = [round(i * dt, 4) for i in range(n)]
    off = {pid: [[0.0, 0.0] for _ in ts] for pid in ids}
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ch[ids[i]], ch[ids[j]]
            dfc, dirs = [], []
            for t in ts:
                dm = dmin(t) if callable(dmin) else dmin
                pa, pb = hermite(a["pelvis"], t), hermite(b["pelvis"], t)
                vx, vy = pa[0] - pb[0], pa[1] - pb[1]
                d = math.hypot(vx, vy) or 1e-6
                dfc.append(max(0.0, dm - d))
                dirs.append((vx / d, vy / d))
            w = max(1, int(round(win / dt)))
            mx = [max(dfc[max(0, k - w):k + w + 1]) for k in range(n)]
            sm = []
            for k in range(n):  # triangular smoothing over +-w
                acc = wsum = 0.0
                for q in range(-w, w + 1):
                    if 0 <= k + q < n:
                        ww = w + 1 - abs(q)
                        acc += mx[k + q] * ww
                        wsum += ww
                sm.append(max(acc / wsum, dfc[k]))
            for k in range(n):
                if sm[k] <= 0:
                    continue
                dx, dy = dirs[k]
                off[ids[i]][k][0] += dx * sm[k] / 2
                off[ids[i]][k][1] += dy * sm[k] / 2
                off[ids[j]][k][0] -= dx * sm[k] / 2
                off[ids[j]][k][1] -= dy * sm[k] / 2
    moved = {}
    for pid in ids:
        o = off[pid]
        if max(abs(v[0]) + abs(v[1]) for v in o) < 1e-4:
            continue
        c = ch[pid]
        at = lambda t: o[min(n - 1, max(0, int(round(t / dt))))]
        c["pelvis"] = [[t, r4(p[0] + o[k][0]), r4(p[1] + o[k][1]), r4(p[2])] for k, t in enumerate(ts) for p in [hermite(c["pelvis"], t)]]
        c["feet0"] = [[r4(f[0] + at(0)[0]), r4(f[1] + at(0)[1]), f[2]] for f in c["feet0"]]
        for s in c["steps"]:
            v = at(s["land"])
            s["at"] = [r4(s["at"][0] + v[0]), r4(s["at"][1] + v[1])]
        moved[pid] = round(max(math.hypot(*v) for v in o), 3)
    # feet / knees: a step that lands within fmin of another player's foot (planted or landing) is pushed away along
    # the line between the two feet (the thigh capsules r 0.085 m cross well before the feet touch)
    fmin = 0.34
    for pid in ids:
        for st in sorted(ch[pid]["steps"], key=lambda q: q["land"]):
            for other in ids:
                if other == pid:
                    continue
                for fo in (0, 1):
                    for tt in (st["land"], st["land"] + 0.15):
                        (ox, oy), _ = foot_at(ch[other], fo, tt)
                        vx, vy = st["at"][0] - ox, st["at"][1] - oy
                        d = math.hypot(vx, vy) or 1e-6
                        if d < fmin:
                            k = (fmin - d) / d
                            st["at"] = [r4(st["at"][0] + vx * k), r4(st["at"][1] + vy * k)]
                            moved[f"{pid}.foot"] = round(max(moved.get(f"{pid}.foot", 0), fmin - d), 3)
    return moved
