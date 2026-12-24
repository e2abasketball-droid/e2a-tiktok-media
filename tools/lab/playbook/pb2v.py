#!/usr/bin/env python3
"""E2A Innovation Lab, Wave D "pb2v": PLAYBOOK TO VIDEO, phases 1-5, as one command (limited but working prototype).

    python3 -I tools/lab/playbook/pb2v.py <board.playbook.json> --out DIR [--render] [--branch A] [--max-s 6]
    python3 -I tools/lab/playbook/pb2v.py <board.playbook.json> --out DIR --two-reads [--render]   # Wave E: setup once,
             MG card "IF X3 SINKS" + branch A, MG card "IF X3 FOLLOWS" + branch B, one shared camera, <= 12 s, silent 9:16

It ORCHESTRATES existing tools; nothing is re-implemented:
  1 board    tools/playbook/schema.py validate_playbook (e2a.playbook/v1 export of interactive/playbook)
  2 play     tools/lab/playbook/board_to_play.py convert (compile, x mirror, structure, human limits, test-play.mts,
             run_ball_suite.py) + tools/lab/ball/ball_state.py V2 (travel, pass through a defender, timed) on the same
             engine dump (template/scripts/dump-play-frames.mts); every error is translated to the BOARD element to fix
             (branch, step, player arrow, ball event, board coordinates = un-mirrored)
  3 reads    branch comparison on the engine dumps: divergence time, the defender whose move decides (the cue), the
             answer of each branch (roll / kick-out / pull-up ...) from the ball events, checked against the board's
             own `read` text; teaching overlay choice (<= 2 Visual Intelligence layers, Visual Standard v1)
  4 edit     tools/lab/camera/cut_planner.py plan (event cuts, approved camera families, 180-degree rule, subjects in
             the 9:16 safe area); if its checks fail the factory's smart camera is used instead (reported as WARN)
  5 factory  writes a production spec (tools/lab/factory/production.schema.json) and runs
             tools/lab/factory/run_production.py (validation, camera, props, [render, post_qc], package: cover V2, SRT
             placeholder, caption DRAFT, report). Render only with --render (silent candidate, <= --max-s seconds).
Stops at the first FAIL with a plain-English message per error. Writes DIR/PB2V_REPORT.json + DIR/PB2V_REPORT.md.
Exit code: 0 all phases PASS/WARN, 1 a phase FAILED, 2 unreadable input.
A PASS is geometry/physics evidence only: REVIEW_REQUIRED (coach) for the basketball, owner for anything published.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
TOOLS = os.path.dirname(LAB)
REPO = os.path.dirname(TOOLS)
sys.path[:0] = [HERE, LAB, os.path.join(LAB, 'ball'), os.path.join(LAB, 'camera'), os.path.join(TOOLS, 'playbook')]

import board_to_play as b2p  # noqa: E402
from schema import validate_playbook  # noqa: E402

PHASES = ['board', 'play', 'reads', 'edit', 'factory']
PHASE_TITLE = {'board': '1 board in', 'play': '2 canonical play + validation', 'reads': '3 reads + teaching overlay',
               'edit': '4 camera + edit plan', 'factory': '5 factory spec -> candidate',
               'two_reads': '4+5 two reads: plan, shared camera, 3 factory runs + MG cards, join'}
PHASES_TWO = ['board', 'play', 'reads', 'two_reads']
RIM = (0.0, 1.575)
THREE_M = 6.75
DIVERGE_M = 0.3          # m: a player is "different" between two branches beyond this
FINISH = ('shot', 'layup', 'dunk', 'floater')
# answer kind -> teaching overlay (VI layers of template/src/lab/vi, max 2, allowed by production.schema.json)
OVERLAY_FOR = {
    'kick-out': (['lanes', 'closeout'], 'the open lane to the shooter and the late closeout'),
    'roll': (['roles', 'lanes'], 'who helps (roles) and the lane to the roller'),
    'pop': (['roles', 'lanes'], 'who helps (roles) and the lane to the popper'),
    'pull-up': (['shot', 'drive'], 'the drive and the shot window'),
    'drive': (['drive', 'roles'], 'the drive and who rotates'),
    'pass': (['lanes', 'roles'], 'the passing lanes and the roles'),
}


# ------------------------------------------------------------------------------------------- small helpers
def err(phase, code, msg, fix, branch=None, player=None, t=None, where=None, source=None, level='FAIL'):
    return {'phase': phase, 'level': level, 'code': code, 'branch': branch, 'player': player,
            't': None if t is None else round(float(t), 2), 'where': where, 'message': msg, 'fix': fix, 'source': source}


def branch_by_id(pb, bid):
    return next((b for b in pb.get('branches', []) if b.get('id') == bid), None)


def mv_end(m):
    if m.get('kind') == 'hold':
        return m.get('t1')
    if m.get('points'):
        return m['points'][-1][0]
    if isinstance(m.get('t0'), (int, float)) and m.get('dur'):
        return m['t0'] + m['dur']
    return None


def locate(b, player=None, t=None, ball_index=None):
    """-> plain-English pointer to the board element: step, player's arrow, ball event (board coordinates)."""
    if b is None:
        return None
    parts = [f"branch {b['id']}"]
    if t is not None:
        ph = next((p for p in b.get('phases') or [] if p['from'] - 1e-6 <= t <= p['to'] + 1e-6), None)
        parts.append(f"at {t:.2f} s" + (f" (step '{ph['name']}', {ph['from']:.2f}-{ph['to']:.2f} s)" if ph else ''))
    if player:
        legs = (b.get('movements') or {}).get(player) or []
        cur = None
        if t is not None:
            for k, m in enumerate(legs):
                t0 = m.get('t0') if isinstance(m.get('t0'), (int, float)) else (m['points'][0][0] if m.get('points') else None)
                if t0 is not None and t0 <= t + 1e-6:
                    cur = (k, m)
        if cur:
            k, m = cur
            end = mv_end(m)
            to = m.get('to') or (m['points'][-1][1:] if m.get('points') else None)
            state = 'during' if end is None or t <= end + 1e-6 else 'after'
            parts.append(f"{player}'s arrow #{k + 1} ('{m.get('kind')}', {m.get('t0')}-{'?' if end is None else round(end, 3)} s"
                         + (f", ends at ({to[0]}, {to[1]})" if to else '') + f") [{state} it]")
        elif (b.get('start') or {}).get(player):
            parts.append(f"{player} standing on his start spot {tuple((b.get('start') or {})[player])} (no arrow yet)")
    ev = b.get('ball') or []
    k = ball_index
    if k is None and t is not None:
        def span(e):
            return (e.get('from'), e.get('to')) if e['type'] in ('hold', 'dribble') else (e.get('t0'), e.get('t1'))
        ok = [i for i, e in enumerate(ev) if isinstance(span(e)[0], (int, float))]
        k = next((i for i in ok if span(ev[i])[0] - 1e-6 <= t < span(ev[i])[1]), None)
        if k is None:
            k = next((i for i in ok if span(ev[i])[0] - 1e-6 <= t <= span(ev[i])[1] + 0.05), None)
    if k is not None and k < len(ev):
        e = ev[k]
        if e['type'] in ('pass', 'handoff'):
            parts.append(f"ball event #{k + 1}: {e['type']} {e['from']} -> {e['to']} ({e['t0']}-{e['t1']} s)")
        elif e['type'] in ('hold', 'dribble'):
            parts.append(f"ball event #{k + 1}: {e['type']} by {e['player']} ({e['from']}-{e['to']} s)")
        else:
            parts.append(f"ball event #{k + 1}: {e['type']} by {e.get('player')} ({e.get('t0')}-{e.get('t1')} s)")
    return '; '.join(parts)


def fix_for(code, player=None, other=None, pass_txt=None):
    p = player or 'the player'
    table = {
        'PASS_THROUGH_DEFENDER': f"Move {p}'s arrow end off the pass line{(' ' + pass_txt) if pass_txt else ''} (keep >= 1 m away), "
                                 "or move the receiver, or change who gets the pass.",
        'PASS_LANE_CLEAR': f"Move {p} off the pass line{(' ' + pass_txt) if pass_txt else ''} (>= 1 m), or move the receiver.",
        'LANE_OPEN': f"Move {p} off the pass line{(' ' + pass_txt) if pass_txt else ''} (>= 1 m), or move the receiver.",
        'TRAVEL': f"{p} moves while holding the ball: end his arrow before the catch, or start it after the pass/shot, or make it a dribble.",
        'RECEIVER_SPEED': f"{p} is still running fast at the catch: end his arrow before the pass arrives (or pass later).",
        'HUMAN_SPEED': f"{p}'s arrow is faster than a human can run: give that step more time or shorten the path.",
        'HUMAN_ACCEL': f"{p}'s arrow starts/stops or turns too sharply: give that step more time, start it earlier, or smooth the path.",
        'ACCEL': f"{p}'s arrow starts/stops or turns too sharply: give that step more time, start it earlier, or smooth the path.",
        'PASS_LOWER_BODY': f"{p} passes behind his own running direction: end his last arrow moving toward the receiver, or add a short move that squares him up.",
        'PASS_ORIENTATION': f"{p} is not facing the receiver at the release: end his last arrow toward the receiver or hold a bit longer.",
        'SHOT_ORIENTATION': f"{p} is not facing the rim at the shot: end his last arrow toward the rim, or hold longer before the shot.",
        'CATCH_ARRIVAL': f"The pass ends away from {p}: make the pass end when {p} is at his arrow end (or move the arrow end).",
        'CATCH_MISS': f"The pass ends away from {p}: make the pass end when {p} is at his arrow end (or move the arrow end).",
        'CATCH_CONTROL': f"{p} passes/shoots too soon after the catch: add >= 0.15 s of hold.",
        'BODY_OVERLAP': f"Two players walk through each other ({p}{(' / ' + other) if other else ''}): move one arrow end >= 0.6 m away.",
        'HOLDER_DISTANCE': f"The ball floats away from {p}: check the ball events (who holds it when) against his arrows.",
        'BALL_PALM_GAP': f"The ball is not in {p}'s hands for a moment: add a short hold between the dribble/catch and the shot or pass.",
        'DOUBLE_DRIBBLE': f"{p} dribbles again after stopping: merge the two dribble events or pass in between.",
        'STRUCTURE': 'Fix the ball events / arrows times as described (no gaps, the passer must hold the ball).',
        'SCHEMA': 'Fix the board element named in the message.',
    }
    return table.get(code, 'Open the board, find the element named in "where", and change its arrow or timing; re-run pb2v.')


# ------------------------------------------------------------------------------------------- phase 1: board
SCHEMA_PATTERNS = [
    (re.compile(r'/(\w+): (\w+) movement (\d+):? (.*)'), lambda m: (m.group(1), m.group(2), f"{m.group(2)} arrow #{int(m.group(3)) + 1}: {m.group(4)}")),
    (re.compile(r'/(\w+): (\w+) starts out of bounds (.*)'), lambda m: (m.group(1), m.group(2), f"{m.group(2)} start spot out of bounds {m.group(3)}")),
    (re.compile(r'/(\w+): no start spot for (\w+)'), lambda m: (m.group(1), m.group(2), f"{m.group(2)} has no start spot")),
    (re.compile(r'/(\w+): ball (\d+):? (.*)'), lambda m: (m.group(1), None, f"ball event #{int(m.group(2)) + 1}: {m.group(3)}")),
]


def phase_board(pb):
    errs, info = [], {}
    if pb.get('schema') != 'e2a.playbook/v1':
        errs.append(err('board', 'SCHEMA', f"not a board export (schema {pb.get('schema')!r}, expected 'e2a.playbook/v1')",
                        'Export the board from interactive/playbook (Export JSON).'))
        return 'FAIL', errs, info
    for e in validate_playbook(pb):
        bid, player, where = None, None, None
        for rx, f in SCHEMA_PATTERNS:
            m = rx.search(e)
            if m:
                bid, player, where = f(m)
                where = f'branch {bid}: {where}'
                break
        errs.append(err('board', 'SCHEMA', e, fix_for('SCHEMA'), bid, player, where=where or e, source='tools/playbook/schema.py'))
    br = pb.get('branches') or []
    info = {'id': pb.get('id'), 'name': pb.get('name'), 'branches': [b.get('id') for b in br],
            'players': len(pb.get('players') or []), 'has_editor_model': bool((pb.get('meta') or {}).get('court'))}
    if errs:
        return 'FAIL', errs, info
    st = 'PASS'
    if len(br) < 2:
        st = 'WARN'
        errs.append(err('board', 'ONE_READ', 'the board has one branch: phase 3 cannot compare two reads',
                        'Add a second branch (the other answer to the defence) in the board editor.', level='WARN'))
    return st, errs, info


# ------------------------------------------------------------------------------------------- phase 2: play + validation
AT_RX = re.compile(r'\((\w\d)@([\d.]+)\)')


def _translate_test_play(line, b, bid):
    m = AT_RX.search(line)
    player, t = (m.group(1), float(m.group(2))) if m else (None, None)
    low = line.lower()
    if 'lane open' in low:
        pm = re.search(r'pass (\w\d)\W+(\w\d)', line)
        txt = f'{pm.group(1)} -> {pm.group(2)}' if pm else None
        return err('play', 'LANE_OPEN', line.split('] ', 1)[-1], fix_for('LANE_OPEN', player, pass_txt=txt), bid, player, t,
                   locate(b, player, t), 'template/scripts/test-play.mts')
    if 'acceleration' in low:
        return err('play', 'ACCEL', line.split('] ', 1)[-1], fix_for('ACCEL', player), bid, player, t, locate(b, player, t),
                   'template/scripts/test-play.mts')
    if 'under control at the catch' in low:
        pm = re.search(r'pass (\w\d)\W+(\w\d)', line)
        rec = pm.group(2) if pm else None
        ev = next((e for e in b.get('ball', []) if e['type'] == 'pass' and pm and e['from'] == pm.group(1) and e['to'] == rec), None)
        tt = ev['t1'] if ev else None
        return err('play', 'RECEIVER_SPEED', line.split('] ', 1)[-1], fix_for('RECEIVER_SPEED', rec), bid, rec, tt,
                   locate(b, rec, tt), 'template/scripts/test-play.mts')
    if ' is open' in low:
        rec = re.search(r'(\w\d) is open', line).group(1)
        return err('play', 'RECEIVER_NOT_OPEN', line.split('] ', 1)[-1], f'{rec} should be open at the catch but a defender is close: '
                   'move that defender\'s arrow end away from him (or make the read text match).', bid, rec, None,
                   f'branch {bid}: {rec} at the catch', 'template/scripts/test-play.mts')
    return err('play', 'TEST_PLAY', line.split('] ', 1)[-1], fix_for('?'), bid, player, t, locate(b, player, t) if t else f'branch {bid}',
               'template/scripts/test-play.mts')


def _ext_details(play_path, dump):
    import e2a_ball_rules_ext as ext
    rows = ext.run(json.load(open(play_path)), dump)
    return {r['check']: r['value'] for r in rows if r['ok'] is False}


def _base_details(play_path, dump_path):
    import run_ball_suite as rbs
    out = {}
    for r in rbs.base_rows(play_path, dump_path):
        if not r['ok']:
            out[rbs.key(r['check'])] = r.get('value') or r.get('detail') or r['check']
    return out


TURN_BUDGET = False   # opt-in (--turn-budget, motionfix S2): pivot ramps + catchV2 on legacy held-ball shots, default off


def _turn_budget(r, force_cv2=False):
    """opt-in: tools/lab/motion/turn_budget.py on a compiled branch play (in place, generated file in DIR/plays), then
    test-play again (catchV2 changes the sampler). Returns the info row."""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'motion'))
    import turn_budget as TB
    P = json.load(open(r['path']))
    palm_ok, palm = TB.palm_fix(P)
    if force_cv2 and not P.get('catchV2'):
        P['catchV2'] = True
        palm = 'catchV2 set to match the other branches (same sampler for the shared prefix)'
    P1, log, before, after, _ = TB.fix_play(P)
    json.dump(P1, open(r['path'], 'w'), indent=1)
    r['test_play'] = b2p.test_play(r['path'])
    return {'version': TB.VERSION, 'palm': palm, 'yaw_err_before': len(before), 'yaw_err_after': len(after),
            'ramps': [{k: x.get(k) for k in ('player', 'ok', 'ramp', 'pre_rotation_s', 'planned_peak', 'reason')} for x in log]}


def phase_play(pb, out):
    pdir = os.path.join(out, 'plays')
    rep = b2p.convert(pb, pdir, run_engine=True, install=False, view_match=True)
    if TURN_BUDGET:
        sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'motion'))
        import turn_budget as TB
        ok = [r for r in rep['branches'] if r.get('path') and not r.get('compile_error') and not r.get('dump_error')]
        # catchV2 changes the sampler: when one branch needs it, every branch gets it (identical shared prefix)
        cv2 = any(TB.palm_fix(json.load(open(r['path'])))[0] for r in ok)
        for r in ok:
            r['turn_budget'] = _turn_budget(r, force_cv2=cv2)
    errs, info = [], {'board_to_play': {k: v for k, v in rep.items() if k != 'branches'}, 'branches': {}}
    for e in rep['schema_errors']:
        errs.append(err('play', 'SCHEMA', e, fix_for('SCHEMA'), source='board_to_play.py'))
    import ball_state as bs
    for r in rep['branches']:
        bid = r['branch']
        b = branch_by_id(pb, bid)
        bi = {'id': r.get('id'), 'play': r.get('path'), 'ok_board_to_play': r['ok']}
        if r.get('turn_budget'):
            bi['turn_budget'] = r['turn_budget']
        info['branches'][bid] = bi
        if r.get('compile_error'):
            errs.append(err('play', 'COMPILE', r['compile_error'], fix_for('SCHEMA'), bid, where=f'branch {bid}', source='compiler.py'))
            continue
        for e in r.get('structure_errors', []):
            pm = re.match(r'(\w\d):', e)
            errs.append(err('play', 'STRUCTURE', e, fix_for('STRUCTURE'), bid, pm.group(1) if pm else None, where=f'branch {bid}: {e}',
                            source='board_to_play.py check_tracks/check_ball'))
        if r.get('dump_error'):
            errs.append(err('play', 'DUMP', r['dump_error'], 'Engine sampler failed on this play: report to the integrator.', bid))
            continue
        for pid in r.get('human_fail', []):
            h = r['human_limits'][pid]
            if h['peak_speed'] > b2p.LIMITS['speed_fail']:
                errs.append(err('play', 'HUMAN_SPEED', f"{pid} runs {h['peak_speed']} m/s (limit {b2p.LIMITS['speed_fail']})",
                                fix_for('HUMAN_SPEED', pid), bid, pid, h['t_speed'], locate(b, pid, h['t_speed']), 'board_to_play.py human_limits'))
            else:
                t = h['t_acc'] if h['peak_acc'] > b2p.LIMITS['acc_fail'] else h['t_tang']
                errs.append(err('play', 'HUMAN_ACCEL', f"{pid} accelerates {max(h['peak_acc'], h['peak_tang_acc'])} m/s^2 "
                                f"(limits: tangential {b2p.LIMITS['tang_fail']}, total {b2p.LIMITS['acc_fail']})",
                                fix_for('HUMAN_ACCEL', pid), bid, pid, t, locate(b, pid, t), 'board_to_play.py human_limits'))
        for line in (r.get('test_play') or {}).get('fails', []):
            errs.append(_translate_test_play(line, b, bid))
        # the same engine dump for the ball rules with times (ball_state V2) and the ext rule values
        dump_path = os.path.join(pdir, r['id'] + '.dump60.json')
        try:
            dump = b2p.dump_frames(r['path'], dump_path)
        except RuntimeError as ex:
            errs.append(err('play', 'DUMP', str(ex), 'Engine sampler failed on this play.', bid))
            continue
        bi['dump'] = dump_path
        P = json.load(open(r['path']))
        bsr = bs.run(P, dump, None)
        open(os.path.join(pdir, r['id'] + '.ball_v2.md'), 'w').write(bs.to_md(bsr))
        bi['ball_state'] = {'fail': bsr['fail'], 'warn': bsr['warn']}
        timed = set()
        for e in bsr['errors']:
            if e['level'] != 'FAIL':
                continue
            pass_txt = None
            pm = re.search(r'pass (\w\d)->(\w\d)', e['info'])
            if pm:
                pass_txt = f'{pm.group(1)} -> {pm.group(2)}'
            # a travel happens over the held segment [t, t1]: point at the arrow that moves him while he holds the ball
            tl = e.get('t1', e['t']) if e['code'] == 'TRAVEL' else e['t']
            where = locate(b, e['who'], tl)
            if e['code'] == 'TRAVEL' and e.get('t1') is not None:
                where = f"{e['who']} holds the ball from {e['t']:.2f} to {e['t1']:.2f} s; " + where
            errs.append(err('play', e['code'], e['info'], fix_for(e['code'], e['who'], pass_txt=pass_txt), bid, e['who'], e['t'],
                            where, 'tools/lab/ball/ball_state.py'))
            timed.add(e['code'])
        suite_fail = (r.get('ball_suite') or {}).get('rc', 0) != 0
        if suite_fail:
            det = {**_base_details(r['path'], dump_path), **_ext_details(r['path'], dump)}
            for code, val in det.items():
                if code == 'PASS_LANE_CLEAR' and 'PASS_THROUGH_DEFENDER' in timed:
                    continue
                player, t, other, ptxt = None, None, None, None
                v0 = val[0] if isinstance(val, list) and val and isinstance(val[0], dict) else (val if isinstance(val, dict) else {})
                if v0:
                    player = v0.get('through') or v0.get('player') or v0.get('shooter') or v0.get('receiver') or v0.get('a') or (v0.get('pass', '').split('->')[0] or None)
                    other = v0.get('b')
                    t = v0.get('t') if v0.get('t') is not None else v0.get('t0')
                    if v0.get('pass'):
                        ptxt = v0['pass'].replace('->', ' -> ')
                errs.append(err('play', code, f'{code}: {json.dumps(val)[:220]}', fix_for(code, player, other, ptxt), bid, player, t,
                                locate(b, player, t) if (player or t is not None) else f'branch {bid}',
                                'tools/lab/run_ball_suite.py (e2a_ball_control + Lab ext)'))
        bi['test_play'] = (r.get('test_play') or {}).get('summary')
        bi['ball_suite'] = (r.get('ball_suite') or {}).get('row')
        if r.get('human_warn'):
            errs.append(err('play', 'HUMAN_WARN', f"fast but possible movement: {', '.join(r['human_warn'])}",
                            'Optional: give those steps more time for a more natural look.', bid, level='WARN'))
    errs = merge_same(errs)
    fails = [e for e in errs if e['level'] == 'FAIL']
    return ('FAIL' if fails else ('WARN' if errs else 'PASS')), errs, info


SOURCE_RANK = ['ball_state', 'board_to_play', 'run_ball_suite', 'test-play']


def merge_same(errs, dt=0.35):
    """one board problem is often seen by 2-3 validators: keep one entry (best source first), list the others in also_found_by"""
    def rank(e):
        return next((i for i, k in enumerate(SOURCE_RANK) if k in (e.get('source') or '')), 9)
    out = []
    for e in sorted(errs, key=rank):
        twin = next((o for o in out if e['level'] == o['level'] == 'FAIL' and e['branch'] == o['branch'] and e['player'] and
                     e['player'] == o['player'] and e['t'] is not None and o['t'] is not None and abs(e['t'] - o['t']) <= dt), None)
        if twin:
            twin.setdefault('also_found_by', []).append(f"{e['code']} ({e['source']}): {e['message'][:120]}")
        else:
            out.append(e)
    return out


# ------------------------------------------------------------------------------------------- phase 3: reads
def _frames_by_t(dump):
    return dump['frames'], 1.0 / dump['fps']


def divergence(dump_a, dump_b, thr=DIVERGE_M):
    """first time any player differs by > thr between two branches + the players ranked by how much they differ in the next 1 s"""
    fa, dt = _frames_by_t(dump_a)
    fb, _ = _frames_by_t(dump_b)
    n = min(len(fa), len(fb))
    t_div = None
    for i in range(n):
        d = {p: math.dist(fa[i]['P'][p][:2], fb[i]['P'][p][:2]) for p in fa[i]['P']}
        movers = [p for p, v in d.items() if v > thr]
        if movers:
            t_div = fa[i]['t']
            i0 = i
            break
    if t_div is None:
        return None, []
    i1 = min(n - 1, i0 + int(round(1.0 / dt)))
    first = {}
    for i in range(i0, i1 + 1):
        for p in fa[i]['P']:
            if p not in first and math.dist(fa[i]['P'][p][:2], fb[i]['P'][p][:2]) > thr:
                first[p] = fa[i]['t']
    peak = {p: max(math.dist(fa[i]['P'][p][:2], fb[i]['P'][p][:2]) for i in range(i0, i1 + 1)) for p in first}
    ranked = sorted(first, key=lambda p: (first[p], -peak[p]))
    return round(t_div, 3), [{'player': p, 'from_t': round(first[p], 3), 'max_diff_1s_m': round(peak[p], 2)} for p in ranked]


def answer_of(play, dump, t_div):
    ev = play.get('ball') or []
    fin = next((e for e in reversed(ev) if e['type'] in FINISH), None)
    passes = [e for e in ev if e['type'] in ('pass', 'handoff') and e['t0'] >= (t_div or 0) - 1e-6]
    screeners = {s.get('screener') for s in play.get('screens') or []} | {
        pid for pid, acts in (play.get('actions') or {}).items() if any(a.get('type') == 'screen' for a in acts)}
    if not fin:
        return {'kind': 'pass' if passes else 'none', 'finisher': None, 'passes': [f"{e['from']}->{e['to']}" for e in passes]}
    shooter = fin['player']
    fr = dump['frames'][min(len(dump['frames']) - 1, int(round(fin['t0'] * dump['fps'])))]
    sx, sy = fr['P'][shooter][:2]
    d_rim = math.dist((sx, sy), RIM)
    last = passes[-1] if passes else None
    if last and last['to'] == shooter:
        if shooter in screeners:
            kind = 'roll' if d_rim < 4.0 else 'pop'
        else:
            kind = 'kick-out' if d_rim > 4.0 else 'pass'
    else:
        kind = 'pull-up' if d_rim > 3.0 else 'drive'
    return {'kind': kind, 'finisher': shooter, 'finish': fin['type'], 'finish_t': fin['t0'], 'finish_end': fin['t1'],
            'shot_dist_m': round(d_rim, 2), 'three': d_rim > THREE_M, 'passes': [f"{e['from']}->{e['to']}" for e in passes],
            'catch_t': last['t1'] if last else None}


def phase_reads(pb, play_info):
    errs, info = [], {'branches': {}}
    br = [b['id'] for b in pb['branches']]
    plays = {bid: json.load(open(play_info['branches'][bid]['play'])) for bid in br}
    dumps = {bid: json.load(open(play_info['branches'][bid]['dump'])) for bid in br}
    base = pb.get('default_branch') or br[0]
    for bid in br:
        b = branch_by_id(pb, bid)
        if bid == base or len(br) < 2:
            t_div, movers = None, []
        else:
            t_div, movers = divergence(dumps[base], dumps[bid])
        info['branches'][bid] = {'declared_read': b.get('read'), 't_diverge': t_div, 'movers': movers}
    # the cue: the first defender that differs between the default branch and the others
    cue, t_div = None, None
    for bid in br:
        if bid == base:
            continue
        bi = info['branches'][bid]
        if bi['t_diverge'] is None:
            errs.append(err('reads', 'NO_DIFFERENCE', f'branch {bid} is identical to branch {base} (no player differs by > {DIVERGE_M} m)',
                            f'Draw a different defender reaction in branch {bid} (that is the read).', bid))
            continue
        defs = [m for m in bi['movers'] if m['player'].startswith('X')]
        offs = [m for m in bi['movers'] if m['player'].startswith('O')]
        c = defs[0]['player'] if defs else None
        bi['cue_detected'] = c
        if offs and (not defs or offs[0]['from_t'] < defs[0]['from_t'] - 0.1):
            errs.append(err('reads', 'OFFENCE_MOVES_FIRST', f"in branch {bid} the offence ({offs[0]['player']}) changes before any defender: "
                            'the attack reacts to nothing', f"Start {offs[0]['player']}'s different arrow after the defender's move "
                            '(the read must come first).', bid, offs[0]['player'], offs[0]['from_t'],
                            locate(branch_by_id(pb, bid), offs[0]['player'], offs[0]['from_t']), level='WARN'))
        cue = cue or c
        t_div = bi['t_diverge'] if t_div is None else min(t_div, bi['t_diverge'])
    info['cue'] = cue
    info['t_diverge'] = t_div
    answers = {}
    for bid in br:
        a = answer_of(plays[bid], dumps[bid], t_div)
        answers[bid] = a
        bi = info['branches'][bid]
        bi['answer_detected'] = a
        lay, why = OVERLAY_FOR.get(a['kind'], (['roles'], 'the roles'))
        bi['overlay'] = {'vi_layers': lay, 'focus': [x for x in (cue, a.get('finisher')) if x], 'why': why}
        d = (branch_by_id(pb, bid).get('read') or {})
        if cue and d.get('cue') and cue not in d['cue']:
            errs.append(err('reads', 'READ_MISMATCH', f"branch {bid}: the board says the cue is \"{d['cue']}\" but the defender whose move "
                            f'differs is {cue}', f'Either name {cue} in the read text, or redraw the defender who should decide.', bid, cue,
                            level='WARN'))
        if a.get('finisher') and d.get('answer') and a['finisher'] not in d['answer'] and a['kind'] != 'pull-up':
            errs.append(err('reads', 'ANSWER_MISMATCH', f"branch {bid}: the board's answer \"{d['answer']}\" does not name the finisher "
                            f"{a['finisher']}", 'Check the ball events of this branch against the read text.', bid, a['finisher'], level='WARN'))
    kinds = {bid: a['kind'] for bid, a in answers.items()}
    if len(br) >= 2 and len(set(kinds.values())) == 1 and len({a.get('finisher') for a in answers.values()}) == 1:
        errs.append(err('reads', 'SAME_ANSWER', f'all branches end the same way ({kinds})', 'Make each read lead to a different answer.',
                        level='WARN'))
    info['summary'] = (f"Read {cue or '?'} at {t_div if t_div is not None else '?'} s: " + ' | '.join(
        f"{bid}: {answers[bid]['kind']} by {answers[bid].get('finisher')}" for bid in br))
    fails = [e for e in errs if e['level'] == 'FAIL']
    return ('FAIL' if fails else ('WARN' if errs else 'PASS')), errs, info


# ------------------------------------------------------------------------------------------- phase 4: camera + edit
def render_window(play, answer, max_s):
    dur = float(play['duration'])
    end = (answer.get('finish_end') or dur) + 0.3
    t1 = round(min(dur, end), 3)
    t0 = round(max(0.0, t1 - max_s), 3)
    return t0, t1


def phase_edit(pb, play_info, reads, out, bid, max_s):
    import cut_planner as cp
    errs = []
    path = play_info['branches'][bid]['play']
    play = json.load(open(path))
    t0, t1 = render_window(play, reads['branches'][bid]['answer_detected'], max_s)
    dur = round(t1 - t0, 3)
    info = {'branch': bid, 'play': path, 't0': t0, 't1': t1, 'candidate_s': dur}
    try:
        p = cp.plan(path, t0, t1, dur, None, '9:16', 1.2, None, dur)
    except Exception as ex:  # a crashing tool is a failed step, never a silent pass
        errs.append(err('edit', 'CUT_PLANNER', f'{type(ex).__name__}: {ex}', 'Report to the integrator (cut planner crashed).', bid))
        return 'FAIL', errs, info
    pj = os.path.join(out, 'edit_plan.json')
    json.dump(p, open(pj, 'w'), indent=1, default=float)
    info['plan_file'] = pj
    info['shots'] = [{'id': s['id'], 'at': s['at'], 'dur': s['dur'], 'family': s['family'], 'cut_on': s['cut_on'],
                      'subjects': s['subjects']} for s in p['plan']]
    info['checks'] = p['checks']
    if p['checks']['pass']:
        info['camera'] = {'mode': 'fixed', 'keys': p['keys'], 'source': 'cut_planner'}
        return 'PASS', errs, info
    bad = [k for k, v in p['checks'].items() if k != 'pass' and not v]
    info['camera'] = {'mode': 'smart', 'action': 'kickout', 'source': 'smart_camera (factory) fallback'}
    errs.append(err('edit', 'CUT_PLAN_CHECKS', f'cut planner checks failed: {bad}; the factory smart camera (one shot) is used instead',
                    'Optional: shorten the window (--max-s) or accept the single smart-camera shot.', bid, level='WARN'))
    return 'WARN', errs, info


# ------------------------------------------------------------------------------------------- phase 5: factory
def make_spec(pb, play_info, reads, edit, fdir, bid):
    """-> spec dict (production.schema.json) + copies the branch plays next to it (the factory resolves '<id>.json' there)."""
    os.makedirs(fdir, exist_ok=True)
    plays = []
    for b in pb['branches']:
        src = play_info['branches'][b['id']]['play']
        name = os.path.basename(src)
        shutil.copyfile(src, os.path.join(fdir, name))
        a = reads['branches'][b['id']]['answer_detected']
        plays.append({'id': name, 'role': 'main' if b['id'] == bid else 'branch',
                      'label': f"{b['id']}: {(b.get('read') or {}).get('cue', b.get('label', ''))} -> {a['kind']}"[:120]})
    main = os.path.basename(play_info['branches'][bid]['play'])
    plays.sort(key=lambda p: p['role'] != 'main')
    cue = reads.get('cue') or 'the defence'
    ov = reads['branches'][bid]['overlay']
    lines = [['hook', f'One screen. Two reads. Watch {cue}.']]
    for b in pb['branches']:
        rd = b.get('read') or {}
        if rd.get('cue') and rd.get('answer'):
            lines.append(['explanation', f"If {rd['cue'][0].lower() + rd['cue'][1:]}: {rd['answer'][0].lower() + rd['answer'][1:]}."])
    lines.append(['close', 'Which read do you see first?'])
    a = reads['branches'][bid]['answer_detected']
    t0 = edit['t0']
    cover_t = round(max(0.0, min(edit['candidate_s'] - 0.1, (a.get('catch_t') or a.get('finish_t') or t0) - t0 + 0.2)), 2)
    cam = {k: v for k, v in edit['camera'].items() if k != 'source'}
    slug = b2p.slug(pb['id'].replace('lab-board-', '').replace('pb2v-', ''))[:40]
    spec = {
        'id': f'pb2v-{slug}-{bid.lower()}'[:60],
        'concept': f"{pb.get('name', pb['id'])}: read {cue} ({reads['summary']})"[:300],
        'content_type': 'offensive_read', 'format': '9:16', 'duration_s': 30,
        'script': {'lines': lines},
        'plays': plays,
        'identity': {'kind': 'e2a'},
        'camera': cam,
        'narrator': {'voice': 'nathaniel', 'audio': 'off'},
        'music': {'mode': 'none'},
        'overlays': {'vi_layers': ov['vi_layers'], 'vi_focus': ov['focus']},
        'render': {'renderer': 'vi3d', 'play': main, 't0': edit['t0'], 't1': edit['t1'], 'candidate_s': edit['candidate_s'],
                   'title': pb.get('name', 'Two reads')[:40], 'sub': ' or '.join(dict.fromkeys(reads['branches'][x['id']]['answer_detected']['kind'] for x in pb['branches'])).capitalize()[:60], 'note': 'Board -> video (Lab pb2v). Coach review required.',
                   'concurrency': 2, 'cover_t': cover_t, 'logo_upright': True},
        'validation': {'skeleton': True, 'waivers': []},
        'cover': {'engine': 'remotion', 'kicker': 'E2A BASKETBALL IQ'},
        'notes': 'Written by tools/lab/playbook/pb2v.py from a board export. Script lines are a DRAFT built from the board read text.',
    }
    return spec


def phase_factory(pb, play_info, reads, edit, out, bid, render):
    fdir = os.path.join(out, 'factory')
    spec = make_spec(pb, play_info, reads, edit, fdir, bid)
    sp = os.path.join(fdir, spec['id'] + '.spec.json')
    json.dump(spec, open(sp, 'w'), indent=1)
    run_dir = os.path.join(fdir, 'run')
    cmd = [sys.executable, '-I', os.path.join(LAB, 'factory', 'run_production.py'), sp, '--out', run_dir]
    if not render:
        cmd.append('--skip-render')
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    open(os.path.join(fdir, 'factory.log'), 'w').write(p.stdout[-20000:] + '\n--- stderr ---\n' + p.stderr[-8000:])
    info = {'spec': sp, 'rc': p.returncode, 'run_dir': run_dir}
    errs = []
    rj = os.path.join(run_dir, 'report.json')
    if p.returncode == 2 or not os.path.exists(rj):
        errs.append(err('factory', 'SPEC', (p.stdout + p.stderr)[-400:], 'The generated spec was refused: report to the integrator.'))
        return 'FAIL', errs, info
    rep = json.load(open(rj))
    info['summary'] = rep.get('summary')
    info['gates'] = [{'gate': g['gate'], 'status': g['status'], 'seconds': g.get('seconds')} for g in rep['gates']]
    arts = {}
    for g in rep['gates']:
        arts.update({f"{g['gate']}.{k}": v for k, v in (g.get('artifacts') or {}).items()})
    info['artifacts'] = arts
    by_play = {os.path.basename(play_info['branches'][b['id']]['play']): b['id'] for b in pb['branches']}
    for g in rep['gates']:
        if g['status'] != 'FAIL':
            continue
        for e in g['errors']:
            pbid = by_play.get(e.get('play')) if e.get('play') else None
            t = e.get('t0')
            errs.append(err('factory', e['check'], f"{g['gate']}: {e['note']}", fix_for(e['check'], e.get('player')), pbid, e.get('player'), t,
                            locate(branch_by_id(pb, pbid), e.get('player'), t) if pbid else g['gate'], e.get('source')))
    st = 'FAIL' if p.returncode == 1 else ('WARN' if any(g['status'] == 'WARN' for g in rep['gates']) else 'PASS')
    return st, errs, info


# ------------------------------------------------------------------------------------------- two-reads mode (Wave E)
TWO_MAX_S = 12.0          # whole two-read candidate (setup + card + A + card + B)
TWO_BUDGET_S = 11.6       # planned seconds (the factory adds one frame per clip, MG cards are rounded to frames)
CARD_S = (1.2, 0.9)       # MG transition card: preferred, minimum
SETUP_S = (1.6, 0.8)      # shared setup shown once: preferred, minimum
TAIL_S = (0.3, 0.1)       # time kept after the finish: preferred, minimum
CARD_COMPONENT = 'ConceptReveal'   # template/src/lab/mg/intros.tsx, rendered by the factory mg gate (FactoryMG)


def cue_phrase(cue, text):
    """'X3 sinks into the lane ...' -> 'X3 SINKS' (the cue's own verb from the board read text), else 'READ X3'"""
    w = (text or '').split()
    if cue and len(w) >= 2 and w[0].upper() == cue.upper():
        return f'{w[0]} {re.sub(r"[^A-Za-z-]", "", w[1])}'.upper()
    return f'READ {cue}'.upper() if cue else 'THE READ'


def two_reads_plan(pb, reads, durations, budget=TWO_BUDGET_S):
    """-> plan of the two-read candidate: one shared setup (default branch, ends just before the read), then per branch a card
    + that branch from the same cut time to its finish. Same cut time and (later) the same camera for both cases (Chicago
    format: case A / case B with the same overhead). Trims in this order until it fits `budget`: setup start, finish tails,
    card length; raises ValueError when even the minimums do not fit."""
    br = [b['id'] for b in pb['branches']]
    if len(br) != 2:
        raise ValueError(f'--two-reads needs exactly 2 branches (board has {len(br)})')
    t_div = reads.get('t_diverge')
    if t_div is None:
        raise ValueError('no divergence time between the branches (phase 3)')
    base = pb.get('default_branch') or br[0]
    order = [base] + [x for x in br if x != base]
    t_cut = round(max(0.0, math.floor((t_div - 0.05) * 30) / 30), 3)   # on a frame, before any player differs by > 0.3 m
    fin = {bid: reads['branches'][bid]['answer_detected'].get('finish_end') or durations[bid] for bid in order}
    setup, tail, card = SETUP_S[0], TAIL_S[0], CARD_S[0]

    def total():
        return min(setup, t_cut) + sum(min(durations[b], fin[b] + tail) - t_cut for b in order) + 2 * card
    while total() > budget + 1e-9:
        if setup > SETUP_S[1] + 1e-9:
            setup = max(SETUP_S[1], setup - 0.1)
        elif tail > TAIL_S[1] + 1e-9:
            tail = max(TAIL_S[1], tail - 0.1)
        elif card > CARD_S[1] + 1e-9:
            card = max(CARD_S[1], card - 0.1)
        else:
            raise ValueError(f'the two reads need {total():.2f} s > {budget} s even with the minimum setup/cards: shorten the branches')
    parts = [{'part': 'setup', 'branch': base, 't0': round(max(0.0, t_cut - setup), 3), 't1': t_cut, 'card': None}]
    rd = {b['id']: b.get('read') or {} for b in pb['branches']}
    cue = reads.get('cue')
    for bid in order:
        a = reads['branches'][bid]['answer_detected']
        t1 = round(min(durations[bid], fin[bid] + tail), 3)
        label = f"IF {cue_phrase(cue, rd[bid].get('cue'))}"
        parts.append({'part': bid.lower(), 'branch': bid, 't0': t_cut, 't1': t1,
                      'card': {'component': CARD_COMPONENT, 'props': {'label': label, 'concept': f"{bid} · {a['kind'].upper()}",
                                                                      'duration': round(card, 2)}, 'plate': 'frame'},
                      'title': label.capitalize().replace(cue.lower() if cue else '\0', cue or ''),
                      'sub': f"{bid}: {a['kind']}" + (f" to {a['finisher']}" if a.get('finisher') and a['kind'] in ('kick-out', 'roll', 'pop', 'pass') else
                                                     (f" by {a['finisher']}" if a.get('finisher') else ''))})
    for p in parts:
        p['s'] = round(p['t1'] - p['t0'], 3)
    planned = round(sum(p['s'] for p in parts) + 2 * card, 3)
    return {'t_diverge': t_div, 't_cut': t_cut, 'cue': cue, 'order': order, 'card_s': round(card, 2), 'setup_s': parts[0]['s'],
            'tail_s': round(tail, 2), 'planned_s': planned, 'max_s': TWO_MAX_S, 'parts': parts}


def shared_camera(plan, play_info, aspect='9:16', title_top=0.25):
    """ONE static elevated orbit key for every part (same framing for case A and case B). Searched over the approved elevated
    family; each candidate is checked by smart_camera.verify on every part; the largest players with 0 % out of the safe area
    (title band on the whole clip) wins. -> (key, per-part verifier reports, chosen params)"""
    import smart_camera as sc
    plays, trks = {}, {}
    for p in plan['parts']:
        bid = p['branch']
        if bid not in plays:
            path = play_info['branches'][bid]['play']
            pj = json.load(open(path))
            trk = sc.Track(sc.dump_frames(path))
            trk.play = pj
            plays[bid], trks[bid] = pj, trk
    hold0 = next((e['player'] for e in plays[plan['order'][0]].get('ball', []) if e['type'] in ('hold', 'dribble')), None)
    spec = ['ball', 'rim'] + list(dict.fromkeys(x for x in (hold0, plan['cue']) if x))
    fin = {b: next((e['player'] for e in reversed(plays[b].get('ball', [])) if e['type'] in FINISH), None) for b in plan['order']}
    spec += [x for x in dict.fromkeys(fin.values()) if x and x not in spec]
    safe = sc.SAFE[aspect]
    safe = (safe[0], safe[1], max(safe[2], title_top), safe[3])
    safe_at = sc.safe_fn(aspect, 1e9, title_top)
    pts = []
    for p in plan['parts']:
        trk, rl = trks[p['branch']], sc.roles(plays[p['branch']], p['t0'], p['t1'])
        tt = p['t0']
        while tt <= p['t1'] + 1e-9:
            pts += [q for _, qs in sc.subject_points(spec, trk, rl, tt, p['t0']) for q in qs]
            tt += 0.1
    F = sc.FAMILIES['elevated']
    best = None
    for yaw in F['yaws']:
        for pitch in F['pitches']:
            for fov in F['fovs']:
                o = sc.fit_orbit(pts, yaw, pitch, fov, sc.ASPECTS[aspect], safe=safe, z=0.6, dmin=5.0, dmax=40.0)
                key = {'at': 0.0, 'rig': {'type': 'orbit', 'target': [round(o['target'][0], 3), round(o['target'][1], 3), 0.6],
                                          'dist': round(o['dist'] * 1.02, 3), 'pitch': pitch, 'yaw': yaw, 'fov': fov}}
                reps = {}
                for p in plan['parts']:
                    reps[p['part']] = sc.verify([key], [[0, p['t0']], [p['s'], p['t1']]], p['s'], trks[p['branch']], plays[p['branch']],
                                                spec, aspect, safe_at)
                bad = sum(r['pct_out_safe'] for r in reps.values())
                px = min(r['player_px_mean'] for r in reps.values())
                rank = (bad == 0, -bad, yaw == 0, px)
                if best is None or rank > best[0]:
                    best = (rank, key, reps, {'yaw': yaw, 'pitch': pitch, 'fov': fov, 'subjects': spec})
    return best[1], best[2], best[3]


def phase_two_reads(pb, play_info, reads, out, render):
    """phase 4+5 of --two-reads: plan + shared camera, three factory runs (setup, A with its MG card as intro, B with its card),
    then the factory's lossless concat of the three clips. Without --render the factory runs are planned/validated only."""
    errs = []
    durations = {b['id']: float(json.load(open(play_info['branches'][b['id']]['play']))['duration']) for b in pb['branches']}
    try:
        plan = two_reads_plan(pb, reads, durations)
    except ValueError as ex:
        return 'FAIL', [err('two_reads', 'TWO_READS_PLAN', str(ex), 'Use a board with 2 branches that differ, or shorten them.')], {}
    key, reps, chosen = shared_camera(plan, play_info)
    plan['camera'] = {'key': key, 'chosen': chosen, 'verify': {k: {x: v[x] for x in ('pct_out_safe', 'pct_out_frame', 'player_px_mean',
                                                                                        'player_h_pct_median')} for k, v in reps.items()}}
    if any(v['pct_out_safe'] > 0 for v in reps.values()):
        errs.append(err('two_reads', 'SHARED_CAMERA_SAFE', f"the shared camera leaves a subject out of the 9:16 safe area: "
                        f"{ {k: v['pct_out_safe'] for k, v in reps.items()} } % frames", 'Optional: shorten the parts.', level='WARN'))
    fdir = os.path.join(out, 'factory2')
    os.makedirs(fdir, exist_ok=True)
    for b in pb['branches']:
        shutil.copyfile(play_info['branches'][b['id']]['play'], os.path.join(fdir, os.path.basename(play_info['branches'][b['id']]['play'])))
    slug = b2p.slug(pb['id'].replace('lab-board-', '').replace('pb2v-', ''))[:36]
    runs, clips = [], []
    for p in plan['parts']:
        bid = p['branch']
        bi = reads['branches'][bid]
        main = os.path.basename(play_info['branches'][bid]['play'])
        plays = [{'id': os.path.basename(play_info['branches'][x['id']]['play']), 'role': 'main' if x['id'] == bid else 'branch',
                  'label': f"{x['id']}: {reads['branches'][x['id']]['answer_detected']['kind']}"} for x in pb['branches']]
        plays.sort(key=lambda q: q['role'] != 'main')
        setup = p['part'] == 'setup'
        spec = {
            'id': f'pb2v2-{slug}-{p["part"]}'[:60],
            'concept': f"{pb.get('name', pb['id'])}: two reads, part {p['part']} ({reads['summary']})"[:300],
            'content_type': 'offensive_read', 'format': '9:16', 'duration_s': 30,
            'script': {'lines': [['hook', f"One screen. Two reads. Watch {plan['cue']}."], ['close', 'Which read do you see first?']]},
            'plays': plays, 'identity': {'kind': 'e2a'},
            'camera': {'mode': 'fixed', 'keys': [key]},
            'narrator': {'voice': 'nathaniel', 'audio': 'off'}, 'music': {'mode': 'none'},
            'overlays': {'vi_layers': ['roles'] if setup else bi['overlay']['vi_layers'],
                         'vi_focus': [plan['cue']] if setup else bi['overlay']['focus']},
            'render': {'renderer': 'vi3d', 'play': main, 't0': p['t0'], 't1': p['t1'], 'candidate_s': p['s'],
                       'title': f"Read {plan['cue']}" if setup else p['title'],
                       'sub': 'One screen, two reads' if setup else p['sub'],
                       'note': 'Board -> video (Lab pb2v2). Coach review required.', 'concurrency': 2, 'logo_upright': True},
            'validation': {'skeleton': True, 'waivers': []},
            'cover': {'engine': 'remotion', 'kicker': 'E2A BASKETBALL IQ'},
            'notes': 'Written by tools/lab/playbook/pb2v.py --two-reads (one part of the two-read candidate).',
        }
        if p['card']:
            spec['mg'] = {'intro': p['card']}
        sp = os.path.join(fdir, spec['id'] + '.spec.json')
        json.dump(spec, open(sp, 'w'), indent=1)
        rd = os.path.join(fdir, 'run-' + p['part'])
        cmd = [sys.executable, '-I', os.path.join(LAB, 'factory', 'run_production.py'), sp, '--out', rd, '--until', 'mg']
        if not render:
            cmd.append('--skip-render')
        pr = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
        open(os.path.join(rd + '.log'), 'w').write(pr.stdout[-20000:] + '\n--- stderr ---\n' + pr.stderr[-8000:])
        rj = os.path.join(rd, 'report.json')
        if not os.path.exists(rj):
            errs.append(err('two_reads', 'SPEC', (pr.stdout + pr.stderr)[-400:], 'The generated spec was refused: report to the integrator.', bid))
            return 'FAIL', errs, {'plan': plan, 'runs': runs}
        rep = json.load(open(rj))
        g = {x['gate']: x for x in rep['gates']}
        runs.append({'part': p['part'], 'spec': sp, 'rc': pr.returncode, 'verdict': rep['summary']['verdict'],
                     'gates': [{'gate': x['gate'], 'status': x['status'], 'seconds': x.get('seconds')} for x in rep['gates']],
                     'render': (g.get('render') or {}).get('info'), 'mg': (g.get('mg') or {}).get('info')})
        for x in rep['gates']:
            if x['status'] == 'FAIL':
                for e in x['errors']:
                    errs.append(err('two_reads', e['check'], f"part {p['part']} {x['gate']}: {e['note']}", fix_for(e['check'], e.get('player')),
                                    bid, e.get('player'), e.get('t0'), locate(branch_by_id(pb, bid), e.get('player'), e.get('t0')), e.get('source')))
        if pr.returncode == 1:
            return 'FAIL', errs, {'plan': plan, 'runs': runs}
        if render:
            arts = {}
            for x in rep['gates']:
                arts.update(x.get('artifacts') or {})
            clip = arts.get('mp4_mg') or arts.get('mp4')
            clips.append(clip if os.path.isabs(clip) else os.path.join(REPO, clip))
    info = {'plan': plan, 'runs': runs}
    if render:
        sys.path.insert(0, os.path.join(LAB, 'factory'))
        import run_production as rp
        final = os.path.join(out, f'pb2v2-{slug}-TWO_READS_CANDIDATE.mp4')
        mode, r = rp.concat_clips(clips, final)
        if r.returncode or not os.path.exists(final):
            errs.append(err('two_reads', 'CONCAT_FAILED', r.stderr[-300:], 'Report to the integrator (ffmpeg concat).'))
            return 'FAIL', errs, info
        st = rp.probe_stream(final)
        want = sum(int(rp.probe_stream(c).get('nb_frames') or 0) for c in clips)
        got = int(st.get('nb_frames') or 0)
        secs = round(got / 30.0, 3)
        info['candidate'] = {'mp4': final, 'join': mode, 'frames': got, 'expected_frames': want, 'seconds': secs,
                             'size': f"{st.get('width')}x{st.get('height')}", 'has_audio': st['has_audio']}
        sheet = os.path.join(out, 'two_reads_contact_sheet.jpg')
        rp.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', f"select='not(mod(n\\,{max(1, got // 12)}))',scale=216:-1,tile=6x2",
                '-frames:v', '1', '-q:v', '4', sheet])
        if os.path.exists(sheet):
            info['candidate']['contact_sheet'] = sheet
        probs = []
        if got != want:
            probs.append(f'{got} frames != {want}')
        if secs > TWO_MAX_S + 1e-6:
            probs.append(f'{secs} s > {TWO_MAX_S} s')
        if (st.get('width'), st.get('height')) != (1080, 1920):
            probs.append(f"size {st.get('width')}x{st.get('height')} is not 9:16 1080x1920")
        if st['has_audio']:
            probs.append('has an audio stream (must be silent)')
        for pmsg in probs:
            errs.append(err('two_reads', 'TWO_READS_OUTPUT', pmsg, 'Report to the integrator.'))
    fails = [e for e in errs if e['level'] == 'FAIL']
    return ('FAIL' if fails else ('WARN' if errs else 'PASS')), errs, info


# ------------------------------------------------------------------------------------------- driver + report
def run(board_path, out, render=False, branch=None, max_s=6.0, until=None, two_reads=False):
    os.makedirs(out, exist_ok=True)
    pb = json.load(open(board_path))
    res = {'board': os.path.relpath(os.path.abspath(board_path), REPO) if os.path.abspath(board_path).startswith(REPO) else board_path,
           'render': render, 'mode': 'two_reads' if two_reads else 'one_read', 'phases': [], 'errors': []}
    ctx = {}
    stopped = False
    for ph in (PHASES_TWO if two_reads else PHASES):
        if stopped:
            res['phases'].append({'phase': ph, 'status': 'NOT_RUN', 'seconds': 0})
            continue
        t = time.monotonic()
        try:
            if ph == 'board':
                st, errs, info = phase_board(pb)
            elif ph == 'play':
                st, errs, info = phase_play(pb, out)
            elif ph == 'reads':
                st, errs, info = phase_reads(pb, ctx['play'])
            elif ph == 'two_reads':
                st, errs, info = phase_two_reads(pb, ctx['play'], ctx['reads'], out, render)
            elif ph == 'edit':
                bid = branch or pb.get('default_branch') or pb['branches'][0]['id']
                st, errs, info = phase_edit(pb, ctx['play'], ctx['reads'], out, bid, max_s)
            else:
                st, errs, info = phase_factory(pb, ctx['play'], ctx['reads'], ctx['edit'], out, ctx['edit']['branch'], render)
        except Exception as ex:  # never a silent pass
            import traceback
            st, errs, info = 'FAIL', [err(ph, 'EXCEPTION', f'{type(ex).__name__}: {ex}', 'Tool crash: report to the integrator.',
                                          where=traceback.format_exc()[-300:])], {}
        ctx[ph] = info
        res['phases'].append({'phase': ph, 'status': st, 'seconds': round(time.monotonic() - t, 2), 'info': info})
        res['errors'] += errs
        if st == 'FAIL' or (until and ph == until):
            stopped = True
    res['verdict'] = next((f"FAIL at phase {p['phase']}" for p in res['phases'] if p['status'] == 'FAIL'), 'PASS')
    res['seconds_total'] = round(sum(p['seconds'] for p in res['phases']), 2)
    txt = json.dumps(res, indent=1, default=float).replace(REPO + os.sep, '')
    open(os.path.join(out, 'PB2V_REPORT.json'), 'w').write(txt + '\n')
    open(os.path.join(out, 'PB2V_REPORT.md'), 'w').write(to_md(res))
    return res


def to_md(res):
    md = [f"# Playbook to Video (pb2v): {res['verdict']}", '', f"Board: `{res['board']}` · render: {res['render']} · "
          f"total {res['seconds_total']} s", '', '| phase | status | seconds |', '|---|---|---|']
    md += [f"| {PHASE_TITLE[p['phase']]} | {p['status']} | {p['seconds']} |" for p in res['phases']]
    fails = [e for e in res['errors'] if e['level'] == 'FAIL']
    warns = [e for e in res['errors'] if e['level'] != 'FAIL']
    if fails:
        md += ['', '## What to fix on the board', '']
        for i, e in enumerate(fails, 1):
            md += [f"{i}. **{e['code']}** — {e['message']}", f"   - where: {e['where']}", f"   - fix: {e['fix']}",
                   f"   - found by: {e['source']}"] + [f"   - also found by: {x}" for x in e.get('also_found_by', [])]
    if warns:
        md += ['', '## Warnings (do not stop the run)', ''] + [f"- {e['code']}: {e['message']} ({e['fix']})" for e in warns]
    by = {p['phase']: p.get('info') or {} for p in res['phases']}
    if by.get('reads', {}).get('summary'):
        r = by['reads']
        md += ['', '## Reads detected', '', r['summary'], '']
        for bid, b in r['branches'].items():
            a = b.get('answer_detected') or {}
            md.append(f"- {bid}: board says \"{(b.get('declared_read') or {}).get('cue', '-')}\" -> \"{(b.get('declared_read') or {}).get('answer', '-')}\"; "
                      f"detected {a.get('kind')} by {a.get('finisher')} (shot {a.get('shot_dist_m')} m); overlay {b['overlay']['vi_layers']} ({b['overlay']['why']})")
    if by.get('edit', {}).get('shots'):
        e = by['edit']
        md += ['', f"## Edit plan (branch {e['branch']}, play {e['t0']}-{e['t1']} s, {e['candidate_s']} s)", '']
        md += [f"- {s['id']} at {s['at']} s for {s['dur']} s: {s['family']} (cut on {s['cut_on']}), subjects {', '.join(s['subjects'])}" for s in e['shots']]
        md.append(f"- camera used: {e['camera']['source']}; checks {json.dumps(e['checks'])}")
    if by.get('two_reads', {}).get('plan'):
        t = by['two_reads']
        pl = t['plan']
        md += ['', f"## Two reads (read {pl['cue']} at {pl['t_diverge']} s, cut at {pl['t_cut']} s; planned {pl['planned_s']} s <= {pl['max_s']} s)", '',
               '| part | branch | play time | s | MG card before it |', '|---|---|---|---|---|']
        md += [f"| {p['part']} | {p['branch']} | {p['t0']}-{p['t1']} | {p['s']} | "
               + (f"{p['card']['component']} '{p['card']['props']['label']}' / '{p['card']['props']['concept']}' ({p['card']['props']['duration']} s)" if p['card'] else '-')
               + ' |' for p in pl['parts']]
        c = pl.get('camera') or {}
        if c:
            md += ['', f"Shared camera (same framing for every part): {json.dumps(c['key']['rig'])}; verifier per part: {json.dumps(c['verify'])}"]
        for r in t.get('runs', []):
            md.append(f"- factory run {r['part']}: {r['verdict']} (" + ', '.join(f"{g['gate']} {g['status']}" for g in r['gates']) + ')')
        if t.get('candidate'):
            md.append(f"- candidate: `{t['candidate']['mp4']}` {t['candidate']['seconds']} s, {t['candidate']['frames']} frames "
                      f"({t['candidate']['join']}), {t['candidate']['size']}, audio {t['candidate']['has_audio']}")
    if by.get('factory', {}).get('gates'):
        f = by['factory']
        md += ['', '## Factory', '', f"spec `{f['spec']}` · verdict {f['summary'].get('verdict') if f.get('summary') else '?'}", '']
        md += ['| gate | status | s |', '|---|---|---|'] + [f"| {g['gate']} | {g['status']} | {g['seconds']} |" for g in f['gates']]
        md += [''] + [f"- {k}: `{v}`" for k, v in f.get('artifacts', {}).items()]
    md += ['', 'A PASS is geometry/physics evidence only: REVIEW_REQUIRED (coach). Nothing here is published.', '']
    return '\n'.join(md).replace(REPO + os.sep, '')


def print_summary(res):
    print(f"pb2v {res['verdict']}  ({res['seconds_total']} s)")
    for p in res['phases']:
        print(f"  {PHASE_TITLE[p['phase']]:32s} {p['status']:8s} {p['seconds']:7.2f}s")
    for e in res['errors']:
        if e['level'] == 'FAIL':
            print(f"  FIX [{e['code']}] {e['message']}\n      where: {e['where']}\n      fix:   {e['fix']}")
    for e in res['errors']:
        if e['level'] != 'FAIL':
            print(f"  warn [{e['code']}] {e['message']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('board')
    ap.add_argument('--out', required=True)
    ap.add_argument('--render', action='store_true', help='render the silent candidate (under /tmp/lab/render.lock)')
    ap.add_argument('--branch', help='branch to render (default: the board default_branch)')
    ap.add_argument('--max-s', type=float, default=6.0, help='max candidate length in seconds (<= 9)')
    ap.add_argument('--until', choices=PHASES + ['two_reads'], help='stop after this phase')
    ap.add_argument('--two-reads', action='store_true', help='candidate = shared setup once, MG card + branch A, MG card + branch B '
                    '(same camera, <= 12 s, silent, 9:16); replaces phases 4-5')
    ap.add_argument('--turn-budget', action='store_true', help='opt-in (motionfix): pivot ramps for standing turns '
                    '(qc2 BODY_YAW_RATE) + catchV2 on legacy held-ball shots (BALL_PALM_GAP), tools/lab/motion/turn_budget.py')
    a = ap.parse_args(argv)
    global TURN_BUDGET
    TURN_BUDGET = a.turn_budget
    try:
        json.load(open(a.board))
    except (OSError, ValueError) as ex:
        print(f'pb2v: cannot read the board file {a.board}: {ex}')
        return 2
    a.board, a.out = os.path.abspath(a.board), os.path.abspath(a.out)   # ownerfix: the engine dump runs with cwd=template
    res = run(a.board, a.out, a.render, a.branch, min(9.0, a.max_s), a.until, a.two_reads)
    print_summary(res)
    print(f"report: {os.path.join(a.out, 'PB2V_REPORT.md')}")
    return 0 if res['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
