#!/usr/bin/env python3
"""research9 visuals: tech radar PNG + physics / tracking / IK result figures (matplotlib, throwaway venv).
usage: /tmp/lab/research9/venv/bin/python -I tools/lab/research9/make_visuals.py --scratch /tmp/lab/research9 --out <dir>
"""
import argparse
import json
import math
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

NAVY, GOLD, DEEP, WHITE, RED = '#0B1C3D', '#C9A24D', '#A9842F', '#FFFFFF', '#C0392B'
HERE = os.path.dirname(os.path.abspath(__file__))
RING_COL = {'ADOPT': GOLD, 'TRIAL': '#E8D9A8', 'HOLD': '#8FA3C7', 'REJECT': RED}


def style(ax):
    ax.set_facecolor(NAVY)
    for s in ax.spines.values():
        s.set_color('#5b6b8c')
    ax.tick_params(colors=WHITE)
    ax.xaxis.label.set_color(WHITE)
    ax.yaxis.label.set_color(WHITE)
    ax.title.set_color(WHITE)


def radar(out):
    d = json.load(open(os.path.join(HERE, 'radar_data.json')))
    rings = d['rings']
    fig = plt.figure(figsize=(16, 11), facecolor=NAVY)
    ax = fig.add_axes([0.02, 0.04, 0.6, 0.88])
    ax.set_facecolor(NAVY)
    ax.set_aspect('equal')
    ax.axis('off')
    R = [1, 2, 3, 4]
    for i, r in enumerate(R[::-1]):
        ax.add_patch(plt.Circle((0, 0), r, color=['#14284f', '#112244', '#0f1f3f', '#0d1b38'][i], zorder=0))
    for r in R:
        ax.add_patch(plt.Circle((0, 0), r, fill=False, color='#5b6b8c', lw=1))
    ax.plot([-4.2, 4.2], [0, 0], color='#5b6b8c', lw=1)
    ax.plot([0, 0], [-4.2, 4.2], color='#5b6b8c', lw=1)
    for i, name in enumerate(rings):
        ax.text(-0.08, R[i] - 0.35, name, color=RING_COL[name], fontsize=11, weight='bold', ha='right')
    qa = [(90, 180), (0, 90), (180, 270), (270, 360)]
    qlab = [(-4.1, 4.15, 'left'), (4.1, 4.15, 'right'), (-4.1, -4.3, 'left'), (4.1, -4.3, 'right')]
    for qi, qn in enumerate(d['quadrants']):
        x, y, ha = qlab[qi]
        ax.text(x, y, qn.upper(), color=GOLD, fontsize=12, weight='bold', ha=ha)
    rng = np.random.default_rng(3)
    legend = {q: [] for q in range(4)}
    for qi in range(4):
        items = [it for it in d['items'] if it['q'] == qi]
        for ri, ring in enumerate(rings):
            its = [it for it in items if it['ring'] == ring]
            for k, it in enumerate(its):
                a0, a1 = qa[qi]
                ang = math.radians(a0 + (a1 - a0) * (k + 1) / (len(its) + 1))
                rr = ri + 0.5 + rng.uniform(-0.18, 0.18)
                x, y = rr * math.cos(ang), rr * math.sin(ang)
                mk = 'o' if it['tested'] else 'D'
                ax.scatter([x], [y], s=330, color=RING_COL[ring], marker=mk, edgecolor=WHITE if it['tested'] else NAVY, lw=1.5, zorder=3)
                ax.text(x, y, str(it['id']), color=NAVY, fontsize=8.5, ha='center', va='center', weight='bold', zorder=4)
        legend[qi] = items
    ax.set_xlim(-4.4, 4.4)
    ax.set_ylim(-4.5, 4.5)
    lx = fig.add_axes([0.62, 0.04, 0.37, 0.88])
    lx.axis('off')
    lx.set_facecolor(NAVY)
    yy = 0.98
    lx.text(0, yy, 'E2A TECH RADAR  S2  (21 Dec 2026)', color=WHITE, fontsize=15, weight='bold', transform=lx.transAxes)
    yy -= 0.035
    lx.text(0, yy, 'circle = functional test run here   diamond = desk review only', color='#c8d0e0', fontsize=9.5, transform=lx.transAxes)
    for qi, qn in enumerate(d['quadrants']):
        yy -= 0.04
        lx.text(0, yy, qn, color=GOLD, fontsize=11.5, weight='bold', transform=lx.transAxes)
        for it in legend[qi]:
            yy -= 0.0245
            lx.text(0.02, yy, f"{it['id']:>2}  {it['name']}", color=WHITE, fontsize=9.5, transform=lx.transAxes)
            lx.text(0.86, yy, it['ring'], color=RING_COL[it['ring']], fontsize=9.5, weight='bold', transform=lx.transAxes)
    fig.savefig(os.path.join(out, 'S2_TECH_RADAR.png'), dpi=110, facecolor=NAVY)
    plt.close(fig)


def physics(scratch, out):
    rep = json.load(open(os.path.join(scratch, 'phys/physics_report.json')))
    bake = json.load(open(os.path.join(scratch, 'phys/baked_samples.json')))
    arc = json.load(open(os.path.join(scratch, 'shot_arc.json')))
    fig, axs = plt.subplots(1, 3, figsize=(18, 6), facecolor=NAVY)
    # 1: engine shot (fixed apex) vs gravity-true arc for the same T and distance (free-throw-ish 6.5 m, T 1.07 s)
    ax = axs[0]; style(ax)
    T, d, r0, aim = 1.07, 6.5, 2.6, 3.10
    u = np.linspace(0, 1, 100)
    z_eng = r0 + (aim - r0) * u + (4.75 - (r0 + 3.05) / 2) * 4 * u * (1 - u)
    vz0 = (aim - r0 + 0.5 * 9.81 * T * T) / T
    t = u * T
    z_g = r0 + vz0 * t - 0.5 * 9.81 * t * t
    ax.plot(d * (1 - u), z_eng, color=RED, lw=2.5, label='engine today (apex fixed 4.75 m, a = -13.3 m/s2)')
    ax.plot(d * (1 - u), z_g, color=GOLD, lw=2.5, label=f'gravity-true, same T (apex {z_g.max():.2f} m)')
    ax.axhline(3.05, color='#5b6b8c', ls=':')
    ax.set_xlabel('distance to hoop (m)'); ax.set_ylabel('height (m)')
    ax.set_title(f"Shot arc: {arc['summary']['shot']['n']} catalogue shots, engine a = {arc['summary']['shot']['engine_az_p10_p50_p90'][1]} m/s2 (p50)")
    ax.invert_xaxis(); ax.legend(facecolor=NAVY, labelcolor=WHITE, fontsize=8.5, loc='lower center')
    # 2: Rapier miss trajectories (side view: distance from hoop centre vs height)
    ax = axs[1]; style(ax)
    cols = [GOLD, '#E8D9A8', '#8FA3C7', WHITE, DEEP, '#6fd1a0']
    for (k, v), c in zip(bake.items(), cols):
        tr = np.array(v['rapier'])
        dist = np.hypot(tr[:, 1] - 0, tr[:, 2] - 1.575)
        sgn = np.sign((tr[:, 1] - v['p0'][0]) * 0 + 1)
        ax.plot(dist * sgn, tr[:, 3], color=c, lw=1.8, label=f"{k.split('|')[0]} d{k.split('|')[1]} l{k.split('|')[2]}: {v['outcome']}")
    ax.axhline(3.05, color='#5b6b8c', ls=':')
    ax.set_xlim(0, 8); ax.set_ylim(0, 5.2)
    ax.set_xlabel('distance from hoop centre (m)'); ax.set_ylabel('height (m)')
    ax.set_title('Rapier: shot -> rim / board -> floor (deterministic, 7 ms/shot)')
    ax.legend(facecolor=NAVY, labelcolor=WHITE, fontsize=7.5, loc='upper right')
    # 3: first floor contact distance of misses by spot (p10-p90) vs analytic constant
    ax = axs[2]; style(ax)
    spots = list(rep['rapier']['bySpot'])
    for i, s in enumerate(spots):
        v = rep['rapier']['bySpot'][s]['landDist']
        ax.plot([i, i], [v['p10'], v['p90']], color=GOLD, lw=6, solid_capstyle='round')
        ax.scatter([i], [v['p50']], color=WHITE, zorder=3, s=40)
    ax.axhline(rep['rapier']['bySpot'][spots[0]]['analyticLandDist'], color=RED, lw=2, ls='--', label='engine miss model: always 2.27 m')
    ax.set_xticks(range(len(spots))); ax.set_xticklabels(spots, rotation=20, color=WHITE)
    ax.set_ylabel('miss lands at (m from hoop)')
    ax.set_title('Where misses land: Rapier p10-p50-p90 vs engine')
    ax.legend(facecolor=NAVY, labelcolor=WHITE, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, 'S2_R9_physics.png'), dpi=100, facecolor=NAVY)
    plt.close(fig)


def tracking(scratch, out):
    tr = json.load(open(os.path.join(scratch, 'tracking.json')))
    rows = tr['rows']
    trk = ['greedy-iou', 'sort', 'bytetrack', 'ocsort']
    sc = ['clean', 'realistic', 'hard']
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.5), facecolor=NAVY)
    for ax, met, title in [(axs[0], 'IDF1', 'IDF1 (identity kept), mean of 3 plays x 3 seeds'), (axs[1], 'IDsw', 'ID switches per clip (~5-10 s)')]:
        style(ax)
        w = 0.2
        for j, t in enumerate(trk):
            vals = [np.mean([r[met] for r in rows if r['tracker'] == t and r['scenario'] == s]) for s in sc]
            ax.bar(np.arange(3) + (j - 1.5) * w, vals, w, label=t, color=[ '#8FA3C7', '#E8D9A8', GOLD, RED][j])
        ax.set_xticks(range(3)); ax.set_xticklabels(sc)
        ax.set_title(title)
        if met == 'IDsw':
            ax.set_yscale('log')
        ax.legend(facecolor=NAVY, labelcolor=WHITE, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, 'S2_R9_tracking.png'), dpi=100, facecolor=NAVY)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scratch', default='/tmp/lab/research9')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    radar(a.out)
    physics(a.scratch, a.out)
    tracking(a.scratch, a.out)
    print('ok', os.listdir(a.out))


if __name__ == '__main__':
    main()
