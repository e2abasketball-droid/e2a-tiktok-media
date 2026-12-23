#!/usr/bin/env python3
"""E2A Innovation Lab S2 / learn5: shared rules for the NEW visual item kinds (generator gen_items_s2.py + validator).

Kinds added in wave 5 (all on lab plays that pass the engine gates):
  coverage    Which ball-screen coverage is the defence playing?   answer = the board's own branch (playbook.branch or the
              title verb), CROSS-CHECKED by a geometric rule on the engine dump (classify_coverage). The rule was written for
              these boards (not an independent classifier): it is a consistency check, a mismatch is flagged GEOM_DISAGREE.
  who_open    Who is the open player?   answer = the receiver of the holder's next pass in the validated ball script;
              checked by VI separation (receiver must have the largest separation of the offered players).
  wrong_right Is this defence right or wrong?   Last Man pair (identical until FORK): answer from the pair's own titles;
              checked by the measured outcome (the receiver's separation at the catch in the wrong vs the right clip).
  def_read    What should Xn do?   defensive decision at a freeze; answer = what the play's defender does (measured
              from the tracks), from the play's coached/lab label. Coaching-judgement items carry COACH_JUDGEMENT.
Pure python (no node): imported by validate_items.py and the tests.
"""
import math
import re

COVERAGES = {
    'drop': 'Drop: the big sinks toward the rim, the ball defender chases',
    'switch': 'Switch: the two defenders swap men',
    'blitz': 'Blitz: two defenders trap the ball',
    'hedge': 'Hedge: the big jumps out high, then recovers to his man',
    'ice': 'Ice: the ball is pushed away from the screen, the big stays low',
}
# pairs the geometry cannot tell apart at a freeze frame: never offered together
AMBIGUOUS = {('blitz', 'hedge'), ('hedge', 'blitz')}
TRAP_M, SWITCH_FAR_M, DEEP_M, ICE_LATERAL_M, MIN_S = 1.5, 3.0, 1.5, 3.0, 0.3
RIM = (0.0, 1.575)

# Last Man pair (lab/lmpair wave 4): identical until FORK 2.429 s.
LM_PAIR = {'wrong': 'lab-lm-wrong-v4', 'right': 'lab-lm-right-v4'}
WRONG_RIGHT_OPTS = {
    'right': 'Right: the split defender stays between the two shooters and closes out on the catch',
    'wrong_guess': 'Wrong: the split defender guessed the corner too early and left the wing open',
    'wrong_nohelp': 'Wrong: the low man never stepped up to stop the drive',
}
DEF_READ_OPTS = {
    # Last Man pair, at FORK: X3 splits O3 (wing) and O4 (corner)
    'stay_between': 'Stay between the two shooters, read the pass, close out on the catch',
    'jump_corner': 'Jump to the corner shooter now',
    'help_driver': 'Leave both shooters and help on the driver',
    # PnR help_out: X3 guards O3 on the weak side, O1 drives the lane line
    'help': 'Step up and help on the drive, outside the restricted area',
    'stay_home': 'Stay home on your man',
    'switch_roller': 'Switch onto the roller',
}


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def coverage_answer(play):
    """the board's own coverage: playbook.branch (lab-s2-pnr*, wing-pnr*) or the title verb (lab-board-pnr-switch-or-drop)"""
    br = ((play.get('playbook') or {}).get('branch') or '').lower()
    if br in COVERAGES:
        return br
    m = re.search(r'\bX\d (switches|drops|blitz|traps|hedges|ices)\b', play.get('title', ''))
    if m:
        return {'switches': 'switch', 'drops': 'drop', 'traps': 'blitz', 'hedges': 'hedge', 'ices': 'ice'}.get(m.group(1), m.group(1))
    return None


def classify_coverage(frames, H, R, B, S, t0, t1):
    """geometric rule on the engine dump frames between t0 (screen / decision) and t1 (freeze).
    H handler, R screener, B on-ball defender, S screener's defender. Returns {'classes': [...], measures...}."""
    W = [f for f in frames if t0 - 1e-6 <= f['t'] <= t1 + 1e-6]
    if len(W) < 2:
        return {'classes': ['unknown'], 'reason': 'empty window'}
    dt = (W[-1]['t'] - W[0]['t']) / (len(W) - 1)
    trap = switch = deep = 0.0
    for f in W:
        P = f['P']
        dSH, dBH = dist(P[S], P[H]), dist(P[B], P[H])
        if dSH < TRAP_M and dBH < TRAP_M:
            trap += dt
        elif dSH < TRAP_M and dBH > SWITCH_FAR_M:
            switch += dt
        if dist(P[S], RIM) < dist(P[H], RIM) - DEEP_M and dSH > 2.0:
            deep += dt
    lateral = abs(W[-1]['P'][H][0] - W[0]['P'][R][0])
    if trap >= MIN_S:
        cls = ['blitz', 'hedge']
    elif switch >= MIN_S:
        cls = ['switch']
    elif deep >= MIN_S:
        cls = ['ice'] if lateral >= ICE_LATERAL_M else ['drop']
    else:
        cls = ['unknown']
    return {'classes': cls, 'trap_s': round(trap, 2), 'switch_s': round(switch, 2), 'deep_s': round(deep, 2),
            'handler_lateral_m': round(lateral, 2), 'window': [round(W[0]['t'], 3), round(W[-1]['t'], 3)],
            'rule': f'trap: S and B < {TRAP_M} m of H; switch: S < {TRAP_M} m, B > {SWITCH_FAR_M} m; deep: S {DEEP_M} m '
                    f'nearer the rim than H; ice: deep and H ends >= {ICE_LATERAL_M} m sideways from the screen spot; '
                    f'each >= {MIN_S} s. Written for these lab boards: a consistency check, not an independent classifier.'}


def wrong_right_answer(play):
    """the pair's own titles say which clip is wrong / right"""
    t = play.get('title', '').lower()
    if t.startswith('too early') and 'guesses the corner' in t:
        return 'wrong_guess'
    if 'stay between' in t:
        return 'right'
    return None


def def_read_answer(play, pid):
    """what the play's defender does, from the play's label (validated by the measured evidence in the item)"""
    if pid == LM_PAIR['right']:
        return 'stay_between' if wrong_right_answer(play) == 'right' else None
    br = ((play.get('playbook') or {}).get('branch') or '').upper()
    if br == 'HELP_OUT' and 'low man X3 helps' in play.get('title', ''):
        return 'help'
    return None


def next_pass(play, holder, t_mark):
    """first non-hold ball event by `holder` at/after t_mark (the same rule as the read items)"""
    for b in play['ball']:
        if b['type'] == 'hold':
            continue
        if (b.get('from') or b.get('player')) == holder and b.get('t0', 0) >= t_mark - 0.05:
            return b
    return None
