#!/usr/bin/env python3
"""E2A INNOVATION LAB - ball: OPT-IN 'pocket pass' orientation limit (2026-12-20). PROPOSAL, not a production default.

Problem: tools/e2a_ball_control.py PASS_ORIENTATION limits the body-vs-target angle at release by style (chest 35,
bounce 40, overhead 50, handoff 110 deg). spain-a-roll O1->O5 (the pocket pass to the roller after the ball screen) is
authored as 'chest' and sits at 55 deg (50 deg 0.2 s before): FAIL by the chest rule.

Proposal: a 'pocket' class with limit 60 deg at release (75 deg at t0-0.2, lower body 70 deg). Why (basketball
reasoning, sources not live-verified in this container):
  * a pocket pass is a ONE-HAND push/bounce pass delivered OFF THE DRIBBLE from the dribbling-hand side, in the gap
    between the screener's defender and the ball-handler's defender, to the screener rolling;
  * the handler keeps his shoulders and hips pointing DOWNHILL (towards the rim / his defender) to keep the drive threat
    alive and to hold the help; the arm, not the chest, aims the pass. So 45-60 deg between the body heading and the
    receiver is the normal look of that pass, not a "pass without squaring up";
  * above ~60 deg the pass goes behind the hip (wrap-around) - a different, rarer skill: keep it flagged.
A pass qualifies as pocket ONLY with --pocket (opt-in) AND either the event says style 'pocket', or all of:
  passer was dribbling until <= 0.30 s before t0, the receiver set a 'screen' action that started before t0 and ended
  <= 3.0 s before t0, pass length <= 6.5 m, style chest/bounce. Without --pocket the verdict equals the base rule.
Recommendation (not imposed): author such passes with style 'bounce' (engine draws the floor bounce) and, if the owner
agrees, accept style 'pocket' in e2a_ball_control.py's LIM table with 60 deg.

  python3 -I tools/lab/ball/pocket_pass.py --play P.json --dump D.json [--pocket]
"""
import argparse
import json
import math

BASE = {'chest': 35, 'bounce': 40, 'overhead': 50, 'handoff': 110}
POCKET = dict(release=60, prep=75, lower=70, max_len=6.5, screen_window=3.0, dribble_gap=0.30)


def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi


def _fr(F, fps, t):
    return F[max(0, min(len(F) - 1, int(round(t * fps))))]


def is_pocket(play, e, dist):
    if e.get('style') == 'pocket':
        return True, 'style pocket'
    if e.get('style', 'chest') not in ('chest', 'bounce'):
        return False, 'style not chest/bounce'
    drib = [h for h in play['ball'] if h['type'] == 'hold' and h['player'] == e['from'] and h.get('dribble')
            and h['from'] < e['t0'] and e['t0'] - h['to'] <= POCKET['dribble_gap']]
    if not drib:
        return False, 'not off the dribble'
    scr = [a for a in play.get('actions', {}).get(e['to'], []) if a.get('type') == 'screen' and a['from'] < e['t0']
           and e['t0'] - a['to'] <= POCKET['screen_window']]
    if not scr:
        return False, 'receiver did not screen just before'
    if dist > POCKET['max_len']:
        return False, f'too long ({dist:.1f} m)'
    return True, f'off the dribble to the screener ({scr[0]["from"]}-{scr[0]["to"]} s), {dist:.1f} m'


def evaluate(play, dump, pocket=False):
    F, fps = dump['frames'], dump['fps']
    rows = []
    for e in play['ball']:
        if e['type'] != 'pass':
            continue
        st = e.get('style', 'chest')
        A = _fr(F, fps, e['t0'])['P'][e['from']]
        tgt = (_fr(F, fps, e['t1']) if st != 'handoff' else _fr(F, fps, e['t0']))['P'][e['to']][:2]
        ang = math.atan2(tgt[1] - A[1], tgt[0] - A[0])
        d0 = abs(math.degrees(wrap(A[4] - ang)))
        Ap = _fr(F, fps, e['t0'] - 0.2)['P'][e['from']]
        dp = abs(math.degrees(wrap(Ap[4] - math.atan2(tgt[1] - Ap[1], tgt[0] - Ap[0]))))
        low = max(abs(math.degrees(wrap(_fr(F, fps, e['t0'] - k)['P'][e['from']][5] - ang))) for k in (0.2, 0.1, 0.0))
        dist = math.dist(A[:2], tgt)
        cand, why = is_pocket(play, e, dist)
        if pocket and cand:
            lim, prep, lowlim, cls = POCKET['release'], POCKET['prep'], POCKET['lower'], 'pocket'
        else:
            lim = BASE.get(st, 35); prep, lowlim, cls = lim + 15, lim + 10, st
        ok = d0 <= lim and dp <= prep and (st == 'handoff' or low <= lowlim)
        rows.append({'pass': f"{e['from']}->{e['to']}", 't0': e['t0'], 'style': st, 'class': cls, 'body_deg': round(d0, 1),
                     'prep_deg': round(dp, 1), 'lower_deg': round(low, 1), 'limit': lim, 'ok': ok,
                     'pocket_candidate': cand, 'why': why})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True); ap.add_argument('--dump', required=True); ap.add_argument('--pocket', action='store_true')
    a = ap.parse_args()
    rows = evaluate(json.load(open(a.play)), json.load(open(a.dump)), a.pocket)
    for r in rows:
        print(json.dumps(r))


if __name__ == '__main__':
    main()
