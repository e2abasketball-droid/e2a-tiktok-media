#!/usr/bin/env python3
"""THE TWIRL ACTION - data deliverables (no rendering):
  E2A_Twirl_Action_Tactical_Event_Map.json   events per branch (HELP / STAY): play time, edit time(s), player, coach-frame position, speed,
                                             ball holder, X4 assignment state, on-screen graphic
  E2A_Twirl_Action_Trajectories.csv          the 10 players of both branches at 10 Hz (coach frame, metres; rim at (0, 1.575))
  E2A_Twirl_Defensive_Assignment_Log.json    Defensive Assignment Controller output
  E2A_Twirl_Real_Motion_Reference.json       the real possession: observed events (source / clip / edit time), confidence, what is NOT claimed,
                                             and the 3D animation decision each observation fed
  python3 tactical/episodes/twirl/_export-twirl-data.py OUT_DIR [--meta /tmp/tw/plates-meta.json]
"""
import argparse, csv, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from twirl_lib import PL, FORK, pos  # noqa: E402
import twirl_edit as TE  # noqa: E402
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
r3 = lambda x: round(x, 3)
GRAPHIC = {'first_screen_feet_planted': 'screenTag 01 FIRST SCREEN (O4)', 'second_screen_feet_planted': 'screenTag 02 SECOND SCREEN (O5)',
           'cutter_acceleration': 'O2 gold ring THE SHOOTER + dashed EXPECTED route (both screens, never animated)',
           'first_screen_contact': 'X2 runs into O4', 'curl_commit': 'EXPECTED route dissolves, O2 solid white route + CURLS tag',
           'twirl_curl_decision_frame': 'shared decision frame: X4 red ring + attention focus + HELP / STAY red dashed options',
           'x4_help_commit': 'HELPS tag, X4 red trail', 'x4_stay_commit': 'STAYS tag + gold driving lane',
           'o4_plant_and_turn': 'O4 white route + TWIRL tag', 'second_screen_used': 'screenTag 02 on O5', 'pass_release': 'gold ball path',
           'pass_catch': 'gold open space / SHOOTING OPPORTUNITY (help) - ATTACKS THE RIM (stay)', 'shot_release': 'gold shot arc',
           'layup_release': 'O2 white route to the rim'}


def speed(pk, pid, t, h=0.05):
    a, b = pos(pk, pid, t - h), pos(pk, pid, t + h)
    return math.hypot(b[0] - a[0], b[1] - a[1]) / (2 * h)


def holder(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] <= t <= e['to']:
            return e['player']
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            return f"in flight {e['from']}->{e['to']}"
        if e['type'] in ('shot', 'layup') and e['t0'] <= t <= e['t1']:
            return f"{e['type']} {e['player']}"
    return None


def asg(pl, x, t):
    cur = None
    for e in pl['defAssign'][x]:
        if e['t'] <= t + 1e-6:
            cur = e
    return cur


def plate_edit_times(meta, pk, t):
    out = []
    for m in (meta or {}).get('map', []):
        if m['play'] != pk or m['id'] in ('rp', 'hC'):
            continue
        rm = m['remap']
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            if pb > pa and pa - 1e-6 <= t <= pb + 1e-6:
                out.append({'shot': m['id'], 'edit_master': r3(m['edit'][0] + a + (b - a) * (t - pa) / (pb - pa))})
    return out


def main(out, meta):
    os.makedirs(out, exist_ok=True)
    em = {'note': 'Coach frame (FIBA, metres): x = across (+ = offence right), y = from the baseline; rim (0, 1.575). Times in play seconds; edit_master = '
                  'position on the master edit (a play moment can appear in several shots). Fork = TWIRL_CURL_DECISION_FRAME, data-detected: the first frame '
                  'after O2 passes O4 with velocity toward the rim > 0.55 of his speed.',
          'fork': FORK, 'branches': {}}
    for pk, name in (('A', 'HELP'), ('B', 'STAY')):
        pl = PL[pk]
        evs = []
        for k, t in sorted(pl['marks'].items(), key=lambda kv: kv[1]):
            if k in ('start', 'end', 'screen1', 'screen2', 'pass', 'pass_c', 'shot', 'shot_in', 'layup', 'layup_in', 'gather', 'decision', 'screen1_hit'):
                continue
            ex = [e for e in pl.get('decision', {}).get('events', {}).items()]
            p = {i: [r3(-pos(pk, i, t)[0]), r3(pos(pk, i, t)[1])] for i in ALL}
            evs.append({'event': k.upper(), 't': r3(t), 'positions': p, 'speeds': {i: r3(speed(pk, i, t)) for i in ('O1', 'O2', 'O4', 'O5', 'X2', 'X4')},
                        'ball': holder(pl, t), 'X4': {kk: asg(pl, 'X4', t).get(kk) for kk in ('guards', 'state', 'cover', 'partner')},
                        'graphic': GRAPHIC.get(k, ''), 'edit': plate_edit_times(meta, pk, t)})
        em['branches'][name] = {'play': pl['id'], 'duration': pl['duration'], 'result': pl['branch']['result'], 'events': evs,
                                'decision': pl['decision']}
    json.dump(em, open(os.path.join(out, 'E2A_Twirl_Action_Tactical_Event_Map.json'), 'w'), indent=1)
    json.dump({k: PL[k]['defAssign'] for k in PL}, open(os.path.join(out, 'E2A_Twirl_Defensive_Assignment_Log.json'), 'w'), indent=1)
    with open(os.path.join(out, 'E2A_Twirl_Action_Trajectories.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['branch', 't'] + [f'{i}_{c}' for i in ALL for c in ('x', 'y')])
        for pk, name in (('A', 'HELP'), ('B', 'STAY')):
            t = 0.0
            while t <= PL[pk]['duration'] + 1e-6:
                row = [name, r3(t)]
                for i in ALL:
                    q = pos(pk, i, t)
                    row += [r3(-q[0]), r3(q[1])]
                w.writerow(row)
                t += 0.1
    trk = json.load(open(os.path.join(HERE, 'real', 'twirl-real-tracks.json')))
    cin = __import__('importlib').import_module
    sys.path.insert(0, HERE)
    import importlib.util
    sp = importlib.util.spec_from_file_location('cin', os.path.join(HERE, '_gen-twirl-cinematic.py'))
    cm = importlib.util.module_from_spec(sp); sp.loader.exec_module(cm)
    E = lambda src: cm.e_of(round(src - 16.9, 3))
    rmr = {
        'name': 'E2A Real Motion Reference - Twirl Action (Heat @ Cavaliers, FOX Sports, 1st Qtr 2:06-2:01)',
        'source': trk['source'], 'tracks_file': 'real/twirl-real-tracks.json (hand-annotated, approximate +-30 px)',
        'rights': 'UNLICENSED broadcast footage: used only in the INTERNAL PREVIEW master; the public version is 3D only.',
        'definition_in_source': 'Italian title card at 0-1 s of the recording: from a diagonal stagger, the twirl is the curl on the first of the two screens '
                                'to steal inside space while the first screener uses the second screener\'s screen.',
        'observations': [
            {'src_t': [17.0, 18.4], 'what': 'Cavs #18 handles the ball on the near right wing, facing the play (not back to the basket)', 'confidence': 'high',
             '3d': 'O1 dribbles to the middle with chest to the rim (engine opt-in v33faceUp, 003/004 fix)'},
            {'src_t': [18.6, 19.4], 'what': 'a Cavs player curls tight round the first screener toward the paint', 'confidence': 'medium (crowded frame)',
             '3d': 'O2 velocity-continuous curl round O4 (flow), the fork is detected on his velocity toward the rim'},
            {'src_t': [19.4, 19.9], 'what': 'the first screener comes off a second Cavs screen and rises to the far wing (ENGIE board)', 'confidence': 'medium',
             '3d': 'O4 releases, plants, turns hips and runs off O5 (O4_TWIRL path, head turn before the release)'},
            {'src_t': [19.6, 20.0], 'what': 'pass from #18 in the air, caught at the far wing outside the arc', 'confidence': 'high',
             '3d': 'chest pass O1 -> O4, hands ready 0.35 s before the catch (shotready)'},
            {'src_t': [20.6, 21.4], 'what': 'Heat #0 flies past on a hard closeout; the receiver shot-fakes', 'confidence': 'high',
             '3d': 'help branch: X4 late closeout with a high hand (contested, not open: no "open" claim)'},
            {'src_t': [21.8, 22.4], 'what': 'the receiver rises for a jumper', 'confidence': 'high (release); result NOT confirmed (rebound scramble follows)'},
            {'src_t': [12.5, 16.5], 'what': 'separate possession (Warriors @ Lakers, TNT): a Warriors cutter curls inside, catches near the right block and finishes '
                                             'at the rim contested', 'confidence': 'medium', '3d': 'stay branch reference: contested finish at the rim', 'used_in_edit': False},
        ],
        'not_claimed': ['player names', 'that the jumper went in', 'the defensive coverage of the first screener\'s defender (not verifiable in the clip)',
                        'that this was the exact play call'],
        'edit': {'clip': 'twirl/real/twirl-real.mp4 = source 16.9-22.8 s, muted', 'rmap_edit_to_clip': cm.RMAP,
                 'events_on_master': {'curl visible': E(18.6), 'catch far wing': E(20.0), 'jumper release': E(22.0)}},
    }
    json.dump(rmr, open(os.path.join(out, 'E2A_Twirl_Real_Motion_Reference.json'), 'w'), indent=1)
    print('ok', out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--meta', default='/tmp/tw/plates-meta.json')
    a = ap.parse_args()
    main(a.out, json.load(open(a.meta)) if os.path.exists(a.meta) else None)
