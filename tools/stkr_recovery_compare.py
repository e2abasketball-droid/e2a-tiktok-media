#!/usr/bin/env python3
"""Stack PnR Remastered V2: X1 recovery comparison (A = V1 hand path, B = compact, C = competitive trailing).
Same offensive animation for all three (generator STKR_RECOVERY=A|B|C, plays in /tmp/stkr2/recX). Distances are CENTRE-TO-CENTRE
horizontal distances in play metres (court = FIBA metres, rim at y 1.575) read from the play tracks the renderer uses.
  python3 -I tools/stkr_recovery_compare.py --dirs /tmp/stkr2/recA /tmp/stkr2/recB /tmp/stkr2/recC --out report.md --json r.json [--png topdown.png]"""
import argparse, json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'template', 'tactical', 'specs'))
import screen_recovery as SR  # noqa: E402
ap = argparse.ArgumentParser(); ap.add_argument("--dirs", nargs="+"); ap.add_argument("--out"); ap.add_argument("--json"); ap.add_argument("--png"); a = ap.parse_args()
rows = {}
for d in a.dirs:
    k = d.rstrip('/')[-1]
    p = json.load(open(os.path.join(d, 'stkr-three.json'))); m = p['marks']; tr = p['tracks']
    # contact = first frame X1 is within 0.65 m of O5 after the screen is set (same rule for all variants)
    t, contact = m['scrSet'], None
    while t < m['decide']:
        a_, b_ = SR._at(tr['X1'], t), SR._at(tr['O5'], t)
        if math.hypot(a_[0] - b_[0], a_[1] - b_[1]) < 0.65:
            contact = t; break
        t += 1 / 120
    cb = contact or m['bump']
    r = SR.measure(tr['X1'], tr['O1'], tr['O5'], cb, m['decide'], m['o1go'] - 0.5, m['decide'] + 1.0)
    # delay: time X1 spends under 1.5 m/s after the contact (real play time)
    slow, t = 0.0, cb
    while t < cb + 1.5:
        a_, b_ = SR._at(tr['X1'], t), SR._at(tr['X1'], t + 1 / 120)
        if math.hypot(b_[0] - a_[0], b_[1] - a_[1]) * 120 < 1.5:
            slow += 1 / 120
        t += 1 / 120
    # max speed and max acceleration of X1 in the window
    vs = []
    t = cb - 0.5
    while t < m['decide'] + 1.0:
        a_, b_ = SR._at(tr['X1'], t), SR._at(tr['X1'], t + 1 / 30)
        vs.append(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) * 30); t += 1 / 30
    acc = max(abs(vs[i + 1] - vs[i]) * 30 for i in range(len(vs) - 1))
    over2, frozen, t = 0.0, 0.0, m['o1go']
    while t < m['decide'] + 1.0:
        a_, b_ = SR._at(tr['X1'], t), SR._at(tr['O1'], t)
        if math.hypot(a_[0] - b_[0], a_[1] - b_[1]) > 2.0:
            over2 += 1 / 120
        c_ = SR._at(tr['X1'], t + 1 / 120)
        if t < m['o1end'] and math.hypot(c_[0] - a_[0], c_[1] - a_[1]) * 120 < 0.05:   # frozen while the ball handler moves
            frozen += 1 / 120
        t += 1 / 120
    r.update({'time_sep_over_2m_s': round(over2, 2), 'frozen_time_after_o1_go_s': round(frozen, 2), 'contact_t': round(cb, 3), 'slow_time_after_contact_s': round(slow, 2), 'max_speed': round(max(vs), 2),
              'max_accel_30hz': round(acc, 1)})
    rows[k] = r
keys = list(next(iter(rows.values())).keys())
md = ['| metric (centre-to-centre, m / s) | ' + ' | '.join(rows) + ' |', '|---|' + '---|' * len(rows)]
md += ['| %s | %s |' % (k, ' | '.join(str(rows[c][k]) for c in rows)) for k in keys]
open(a.out, 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))
if a.json:
    json.dump(rows, open(a.json, 'w'), indent=1)
if a.png:   # top-down trajectories, rim at the TOP (same orientation as the overhead shot of the reel)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    names = {'A': 'A  V1 path', 'B': 'B  compact recovery', 'C': 'C  competitive trailing (V2)'}
    fig, axs = plt.subplots(1, len(a.dirs), figsize=(5.2 * len(a.dirs), 6.4), facecolor='#0B1C3D')
    for ax, d in zip(axs, a.dirs):
        k = d.rstrip('/')[-1]; p = json.load(open(os.path.join(d, 'stkr-three.json'))); m = p['marks']; tr = p['tracks']
        t0, t1 = m['o1go'] - 0.4, m['decide'] + 0.5
        ts = [t0 + i * (t1 - t0) / 200 for i in range(201)]
        for pid, col, lw in (('O1', '#FFFFFF', 2.2), ('X1', '#E5484D', 2.6), ('O5', '#C9A24D', 1.6)):
            xy = [SR._at(tr[pid], t) for t in ts]
            ax.plot([q[0] for q in xy], [q[1] for q in xy], color=col, lw=lw, label=pid)
            for tm, mk in ((rows[k]['contact_t'], 'o'), (m['decide'], 's')):
                q = SR._at(tr[pid], tm); ax.plot(q[0], q[1], mk, color=col, ms=6)
        ax.plot(0, 1.575, 'o', color='#FF8C00', ms=9)
        ax.set_xlim(-3.0, 5.0); ax.set_ylim(10.0, 1.0); ax.set_aspect('equal'); ax.set_facecolor('#132a55')
        ax.set_title('%s\nmax sep %.2f m | at decision %.2f m' % (names.get(k, k), rows[k]['max_sep'], rows[k]['sep_at_decision']), color='white', fontsize=11)
        ax.tick_params(colors='#9fb0cc'); ax.legend(loc='lower right', fontsize=8)
    fig.text(0.5, 0.01, 'o = contact with the screen   s = decision moment   orange = rim (top)   metres, centre-to-centre', color='#9fb0cc', ha='center', fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(a.png, dpi=130, facecolor=fig.get_facecolor())
