#!/usr/bin/env python3
"""E2A Innovation Lab S2 - formatsB: builder for three silent 9:16 prototype formats (12-25 s, no voice, on-screen English only).

  python3 -I tools/lab/formats/build_format2.py --format mind|detail|euro --out /tmp/lab/formatsB/mind [--play ID] [--render] [--qc]

  mind   "INSIDE THE PLAYER'S MIND"      camera behind/above a FICTIONAL E2A ball handler; two looks revealed one by one
                                          (passing lanes + defender roles + open space from the Lab analytics), then the decision
  detail "THE HIDDEN DETAIL"             the screen most viewers miss: rewind, freeze + zoom, measured screener-to-path gap and
                                          body orientation (vis3 screen wedge), slow motion, replay at normal speed
  euro   "EUROPEAN BASKETBALL EXPLAINED" documentary cards + 3D stills + 2D board: spacing rules (corners filled, off-ball
                                          adjust on drives) checked by vi2 spacingCheck

Steps: facts (template/src/lab/formats2/facts.mts: every number on screen) -> plan (pure Python, tested) -> props + 3D jobs.
--render: 3D plates once (vis3 VIS3Lab image sequence <= 6 s + VIS3Gallery stills, under the render lock, concurrency 2), then
the 2D composite Format2 (master + CLEAN twin without text) with a small public dir. --qc: visual_qa (master vs clean), black
frames, 360x640 legibility sheet + contact sheet. Owner rules encoded in the plan and checked by `check_plan`:
  max 2 tactical overlays at any instant (baked layer stills count), red only for defensive errors, no thoughts of real players
  (the handler is a fictional E2A player), no gaze claims (body orientation only), no probabilities, white subtitles <= 2 lines.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
FPS = 30
BROWSER = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
LOCK = '/tmp/lab/render.lock'
DEFAULT_PLAY = {'mind': 'horns-rp-a-help', 'detail': 'chicago-b-backdoor', 'euro': 'e2al15-drift'}
TACTICAL = {'ring', 'spot', 'pass', 'dist', 'arrow', 'zone'}
BANNED = [r'\bthinks?\b', r'\bthought\b', r'\bsees?\b', r'\bsaw\b', r'\blooks? at\b', r'\beyes?\b', r'\bgaze\b', r'\bwatching\b',
          r'\bprobabilit', r'\bchance\b', r'\blikely\b', r'\bodds\b', r'\d+\s*%']
MOTTO = 'MORE THAN A GAME'
READOUT_LOW_Y = 440            # detail readouts: under the title (ends 402), above the players (they occupy y 830-1650 in the detail
                               # camera). v1 1110 touched the first subtitle line; 1050 clears it but covers X2 in the replay (check_layout)
TITLE_TOP = 262                # Format2 Title top (v1 250 touched the freeze tag, 200-244)
LOWER_CARD_Y = 230             # lower thirds sit in the top band (stands / above the board), never over the court
EURO_BOARD_SCALE = 0.86        # euro 2D board never edge-to-edge (v1 = 1.0 put the corners and their labels at the frame edge)


def load_play(pid):
    path = pid if os.path.exists(pid) else os.path.join(PLAYS, pid + '.json')
    with open(path) as f:
        return json.load(f), os.path.abspath(path)


def facts(fmt, play_path):
    out = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', 'src/lab/formats2/facts.mts', fmt, play_path],
                         cwd=TEMPLATE, capture_output=True, text=True, timeout=600)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-2000:])
    return json.loads(out.stdout)


def m1(x):
    return f'{x:.1f}'


# ------------------------------------------------------------------------------------------------ cameras (play-time keys)
def cams_pov(handler, look_first, look_second, t_a, t_b, t_end):
    """behind / above the handler (pov rig, raised to 4.4 m): first towards the paint, then the second option"""
    base = {'type': 'pov', 'behind': handler, 'back': 6.0, 'height': 7.0, 'side': 0.0, 'fov': 70, 'lookZ': 0.5, 'window': 0.6}
    return [{'at': 0, 'rig': {**base, 'look': look_first}, 'ease': 'inOut'},
            {'at': t_a, 'rig': {**base, 'look': look_first}, 'ease': 'inOut'},
            {'at': t_b, 'rig': {**base, 'look': look_second}, 'ease': 'inOut'},
            {'at': t_end, 'rig': {**base, 'look': look_second}, 'ease': 'inOut'}]


def cams_mobile(target, dist=13.0, pitch=52, yaw=0, fov=48):
    return [{'at': 0, 'rig': {'type': 'orbit', 'target': [target[0], target[1] - 1.0, 0.5], 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}}]


def play_pos_x(play, pid, t):
    """x of a player's authored track at time t (nearest key; enough to choose a side)"""
    tr = play['tracks'][pid]
    keys = tr if isinstance(tr, list) else tr.get('keys', [])
    best = None
    for k in keys:
        kt = k.get('t', 0) if isinstance(k, dict) else k[0]
        kp = (k.get('p') or k.get('pos')) if isinstance(k, dict) else k[1:3]
        if kp is not None and (best is None or abs(kt - t) < best[0]):
            best = (abs(kt - t), kp[0])
    return best[1] if best else 1.0


def seg(t0, t1, plate, pt0, pt1=None, **kw):
    s = {'t0': round(t0, 3), 't1': round(t1, 3), 'plate': plate, 'pt0': round(pt0, 3), 'pt1': round(pt0 if pt1 is None else pt1, 3)}
    s.update(kw)
    return s


def ov(t0, t1, kind, **kw):
    return {'t0': round(t0, 3), 't1': round(t1, 3), 'kind': kind, **kw}


def tx(t0, t1, text):
    return {'t0': round(t0, 3), 't1': round(t1, 3), 'text': text}


# ------------------------------------------------------------------------------------------------ plans
def plan_mind(play, F):
    h, rcv = F['handler'], F['receiver']
    A, B = F['lookA'], F['lookB']
    lane = lambda look, r: next(l for l in look['lanes'] if l['receiver'] == r)
    roleB = {r['defender']: r['role'] for r in B['roles']}
    roleA = {r['defender']: r['role'] for r in A['roles']}
    # first option = the most open lane at look A that is NOT the final receiver; the defender who later changes job = the swing
    first = max((l for l in A['lanes'] if l['receiver'] != rcv), key=lambda l: l['clearance'])['receiver']
    swing = lane(A, rcv)['by']
    ptA, ptB, rel = A['t'], B['t'], F['pass']['t0']
    seq_t0 = round(max(0.0, ptA - 1.85), 2)
    seq_t1 = round(min(F['duration'], F['pass']['t1'] + 1.5), 2)
    # fixed look points (a player look target swings the camera too fast): the paint side first, then the receiver's side
    rx = play_pos_x(play, rcv, rel)
    seq = {'dir': 'seq', 't0': seq_t0, 'n': int(math.ceil((seq_t1 - seq_t0) * FPS)) + 1,
           'cams': cams_pov(h, [0.8 * (1 if rx >= 0 else -1), 5.0, 0.5], [2.0 * (1 if rx >= 0 else -1), 5.0, 0.5], 0, ptA + 0.15, rel + 0.05)}
    stills = {'spaceB': {'src': 'stills/spaceB.jpeg', 'pt': ptB, 'cams': seq['cams'], 'layers': ['space'], 'variant': {'space': 'D'}}}
    pocket = next((p for p in B['pockets'] if p['owner'] == rcv), B['pockets'][0] if B['pockets'] else None)
    la, lr = lane(A, first), lane(A, rcv)
    lb = lane(B, rcv)
    cw = F['catchWindow']
    t = 0.0
    segs, ovs, subs, titles, reads, cards = [], [], [], [], [], []
    segs.append(seg(0, 2.6, 'seq', seq_t0, dim=0.45))
    cards.append({'t0': 0.15, 't1': 2.6, 'type': 'cinematic', 'title': "INSIDE THE PLAYER'S MIND", 'kicker': 'E2A FORMAT · PROTOTYPE',
                  'sub': 'A fictional E2A guard. One possession.'})
    t = 2.6
    live = ptA - seq_t0
    segs.append(seg(t, t + live, 'seq', seq_t0, ptA))
    subs.append(tx(t + 0.1, t + live, 'Ball screen. Now read the floor.'))
    t += live
    # LOOK 1 (freeze at look A): first option, then the defender guarding the final option's lane
    segs.append(seg(t, t + 4.2, 'seq', ptA, flash=True, freezeTag='❚❚ LOOK 1'))
    titles.append({'t0': t + 0.1, 't1': t + 4.1, 'kicker': 'SCAN', 'title': 'LOOK 1'})
    ovs.append(ov(t + 0.2, t + 2.2, 'ring', a=first, label='ROLLER' if first == 'O5' else 'OPTION 1'))
    ovs.append(ov(t + 0.2, t + 2.2, 'pass', a=h, b=first, label='LANE ' + ('OPEN' if la['status'] == 'available' else la['status'].upper())))
    subs.append(tx(t + 0.25, t + 2.2, 'Option 1: the roll. Lane open.'))
    swing_role = roleA.get(swing, 'help').replace('-', ' ').upper()
    ovs.append(ov(t + 2.2, t + 4.2, 'ring', a=swing, team='X', label=swing_role))
    ovs.append(ov(t + 2.2, t + 4.2, 'pass', a=h, b=rcv, label=f"LANE {lr['status'].upper()} · {m1(lr['clearance'])} M"))
    subs.append(tx(t + 2.25, t + 4.2, f"Option 2: the pop. {swing} sits in between."))
    t += 4.2
    # one beat later, slow motion (pre-rendered sequence)
    slow_src = ptB - ptA
    segs.append(seg(t, t + slow_src / 0.5, 'seq', ptA, ptB, slow={'rate': 0.5, 'tag': 'SLOW MOTION'}))
    subs.append(tx(t + 0.1, t + slow_src / 0.5, f'Hold. Make {swing} choose.'))
    t += slow_src / 0.5
    # LOOK 2 (freeze at look B): open space layer + the swing defender's new job, then the decision
    segs.append(seg(t, t + 4.0, 'seq', ptB, flash=True, freezeTag='❚❚ LOOK 2', layerStill='spaceB', layerIn=t + 0.15, layerOut=t + 2.0))
    titles.append({'t0': t + 0.1, 't1': t + 2.0, 'kicker': 'SCAN', 'title': 'LOOK 2'})
    new_role = roleB.get(swing, 'help').replace('-', ' ').upper()
    ovs.append(ov(t + 0.2, t + 2.0, 'ring', a=swing, team='X', label=f'{new_role}S THE ROLL' if new_role == 'TAG' else new_role))
    if pocket:
        reads.append({'t0': t + 0.3, 't1': t + 2.0, 'value': f"{m1(pocket['area'])} m²", 'label': 'OPEN SPACE AT THE POP (REACH MODEL)'})
    subs.append(tx(t + 0.25, t + 2.0, f"{swing} commits to the roll."))
    ovs.append(ov(t + 2.0, t + 4.0, 'pass', a=h, b=rcv, label=f"LANE {'OPEN' if lb['status'] == 'available' else lb['status'].upper()} · {m1(lb['clearance'])} M"))
    ovs.append(ov(t + 2.0, t + 4.0, 'ring', a=rcv, label='THE POP'))
    titles.append({'t0': t + 2.05, 't1': t + 4.0, 'kicker': 'DECISION', 'title': 'KICK IT OUT'})
    subs.append(tx(t + 2.05, t + 4.0, 'The pop is open. Decision: kick it out.'))
    t += 4.0
    # play it out at normal speed
    out = seq_t1 - ptB
    segs.append(seg(t, t + out, 'seq', ptB, seq_t1))
    cpt = F['pass']['t1']
    tc = t + (cpt - ptB)
    ovs.append(ov(tc, t + out, 'ring', a=rcv, label=f"OPEN SHOT · {m1(cw['d'])} M"))
    subs.append(tx(t + 0.1, t + out, f"Catch. Nearest defender {m1(cw['d'])} m away."))
    t += out
    segs.append(seg(t, t + 2.0, 'seq', seq_t1))
    cards.append({'t0': t, 't1': t + 2.0, 'type': 'end', 'title': 'READ. DECIDE. PLAY.', 'sub': MOTTO})
    t += 2.0
    return {'format': 'mind', 'duration': round(t, 3), 'seq': seq, 'stills': stills, 'segs': segs, 'overlays': ovs, 'subs': subs,
            'titles': titles, 'readouts': reads, 'cards': cards, 'tag': 'LAB PROTOTYPE · SILENT'}


def plan_detail(play, F):
    sc, w, body, win, ps = F['screen'], F['wedge'], F['body'], F['window'], F['pass']
    scr, usr, dfd = sc['screener'], sc['user'], sc['userDef']
    tgo = sc['tGo']
    seq_t0 = round(max(0.0, tgo - 1.0), 2)
    seq_t1 = round(min(F['duration'], (win['t1'] if win else ps['t1']) + 0.45), 2)
    spot = sc['spot']
    seq = {'dir': 'seq', 't0': seq_t0, 'n': int(math.ceil((seq_t1 - seq_t0) * FPS)) + 1, 'cams': cams_mobile([spot[0] + 0.8, spot[1] + 1.4], dist=13.5, pitch=52)}
    stills = {'wedge': {'src': 'stills/wedge.jpeg', 'pt': tgo, 'cams': seq['cams'], 'layers': ['wedge']}}
    segs, ovs, subs, titles, reads, cards = [], [], [], [], [], []
    segs.append(seg(0, 2.4, 'seq', seq_t0, dim=0.45))
    cards.append({'t0': 0.15, 't1': 2.4, 'type': 'cinematic', 'title': 'THE HIDDEN DETAIL', 'kicker': 'E2A FORMAT · PROTOTYPE', 'sub': 'Watch the screener, not the ball.'})
    t = 2.4
    full = seq_t1 - seq_t0
    segs.append(seg(t, t + full, 'seq', seq_t0, seq_t1))
    subs.append(tx(t + 0.1, t + 1.9, 'Backdoor layup. Looks simple.'))
    subs.append(tx(t + 1.9, t + full, 'Most viewers miss what made it.'))
    t += full
    segs.append(seg(t, t + 0.7, 'seq', seq_t1, tgo, flash=True, freezeTag='◀◀ REWIND'))
    t += 0.7
    # freeze at the moment the screen is used + controlled zoom + measured numbers
    segs.append(seg(t, t + 4.4, 'seq', tgo, freezeTag='❚❚ FREEZE', layerStill='wedge', layerIn=t + 0.3, layerOut=t + 4.4,
                    zoom={'focus': scr, 'scale': 1.3, 'at': 0.2, 'zin': 0.6, 'hold': 3.2, 'zout': 0.4}))
    titles.append({'t0': t + 0.1, 't1': t + 4.3, 'kicker': 'THE DETAIL', 'title': 'THE SCREEN ANGLE'})
    ovs.append(ov(t + 0.3, t + 4.4, 'ring', a=scr, label='SCREENER'))
    reads.append({'t0': t + 0.6, 't1': t + 2.5, 'value': f"{w['blockGap']:.2f} m", 'label': f"SCREENER FROM {dfd}'S PATH", 'y': READOUT_LOW_Y})
    subs.append(tx(t + 0.6, t + 2.5, f"He sets it {w['blockGap']:.2f} m from {dfd}'s path."))
    reads.append({'t0': t + 2.5, 't1': t + 4.4, 'value': f"{body['offDeg']}°", 'label': f'BODY FROM SQUARE TO {dfd}', 'y': READOUT_LOW_Y})
    subs.append(tx(t + 2.5, t + 4.4, f"Body {body['offDeg']}° off square to {dfd}."))
    t += 4.4
    # slow motion of what the defender does next (authored in the play notes) + the live gap from data
    slow_t1 = round(min(seq_t1, ps['t0']), 2)
    sl = (slow_t1 - tgo) / 0.5
    segs.append(seg(t, t + sl, 'seq', tgo, slow_t1, slow={'rate': 0.5, 'tag': 'SLOW MOTION'}))
    ovs.append(ov(t + 0.2, t + sl, 'dist', a=usr, b=dfd, label='GAP', tone='space'))
    ovs.append(ov(t + sl * 0.45, t + sl, 'ring', a=dfd, team='X', error=True, label='JUMPS THE HAND-OFF'))
    subs.append(tx(t + 0.2, t + sl * 0.45, f'{dfd} fights over the top...'))
    subs.append(tx(t + sl * 0.45, t + sl, '...and jumps the hand-off line.'))
    t += sl
    # replay at normal speed through the window
    rp = seq_t1 - tgo
    segs.append(seg(t, t + rp, 'seq', tgo, seq_t1))
    if win:
        tw = t + (win['t0'] - tgo)
        reads.append({'t0': tw - 0.4, 't1': t + rp, 'value': f"{win['dur']:.1f} s", 'label': f"BACKDOOR WINDOW · GAP UP TO {m1(win['peak'])} M", 'y': READOUT_LOW_Y})
        subs.append(tx(t + 0.1, tw - 0.4, 'Normal speed.'))
        subs.append(tx(tw - 0.4, t + rp, f"The window lasts {win['dur']:.1f} s."))
    t += rp
    segs.append(seg(t, t + 2.0, 'seq', seq_t1))
    cards.append({'t0': t, 't1': t + 2.0, 'type': 'end', 'title': 'SPOT THE DETAIL.', 'sub': MOTTO})
    t += 2.0
    return {'format': 'detail', 'duration': round(t, 3), 'seq': seq, 'stills': stills, 'segs': segs, 'overlays': ovs, 'subs': subs,
            'titles': titles, 'readouts': reads, 'cards': cards, 'tag': 'LAB PROTOTYPE · SILENT'}


def plan_euro(play, F):
    ps, mv, cw = F['pass'], F['movers'][0], F['catchWindow']
    weak = F['weakCorners'][0] if F['weakCorners'] else 'R'
    t0_corners = F['ticks'][0]['corners']
    filler = (t0_corners.get(weak) or [None])[0]
    spot = F['cornerSpot'][weak]
    driver = F['drive']['holder'] if F['drive'] else ps['from']
    helper = next((h['id'] for h in F['nearPasserAtRelease'] if h['id'] == cw['nearest']), F['nearPasserAtRelease'][0]['id'])
    wide = cams_mobile([0.0, 5.0], dist=22.5, pitch=55, fov=54)
    # RULE 1 still: the camera is pulled toward the weak corner so the filled corner sits inside the frame (v1 used the wide
    # still: the corner and its FILLED label were at / past the frame edge). 3D view: court +x is on screen LEFT.
    corner_cam = cams_mobile([spot[0] * 0.55, spot[1] + 3.2], dist=17.5, pitch=56, fov=54)
    stills = {'wide0': {'src': 'stills/wide0.jpeg', 'pt': 0.0, 'cams': wide, 'layers': []},
              'corner': {'src': 'stills/corner.jpeg', 'pt': 0.0, 'cams': corner_cam, 'layers': []},
              'catch': {'src': 'stills/catch.jpeg', 'pt': round(ps['t1'], 2), 'cams': cams_mobile([mv['to'][0] + 2.5, mv['to'][1] + 2.5], dist=13, pitch=52), 'layers': []}}
    segs, ovs, subs, titles, reads, cards = [], [], [], [], [], []
    segs.append(seg(0, 3.0, 'still', 0.0, still='wide0', dim=0.5, push={'scale': 1.05, 'focus': driver}))
    cards.append({'t0': 0.15, 't1': 3.0, 'type': 'cinematic', 'title': 'EUROPEAN BASKETBALL EXPLAINED', 'kicker': 'E2A FORMAT · PROTOTYPE', 'sub': 'Spacing on a drive: two rules.'})
    t = 3.0
    segs.append(seg(t, t + 3.4, 'still', 0.0, still='corner', push={'scale': 1.04, 'focus': filler or driver}))
    cards.append({'t0': t + 0.1, 't1': t + 3.4, 'type': 'lower', 'kicker': 'RULE 1', 'title': 'KEEP THE CORNERS FILLED', 'y': LOWER_CARD_Y})
    ovs.append(ov(t + 0.4, t + 3.4, 'zone', spot=spot, rM=1.3))
    if filler:
        ovs.append(ov(t + 0.4, t + 3.4, 'ring', a=filler, label='FILLED'))
    subs.append(tx(t + 0.3, t + 3.4, 'Rule 1: keep the corners filled.'))
    t += 3.4
    # 2D board demonstration of the drive + drift + kick-out (rate 0.6)
    b0, b1 = 0.2, round(ps['t1'] + 0.1, 2)
    rate = 0.6
    bd = (b1 - b0) / rate
    segs.append(seg(t, t + bd, 'board', b0, b1))
    cards.append({'t0': t + 0.1, 't1': t + 2.6, 'type': 'lower', 'kicker': 'RULE 2', 'title': 'ON A DRIVE, MOVE', 'y': LOWER_CARD_Y})
    tl = lambda pt: t + (pt - b0) / rate
    d0 = F['drive']['t0'] if F['drive'] else b0
    ovs.append(ov(tl(d0) - 0.2, tl(ps['t0']) - 0.3, 'arrow', a=mv['id'], path=[F['tMove'] or d0, ps['t0']], label='DRIFT'))
    ovs.append(ov(tl(d0) - 0.2, tl(ps['t0']) - 0.3, 'ring', a=driver, label='DRIVE'))
    subs.append(tx(t + 0.2, tl(d0) + 0.6, 'Rule 2: on a drive, everyone moves.'))
    subs.append(tx(tl(d0) + 0.6, tl(ps['t0']) - 0.3, f"The wing drifts to the corner: {m1(mv['metres'])} m."))
    ovs.append(ov(tl(ps['t0']) - 0.3, t + bd, 'pass', a=ps['from'], b=ps['to'], label='KICK-OUT'))
    ovs.append(ov(tl(ps['t0']) - 0.3, t + bd, 'ring', a=helper, team='X', label='HELPED'))
    subs.append(tx(tl(ps['t0']) - 0.3, t + bd, f'{helper} helped. The corner is free.'))
    t += bd
    # 3D still at the catch: the result, measured
    segs.append(seg(t, t + 3.4, 'still', stills['catch']['pt'], still='catch', push={'scale': 1.06, 'focus': ps['to']}))
    ovs.append(ov(t + 0.3, t + 3.4, 'dist', a=ps['to'], b=cw['nearest'], label='NEAREST DEFENDER', tone='space'))
    reads.append({'t0': t + 0.4, 't1': t + 3.4, 'value': f"{m1(cw['d'])} m", 'label': 'NEAREST DEFENDER AT THE CATCH'})
    subs.append(tx(t + 0.3, t + 3.4, f"Catch in the corner: {m1(cw['d'])} m of space."))
    t += 3.4
    segs.append(seg(t, t + 2.2, 'still', stills['catch']['pt'], still='catch'))
    cards.append({'t0': t, 't1': t + 2.2, 'type': 'end', 'title': 'SPACE IS A HABIT.', 'sub': MOTTO})
    t += 2.2
    return {'format': 'euro', 'duration': round(t, 3), 'stills': stills, 'boardScale': EURO_BOARD_SCALE, 'segs': segs, 'overlays': ovs, 'subs': subs,
            'titles': titles, 'readouts': reads, 'cards': cards, 'tag': 'LAB PROTOTYPE · SILENT'}


PLANS = {'mind': plan_mind, 'detail': plan_detail, 'euro': plan_euro}


def build_plan(fmt, play, F):
    p = PLANS[fmt](play, F)
    p['play'] = play
    return p


# ------------------------------------------------------------------------------------------------ owner-rule checks
def tactical_count_at(plan, t):
    n = sum(1 for o in plan['overlays'] if o['kind'] in TACTICAL and o['t0'] <= t < o['t1'])
    for s in plan['segs']:
        if s.get('layerStill') and s['t0'] <= t < s['t1'] and s.get('layerIn', s['t0']) <= t < s.get('layerOut', s['t1']):
            n += len(plan['stills'][s['layerStill']].get('layers', [])) or 1
    return n


def wrap_lines(text, width=1080 - 160, size=56):
    """approximate line count of a white subtitle (Inter 600 at `size` px: ~0.55 em per char)"""
    per = max(1, int(width / (size * 0.55)))
    words, lines, cur = text.split(), 1, 0
    for w in words:
        if cur and cur + 1 + len(w) > per:
            lines += 1
            cur = len(w)
        else:
            cur += (1 if cur else 0) + len(w)
    return lines


def check_plan(plan):
    errs = []
    d = plan['duration']
    if not (12.0 <= d <= 25.0):
        errs.append(f'duration {d} outside 12-25 s')
    segs = sorted(plan['segs'], key=lambda s: s['t0'])
    if abs(segs[0]['t0']) > 1e-6 or abs(segs[-1]['t1'] - d) > 1e-3:
        errs.append('segments do not cover the duration')
    for a, b in zip(segs, segs[1:]):
        if abs(a['t1'] - b['t0']) > 1e-3:
            errs.append(f"gap/overlap between segments at {a['t1']}")
    for s in segs:
        if s.get('zoom') and s['zoom']['scale'] > 1.35:
            errs.append('zoom over 3D > 1.35')
        if s.get('slow') and s['plate'] != 'seq':
            errs.append('slow motion only on the pre-rendered sequence')
        if s['plate'] == 'seq':
            sq = plan['seq']
            for pt in (s['pt0'], s['pt1']):
                if pt < sq['t0'] - 1e-6 or pt > sq['t0'] + (sq['n'] - 1) / FPS + 1e-6:
                    errs.append(f"segment pt {pt} outside the rendered sequence")
    if plan.get('seq') and (plan['seq']['n'] - 1) / FPS > 6.0 + 1e-6:
        errs.append('3D clip longer than 6 s (CPU budget)')
    for k in range(int(d * FPS)):
        n = tactical_count_at(plan, k / FPS)
        if n > 2:
            errs.append(f'{n} tactical overlays at t={k / FPS:.2f}')
            break
    for o in plan['overlays']:
        if (o.get('error') or o.get('tone') == 'error') and o.get('team') != 'X':
            errs.append(f'red/error used on a non-defender overlay {o}')
    texts = [x['text'] for x in plan['subs']] + [x['title'] for x in plan['titles']] + [x['label'] for x in plan.get('readouts', [])] + \
        [x.get('label', '') or '' for x in plan['overlays']] + [c['title'] + ' ' + (c.get('sub') or '') for c in plan.get('cards', [])]
    for s in texts:
        for pat in BANNED:
            if re.search(pat, s, re.I):
                errs.append(f'banned wording {pat!r} in {s!r}')
    for x in plan['subs']:
        if wrap_lines(x['text']) > 2:
            errs.append(f"subtitle over 2 lines: {x['text']!r}")
        if x['t1'] - x['t0'] < 0.7:
            errs.append(f"subtitle shorter than 0.7 s: {x['text']!r}")
        if len(x['text']) / max(0.1, x['t1'] - x['t0']) > 20:
            errs.append(f"subtitle reading speed > 20 cps: {x['text']!r}")
    subs = sorted(plan['subs'], key=lambda x: x['t0'])
    for a, b in zip(subs, subs[1:]):
        if b['t0'] < a['t1'] - 1e-6:
            errs.append(f"overlapping subtitles {a['text']!r} / {b['text']!r}")
    names = {p['id'] for p in plan['play']['players']}
    for o in plan['overlays']:
        for k in ('a', 'b'):
            if o.get(k) and o[k] not in names and o[k] != 'ball':
                errs.append(f'unknown player {o[k]}')
    return errs


# ------------------------------------------------------------------------------------------------ layout: labels + text (formatsfix)
# Rect models of the mg2 labels and the Format2 text layers (keep in sync with mg2/focus.tsx, mg2/court.tsx, Format2.tsx).
# Overlay anchors come from template/src/lab/formats2/probe.mts (same geometry module as the render: formats2/geom.ts).
FRAME_PAD = 8
PLAYER_R = 34


def probe(plan, step=2):
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(props_of(plan), f)
        path = f.name
    try:
        out = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', 'src/lab/formats2/probe.mts', path, str(step)],
                             cwd=TEMPLATE, capture_output=True, text=True, timeout=600)
        if out.returncode:
            raise RuntimeError(out.stderr[-2000:])
        return json.loads(out.stdout)
    finally:
        os.remove(path)


def _xf(r, tr):
    return (r[0] * tr['s'] + tr['tx'], r[1] * tr['s'] + tr['ty'], r[2] * tr['s'] + tr['tx'], r[3] * tr['s'] + tr['ty'])


def _inter(a, b, pad=0.0):
    w = min(a[2], b[2]) - max(a[0], b[0]) + pad
    h = min(a[3], b[3]) - max(a[1], b[1]) + pad
    return w * h if w > 0 and h > 0 else 0.0


def label_rect(e, ls=(0, 0)):
    """plate-space rect of an overlay label (None when the overlay draws no label)"""
    lab = e.get('label')
    k = e['kind']
    dx, dy = ls
    if k == 'ring' and lab:
        x, y = e['at']
        w = len(lab) * (34 * 0.62 + 3) + 32
        n = math.ceil(w / 440)                       # the chip sits in a 440 px box: longer labels wrap DOWNWARD
        w = min(w, 440)
        return (x - w / 2 + dx, y - 256 + dy, x + w / 2 + dx, y - 256 + 53 + (n - 1) * 47 + dy)
    if k == 'pass':
        lab = lab or 'LANE OPEN'
        (ax, ay), (bx, by) = e['a'], e['b']
        ang = math.atan2(by - ay, bx - ax)
        nx, ny = -math.sin(ang) * 60, math.cos(ang) * 60
        cx = (ax + bx) / 2 - (-nx if ny < 0 else nx) * 1.9 + dx
        top = (ay + by) / 2 - abs(ny) * 1.9 - 30 + dy
        w = len(lab) * (32 * 0.62 + 3) + 28
        n = math.ceil(w / 440)
        w = min(w, 440)
        return (cx - w / 2, top, cx + w / 2, top + 50 + (n - 1) * 44)
    if k == 'dist':
        (ax, ay), (bx, by) = e['a'], e['b']
        ang = math.atan2(by - ay, bx - ax)
        nx, ny = -math.sin(ang), math.cos(ang)
        side = 1 if ny < 0 else -1
        cx = (ax + bx) / 2 + nx * 70 * side + dx
        top = (ay + by) / 2 + ny * 70 * side - 46 + dy
        w = max(len(f"{e.get('m', 0):.1f} m") * 54 * 0.5, len(lab or '') * (24 * 0.66 + 3)) + 38
        return (cx - w / 2, top, cx + w / 2, top + 118)
    if k == 'arrow' and lab:
        x, y = e['tip']
        w = len(lab) * 54 * 0.5
        return (x - w / 2 + dx, y - 110 + dy, x + w / 2 + dx, y - 110 + 81 + dy)
    if k == 'zone' and lab:
        x, y = e['c']
        w = len(lab) * 56 * 0.5
        top = y - e['ry'] - 80 + dy
        return (x - w / 2 + dx, top, x + w / 2 + dx, top + 84)
    return None


def anchors_of(e):
    return [tuple(e[k]) for k in ('at', 'a', 'b', 'tip', 'c') if e.get(k)]


def text_rects(plan, t):
    """screen-space text boxes of Format2 at comp time t: [(name, rect)] (master only; the CLEAN twin has none)"""
    out = []
    on = lambda x: x['t0'] <= t < x['t1']
    for x in plan['titles']:
        if on(x):
            w = min(850, len(x['title']) * 92 * 0.47)
            lines = max(1, math.ceil(len(x['title']) * 92 * 0.47 / 850))
            out.append((f"title {x['title']!r}", (70, TITLE_TOP, 70 + w, TITLE_TOP + (42 if x.get('kicker') else 0) + lines * 92 + 6)))
    for r in plan.get('readouts', []):
        if on(r):
            y = r.get('y', 470)
            lab_w = min(520, len(r['label']) * 34 * 0.7)
            out.append((f"readout {r['value']!r}", (70, y, 70 + len(r['value']) * 110 * 0.5 + 18 + lab_w, y + 165)))
    for x in plan['subs']:
        if on(x):
            out.append((f"subtitle {x['text'][:22]!r}", (80, 1290, 940, 1290 + wrap_lines(x['text']) * 66)))
    for c in plan.get('cards', []):
        if on(c) and c['type'] == 'lower':
            y = c.get('y', 800)
            out.append((f"lower third {c['title']!r}", (60, y, 930, y + 216)))
        if on(c) and c['type'] == 'cinematic':
            lines = max(1, math.ceil(len(c['title']) * 112 * 0.47 / 860))
            out.append((f"opening card", (70, 640, 930, 640 + 50 + lines * 114 + 32 + (74 if c.get('sub') else 0))))
    for sgm in plan['segs']:
        if sgm.get('freezeTag') and on(sgm):
            w = len(sgm['freezeTag']) * 28 * 0.7 + 24
            out.append(('freeze tag', (1080 - 170 - w, 200, 1080 - 170, 244)))
    return out


def _player_boxes(fr):
    return [(pid, (q[0] * fr['tr']['s'] + fr['tr']['tx'] - PLAYER_R, q[1] * fr['tr']['s'] + fr['tr']['ty'] - PLAYER_R,
                   q[0] * fr['tr']['s'] + fr['tr']['tx'] + PLAYER_R, q[1] * fr['tr']['s'] + fr['tr']['ty'] + PLAYER_R)) for pid, q in fr['players'].items()]


def _board_rect(plan):
    size = round(1080 * plan.get('boardScale', 1))
    h = size * 14 / 15
    left, top = round((1080 - size) / 2), round((1920 - h) / 2)
    return (left, top, left + size, top + h)


def check_layout(plan, frames=None):
    """text-collision / safe-area check -> list of errors. Catches: a label clipped by the frame edge, two labels on top of each
    other, a label on a text layer, text layers touching each other (16 px margin), a text card covering the court (any
    player on a 3D plate, the board box on a board plate, or a tactical anchor), a highlighted player at the frame edge."""
    frames = frames if frames is not None else probe(plan)
    errs = {}

    def add(key, msg):
        errs.setdefault(key, msg)
    for fr in frames:
        t, tr = fr['t'], fr['tr']
        ovs = {e['i']: e for e in fr['ovs']}
        labs = []
        for i, e in ovs.items():
            r = label_rect(e, tuple(plan['overlays'][i].get('ls') or (0, 0)))
            if r:
                labs.append((e.get('label') or e['kind'], _xf(r, tr)))
            if e['kind'] in ('ring', 'zone'):
                for a in anchors_of(e):
                    x = a[0] * tr['s'] + tr['tx']
                    if not 40 <= x <= 1040:
                        add(('edge', i), f"ANCHOR of {e['kind']} {e.get('label')!r} at the frame edge (x={x:.0f}) t={t:.2f}")
        texts = text_rects(plan, t)
        for n, r in labs:
            if r[0] < FRAME_PAD or r[2] > 1080 - FRAME_PAD or r[1] < FRAME_PAD or r[3] > 1920 - FRAME_PAD:
                add(('clip', n), f'LABEL {n!r} clipped by the frame edge at t={t:.2f} ({r[0]:.0f}..{r[2]:.0f})')
            for tn, tr_ in texts:
                if _inter(r, tr_) > 16:
                    add(('lt', n, tn), f'LABEL {n!r} overlaps {tn} at t={t:.2f}')
        for i, (n1, r1) in enumerate(labs):
            for n2, r2 in labs[i + 1:]:
                if _inter(r1, r2) > 16:
                    add(('ll', n1, n2), f'LABELS {n1!r} and {n2!r} overlap at t={t:.2f}')
        for i, (n1, r1) in enumerate(texts):
            for n2, r2 in texts[i + 1:]:
                if _inter(r1, r2, pad=16) > 0:
                    add(('tt', n1, n2), f'TEXT {n1} touches {n2} at t={t:.2f}')
            if n1.startswith(('lower third', 'readout', 'title')):
                if fr['plate'] == 'board' and n1.startswith('lower third') and _inter(r1, _board_rect(plan)) > 0:
                    add(('court', n1), f'TEXT {n1} covers the court (board) at t={t:.2f}')
                elif fr['plate'] != 'board':
                    hit = [pid for pid, b in _player_boxes(fr) if _inter(r1, b) > 0]
                    if hit:
                        add(('court', n1), f'TEXT {n1} covers player(s) {",".join(hit)} at t={t:.2f}')
                for e in ovs.values():
                    for a in anchors_of(e):
                        x, y = a[0] * tr['s'] + tr['tx'], a[1] * tr['s'] + tr['ty']
                        if r1[0] <= x <= r1[2] and r1[1] <= y <= r1[3]:
                            add(('anch', n1, e['i']), f"TEXT {n1} covers the {e['kind']} anchor at t={t:.2f}")
    return sorted(errs.values())


def place_labels(plan, frames=None):
    """choose a label shift `ls` (plate px) per overlay: inside the frame, off other labels and text. Deterministic."""
    frames = frames if frames is not None else probe(plan)
    by_i = {}
    for fr in frames:
        for e in fr['ovs']:
            by_i.setdefault(e['i'], []).append((fr, e))
    placed = {}                                                    # i -> {t: rect}
    for i in sorted(by_i, key=lambda k: plan['overlays'][k]['t0']):
        samples = by_i[i]
        rects0 = [(fr, label_rect(e)) for fr, e in samples]
        rects0 = [(fr, r) for fr, r in rects0 if r]
        if not rects0:
            continue
        # horizontal shift that brings the worst sample inside the frame
        lo = max(0.0, max(FRAME_PAD + 4 - _xf(r, fr['tr'])[0] for fr, r in rects0) / max(1.0, rects0[0][0]['tr']['s']))
        hi = max(0.0, max(_xf(r, fr['tr'])[2] - (1080 - FRAME_PAD - 4) for fr, r in rects0) / max(1.0, rects0[0][0]['tr']['s']))
        dx0 = lo - hi
        cands = [(dx0, 0), (dx0, -70), (dx0, 70), (dx0, 140), (dx0 + 160, 0), (dx0 - 160, 0), (dx0, -140), (dx0, 210)]
        best = None
        for c in cands:
            cost, rr = 0.0, {}
            for fr, e in samples:
                r = label_rect(e, c)
                if not r:
                    continue
                r = _xf(r, fr['tr'])
                rr[fr['t']] = r
                cost += 50 * max(0, FRAME_PAD - r[0]) + 50 * max(0, r[2] - 1080 + FRAME_PAD) + 50 * max(0, FRAME_PAD - r[1])
                for j, other in placed.items():
                    if fr['t'] in other:
                        cost += _inter(r, other[fr['t']])
                for _, tr_ in text_rects(plan, fr['t']):
                    cost += 2 * _inter(r, tr_)
            if best is None or cost < best[0] - 1e-6:
                best = (cost, c, rr)
        placed[i] = best[2]
        if abs(best[1][0]) > 0.5 or abs(best[1][1]) > 0.5:
            plan['overlays'][i]['ls'] = [round(best[1][0], 1), round(best[1][1], 1)]
        else:
            plan['overlays'][i].pop('ls', None)
    return plan


def props_of(plan, clean=False):
    p = {k: v for k, v in plan.items()}
    p['clean'] = clean
    return p


# ------------------------------------------------------------------------------------------------ rendering
def sh(cmd, **kw):
    print('+', ' '.join(cmd) if isinstance(cmd, list) else cmd, flush=True)
    return subprocess.run(cmd, check=True, **kw)


def remotion(args):
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    return sh(['flock', LOCK, 'npx', 'remotion', *args, '--gl=swangle', '--concurrency=2', '--timeout=240000', f'--browser-executable={BROWSER}'], cwd=TEMPLATE)


def render_plates(plan, out):
    """3D plates: ONE bundle of the vis3 entry, the image sequence (VIS3Lab, no layer) + all stills (VIS3Gallery)"""
    pub = os.path.join(out, 'pub')
    os.makedirs(os.path.join(pub, 'stills'), exist_ok=True)
    bundle = os.path.join('/tmp/lab/formatsB', 'bundle3d')
    if not os.path.exists(os.path.join(bundle, 'index.html')):
        sh(['npx', 'remotion', 'bundle', 'src/lab/vis3/entry.tsx', '--out-dir', bundle], cwd=TEMPLATE)
    play = plan['play']
    if plan.get('seq'):
        sq = plan['seq']
        job = {'play': play, 't0': sq['t0'], 't1': sq['t0'] + (sq['n'] - 1) / FPS, 'rate': 1, 'cams': sq['cams'], 'layers': []}
        jp = os.path.join(out, 'seq_job.json')
        json.dump(job, open(jp, 'w'))
        sd = os.path.join(pub, 'seq')
        if not (os.path.isdir(sd) and len(os.listdir(sd)) >= sq['n']):
            remotion(['render', bundle, 'VIS3Lab', sd, f'--props={jp}', '--sequence', '--image-format=jpeg', '--jpeg-quality=88',
                      '--image-sequence-pattern=f[frame].[ext]'])
    names = sorted(plan['stills'])
    todo = [n for n in names if not os.path.exists(os.path.join(pub, plan['stills'][n]['src']))]
    if todo:
        jobs = []
        for n in todo:
            s = plan['stills'][n]
            j = {'playId': play['id'], 't0': s['pt'], 't1': s['pt'], 'rate': 0, 'cams': s['cams'], 'layers': s.get('layers', [])}
            if s.get('variant'):
                j['variant'] = s['variant']
            jobs.append(j)
        gp = os.path.join(out, 'gallery_job.json')
        json.dump({'plays': {play['id']: play}, 'jobs': jobs}, open(gp, 'w'))
        gd = os.path.join(out, 'gallery')
        remotion(['render', bundle, 'VIS3Gallery', gd, f'--props={gp}', '--sequence', '--image-format=jpeg', '--jpeg-quality=90',
                  '--image-sequence-pattern=g[frame].[ext]'])
        for i, n in enumerate(todo):
            src = os.path.join(gd, f'g{i:0{max(1, len(str(len(todo) - 1)))}d}.jpeg')
            if not os.path.exists(src):
                cands = sorted(f for f in os.listdir(gd) if f.endswith('.jpeg'))
                src = os.path.join(gd, cands[i])
            shutil.copy(src, os.path.join(pub, plan['stills'][n]['src']))
    for f in ('anton.woff2', 'inter.woff2'):
        shutil.copy(os.path.join(TEMPLATE, 'public', f), os.path.join(pub, f))
    os.makedirs(os.path.join(pub, 'brand'), exist_ok=True)
    shutil.copy(os.path.join(TEMPLATE, 'public', 'brand', 'e2a-logo-2026.png'), os.path.join(pub, 'brand', 'e2a-logo-2026.png'))
    return pub


def write_spans(target, props):
    """QC spans sidecar next to `target` (X.mp4 / X.json -> X.spans.json) = `spans.py derive --format format2 --key <play id>`"""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'qc'))
    import spans as SP
    return SP.write_sidecar(target, props, 'format2', key=props['play']['id'])


def render_composite(plan, out, pub, name):
    paths = {}
    for clean in (False, True):
        pp = os.path.join(out, f'props_{"clean" if clean else "master"}.json')
        json.dump(props_of(plan, clean), open(pp, 'w'))
        mp4 = os.path.join(out, f'{name}{"_CLEAN" if clean else ""}.mp4')
        remotion(['render', 'src/lab/formats2/entry.tsx', 'Format2', mp4, f'--props={pp}', f'--public-dir={pub}', '--crf=20'])
        write_spans(mp4, props_of(plan, clean))
        paths['clean' if clean else 'master'] = mp4
    return paths


def write_srt(plan, path):
    def ts(x):
        ms = int(round(x * 1000))
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    with open(path, 'w') as f:
        for i, s in enumerate(sorted(plan['subs'], key=lambda x: x['t0']), 1):
            f.write(f"{i}\n{ts(s['t0'])} --> {ts(s['t1'])}\n{s['text']}\n\n")


def qc(plan, out, paths, name):
    rep = {}
    srt = os.path.join(out, f'{name}.srt')
    write_srt(plan, srt)
    cuts = [s['t0'] for s in plan['segs'][1:]]
    vq = os.path.join(out, 'visual_qa.json')
    r = subprocess.run([sys.executable, '-I', os.path.join(REPO, 'tools', 'lab', 'qc', 'visual_qa.py'), paths['master'], '--clean', paths['clean'],
                        '--srt', srt, '--cuts', *[f'{c:.3f}' for c in cuts], '--out', vq], capture_output=True, text=True)
    rep['visual_qa_rc'] = r.returncode
    rep['visual_qa_tail'] = r.stdout[-1500:] + r.stderr[-500:]
    bd = subprocess.run(['ffmpeg', '-hide_banner', '-i', paths['master'], '-vf', 'blackdetect=d=0.1:pix_th=0.06', '-an', '-f', 'null', '-'],
                        capture_output=True, text=True)
    rep['black_segments'] = bd.stderr.count('black_start')
    d = plan['duration']
    times = [round(d * (i + 0.5) / 12, 2) for i in range(12)]
    shots = []
    for i, tt in enumerate(times):
        fp = os.path.join(out, f'_cs{i:02d}.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(tt), '-i', paths['master'], '-frames:v', '1', '-vf', 'scale=360:640', fp], check=True)
        shots.append(fp)
    sheet = os.path.join(out, f'{name}_contact_360x640.jpg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum([['-i', s] for s in shots], []), '-filter_complex',
                    ''.join(f'[{i}:v]' for i in range(12)) + 'xstack=inputs=12:layout=' +
                    '|'.join(f'{(i % 6) * 360}_{(i // 6) * 640}' for i in range(12)) + '[v]', '-map', '[v]', '-q:v', '4', sheet], check=True)
    for s in shots:
        os.remove(s)
    rep['contact_sheet'] = sheet
    rep['times'] = times
    json.dump(rep, open(os.path.join(out, 'qc.json'), 'w'), indent=1)
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--format', required=True, choices=sorted(PLANS))
    ap.add_argument('--play', default=None)
    ap.add_argument('--out', required=True)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--qc', action='store_true')
    ap.add_argument('--name', default=None)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    play, path = load_play(a.play or DEFAULT_PLAY[a.format])
    F = facts(a.format, path)
    json.dump(F, open(os.path.join(a.out, 'facts.json'), 'w'), indent=1)
    plan = build_plan(a.format, play, F)
    frames = probe(plan)
    place_labels(plan, frames)
    errs = check_plan(plan) + check_layout(plan, frames)
    json.dump(props_of(plan), open(os.path.join(a.out, 'props_master.json'), 'w'))
    write_spans(os.path.join(a.out, 'props_master.json'), props_of(plan))
    print(json.dumps({'format': a.format, 'play': play['id'], 'duration': plan['duration'], 'segments': len(plan['segs']),
                      'overlays': len(plan['overlays']), 'plan_errors': errs}, indent=1))
    if errs:
        return 1
    name = a.name or f'E2A_LAB_FORMAT_{a.format.upper()}_{play["id"]}'
    if a.render:
        pub = render_plates(plan, a.out)
        paths = render_composite(plan, a.out, pub, name)
        if a.qc:
            rep = qc(plan, a.out, paths, name)
            print(json.dumps({k: v for k, v in rep.items() if k != 'visual_qa_tail'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
