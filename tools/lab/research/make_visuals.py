#!/usr/bin/env python3
"""E2A Research Lab: figures for the showroom (needs matplotlib; run it in the lab venv, not a repo dependency).
  python tools/lab/research/make_visuals.py --scratch /tmp/lab/research --out <dir>
"""
import argparse, glob, json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle, Circle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decision_sim as DS  # noqa: E402
import motion_match as MM  # noqa: E402

NAVY, GOLD, DGOLD, RED = '#0B1C3D', '#C9A24D', '#A9842F', '#C0392B'


def court(ax):
    ax.set_facecolor('#F4EFE6')
    ax.plot([-7.5, 7.5], [0, 0], color=NAVY, lw=1)
    ax.add_patch(Rectangle((-2.45, 0), 4.9, 5.8, fill=False, ec=NAVY, lw=1))
    ax.add_patch(Arc((0, 1.575), 13.5, 13.5, theta1=12, theta2=168, ec=NAVY, lw=1))
    ax.plot([-6.6, -6.6], [0, 2.99], color=NAVY, lw=1); ax.plot([6.6, 6.6], [0, 2.99], color=NAVY, lw=1)
    ax.add_patch(Circle((0, 1.575), 0.23, fill=False, ec=DGOLD, lw=1.5))
    ax.set_xlim(-7.6, 7.6); ax.set_ylim(-0.3, 11.5); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])


def fig_decisions(out):
    DS.MODEL = 1
    cache = {}
    n = len(DS.CASES); cols = 5; rows = math.ceil(n / cols)
    fig, axs = plt.subplots(rows, cols, figsize=(cols * 3.6, rows * 4.3))
    for ax, (pid, t, exp, why) in zip(axs.flat, DS.CASES):
        if pid not in cache:
            cache[pid] = DS.dump(pid)
        play, frames = cache[pid]; fr = DS.frame_at(frames, t); opts = DS.options(play, fr); s = DS.State(play, fr)
        court(ax); h = s.holder; vals = {o['id']: o['value'] for o in opts}; vmax = max(vals.values()) or 1
        for o in s.off:
            if o != h:
                v = vals.get('pass:' + o, 0)
                ax.annotate('', xy=s.pos[o], xytext=s.pos[h], arrowprops=dict(arrowstyle='->', color=GOLD,
                            lw=0.6 + 3.5 * v / vmax, alpha=0.35 + 0.65 * v / vmax))
        for k, p in s.pos.items():
            off = k in s.off
            ax.scatter(*p, s=110 if k == h else 70, c=NAVY if off else 'white', edgecolors=NAVY if off else RED, zorder=3)
            ax.text(p[0], p[1] + 0.45, k, ha='center', fontsize=6.5, color=NAVY)
        top = opts[0]['id']; hit = DS.check(exp, top)
        ax.set_title(f"{pid}\nt={fr['t']:.2f}  coached: {exp}\nsim: {top} {'OK' if hit else 'MISS'}", fontsize=7.5,
                     color=NAVY if hit else RED)
        ax.text(-7.4, 11.2, '\n'.join(f"{o['id']}: {o['value']:.2f}" for o in opts[:4]), fontsize=6, va='top', color=NAVY)
    for ax in list(axs.flat)[n:]:
        ax.axis('off')
    fig.suptitle('E2A Research Lab D - decision simulator v1 on coached branch plays (value = expected-points PROXY, not a probability)',
                 fontsize=10, color=NAVY)
    fig.tight_layout(); fig.savefig(out, dpi=110); plt.close(fig)


def fig_motion(scratch, out):
    d = json.load(open(os.path.join(scratch, 'mm', 'horns_a.json'))); res = json.load(open(os.path.join(scratch, 'mm', 'mm_horns_a.json')))
    fr = d['players']['O5']['frames']; E = MM.engine_joints(fr); root = np.array([f['root'] for f in fr], float)
    db = MM.load_db(); Fdb, poses, meta, _ = MM.prep_db(db, float(np.median(E['pelvis'][:, 2])))
    fwd = MM.facing_from_hips(E['hipL'], E['hipR']); W, idx, jumps, te, jp = MM.run_match(Fdb, poses, meta, root, fwd)
    fig, axs = plt.subplots(1, 3, figsize=(15, 5))
    sl = slice(80, 160)
    for J, lab, c in ((E, 'engine V3.3 (procedural)', NAVY), (W, 'motion matching (2 mocap clips)', GOLD)):
        for s_, ls in (('L', '-'), ('R', '--')):
            a = J['heel' + s_][sl]; axs[0].plot(a[:, 0], a[:, 1], ls, color=c, lw=1.2, label=f'{lab} heel {s_}')
    axs[0].plot(root[sl, 0], root[sl, 1], ':', color='grey', label='play root track'); axs[0].set_aspect('equal')
    axs[0].set_title('O5 horns-rp-a-help, 2.7-5.3 s: heel paths (top view, m)', fontsize=9); axs[0].legend(fontsize=6)
    pids = list(res); x = np.arange(len(pids))
    axs[1].bar(x - 0.2, [res[p]['engine_skate_mps'][0] for p in pids], 0.4, color=NAVY, label='engine')
    axs[1].bar(x + 0.2, [res[p]['mm_skate_mps'][0] for p in pids], 0.4, color=GOLD, label='motion matching')
    axs[1].set_xticks(x, pids); axs[1].set_ylabel('m/s'); axs[1].set_title('foot skate while in contact (moving frames)', fontsize=9); axs[1].legend(fontsize=7)
    sp = np.linalg.norm(np.gradient(root, axis=0), axis=1) * 30
    axs[2].plot(np.arange(len(sp)) / 30, sp, color=NAVY, label='O5 root speed')
    for j in jumps:
        axs[2].axvline(j / 30, color=GOLD, lw=0.5, alpha=0.6)
    axs[2].set_title(f'database jumps (gold lines): {len(jumps)} in {len(sp) / 30:.1f} s', fontsize=9); axs[2].set_xlabel('s'); axs[2].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(out, dpi=110); plt.close(fig)


def fig_pose(scratch, out):
    rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(scratch, 'out_pose', 'IMG_*.json')))]
    clips = sorted({r['clip'] for r in rows}); models = ['pose_landmarker_lite.task', 'pose_landmarker_full.task', 'pose_landmarker_heavy.task']
    fig, axs = plt.subplots(1, 3, figsize=(14, 4))
    for k, (key, title) in enumerate((('ms_per_frame_median', 'ms / frame (CPU, 720 px, shared machine)'),
                                      ('detect_rate', 'detection rate (main person)'),
                                      ('jitter_pct_body_height', 'median |2nd diff| of joints, % body height'))):
        for i, m in enumerate(models):
            vals = [next((r[key] for r in rows if r['clip'] == c and r['model'] == m), 0) for c in clips]
            axs[k].bar(np.arange(len(clips)) + (i - 1) * 0.27, vals, 0.27, label=m.split('_')[-1].split('.')[0],
                       color=[NAVY, GOLD, DGOLD][i])
        axs[k].set_xticks(np.arange(len(clips)), [c.split('.')[0] for c in clips], fontsize=8); axs[k].set_title(title, fontsize=9)
    axs[0].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(out, dpi=110); plt.close(fig)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--scratch', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    fig_pose(a.scratch, os.path.join(a.out, 'A_pose_metrics.png'))
    fig_motion(a.scratch, os.path.join(a.out, 'B_motion_matching.png'))
    fig_decisions(os.path.join(a.out, 'D_decision_cases.png'))
    print('ok', os.listdir(a.out))
