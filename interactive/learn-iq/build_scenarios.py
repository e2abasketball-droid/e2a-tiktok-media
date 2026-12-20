#!/usr/bin/env python3
"""E2A Learn Basketball IQ trainer: build scenarios.json from the CURRENT E2A Learn master props.

Every movement comes from a play that is already in a delivered Learn master (validated play files compiled into
template/learn/episodes/E2AL-NNN/e2alNNN.props.json on the episode's branch). Nothing is drawn or copied by hand.

Usage:
  python3 -I interactive/learn-iq/build_scenarios.py --props-dir DIR [--out interactive/learn-iq/scenarios.json]
DIR holds NNN.json = the props of each episode (git show origin/<branch>:template/learn/episodes/E2AL-NNN/e2alNNN.props.json).
The build refuses to write if any tactical check (validate()) fails.
"""
import argparse, bisect, hashlib, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iq_lib  # noqa: E402
import modes_v03  # noqa: E402
import situations_v03  # noqa: E402

RIM = (0.0, 1.575)
FPS = 15   # V03: 15 fps keeps the single offline file small (the player interpolates)
# Episode -> media branch whose props are the source of the CURRENT master (last merged masters PR, see registry).
SOURCE_BRANCH = {'004': 'claude/project-thread-cwbw97', '007': 'claude/project-thread-41dscu',
                 '020': 'claude/project-thread-vquqju', '038': 'claude/project-thread-3wfnbj',
                 '047': 'claude/project-thread-36h4ju', '003': 'claude/project-thread-e72xs3', '001': 'claude/project-thread-i3bskk'}

QUESTIONS = [
    {'scenario_id': 'IQ-01-pnr-drop', 'situation': 'Pick and roll vs drop', 'episode': '004', 'play': 'drop-pullup',
     'side': 'offense', 'difficulty': 1, 'event': ('shot', 'O1'), 'ask_before': 0.65, 'focus': ['X5', 'O1', 'O5'],
     'prompt': 'Pick and roll. X5 drops back into the paint. You are O1 with the ball. Best read?',
     'options': [
         {'id': 'pullup', 'act': 'shot', 'label': 'Pull up in the space in front of X5', 'target': 'O1', 'correct': True,
          'feedback': 'Yes. Drop gives up space in front of the big. A shooter pulls up there; floaters live there too.'},
         {'id': 'roll', 'label': 'Force the pass to O5 on the roll', 'target': 'O5', 'correct': False,
          'feedback': 'X5 is sitting between you and the roller. That pass is exactly what drop coverage wants to take away.'},
         {'id': 'reset', 'act': 'hold', 'label': 'Pick up the ball and reset to the top', 'target': 'O1', 'correct': False,
          'feedback': 'You beat X1 with the screen. Resetting throws that advantage away.'}],
     'source_line': 'E2AL-004: "But drop gives up space. A shooter pulls up in front of the big. Floaters live there too."'},
    {'scenario_id': 'IQ-02-pnr-blitz', 'situation': 'Pick and roll vs aggressive defense (blitz)', 'episode': '004',
     'play': 'blitz-short', 'side': 'offense', 'difficulty': 2, 'event': ('pass', 'O1'), 'ask_before': 0.35,
     'focus': ['X1', 'X5', 'O5'],
     'prompt': 'X1 and X5 both trap you above the screen. You are O1. Where does the ball go?',
     'options': [
         {'id': 'short', 'label': 'Hit O5 on the short roll', 'target': 'O5', 'correct': True,
          'feedback': 'Yes. Two defenders are on the ball, so it is four against three behind the trap. O5 catches in the middle and attacks.'},
         {'id': 'split', 'act': 'drive', 'label': 'Dribble between the two defenders', 'target': 'O1', 'correct': False,
          'feedback': 'Splitting a shoulder-to-shoulder trap is a rushed decision. That is what the blitz is trying to force.'},
         {'id': 'retreat', 'act': 'hold', 'label': 'Retreat dribble and hold the ball', 'target': 'O1', 'correct': False,
          'feedback': 'Holding it keeps the ball in the trap and lets the defense recover. Move it while it is four against three.'}],
     'source_line': 'E2AL-004: "But it is four against three. The short roll catches in the middle, the low man steps up, and the weak-side corner opens."'},
    {'scenario_id': 'IQ-02b-short-roll-read', 'situation': 'Pick and roll vs blitz, step two', 'episode': '004',
     'play': 'blitz-short', 'side': 'offense', 'difficulty': 3, 'event': ('pass', 'O5'), 'ask_before': 0.3, 't_start': 2.6,
     'focus': ['X3', 'O3', 'O5'],
     'prompt': 'O5 has it on the short roll. The low man X3 steps up to stop him. Where does the ball go?',
     'options': [
         {'id': 'corner', 'label': 'To O3, the corner X3 just left', 'target': 'O3', 'correct': True,
          'feedback': 'Yes. The low man stepped up, so the weak-side corner opens. Catch and shoot.'},
         {'id': 'finish', 'act': 'drive', 'label': 'O5 keeps going to the rim', 'target': 'O5', 'correct': False,
          'feedback': 'X3 is stepping into O5. Driving into the help turns a 4 v 3 into a contested finish.'},
         {'id': 'back', 'label': 'Back out to O1', 'target': 'O1', 'correct': False,
          'feedback': 'O1 is still near the trap. The advantage is on the weak side, not behind you.'}],
     'source_line': 'E2AL-004: "...the low man steps up, and the weak-side corner opens."'},
    {'scenario_id': 'IQ-03-help-big', 'situation': 'Weak-side help read (A)', 'episode': '007', 'play': 'mid-x5',
     'side': 'offense', 'difficulty': 1, 'event': ('pass', 'O1'), 'ask_before': 0.35, 'focus': ['X5', 'X2', 'O5', 'O2'],
     'prompt': 'Middle drive. Watch who helps. You are O1. Where does the ball go?',
     'options': [
         {'id': 'dropoff', 'label': 'Drop it off to O5', 'target': 'O5', 'correct': True,
          'feedback': "Yes. The big's defender X5 stepped up to stop you, so the drop-off to O5 is open."},
         {'id': 'kick', 'label': 'Kick it out to O2', 'target': 'O2', 'correct': False,
          'feedback': 'X2 stayed with O2. The kick-out is covered this time; the help came from the big.'},
         {'id': 'finish', 'act': 'drive', 'label': 'Keep going to the rim', 'target': 'O1', 'correct': False,
          'feedback': 'X5 is already in front of you. The help left someone open: find him.'}],
     'source_line': 'E2AL-007: "If the big\'s defender steps up, the drop-off is open."'},
    {'scenario_id': 'IQ-03b-help-wing', 'situation': 'Weak-side help read (B)', 'episode': '007', 'play': 'mid-x2',
     'side': 'offense', 'difficulty': 1, 'event': ('pass', 'O1'), 'ask_before': 0.35, 'focus': ['X5', 'X2', 'O5', 'O2'],
     'prompt': 'Same drive. Watch the help again. Where does the ball go now?',
     'options': [
         {'id': 'dropoff', 'label': 'Drop it off to O5', 'target': 'O5', 'correct': False,
          'feedback': 'X5 stayed home with O5. The drop-off is covered this time.'},
         {'id': 'kick', 'label': 'Kick it out to O2', 'target': 'O2', 'correct': True,
          'feedback': "Yes. The wing's defender X2 helped on the drive, so the kick-out to O2 is open."},
         {'id': 'finish', 'act': 'drive', 'label': 'Keep going to the rim', 'target': 'O1', 'correct': False,
          'feedback': 'X2 has come to meet you. The help left a shooter: find him.'}],
     'source_line': 'E2AL-007: "If the wing\'s defender helps, the kick-out is open."'},
    {'scenario_id': 'IQ-04-closeout', 'situation': 'Attacking a closeout', 'episode': '020', 'play': 'ex2',
     'side': 'offense', 'difficulty': 2, 'event': ('catch', 'O3'), 'ask_before': -0.35, 'focus': ['X3', 'O3'],
     'prompt': 'O3 catches. X3 is flying out with high hands. You are O3. Best read?',
     'options': [
         {'id': 'shoot', 'act': 'shot', 'label': 'Shoot it right away', 'target': 'O3', 'correct': False,
          'feedback': 'He is coming fast with high hands to take away the shot. Far and late is when you shoot; this is not that.'},
         {'id': 'drive', 'act': 'drive', 'label': 'Drive past his shoulder', 'target': 'O3', 'correct': True,
          'feedback': 'Yes. He is running too fast to stop. Attack past his hip, into the space he left; the help arrives late.'},
         {'id': 'swing', 'label': 'Swing it back to O1', 'target': 'O1', 'correct': False,
          'feedback': 'The closeout already gave you the advantage. Passing it away gives the defense time to recover.'}],
     'source_line': 'E2AL-020: "This time the defender flies out to take away the shot... Catch, and drive past his shoulder."'},
    {'scenario_id': 'IQ-05-3v2-tandem', 'situation': '3 v 2 (defending)', 'episode': '038', 'play': 'c5-tandem',
     'side': 'defense', 'difficulty': 2, 'event': ('pass', 'O1'), 'ask_before': -0.15, 'focus': ['X1', 'X2', 'O2'],
     'prompt': 'Three on two. X1 is on top, X2 at the basket. O1 passes to O2 on the wing; X3 and X4 are still running back. You are X2. What do you do?',
     'options': [
         {'id': 'take', 'act': 'take', 'label': 'Take the ball; X1 drops to the basket', 'target': 'X2', 'correct': True,
          'feedback': 'Yes. Pass to the wing: the bottom defender takes the ball, the top defender drops to the basket. Talk on every pass.'},
         {'id': 'stay', 'act': 'stay', 'label': 'Stay at the rim; X1 chases the pass', 'target': 'X1', 'correct': False, 'toward': [['X1', 'O2']],
          'feedback': 'X1 cannot get there in time from the top. O2 gets an open shot or a free drive.'},
         {'id': 'both', 'act': 'double', 'label': 'Both of you go to the ball', 'target': 'X2', 'correct': False, 'toward': [['X1', 'O2'], ['X2', 'O2']],
          'feedback': 'Then nobody protects the rim, and one more pass is a layup. One takes the ball, the other drops.'}],
     'source_line': 'E2AL-038: "Pass to the wing: the bottom defender takes the ball, the top defender drops to the basket."'},
    # ---- V02 (night 20 Dec): five more situations. 'tells' = generic visible-cue checks at the pause:
    # ('far', a, b, d): a is more than d m from b · ('near', a, b, d) · ('between', d, att): d closer to the rim than att
    {'scenario_id': 'IQ-06-dho-trail', 'situation': 'Dribble handoff: defender trails', 'episode': '047', 'play': 'base',
     'side': 'offense', 'difficulty': 1, 'event': ('catch', 'O2'), 'ask_before': -0.2, 'focus': ['X2', 'O2', 'X5'],
     'tells': [('far', 'X2', 'O2', 1.4)],
     'prompt': 'Handoff from O5. X2 is trailing behind you over the top. You are O2. Best read?',
     'options': [
         {'id': 'corner', 'label': 'Turn the corner and go downhill', 'act': 'drive', 'target': 'O2', 'correct': True,
          'feedback': 'Yes. Trail over the top means he is behind the play: turn the corner, go downhill, then read the big.'},
         {'id': 'back', 'label': 'Give it straight back to O5', 'target': 'O5', 'correct': False,
          'feedback': 'The handoff already beat X2. Giving it back throws the advantage away.'},
         {'id': 'three', 'label': 'Pull up from three right away', 'act': 'shot', 'target': 'O2', 'correct': False,
          'feedback': 'Shooting behind the handoff is the read when the defender goes UNDER. He trailed over the top: attack.'}],
     'source_line': 'E2AL-047: "Read one: the defender trails over the top. He is behind the play. Turn the corner and go downhill."'},
    {'scenario_id': 'IQ-07-dho-slip', 'situation': 'Dribble handoff vs a switch', 'episode': '047', 'play': 'slip',
     'side': 'offense', 'difficulty': 2, 'event': ('pass', 'O2'), 'ask_before': 0.3, 'focus': ['X2', 'X5', 'O5'],
     'prompt': 'The defense switches the handoff. O5 slips to the rim before the switch is set. You are O2. Where does the ball go?',
     'options': [
         {'id': 'slip', 'label': 'Hit O5 slipping to the rim', 'target': 'O5', 'correct': True,
          'feedback': 'Yes. The giver can slip to the rim before the switch is set: the pass beats the late switch.'},
         {'id': 'drive', 'label': 'Drive at the new defender', 'act': 'drive', 'target': 'O2', 'correct': False,
          'feedback': 'Attacking the big on a switch is a good read later; right now O5 is already open on the slip.'},
         {'id': 'reset', 'label': 'Hold it and reset', 'act': 'hold', 'target': 'O2', 'correct': False,
          'feedback': 'Waiting lets the switch get set and the slip disappears.'}],
     'source_line': 'E2AL-047: "Read three: the defense switches. The giver can slip to the rim before the switch is set."'},
    {'scenario_id': 'IQ-08-dho-fake', 'situation': 'Fake handoff', 'episode': '047', 'play': 'fake',
     'side': 'offense', 'difficulty': 3, 'event': ('mark', 'keep'), 'ask_before': 0.05, 'focus': ['X2', 'X5', 'O2'],
     'tells': [('near', 'X2', 'O5', 1.6)],
     'prompt': 'X2 jumps the handoff and X5 leans toward it. You are O5 with the ball. Best read?',
     'options': [
         {'id': 'keep', 'label': 'Keep it and attack the rim yourself', 'act': 'drive', 'target': 'O5', 'correct': True,
          'feedback': 'Yes. When the defense anticipates the exchange, the giver shows it, pulls it back and attacks the rim himself.'},
         {'id': 'give', 'label': 'Hand it off anyway', 'target': 'O2', 'correct': False,
          'feedback': 'X2 has jumped the exchange: handing it off now walks into him.'},
         {'id': 'pull', 'label': 'Pull up from where you are', 'act': 'shot', 'target': 'O5', 'correct': False,
          'feedback': 'Both defenders leaned to the handoff and the lane is open: go to the rim, not a long jumper.'}],
     'source_line': 'E2AL-047: "When the receiver\'s defender jumps the exchange, and the big leans toward it, the giver keeps it."'},
    {'scenario_id': 'IQ-09-spain-pop', 'situation': 'Spain pick and roll: read two', 'episode': '003', 'play': 'e2al3-r2',
     'side': 'offense', 'difficulty': 2, 'event': ('pass', 'O1'), 'ask_before': 0.3, 'focus': ['X2', 'O2', 'O5'],
     'tells': [('far', 'X2', 'O2', 3.0)],
     'prompt': 'Spain pick and roll. X2 leaves the back screener to stop the roll. You are O1. Where does the ball go?',
     'options': [
         {'id': 'pop', 'label': 'To O2, popping for the three', 'target': 'O2', 'correct': True,
          'feedback': 'Yes. X2 left to stop the roll, so the back screener pops open behind the arc.'},
         {'id': 'roll', 'label': 'To O5 on the roll', 'target': 'O5', 'correct': False,
          'feedback': 'X2 dropped onto the roll: that pass is now covered.'},
         {'id': 'attack', 'label': 'Keep it and attack the space', 'act': 'shot', 'target': 'O1', 'correct': False,
          'feedback': 'Attacking the space is read three (X5 escapes to the roll). Here X2 helped: punish him.'}],
     'source_line': 'E2AL-003: "read 2: X2 leaves to stop the roll -> O2 pops for the three" (play file); narration: the pop is open.'},
    {'scenario_id': 'IQ-10-spain-space', 'situation': 'Spain pick and roll: read three', 'episode': '003', 'play': 'e2al3-r3',
     'side': 'offense', 'difficulty': 3, 'event': ('shot', 'O1'), 'ask_before': 0.45, 'focus': ['X5', 'X2', 'O1'],
     'prompt': 'X5 escapes to the roller and X2 stays home with O2. You are O1. Best read?',
     'options': [
         {'id': 'space', 'label': 'Attack the space and pull up', 'act': 'shot', 'target': 'O1', 'correct': True,
          'feedback': 'Yes. X5 went with the roll and X2 stayed home: the space in front of you is open.'},
         {'id': 'roll', 'label': 'Force it to O5 on the roll', 'target': 'O5', 'correct': False,
          'feedback': 'X5 escaped to the roller: that pass is covered.'},
         {'id': 'pop', 'label': 'Kick it to O2 on the pop', 'target': 'O2', 'correct': False,
          'feedback': 'X2 stayed home with O2. The pop is guarded.'}],
     'source_line': 'E2AL-003: "read 3: X5 escapes to the roll, X2 home -> O1 attacks the space" (play file).'},
    {'scenario_id': 'IQ-11-zone-highpost', 'situation': 'Attacking the 2-3 zone: high post', 'episode': '001', 'play': 'c4-r2',
     'side': 'offense', 'difficulty': 2, 'event': ('pass', 'O4'), 'ask_before': 0.3, 'focus': ['X5', 'O4', 'O5'],
     'tells': [('near', 'X5', 'O4', 2.0)],
     'prompt': 'O4 catches at the high post and faces. The middle defender X5 steps up. Where does the ball go?',
     'options': [
         {'id': 'behind', 'label': 'To O5 cutting behind him', 'target': 'O5', 'correct': True,
          'feedback': 'Yes. When the middle defender steps up, the space behind him opens: O5 cuts in and finishes.'},
         {'id': 'shoot', 'label': 'O4 shoots the jumper', 'act': 'shot', 'target': 'O4', 'correct': False,
          'feedback': 'X5 is stepping up into the shot. Shoot when nobody steps up (read one).'},
         {'id': 'kick', 'label': 'Kick it back out to O2', 'target': 'O2', 'correct': False,
          'feedback': 'The kick-out is read three, when the TOP defenders collapse. Here the middle stepped up.'}],
     'source_line': 'E2AL-001 ch4: "read 2: middle defender steps up, five cuts behind him" (play file).'},
    {'scenario_id': 'IQ-12-zone-skip', 'situation': 'Attacking the 2-3 zone: skip pass', 'episode': '001', 'play': 'c6-f-skip',
     'side': 'offense', 'difficulty': 1, 'event': ('pass', 'O2'), 'ask_before': 0.3, 'focus': ['X3', 'O3'],
     'tells': [('far', 'X3', 'O3', 4.0)],
     'prompt': 'The weak side of the zone sinks into the paint. You are O2 on the wing. Where does the ball go?',
     'options': [
         {'id': 'skip', 'label': 'Skip it to O3 on the far wing', 'target': 'O3', 'correct': True,
          'feedback': 'Yes. The weak side sank into the paint: the skip pass finds O3 with no defender near him.'},
         {'id': 'reverse', 'label': 'Reverse it through O1', 'target': 'O1', 'correct': False,
          'feedback': 'A reversal through the top is slower; the zone shifts back in time. The skip beats a sinking weak side.'},
         {'id': 'drive', 'label': 'Drive into the paint', 'act': 'drive', 'target': 'O2', 'correct': False,
          'feedback': 'The sunken weak side is waiting in the paint. Move it over the top instead.'}],
     'source_line': 'E2AL-001 ch6 F: "weak side sinks into the paint -> skip pass" (play file).'},
    {'scenario_id': 'IQ-13-2v1-defense', 'situation': '2 v 1 (defending)', 'episode': '038', 'play': 'c4-hold',
     'side': 'defense2v1', 'difficulty': 2, 'event': ('pass', 'O1'), 'ask_before': 0.3, 'focus': ['X1', 'O1', 'O2'],
     'prompt': 'Two on one. You are X1, the only defender back. What do you do?',
     'options': [
         {'id': 'fake', 'label': 'Fake at the ball, then drop and protect the rim', 'act': 'fake', 'target': 'X1', 'correct': True,
          'feedback': 'Yes. Start in the paint, fake at the ball, then drop. Make him decide early and buy time for the trailer.'},
         {'id': 'commit', 'label': 'Commit to the ball handler', 'act': 'commit', 'target': 'X1', 'correct': False, 'toward': [['X1', 'O1']],
          'feedback': 'Commit too soon, and one pass makes it a layup.'},
         {'id': 'wing', 'label': 'Run out to O2 on the wing', 'act': 'wing', 'target': 'X1', 'correct': False, 'toward': [['X1', 'O2']],
          'feedback': 'Then nobody protects the basket and O1 walks in. The basket comes first.'}],
     'source_line': 'E2AL-038: "His job: protect the basket, and buy time... Fake at the ball, then drop. Commit too soon, and one pass makes it a layup."'},
]


V02_CONCEPTS = {'IQ-01': ['pnr-reads', 'pnr-drop'], 'IQ-02': ['pnr-reads', 'pnr-blitz', 'short-roll'],
                'IQ-02b': ['short-roll', 'pnr-reads'], 'IQ-03': ['help-defense', 'drive-and-kick'],
                'IQ-03b': ['help-defense', 'drive-and-kick'], 'IQ-04': ['closeouts'], 'IQ-05': ['transition-defense'],
                'IQ-06': ['dho'], 'IQ-07': ['dho', 'switching'], 'IQ-08': ['dho'], 'IQ-09': ['pnr-reads', 'spain-pnr'],
                'IQ-10': ['pnr-reads', 'spain-pnr'], 'IQ-11': ['zone-offense', 'high-post'], 'IQ-12': ['zone-offense', 'skip-pass'],
                'IQ-13': ['transition-defense']}


def pos(tr, t):
    ts = [p[0] for p in tr]
    i = bisect.bisect_right(ts, t) - 1
    if i < 0:
        return tuple(tr[0][1:3])
    if i >= len(tr) - 1:
        return tuple(tr[-1][1:3])
    a, b = tr[i], tr[i + 1]
    u = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0.0
    return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)


def ball_at(play, t):
    """(x, y, z, holder) from the play's ball segments."""
    T = play['tracks']
    segs = play['ball']
    cur = None
    for s in segs:
        a = s.get('from', s.get('t0')) if s['type'] == 'hold' else s['t0']
        b = s.get('to', s.get('t1')) if s['type'] == 'hold' else s['t1']
        if isinstance(a, str):
            a, b = s['t0'], s['t1']
        if a - 1e-6 <= t <= b + 1e-6:
            cur = (s, a, b)
            break
        if t > b:
            cur = (s, a, b)
    s, a, b = cur
    u = 0.0 if b <= a else max(0.0, min(1.0, (t - a) / (b - a)))
    if s['type'] == 'hold':
        tr = T[s['player']]
        x, y = pos(tr, t)
        xa, ya = pos(tr, t - 0.12)
        xb, yb = pos(tr, t + 0.12)
        dx, dy = (xb - xa, yb - ya) if math.hypot(xb - xa, yb - ya) > 0.1 else (RIM[0] - x, RIM[1] - y)
        L = math.hypot(dx, dy) or 1.0
        return (x + 0.4 * dx / L + 0.2 * dy / L, y + 0.4 * dy / L - 0.2 * dx / L, 1.0, s['player'])
    if s['type'] == 'pass':
        x0, y0 = pos(T[s['from']], s['t0'])
        x1, y1 = pos(T[s['to']], s['t1'])
        return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 1.2 + 1.2 * math.sin(math.pi * u), None)
    if s['type'] in ('shot', 'layup'):
        x0, y0 = pos(T[s['player']], s['t0'])
        peak = 4.2 if s['type'] == 'shot' else 3.2
        return (x0 + (RIM[0] - x0) * u, y0 + (RIM[1] - y0) * u, 2.2 + (peak - 2.2) * math.sin(math.pi * u) + 0.85 * u, None)
    x, y = pos(T[s.get('player', next(iter(T)))], t)
    return (x, y, 1.0, None)


def heading(play, pid, t, bxy):
    tr = play['tracks'][pid]
    x0, y0 = pos(tr, t - 0.12)
    x1, y1 = pos(tr, t + 0.12)
    if math.hypot(x1 - x0, y1 - y0) / 0.24 > 0.8:
        return math.atan2(y1 - y0, x1 - x0)
    x, y = pos(tr, t)
    if math.hypot(bxy[0] - x, bxy[1] - y) < 0.3:
        return math.atan2(RIM[1] - y, RIM[0] - x)
    return math.atan2(bxy[1] - y, bxy[0] - x)


def sample(play, pid_list):
    n = int(play['duration'] * FPS) + 1
    frames = []
    for i in range(n):
        t = min(i / FPS, play['duration'])
        bx, by, bz, h = ball_at(play, t)
        P = {}
        for pid in pid_list:
            x, y = pos(play['tracks'][pid], t)
            P[pid] = [round(x, 3), round(y, 3), round(heading(play, pid, t, (bx, by)), 3)]
        frames.append({'t': round(t, 4), 'P': P, 'B': [round(bx, 3), round(by, 3), round(bz, 2)], 'h': h})
    return frames


def event_time(play, ev):
    kind, who = ev
    if kind == 'mark':
        return play['marks'][who]
    for s in play['ball']:
        if kind == 'pass' and s['type'] == 'pass' and s['from'] == who:
            return s['t0']
        if kind == 'shot' and s['type'] in ('shot', 'layup') and s['player'] == who:
            return s['t0']
        if kind == 'catch' and s['type'] == 'pass' and s['to'] == who:
            return s['t1']
    raise SystemExit(f'event {ev} not found')


def outcome_after(play, t):
    """First ball decision strictly after t: ('pass', from, to) or ('shot', player)."""
    for s in play['ball']:
        if s['type'] == 'pass' and s['t0'] > t:
            return ('pass', s['from'], s['to'], s['t0'], s['t1'])
        if s['type'] in ('shot', 'layup') and s['t0'] > t:
            return (s['type'], s['player'], s['t0'])
    return None


def validate(q, play):
    """Tactical checks: the correct option is what the validated play actually does, and the tell is visible."""
    T = play['tracks']
    tq = q['t_question']
    right = [o for o in q['options'] if o['correct']]
    errs = []
    if len(right) != 1:
        errs.append('needs exactly one correct option')
        return errs
    r = right[0]
    d = lambda a, b, t: math.dist(pos(T[a], t), pos(T[b], t))
    rim = lambda a, t: math.dist(pos(T[a], t), RIM)
    sid = q['scenario_id']
    out = outcome_after(play, tq)
    if q['side'] == 'offense':
        h = ball_at(play, tq)[3]
        act = r.get('act') or ('pass' if r['target'] != h else None)
        if out[0] == 'pass':
            real = 'pass'
        elif out[1] != h:
            real = 'other'
        else:
            # same player: a shot from where he stands is 'shot'; a layup after carrying the ball in is 'drive'
            real = 'drive' if out[0] == 'layup' and rim(h, tq) > 3.0 else 'shot'
        if act != real:
            errs.append(f'correct option act {act} but the play does {real}')
        if sid == 'IQ-04-closeout':
            # catch then drive: next outcome is a layup by the catcher, no pass in between; X3 closing fast
            if out[0] != 'layup' or out[1] != 'O3':
                errs.append(f'closeout branch should end in an O3 layup, got {out}')
            v = math.dist(pos(T['X3'], tq - 0.1), pos(T['X3'], tq + 0.1)) / 0.2
            if v < 3.0:
                errs.append(f'X3 is not flying out ({v:.1f} m/s at the question)')
        elif out[0] == 'pass':
            if out[1] != h:
                errs.append(f'holder {h} is not the passer {out[1]}')
            if out[2] != r['target']:
                errs.append(f'correct target {r["target"]} but the play passes to {out[2]}')
        else:
            if out[1] != r['target']:
                errs.append(f'correct target {r["target"]} but {out[1]} shoots')
        if sid == 'IQ-01-pnr-drop':
            if not (rim('X5', tq) < rim('O1', tq) - 2.0):
                errs.append('X5 is not dropped below the ball')
        if sid == 'IQ-02-pnr-blitz':
            if not (d('X1', 'O1', tq) < 2.2 and d('X5', 'O1', tq) < 2.2):
                errs.append(f'not a two-man trap: X1 {d("X1", "O1", tq):.1f} m, X5 {d("X5", "O1", tq):.1f} m')
        if sid == 'IQ-02b-short-roll-read':
            if not (d('X3', 'O3', tq) > 3.0):
                errs.append(f'X3 has not left O3 ({d("X3", "O3", tq):.1f} m)')
        if sid in ('IQ-03-help-big', 'IQ-03b-help-wing'):
            helper, other = ('X5', 'X2') if sid == 'IQ-03-help-big' else ('X2', 'X5')
            if not (d(helper, 'O1', tq) < d(other, 'O1', tq)):
                errs.append(f'{helper} is not the closer helper')
            own = {'X5': 'O5', 'X2': 'O2'}
            if d(other, own[other], tq) > d(helper, own[helper], tq):
                errs.append(f'{other} left his man more than the helper did')
    elif q['side'] == 'defense2v1':
        # the lone defender stays between ball and basket, is not committed at the pause, and the ball is then passed
        if r.get('act') != 'fake':
            errs.append('correct option must be: fake and drop')
        if not (rim('X1', tq) < rim('O1', tq)):
            errs.append('X1 is not between the ball and the basket')
        if d('X1', 'O1', tq) < 1.2:
            errs.append(f'X1 is already committed ({d("X1", "O1", tq):.1f} m)')
        if not out or out[0] != 'pass':
            errs.append('the 2 v 1 should continue with a pass after the pause')
    else:  # 3 v 2 tandem
        if r.get('act') != 'take' or r['target'] != 'X2':
            errs.append('correct option must be: X2 takes the ball')
        cur = [s for s in play['ball'] if s['type'] == 'pass' and s['t0'] <= tq <= s['t1']]
        if not cur or cur[0]['to'] != 'O2':
            errs.append('the question must stop with the ball in the air to O2')
            return errs
        ev, catch = cur[0]['t0'], cur[0]['t1']
        t2 = catch + 0.7
        near = min(('X1', 'X2', 'X3'), key=lambda x: d(x, 'O2', t2))
        if near != 'X2':
            errs.append(f'the defender taking O2 is {near}, not X2')
        if not (rim('X1', t2) < rim('X1', ev) - 1.0):
            errs.append('X1 does not drop toward the basket')
        if not (rim('X2', ev) < rim('X1', ev)):
            errs.append('X2 is not the bottom defender at the pass')
    for tl in q.get('tells', []):
        kind, a_, b_, v_ = tl
        if kind == 'far' and not d(a_, b_, tq) > v_:
            errs.append(f'tell: {a_} should be > {v_} m from {b_} (is {d(a_, b_, tq):.1f})')
        if kind == 'near' and not d(a_, b_, tq) < v_:
            errs.append(f'tell: {a_} should be < {v_} m from {b_} (is {d(a_, b_, tq):.1f})')
    return errs


def play_entry(key, ep, p):
    pids = [pl['id'] for pl in p['players']]
    ys = [pt[2] for tr in p['tracks'].values() for pt in tr]
    full = max(ys) > 14.5
    return {'play_id': key, 'title': p.get('title', key), 'episode': f'E2AL-{ep}',
            'source': f'{SOURCE_BRANCH.get(ep, "media branch of the current master (see E2A_LEARN_REGISTRY.json)")}:'
                      f'template/learn/episodes/E2AL-{ep}/e2al{ep}.props.json',
            'sha256': hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()[:16],
            'duration': p['duration'], 'fps': FPS,
            'view': {'y1': round(min(28.0, max(ys) + 1.5), 1) if full else 14.0, 'full': full},
            'players': [{'id': pl['id'], 'team': pl['team']} for pl in p['players']],
            'frames': sample(p, pids)}


def load_play(props_dir, cache, ep, pid):
    if ep not in cache:
        cache[ep] = iq_lib.load_episode(props_dir, ep)
    return cache[ep], cache[ep]['plays'][pid]


def build_all(props_dir):
    """Returns (questions, plays, problems, v03_items_with_play) - every item validated against its play."""
    cache, plays, questions, problems, v03 = {}, {}, [], [], []
    for q in QUESTIONS:
        ep = q['episode']
        e, p = load_play(props_dir, cache, ep, q['play'])
        key = f'E2AL-{ep}/{q["play"]}'
        t_ev = event_time(p, q['event'])
        qq = {k: v for k, v in q.items() if k not in ('event', 'ask_before')}
        qq['tells'] = [list(x) for x in q.get('tells', [])]
        qq['t_question'] = round(t_ev - q['ask_before'], 3)
        qq['stem_play'] = key
        qq['mode'] = 'wwyd'
        qq['concepts'] = V02_CONCEPTS[q['scenario_id'].split('-')[0] + '-' + q['scenario_id'].split('-')[1]]
        qq['explanation'] = next(o['feedback'] for o in q['options'] if o['correct'])
        mt, txt = iq_lib.narration_at(e, q['play'], qq['t_question'])
        qq['source'] = {'episode': f'E2AL-{ep}', 'play': q['play'], 't_play': qq['t_question'], 'master_time_s': mt,
                        'narration': txt}
        for o in qq['options']:
            o['branch_play'] = key if o['correct'] else None
            o['grade'] = 'best' if o['correct'] else 'wrong'
        errs = validate(qq, p)
        problems += [f'{q["scenario_id"]}: {x}' for x in errs]
        questions.append(qq)
        plays.setdefault(key, play_entry(key, ep, p))
    for spec in situations_v03.SPECS:
        ep = spec['episode']
        e, p = load_play(props_dir, cache, ep, spec['play'])
        key = f'E2AL-{ep}/{spec["play"]}'
        try:
            item = modes_v03.build(spec, e, p)
            errs = modes_v03.verify(item, p)
        except Exception as ex:  # a broken spec is a validation failure, not a crash
            item, errs = dict(spec), [f'build error: {ex!r}']
        item['stem_play'] = key
        item['branch_play'] = key
        item['status'] = 'CANDIDATE - REVIEW_REQUIRED (coach)'
        problems += [f'{spec["scenario_id"]}: {x}' for x in errs]
        questions.append(item)
        v03.append((item, p))
        plays.setdefault(key, play_entry(key, ep, p))
    # duplicates / ambiguity across the whole bank
    seen_id, seen_moment, seen_prompt_moment = set(), {}, set()
    for q in questions:
        if q['scenario_id'] in seen_id:
            problems.append(f'{q["scenario_id"]}: duplicate scenario_id')
        seen_id.add(q['scenario_id'])
        mk = (q['mode'], q['stem_play'], round(q.get('t_question', -1) * 2) / 2)
        if mk in seen_moment:
            problems.append(f'{q["scenario_id"]}: duplicate of {seen_moment[mk]} (same mode, play and moment)')
        seen_moment[mk] = q['scenario_id']
    return questions, plays, problems, v03


def selftest(questions, props_dir, v03):
    """V02: every flipped answer must be caught. V03: every corruption of a built item must be caught by verify()."""
    missed, total = [], 0
    cache = {}
    for q in questions:
        if q.get('mode') != 'wwyd' or 'side' not in q:
            continue
        ep = q['stem_play'].split('/')[0][5:]
        _, p = load_play(props_dir, cache, ep, q['stem_play'].split('/', 1)[1])
        for k, o in enumerate(q['options']):
            if o['correct']:
                continue
            f = json.loads(json.dumps(q))
            for j, oo in enumerate(f['options']):
                oo['correct'] = (j == k)
            total += 1
            if not validate(f, p):
                missed.append(f'{q["scenario_id"]}:{o["id"]}')
    per_mode = {}
    for item, p in v03:
        for name, bad in modes_v03.corruptions(item, p):
            total += 1
            per_mode.setdefault(item['mode'], [0, 0])[0] += 1
            if not modes_v03.verify(json.loads(json.dumps(bad)), p):
                missed.append(f'{item["scenario_id"]}:{name}')
                per_mode[item['mode']][1] += 1
    return total, missed, per_mode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--props-dir', required=True)
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenarios.json'))
    a = ap.parse_args()
    questions, plays, problems, v03 = build_all(a.props_dir)
    if problems:
        print('VALIDATION FAILED:'); [print('  ' + x) for x in problems]
        sys.exit(1)
    if a.selftest:
        total, missed, per_mode = selftest(questions, a.props_dir, v03)
        print(f'selftest: {total} corrupted/flipped answers, undetected: {missed or "none"}')
        print('  per mode (corruptions, undetected):', {k: tuple(v) for k, v in sorted(per_mode.items())})
        if missed:
            sys.exit(2)
    counts = {}
    for q in questions:
        counts[q['mode']] = counts.get(q['mode'], 0) + 1
    doc = {'schema': 'e2a.interactive.scenario/v1+learn', 'version': 'V03', 'status': 'CANDIDATE (coach review pending)',
           'coords': 'Learn engine metres: basket (0,1.575), y from the endline',
           'modes': [{'id': m, 'title': modes_v03.MODE_TITLES[m], 'count': counts.get(m, 0)} for m in modes_v03.MODES],
           'thresholds': {'pass_lane_clear_m': iq_lib.PASS_LANE_CLEAR, 'pass_lane_skip_end_m': iq_lib.PASS_LANE_SKIP_END,
                          'pass_receiver_open_m': iq_lib.PASS_RECEIVER_OPEN, 'find_tolerance_m': iq_lib.FIND_TOLERANCE,
                          'find_margin_m': iq_lib.FIND_MARGIN, 'spacing_good_m': iq_lib.SPACING_GOOD},
           'questions': questions, 'plays': plays}
    json.dump(doc, open(a.out, 'w'), separators=(',', ':'))
    print(f'OK {len(questions)} situations, {len(plays)} plays, {len({q["episode"] for q in questions})} episodes '
          f'-> {a.out} ({os.path.getsize(a.out) // 1024} KB)')
    print('  per mode:', {m: counts.get(m, 0) for m in modes_v03.MODES})


if __name__ == '__main__':
    main()
