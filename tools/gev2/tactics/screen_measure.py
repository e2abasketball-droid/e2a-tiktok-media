"""Measure an off-ball screen + double cut play (screener becomes the threat) from its generated play file, in metres and
seconds. Used to compare two versions of the same play (Lithuania Horns V001 vs V002, owner brief 26 Dec 2026).

    python3 tools/gev2/tactics/screen_measure.py PLAY.json [PLAY2.json] --cutter O1 --screener O4 --passer O5 --chaser X1 --helper X4

Coordinates are the coach's (y from the baseline, basket at (0, 1.575)); "below" the screened defender = further from the
baseline (toward half court). Nothing here is a target: it only reports what the animation does."""
import argparse, json, math

HOOP = (0.0, 1.575)


def track(p, pid):
    return p['tracks'][pid]


def at(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return tr[-1][1], tr[-1][2]


d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])


def measure(p, R):
    M, T = p['marks'], {k: track(p, v) for k, v in R.items()}
    defs = [k for k in p['tracks'] if k.startswith('X')]
    out = {}
    c = M['contact.scr']
    S, C, H = at(T['screener'], c), at(T['chaser'], c), at(T['cutter'], c)
    out['screen_contact_t'] = c
    out['screen_set_t'] = M.get('scr.set')
    out['screen_still_before_contact_s'] = round(c - M.get('scr.set', c), 2)
    out['screener_below_chaser_m'] = round(S[1] - C[1], 2)          # + = screener further from the baseline than his target
    out['screener_side_offset_m'] = round(abs(S[0] - C[0]), 2)       # lateral distance screener - screened defender
    out['screener_xy'] = [round(S[0], 2), round(S[1], 2)]
    out['chaser_xy'] = [round(C[0], 2), round(C[1], 2)]
    # first cut: overall direction from screen contact for 0.8 s (0 deg = straight at the baseline)
    s0 = M['cut1.shoulder']
    a, b = at(T['cutter'], c), at(T['cutter'], c + 0.8)
    ang = math.degrees(math.atan2(abs(b[0] - a[0]), max(1e-6, a[1] - b[1])))
    out['first_cut_angle_from_vertical_deg'] = round(ang, 1)
    tt = [s0 + i * 0.02 for i in range(60)]
    out['cutter_closest_to_rim_m'] = round(min(d(at(T['cutter'], t), HOOP) for t in tt), 2)
    out['chaser_to_cutter_0.45s_after_contact_m'] = round(d(at(T['chaser'], c + 0.45), at(T['cutter'], c + 0.45)), 2)
    # help
    hs = M.get('show.' + R['helper'])
    out['help_starts_t'] = hs
    out['help_start_after_shoulder_s'] = round(hs - s0, 2) if hs is not None else None
    h0 = at(T['helper'], s0 - 0.2)
    win = [s0 + i * 0.02 for i in range(int((M['feed.release'] - s0) / 0.02) + 1)]
    dh = [(d(at(T['helper'], t), at(T['cutter'], t)), t) for t in win]
    m, mt = min(dh)
    out['helper_to_cutter_min_m'] = round(m, 2)
    out['helper_to_cutter_min_t'] = round(mt, 2)
    out['helper_travel_m'] = round(d(h0, at(T['helper'], mt)), 2)
    out['helper_start_xy'] = [round(h0[0], 2), round(h0[1], 2)]
    out['helper_help_xy'] = [round(at(T['helper'], mt)[0], 2), round(at(T['helper'], mt)[1], 2)]
    # second cut: space = distance from the screener to the nearest defender while he cuts, catch, release
    ds, cat, rel = M['dive.start'], M['feed.catch'], M['feed.release']
    sp = [min(d(at(T['screener'], t), at(track(p, x), t)) for x in defs) for t in [ds + i * 0.02 for i in range(int((cat - ds) / 0.02) + 1)]]
    out['second_cut_starts_after_help_s'] = round(ds - hs, 2) if hs is not None else None
    out['screener_space_mean_m'] = round(sum(sp) / len(sp), 2)
    out['screener_space_min_m'] = round(min(sp), 2)
    out['helper_to_screener_at_release_m'] = round(d(at(T['helper'], rel), at(T['screener'], rel)), 2)
    out['helper_to_screener_at_catch_m'] = round(d(at(T['helper'], cat), at(T['screener'], cat)), 2)
    near = min(defs, key=lambda x: d(at(track(p, x), cat), at(T['screener'], cat)))
    out['nearest_defender_at_catch'] = [near, round(d(at(track(p, near), cat), at(T['screener'], cat)), 2)]
    out['catch_to_rim_m'] = round(d(at(T['screener'], cat), HOOP), 2)
    fr = M.get('finish.release')
    if fr:
        near = min(defs, key=lambda x: d(at(track(p, x), fr), at(T['screener'], fr)))
        out['nearest_defender_at_shot_release'] = [near, round(d(at(track(p, near), fr), at(T['screener'], fr)), 2)]
    # pass lane: least distance of any defender's body centre to the straight ball line passer->catch, during the flight
    A, B = at(T['passer'], rel), at(T['screener'], cat)
    worst = (9, None)
    for i in range(21):
        u = i / 20
        t = rel + (cat - rel) * u
        bx, by = A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u
        for x in defs:
            q = d((bx, by), at(track(p, x), t))
            if q < worst[0]:
                worst = (q, x)
    out['pass_lane_closest_defender'] = [worst[1], round(worst[0], 2)]
    out['pass_flight_s'] = round(cat - rel, 2)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('plays', nargs='+')
    for k, v in (('cutter', 'O1'), ('screener', 'O4'), ('passer', 'O5'), ('chaser', 'X1'), ('helper', 'X4')):
        ap.add_argument('--' + k, default=v)
    ap.add_argument('--json')
    a = ap.parse_args()
    R = {k: getattr(a, k) for k in ('cutter', 'screener', 'passer', 'chaser', 'helper')}
    res = [measure(json.load(open(f)), R) for f in a.plays]
    keys = list(res[0].keys())
    for k in keys:
        print(f"{k:42s} " + '  |  '.join(str(r.get(k)) for r in res))
    if a.json:
        json.dump({f: r for f, r in zip(a.plays, res)}, open(a.json, 'w'), indent=1)
