#!/usr/bin/env python3
"""E2A_MOTION_QA foot-contact report + debug visualisation (2026-11-30, 2-1-2 defense V2).

Input: the per-frame dump of template/scripts/motion-dump-v4.mts (the SOLVED skeleton the renderer draws).

Report (JSON / Markdown): for every player and foot, every planted interval (engine flag planted and support > 0.5)
with its duration, the horizontal drift of the heel point while the heel is on the floor (z < 2 cm), of the toe point
while the toe is on the floor, and the CONTACT drift = the smaller of the two (a foot rolling onto its ball before the
lift moves the heel up, not the contact). Also the root-vs-stride check: the horizontal distance from the hip centre
to each supporting ankle (a leg that cannot reach its planted foot = root outruns the stride).

Visualisation (--video): a top-down 1080x1920 debug film, no tactical graphics: half court lines, each player's root
trajectory (trail), footprints of every planted interval (left = cyan, right = orange; red when the contact drift
exceeds the tolerance), the current support state (filled = planted), and a running counter of contacts / max drift.

  python3 tools/motion/foot_contacts.py --dump mdump.json --out report.json --md report.md [--video out.mp4 --fps 30]
"""
import argparse, json, math, os, subprocess, tempfile

TOL = 0.02  # m per contact (the motion validator's foot_slide tolerance)


def contacts(fr, side):
    """planted intervals of one foot: list of dict(t0, t1, heel_drift, toe_drift, drift, pos)"""
    S = "L" if side == 0 else "R"
    out, cur = [], None
    for f in fr:
        ft = f["feet"][side]
        on = ft["planted"] and ft["support"] > 0.5
        J = f["J"]
        if on:
            if cur is None:
                cur = {"t0": f["t"], "heel": [], "toe": []}
            cur["t1"] = f["t"]
            if J["heel" + S][2] < 0.02:
                cur["heel"].append(J["heel" + S][:2])
            if J["toe" + S][2] < 0.02:
                cur["toe"].append(J["toe" + S][:2])
        elif cur is not None:
            out.append(cur)
            cur = None
    if cur is not None:
        out.append(cur)
    res = []
    for c in out:
        def drift(pts):
            if len(pts) < 2:
                return None
            p0 = pts[0]
            return max(math.hypot(p[0] - p0[0], p[1] - p0[1]) for p in pts)
        hd, td = drift(c["heel"]), drift(c["toe"])
        ds = [d for d in (hd, td) if d is not None]
        pts = c["heel"] or c["toe"]
        res.append({"t0": round(c["t0"], 3), "t1": round(c["t1"], 3), "dur": round(c["t1"] - c["t0"], 3),
                    "heel_drift": None if hd is None else round(hd, 4), "toe_drift": None if td is None else round(td, 4),
                    "drift": round(min(ds), 4) if ds else 0.0,
                    "pos": [round(sum(p[0] for p in pts) / len(pts), 3), round(sum(p[1] for p in pts) / len(pts), 3)] if pts else None})
    return res


def snaps(fr, hz):
    """largest one-frame CHANGE of horizontal velocity (m/s) of a toe / heel point near the floor (z < 3 cm in three
    frames): a swing that ends away from its planted spot snaps the foot at touchdown; a low but smooth swing does not"""
    worst, at = 0.0, 0.0
    for a, b, c in zip(fr, fr[1:], fr[2:]):
        for P in ("toeL", "toeR", "heelL", "heelR"):
            p, q, r = a["J"][P], b["J"][P], c["J"][P]
            if max(p[2], q[2], r[2]) < 0.03:
                dv = math.hypot(r[0] - 2 * q[0] + p[0], r[1] - 2 * q[1] + p[1]) * hz
                if dv > worst:
                    worst, at = dv, c["t"]
    return round(worst, 2), round(at, 3)


def reach(fr, leg):
    """max hip-centre -> supporting-ankle distance / leg length (3D) per player"""
    worst, at = 0.0, 0.0
    for f in fr:
        J = f["J"]
        for side, S in ((0, "L"), (1, "R")):
            if f["feet"][side]["support"] < 0.5:
                continue
            r = math.dist(J["hip" + S], J["an" + S]) / leg
            if r > worst:
                worst, at = r, f["t"]
    return round(worst, 3), round(at, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", required=True); ap.add_argument("--out", required=True); ap.add_argument("--md")
    ap.add_argument("--video"); ap.add_argument("--fps", type=int, default=30); ap.add_argument("--title", default="")
    a = ap.parse_args()
    d = json.load(open(a.dump))
    rep = {"play": d["play"], "tolerance_m": TOL, "players": {}}
    for pid, p in d["players"].items():
        fr = p["frames"]
        cs = {"L": contacts(fr, 0), "R": contacts(fr, 1)}
        allc = cs["L"] + cs["R"]
        rr, rt = reach(fr, p["leg"])
        sv, st = snaps(fr, d["hz"])
        rep["players"][pid] = {"contacts": len(allc), "drift_max": max([c["drift"] for c in allc] or [0]),
                               "over_tol": sum(1 for c in allc if c["drift"] > TOL), "planted_s": round(sum(c["dur"] for c in allc), 2),
                               "reach_max": rr, "reach_at": rt,
                               "snap_max_ms": sv, "snap_at": st, "feet": cs}
    json.dump(rep, open(a.out, "w"), indent=1)
    if a.md:
        L = [f"# Foot contacts: {d['play']}", "", f"Contact drift = min(heel drift while the heel is down, toe drift while the toe is down), "
             f"per planted interval. Tolerance {TOL * 100:.0f} cm. Reach = hip -> supporting ankle / leg length. "
             f"Snap = largest one-frame change of horizontal velocity of a toe / heel point near the floor (z < 3 cm), m/s.", "",
             "| player | contacts | planted s | drift max (cm) | over tol | reach max | at | snap max (dv m/s) | at |", "|---|---|---|---|---|---|---|---|---|"]
        for pid, r in rep["players"].items():
            L.append(f"| {pid} | {r['contacts']} | {r['planted_s']} | {r['drift_max'] * 100:.1f} | {r['over_tol']} | {r['reach_max']} | {r['reach_at']} | {r['snap_max_ms']} | {r['snap_at']} |")
        open(a.md, "w").write("\n".join(L) + "\n")
    print(json.dumps({k: {x: v[x] for x in ("contacts", "drift_max", "over_tol", "reach_max", "snap_max_ms", "snap_at")} for k, v in rep["players"].items()}))
    if a.video:
        render(d, rep, a.video, a.fps, a.title)


def render(d, rep, out, fps, title):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1080, 1920
    # engine half court: x -7.5..7.5, y -1.2..10.5 (basket at y 1.575, baseline y 0)
    S = 66.0
    ox, oy = W / 2, 380
    P = lambda x, y: (ox - x * S, oy + y * S)  # x mirrored so the offence's right is screen-right (owner view)
    try:
        F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    except OSError:
        F = f2 = ImageFont.load_default()
    COL = {"X": (230, 236, 248), "O": (201, 162, 77)}
    base = Image.new("RGB", (W, H), (11, 28, 61))
    g = ImageDraw.Draw(base)
    line = (150, 160, 190)
    g.line([P(7.5, 0), P(-7.5, 0)], fill=line, width=3)
    g.rectangle([P(2.45, 0)[0], P(2.45, 0)[1], P(-2.45, 5.8)[0], P(-2.45, 5.8)[1]], outline=line, width=3)
    bx, by = P(0, 1.575)
    g.ellipse([bx - 15, by - 15, bx + 15, by + 15], outline=(255, 120, 60), width=4)
    arc = [P(6.75 * math.sin(a / 100), 1.575 + 6.75 * math.cos(a / 100)) for a in range(-148, 149)]
    g.line([P(6.6, 0), P(6.6, 1.575 + math.sqrt(6.75 ** 2 - 6.6 ** 2))], fill=line, width=3)
    g.line([P(-6.6, 0), P(-6.6, 1.575 + math.sqrt(6.75 ** 2 - 6.6 ** 2))], fill=line, width=3)
    g.line(arc, fill=line, width=3)
    hz = d["hz"]
    n = int(d["duration"] * fps)
    tmp = tempfile.mkdtemp()
    pl = d["players"]
    for i in range(n + 1):
        t = i / fps
        k = min(len(next(iter(pl.values()))["frames"]) - 1, int(round(t * hz)))
        im = base.copy()
        dr = ImageDraw.Draw(im)
        dr.text((40, 40), "FOOT-CONTACT DIAGNOSTIC", font=F, fill=(201, 162, 77))
        dr.text((40, 82), title or d["play"], font=f2, fill=(230, 236, 248))
        dr.text((40, 116), f"t = {t:5.2f} s   footprints: L cyan, R orange, red = drift > {TOL * 100:.0f} cm   line = root path", font=f2, fill=(180, 190, 210))
        ytxt = 1250
        for pid, p in pl.items():
            fr = p["frames"]
            # root trail (last 2 s)
            tr = [P(*fr[j]["root"]) for j in range(max(0, k - 2 * hz), k + 1, 2)]
            if len(tr) > 1:
                dr.line(tr, fill=COL[pid[0]] if pid[0] == "X" else (160, 130, 70), width=2)
            for side, Sx, col in ((0, "L", (80, 220, 240)), (1, "R", (255, 150, 60))):
                for c in rep["players"][pid]["feet"][Sx]:
                    if c["t0"] > t or c["pos"] is None or c["t1"] < t - 1.5:
                        continue
                    x, y = P(*c["pos"])
                    bad = c["drift"] > TOL
                    active = c["t0"] <= t <= c["t1"]
                    r = 7 if active else 4
                    cc = (255, 60, 60) if bad else col
                    if active:
                        dr.ellipse([x - r, y - r, x + r, y + r], fill=cc)
                    else:
                        dr.ellipse([x - r, y - r, x + r, y + r], outline=cc, width=2)
            J = fr[k]["J"]
            px, py = P(J["pelvis"][0], J["pelvis"][1])
            dr.ellipse([px - 11, py - 11, px + 11, py + 11], outline=COL[pid[0]], width=3)
            dr.text((px + 14, py - 30), pid, font=f2, fill=COL[pid[0]])
        for pid, r in rep["players"].items():
            done = [c for s in ("L", "R") for c in r["feet"][s] if c["t1"] <= t]
            mx = max([c["drift"] for c in done] or [0])
            dr.text((40 if pid[0] == "X" else 560, ytxt + 46 * (int(pid[1]) - 1)),
                    f"{pid}  contacts {len(done):3d}  max drift {mx * 100:4.1f} cm", font=f2, fill=(255, 90, 90) if mx > TOL else (230, 236, 248))
        im.save(os.path.join(tmp, f"{i:05d}.png"))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", os.path.join(tmp, "%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", out], check=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)


if __name__ == "__main__":
    main()
