"""E2A Learn Basketball IQ V03 situation specs (all eight modes).

Every spec points at a play inside a delivered E2A Learn master (episode + play id) and a moment of it (an event or a
time). The build (build_scenarios.py) computes the answer where it can (find / pass / spacing / pnr) and checks every
claim of a choice option against the tracks (modes_v03.verify). The master's narration around that moment is recorded
automatically in each item (source.narration); prompts and explanations paraphrase it.
All items: status CANDIDATE, REVIEW_REQUIRED (coach). None is owner-approved.
"""


def opt(i, label, grade, check, feedback, ghost=None, condition=None):
    o = {'id': i, 'label': label, 'grade': grade, 'check': check, 'feedback': feedback}
    if ghost:
        o['ghost'] = ghost
    if condition:
        o['condition'] = condition
    return o


def rot(who, to, t0='q', t1='q+1.6', d=1.0, end=2.5):
    """Defender `who` really goes to `to`: gets >= d m closer and finishes within `end` m."""
    return [['approach', who, to, t0, t1, d], ['dist_lt', who, to, t1, end]]


SPECS = []
S = SPECS.append

# =============================================================== 2. FIND THE ADVANTAGE (tap the open player)
FIND_PROMPT = 'Freeze frame. Tap the attacker with the biggest advantage right now.'
S({'scenario_id': 'FA-01-zone-late-skip', 'mode': 'find', 'episode': '001', 'play': 'c5-skip', 'at': ['pass', 'O3'], 'before': 0.25,
   'situation': '2-3 zone: the shift is late', 'difficulty': 2, 'concepts': ['zone-offense', 'skip-pass'],
   'context': 'The ball is on the strong side of the 2-3 zone. Watch how far the weak side has to travel.',
   'prompt': FIND_PROMPT, 'expect': 'O2',
   'explanation': 'The zone shifted to the ball and the weak side is late: the skip pass reaches O2 before the defender does.'})
S({'scenario_id': 'FA-02-spain-help-lift', 'mode': 'find', 'episode': '003', 'play': 'e2al3-c6-help', 'at': ['pass', 'O1'], 'before': 0.25,
   'situation': 'Spain pick and roll: weak-side help', 'difficulty': 2, 'concepts': ['pnr-reads', 'help-defense'],
   'context': 'The weak-side defender helps on the roller. The weak side lifts.',
   'prompt': FIND_PROMPT, 'expect': 'O4',
   'explanation': 'The weak-side defender helped on the roller. Four lifts, and the kick-out punishes the help with an open shot.'})
S({'scenario_id': 'FA-03-press-safety-up', 'mode': 'find', 'episode': '006', 'play': 'c6-s3', 't': 4.05,
   'situation': 'Diamond press: the safety steps up', 'difficulty': 2, 'concepts': ['press-break', 'passing'],
   'context': 'Breaking the 1-2-1-1. The safety has stepped up to the trap.',
   'prompt': FIND_PROMPT, 'expect': 'O2',
   'explanation': 'When the safety steps up, nobody is left deep: throw over the first line to the player behind the press.'})
S({'scenario_id': 'FA-04-corner-help', 'mode': 'find', 'episode': '007', 'play': 'mid-corner', 'at': ['pass', 'O1'], 'before': 0.25,
   'situation': 'Middle drive: help from the corner', 'difficulty': 1, 'concepts': ['spacing', 'drive-and-kick'],
   'context': 'Middle penetration in a four-out, one-in spacing.',
   'prompt': FIND_PROMPT, 'expect': 'O4',
   'explanation': 'The help comes from the corner, so the corner is open: wide and deep spacing makes that pass easy.'})
S({'scenario_id': 'FA-05-32-low-steps-up', 'mode': 'find', 'episode': '008', 'play': 'c7-r1', 'at': ['pass', 'O5'], 'before': 0.25,
   'situation': '3-2 zone: read the low defenders', 'difficulty': 2, 'concepts': ['zone-offense', 'high-post'],
   'context': 'The ball is in the middle of the 3-2. Read the low defenders.',
   'prompt': FIND_PROMPT, 'expect': 'O3',
   'explanation': 'A low defender stepped up to the ball, so the baseline behind him is open.'})
S({'scenario_id': 'FA-06-xout-wrong', 'mode': 'find', 'episode': '009', 'play': 'xout-wrong', 'at': ['pass', 'O4'], 'before': 0.25,
   'situation': 'Wrong X-out rotation', 'difficulty': 2, 'concepts': ['rotations', 'help-defense'],
   'context': 'The defense rotates after the kick to the corner. Watch both defenders.',
   'prompt': FIND_PROMPT, 'expect': 'O3',
   'explanation': 'Both defenders took the corner. Nobody went to the wing, so the next pass finds O3 wide open.'})
S({'scenario_id': 'FA-07-hammer-corner', 'mode': 'find', 'episode': '021', 'play': 'base', 'at': ['pass', 'O1'], 'before': 0.25,
   'situation': 'Hammer action', 'difficulty': 1, 'concepts': ['screens', 'drive-and-kick'],
   'context': 'Baseline drive, the defense collapses, a weak-side screen.',
   'prompt': FIND_PROMPT, 'expect': 'O2',
   'explanation': 'The defense collapsed on the drive and the Hammer screen hid the shooter: the open shot is in the corner nobody is guarding.'})
S({'scenario_id': 'FA-08-matchup-double', 'mode': 'find', 'episode': '024', 'play': 'cut-double', 't': 5.52,
   'situation': 'Matchup zone: two defenders, one cutter', 'difficulty': 2, 'concepts': ['zone-defense', 'communication'],
   'context': 'A cutter goes through the matchup zone. Count the defenders around him.',
   'prompt': FIND_PROMPT, 'expect': 'O4',
   'explanation': 'Two defenders followed the same cutter. His teammate is left alone for an easy shot.'})
S({'scenario_id': 'FA-09-switch-extra', 'mode': 'find', 'episode': '031', 'play': 'kick', 'at': ['pass', 'O1'], 'before': 0.25,
   'situation': 'Help on the mismatch: one more pass', 'difficulty': 3, 'concepts': ['switching', 'passing'],
   'context': 'A helper digs on the post mismatch; the ball comes back out.',
   'prompt': FIND_PROMPT, 'expect': 'O3',
   'explanation': 'The shooter relocated and the closeout is hard on the first pass, so one more pass finds the open corner three.'})
S({'scenario_id': 'FA-10-131-weak-shooter', 'mode': 'find', 'episode': '035', 'play': 'm_shooter', 'at': ['pass', 'O1'], 'before': 0.25,
   'situation': '1-3-1 trap: losing the weak-side shooter', 'difficulty': 1, 'concepts': ['press-defense', 'skip-pass'],
   'context': 'The 1-3-1 half-court trap closes on the ball.',
   'prompt': FIND_PROMPT, 'expect': 'O3',
   'explanation': 'The trap pulled the zone to the ball and nobody stayed with the weak-side shooter: skip pass, open three.'})
S({'scenario_id': 'FA-11-spain-blitz-corner', 'mode': 'find', 'episode': '044', 'play': 'blitz-sr', 'at': ['pass', 'O5'], 'before': 0.25,
   'situation': 'Spain PnR vs blitz: after the short roll', 'difficulty': 3, 'concepts': ['short-roll', 'pnr-reads'],
   'context': 'The blitz is beaten by a quick pass to the short roll.',
   'prompt': FIND_PROMPT, 'expect': 'O4',
   'explanation': 'The low man stepped up to the short roller, and the corner opens behind him.'})
S({'scenario_id': 'FA-12-122-wing-steps-up', 'mode': 'find', 'episode': '051', 'play': 'gap-corner', 'at': ['pass', 'O1'], 'before': 0.25,
   'situation': '1-2-2 zone: gap drive', 'difficulty': 2, 'concepts': ['zone-offense', 'drive-and-kick'],
   'context': 'The guard drives the gap of the 1-2-2. Read the defender who comes.',
   'prompt': FIND_PROMPT, 'expect': 'O3',
   'explanation': 'The wing stepped up to the drive, so the corner behind him is open.'})
S({'scenario_id': 'FA-13-silent-recovery', 'mode': 'find', 'episode': '059', 'play': 'talk-bad', 'at': ['pass', 'O1'], 'before': 0.25,
   'situation': 'Press into half court: silent recovery', 'difficulty': 1, 'concepts': ['transition-defense', 'communication'],
   'context': 'The press is beaten and the defense recovers without talking.',
   'prompt': FIND_PROMPT, 'expect': 'O3',
   'explanation': 'Silent recovery: two defenders took the same driver, and the corner shooter is wide open.'})

# =============================================================== 5. PASSING VISION (tap a teammate)
PASS_PROMPT = 'You have the ball. Tap the teammate you pass to.'
S({'scenario_id': 'PV-01-23-collapse', 'mode': 'pass', 'episode': '001', 'play': 'c4-r3', 'at': ['pass', 'O4'], 'before': 0.2,
   'situation': '2-3 zone: the top collapses', 'difficulty': 2, 'concepts': ['zone-offense', 'high-post', 'passing'],
   'context': 'O4 caught at the high post. The top defenders collapse on him.', 'prompt': PASS_PROMPT, 'expect': 'O2',
   'acceptable_condition': 'the shooter the play finds has the bigger window',
   'explanation': 'Read three: the top defenders collapse, so four passes back out to the open shooter.'})
S({'scenario_id': 'PV-02-open-window', 'mode': 'pass', 'episode': '007', 'play': 'dyn', 't': 9.94,
   'situation': 'Dynamic spacing: find the window', 'difficulty': 2, 'concepts': ['spacing', 'passing'],
   'context': 'The defense helps. Find the open window.', 'prompt': PASS_PROMPT, 'expect': 'O5',
   'acceptable_condition': 'it is open, but the inside pass punishes the help closer to the rim',
   'explanation': 'The defense helped; the open window is to O5. Move with purpose and stay balanced.'})
S({'scenario_id': 'PV-03-32-overload-wing', 'mode': 'pass', 'episode': '008', 'play': 'c6-b-wing', 't': 2.14,
   'situation': '3-2 zone overload: the wing defender helps down', 'difficulty': 2, 'concepts': ['zone-offense', 'overload'],
   'context': 'Overload on one side of the 3-2.', 'prompt': PASS_PROMPT, 'expect': 'O3',
   'acceptable_condition': 'the reversal keeps the ball moving but gives the zone time to recover',
   'explanation': 'If the low defender takes the corner, the short corner is open; if the wing defender helps down, the wing is open.'})
S({'scenario_id': 'PV-04-32-zone-sinks', 'mode': 'pass', 'episode': '012', 'play': 'c5-collapse', 'at': ['pass', 'O2'], 'before': 0.2,
   'situation': '3-2 zone collapses', 'difficulty': 1, 'concepts': ['zone-defense', 'passing'],
   'context': 'All five defenders sink to protect the rim.', 'prompt': PASS_PROMPT, 'expect': 'O3',
   'acceptable_condition': 'it is open, but the play\'s pass goes to the shooter the collapse left furthest from help',
   'explanation': 'If all five sink, the shooters are open. Protect the rim, but do not collapse.'})
S({'scenario_id': 'PV-05-gap-kick', 'mode': 'pass', 'episode': '020', 'play': 'base', 'at': ['pass', 'O1'], 'before': 0.2,
   'situation': 'Gap drive: the wing defender helps', 'difficulty': 1, 'concepts': ['drive-and-kick', 'closeouts'],
   'context': 'The point guard drives the gap. The wing defender helps.', 'prompt': PASS_PROMPT, 'expect': 'O3',
   'acceptable_condition': 'it is open too, but the help came from the wing: kicking to the wing makes his defender close out',
   'explanation': 'The wing defender helped, so the kick-out goes to the wing. Now his defender must close out.'})
S({'scenario_id': 'PV-06-press-diagonal', 'mode': 'pass', 'episode': '026', 'play': 'c7-diag', 'at': ['pass', 'O1'], 'before': 0.2,
   'situation': '1-2-2 press: the back line shifts', 'difficulty': 2, 'concepts': ['press-break', 'passing'],
   'context': 'Breaking the 1-2-2. The back line shifts to the ball.', 'prompt': PASS_PROMPT, 'expect': 'O2',
   'acceptable_condition': 'it is safe, but the diagonal pass forward gains more ground against a shifted back line',
   'explanation': 'When the back line shifts to the ball, the far lane opens: a diagonal pass forward, ahead of the receiver.'})
S({'scenario_id': 'PV-07-trap-two-answers', 'mode': 'pass', 'episode': '036', 'play': 'c8-reverse', 'at': ['pass', 'O4'], 'before': 0.2,
   'situation': 'Breaking a half-court trap: two good answers', 'difficulty': 3, 'concepts': ['press-break', 'passing'],
   'context': 'The baseline defender must choose. Both the short corner and the weak side are options.',
   'prompt': PASS_PROMPT, 'expect': 'O3',
   'acceptable_condition': 'the reversal is the right answer when the short corner is covered; here the play hits the short corner',
   'explanation': 'The baseline defender must choose: hit the short corner, or reverse to the weak side. Both lanes are open here.'})
S({'scenario_id': 'PV-08-elevator-extra', 'mode': 'pass', 'episode': '037', 'play': 'kick', 'at': ['pass', 'O2'], 'before': 0.2,
   'situation': 'Elevator screen: the passer\'s defender sinks', 'difficulty': 3, 'concepts': ['screens', 'passing'],
   'context': 'The shooter comes through the elevator doors; the passer\'s defender sinks.', 'prompt': PASS_PROMPT, 'expect': 'O1',
   'acceptable_condition': 'it is open, but the extra pass to the player whose defender sank gives the best shot',
   'explanation': 'The passer\'s defender sinks: the extra pass, open three.'})
S({'scenario_id': 'PV-09-zone-inner-screen', 'mode': 'pass', 'episode': '029', 'play': 'inner23', 'at': ['pass', 'O2'], 'before': 0.2,
   'situation': 'Screening the 2-3: inside screen on the low defender', 'difficulty': 3, 'concepts': ['zone-offense', 'screens'],
   'context': 'Our big screens inside the low defender before the corner pass.', 'prompt': PASS_PROMPT, 'expect': 'O4',
   'acceptable_condition': 'the pass back is safe but does not use the screen',
   'explanation': 'In a two-three the low defender takes the corner pass. The big screened inside him first, so the corner is open.'})
S({'scenario_id': 'PV-10-t2-corner', 'mode': 'pass', 'episode': '040', 'play': 'skip', 'at': ['pass', 'O1'], 'before': 0.2,
   'situation': 'Attacking the triangle-and-two', 'difficulty': 2, 'concepts': ['zone-offense', 'skip-pass'],
   'context': 'Corner spacing and quick reversal against the triangle.', 'prompt': PASS_PROMPT, 'expect': 'O3',
   'explanation': 'Three defenders cannot cover everything: corner spacing and quick ball movement find the open lane.'})
S({'scenario_id': 'PV-11-t2-kick', 'mode': 'pass', 'episode': '042', 'play': 'hp-kick', 'at': ['pass', 'O5'], 'before': 0.2,
   'situation': 'Triangle-and-two: high post, weak side helps', 'difficulty': 2, 'concepts': ['high-post', 'zone-offense'],
   'context': 'The ball is in the high post. The weak side helps.', 'prompt': PASS_PROMPT, 'expect': 'O3',
   'explanation': 'If a low defender steps up, hit the cutter behind him; if the weak side helps, kick it out.'})
S({'scenario_id': 'PV-12-131-corner', 'mode': 'pass', 'episode': '014', 'play': 'e2al14-c5-middle', 'at': ['pass', 'O2'], 'before': 0.2,
   'situation': 'Attacking the 1-3-1: the corner', 'difficulty': 1, 'concepts': ['zone-offense', 'passing'],
   'context': 'The ball is on the wing of the 1-3-1.', 'prompt': PASS_PROMPT, 'expect': 'O3',
   'explanation': 'The corner is the hardest pass for this zone to guard: the baseline defender has to run out to take it.'})

# =============================================================== 4. READ THE PICK AND ROLL (coverage from geometry)
PNR_PROMPT = 'Which coverage is the defense playing on this ball screen?'
for sid, pl, cov, diff, expl, follow in [
    ('PR-01-drop', 'drop-good', 'drop', 1, 'The big stays deep, between the ball and the rim, and keeps two on two in front of him: drop.', None),
    ('PR-02-drop-pop', 'drop-pop', 'drop', 2, 'The big sat deep in the paint: drop. That is why the popping screener is open — the big is too deep to close out.',
     {'prompt': 'The screener pops. You are O1. Best read?', 'at': ['pass', 'O1'], 'before': 0.2, 'options': [
         opt('pop', 'Hit O5 on the pop', 'best', [['next_pass', 'O1', 'O5']], 'Yes. The big is too deep to close out on the popping screener.'),
         opt('drive', 'Keep driving into the big', 'wrong', [['next_layup', 'O1']], 'The big is waiting in the paint; the open man is the screener.', ghost=['drive', 'O1']),
         opt('corner', 'Kick to the far corner', 'wrong', [['next_pass', 'O1', 'O3']], 'The low man stayed home; the advantage is the pop.', ghost=['pass', 'O1', 'O3'])]}),
    ('PR-03-hedge', 'hedge-good', 'hedge', 2, 'The big jumped out above the screen and pushed the ball handler wide and back, then recovered: hedge.', None),
    ('PR-04-hedge-late', 'hedge-late', 'hedge', 2, 'Hedge: the big jumped out and pushed the ball back. His recovery is late, so the roller is behind him.',
     {'prompt': 'The hedge recovers late. You are O1. Where does the ball go?', 'at': ['pass', 'O1'], 'before': 0.2, 'options': [
         opt('roll', 'Quick pass behind the hedge to the roller', 'best', [['next_pass', 'O1', 'O5']], 'Yes. One quick pass behind the late hedge finds the roller.'),
         opt('shot', 'Pull up over the hedge', 'wrong', [['next_shot', 'O1']], 'The hedge pushed you away from the rim; the advantage is behind it.', ghost=['shot', 'O1']),
         opt('wing', 'Reverse to the wing', 'wrong', [['next_pass', 'O1', 'O4']], 'That gives the big time to recover to the roller.', ghost=['pass', 'O1', 'O4'])]}),
    ('PR-05-level', 'level-good', 'level', 2, 'The big came up to the level of the screen, not above it: he shows his body, slows the ball and stays close to the roller.', None),
    ('PR-06-level-late', 'level-late', 'level', 3, 'At the level. With a slow guard, the pocket pass and the short roll get behind the big.', None),
    ('PR-07-switch', 'switch-good', 'switch', 1, 'The screener\'s defender stepped up flat and took the ball; the ball handler\'s defender stayed with the roller: switch.', None),
    ('PR-08-blitz', 'blitz-good', 'blitz', 2, 'Both defenders went to the ball above the screen: blitz. Here the blitz wins, and the ball goes back.', None),
    ('PR-09-ice', 'ice-good', 'ice', 3, 'The ball handler\'s defender took away the middle and the big dropped on the baseline side: ICE. The ball goes to the baseline.', None),
    ('PR-10-ice-pop', 'ice-pop', 'ice', 3, 'ICE: the middle is taken away and the ball goes to the baseline. Be ready for the pop.', None)]:
    sp = {'scenario_id': sid, 'mode': 'pnr', 'episode': '004', 'play': pl, 'at': ['mark', 'screen'], 'before': -1.4,
          'situation': f'Ball screen coverage: {cov}', 'difficulty': diff, 'concepts': ['pnr-coverage', 'pnr-' + cov],
          'context': 'High pick and roll. Watch the screener\'s defender (the big) and the ball handler\'s defender.',
          'prompt': PNR_PROMPT, 'expect': cov, 'explanation': expl}
    if follow:
        sp['follow'] = follow
    S(sp)
S({'scenario_id': 'PR-11-tag-drop', 'mode': 'pnr', 'episode': '009', 'play': 'pnr-tag', 'at': ['mark', 'screen'], 'before': -1.4,
   'situation': 'Ball screen coverage with the low man', 'difficulty': 1, 'concepts': ['pnr-coverage', 'pnr-drop', 'help-defense'],
   'context': 'Pick and roll from Help Defense and Rotations. Watch the big, then the low man.', 'prompt': PNR_PROMPT, 'expect': 'drop',
   'explanation': 'The big stays deep (drop); the low man tags the roller so the big can recover.',
   'follow': {'prompt': 'Who tags the roller?', 'at': ['mark', 'screen'], 'before': -2.2, 'options': [
       opt('low', 'X3, the low man', 'best', rot('X3', 'O5', 'q-0.8', 'q+0.4', 1.0, 2.0), 'Yes. The low man meets the roller so the big can recover to the ball.'),
       opt('x2', 'X2 from the top', 'wrong', rot('X2', 'O5', 'q-0.8', 'q+0.4', 1.0, 2.0), 'X2 stays in the gap; the tag comes from the lowest weak-side defender.', ghost=['move', 'X2', 'O5']),
       opt('x1', 'X1 chases the roller', 'wrong', rot('X1', 'O5', 'q-0.8', 'q+0.4', 1.0, 2.0), 'X1 is fighting over the screen to the ball.', ghost=['move', 'X1', 'O5'])]}})

# =============================================================== 6. SPACING CHALLENGE (drag players to good spots)
SPACE_PROMPT = 'Drag the highlighted player(s) to the best spot, then press Check.'
for sid, ep, pl, t, movers, diff, sit, concepts, expl in [
    ('SP-01-five-out', '007', 'al5', 4.0, ['O4', 'O5'], 1, 'Five-out alignment', ['spacing'],
     'Five out: two corners, two wings, one top. Corners wide and deep so one defender cannot guard two players.'),
    ('SP-02-corners-deep', '007', 'mid-corner', 0.9, ['O3', 'O4'], 1, 'Four-out, one-in before the drive', ['spacing', 'drive-and-kick'],
     'Before the drive the corners stay wide and deep, keeping their defenders honest and the passing lanes clear.'),
    ('SP-03-hammer-deep', '021', 'base', 1.5, ['O2'], 2, 'Hammer: the shooter\'s spot', ['spacing', 'screens'],
     'The Hammer shooter must be deep: one defender cannot guard two players when the corner is filled properly.'),
    ('SP-04-131-attack', '014', 'e2al14-c3-good', 1.0, ['O3', 'O4'], 2, 'Alignment vs the 1-3-1', ['zone-offense', 'spacing'],
     'Two guards beside the chaser, one in the high post, and two in the corners: the baseline defender cannot cover both corners.'),
    ('SP-05-horns-corners', '050', 'align', 2.0, ['O2', 'O3'], 1, 'Horns alignment', ['spacing', 'horns'],
     'Horns: two bigs at the elbows, two shooters in the corners, the guard at the top.'),
    ('SP-06-122-alignment', '051', 'top', 1.0, ['O3', 'O4'], 2, 'Alignment vs the 1-2-2 zone', ['zone-offense', 'spacing'],
     'Against the 1-2-2, two guards split the top defender and the bottom players stretch the back line.'),
    ('SP-07-dho-spacing', '047', 'base', 0.5, ['O3', 'O4'], 2, 'Dribble handoff spacing', ['spacing', 'dho'],
     'Corners filled and deep before the handoff, so the help has a long way to come.')]:
    sp = {'scenario_id': sid, 'mode': 'spacing', 'episode': ep, 'play': pl, 't': t, 'movers': movers, 'situation': sit,
          'difficulty': diff, 'concepts': concepts, 'prompt': SPACE_PROMPT, 'explanation': expl,
          'context': 'The highlighted attacker(s) drifted out of position. Put them where the play has them.'}
    if sid == 'SP-03-hammer-deep':
        sp['start'] = {'O2': [2.6, 3.1]}    # the shooter stops short, next to the screener (master: mistake 2)
    S(sp)

# =============================================================== 3. DEFENSIVE REACTION (choose the rotation)
S({'scenario_id': 'DR-01-xout', 'mode': 'defense', 'episode': '009', 'play': 'xout', 'at': ['pass', 'O2'], 'before': 0.0,
   'situation': 'X-out after the kick to the corner', 'difficulty': 2, 'concepts': ['rotations', 'closeouts'],
   'context': 'The low man stopped the drive. The ball is kicked to the far corner; one defender is between two weak-side shooters.',
   'prompt': 'Who closes out to the corner?',
   'options': [
       opt('high', 'X3, the high defender, closes out to the corner', 'best', rot('X3', 'O4', 'q', 'q+1.2', 1.5, 2.6),
           'Yes. The X-out: the high defender closes out to the corner, the low man runs out to the wing.'),
       opt('low', 'X4, the low man, sprints to the corner', 'wrong', rot('X4', 'O4', 'q', 'q+1.2', 1.5, 2.6),
           'The low man is protecting the rim; his job is the wing on the next pass.', ghost=['move', 'X4', 'O4']),
       opt('none', 'Nobody: X3 stays with O3 on the wing', 'wrong', [['dist_lt', 'X3', 'O3', 'q+1.2', 2.5]],
           'Then O4 shoots an open corner three.', ghost=['move', 'X3', 'O3'])],
   'explanation': 'Sometimes two weak-side players are exposed and one defender is between them. The high defender closes out to the corner; the low man runs out to the wing.'})
S({'scenario_id': 'DR-02-deep-drive', 'mode': 'defense', 'episode': '009', 'play': 'mid-deep2', 'at': ['mark', 'beat'], 'before': 0.15,
   'situation': 'The drive beats the gap help', 'difficulty': 2, 'concepts': ['help-defense', 'rotations'],
   'context': 'Middle drive. The gap help is beaten and the driver is getting deep.',
   'prompt': 'Who stops the ball at the rim?',
   'options': [
       opt('low', 'X3, the low man, steps up to the rim', 'best', rot('X3', 'rim', 'q', 'q+1.2', 1.0, 2.6),
           'Yes. The low man steps up and protects the rim; the weak side rotates down behind him.'),
       opt('gap', 'X1 keeps chasing from the gap', 'wrong', rot('X1', 'O2', 'q', 'q+1.2', 1.0, 1.5),
           'X1 is already beaten. Chasing from behind does not protect the rim.', ghost=['move', 'X1', 'O2']),
       opt('big', 'X5 leaves his man in the corner', 'wrong', rot('X5', 'rim', 'q', 'q+1.2', 1.0, 3.5),
           'X5 is the furthest away; the lowest weak-side defender is the low man.', ghost=['move', 'X5', 'rim'])],
   'explanation': 'If the drive beats the gap help and gets deep, the low man steps up and protects the rim, and the weak side rotates down behind him.'})
S({'scenario_id': 'DR-03-post-double', 'mode': 'defense', 'episode': '028', 'play': 'dbl-base', 'at': ['pass', 'O5'], 'before': 0.0,
   'situation': 'After the post double: the skip', 'difficulty': 3, 'concepts': ['post-defense', 'rotations'],
   'context': 'The post was doubled from the baseline. He skips the ball to the weak-side corner.',
   'prompt': 'Who closes out on the corner shooter O4?',
   'options': [
       opt('x3', 'X3, who was sinking to protect the rim', 'best', rot('X3', 'O4', 'q', 'q+1.0', 1.5, 2.6),
           'Yes. The defender who sank to protect the rim sprints out to the corner; the trapper runs back to the rim.'),
       opt('x4', 'X4, the trapper, chases the skip', 'wrong', rot('X4', 'O4', 'q', 'q+1.0', 1.5, 2.6),
           'The trapper sprints back to the rim and the open man, not to the far corner.', ghost=['move', 'X4', 'O4']),
       opt('x1', 'X1 from the top', 'wrong', rot('X1', 'O4', 'q', 'q+1.0', 1.5, 2.6),
           'X1 rotates to the wing; the corner is too far for him.', ghost=['move', 'X1', 'O4'])],
   'explanation': 'Stop the scorer closest to the rim without giving up open shots: everyone moves one man on the skip.'})
S({'scenario_id': 'DR-04-hammer-switch', 'mode': 'defense', 'episode': '021', 'play': 'switch', 'at': ['mark', 'hscreen'], 'before': 0.0,
   'situation': 'Defending the Hammer screen', 'difficulty': 3, 'concepts': ['screens', 'switching'],
   'context': 'The weak-side screen hits as the shooter fades to the corner. The defense switches it.',
   'prompt': 'On the switch, who takes the shooter in the corner?',
   'options': [
       opt('x4', 'X4, the screener\'s defender, jumps out to the corner', 'best', rot('X4', 'O2', 'q', 'q+1.6', 2.0, 1.6),
           'Yes. On the switch the screener\'s defender jumps out to the corner. Now the screener has the other defender.'),
       opt('x2', 'X2 fights through the screen to the corner', 'wrong', rot('X2', 'O2', 'q', 'q+1.6', 2.0, 1.6),
           'X2 is screened; on a switch he takes the screener.', ghost=['move', 'X2', 'O2']),
       opt('x5', 'X5 leaves the rim', 'wrong', rot('X5', 'O2', 'q', 'q+1.6', 2.0, 1.6),
           'X5 is stopping the ball at the rim.', ghost=['move', 'X5', 'O2'])],
   'explanation': 'If the defense switches the Hammer screen, the screener\'s defender jumps out to the corner, and the screener seals the other defender.'})
S({'scenario_id': 'DR-05-front-lob', 'mode': 'defense', 'episode': '028', 'play': 'front', 'at': ['pass', 'O2'], 'before': 0.3,
   'situation': 'Full front on the post: the lob', 'difficulty': 1, 'concepts': ['post-defense', 'help-defense'],
   'context': 'X5 is fronting the post. The only pass left is the lob.',
   'prompt': 'Who takes the lob away?',
   'options': [
       opt('x4', 'X4, the weak-side defender in the paint', 'best', rot('X4', 'O5', 'q', 'q+1.0', 1.5, 1.6),
           'Yes. That is why the weak-side defender must be in the paint: he comes and takes the lob away.'),
       opt('x5', 'X5 turns and chases the lob', 'wrong', rot('X5', 'rim', 'q', 'q+1.0', 1.0, 1.5),
           'The fronting defender is on the wrong side; he cannot recover in time.', ghost=['move', 'X5', 'rim']),
       opt('x3', 'X3 from the top of the zone', 'wrong', rot('X3', 'O5', 'q', 'q+1.0', 1.5, 1.6),
           'X3 is too far away and stays home.', ghost=['move', 'X3', 'O5'])],
   'explanation': 'Fronting the post only works with weak-side help in the paint ready for the lob.'})
S({'scenario_id': 'DR-06-extra-rotation', 'mode': 'defense', 'episode': '007', 'play': 'mid-extra', 'at': ['pass', 'O1'], 'before': 0.0,
   'situation': 'After the kick-out: the next rotation', 'difficulty': 2, 'concepts': ['rotations', 'closeouts'],
   'context': 'X2 helped on the drive and the ball is kicked to his man O2.',
   'prompt': 'Who rotates up to O2?',
   'options': [
       opt('x4', 'X4 rotates up (X-out)', 'best', rot('X4', 'O2', 'q', 'q+1.6', 1.5, 2.0),
           'Yes. Another defender rotates up to the shooter. The offense answers with the extra pass.'),
       opt('x2', 'X2 recovers to his own man', 'wrong', rot('X2', 'O2', 'q', 'q+1.6', 1.5, 2.0),
           'X2 is too deep in the help to get back in time.', ghost=['move', 'X2', 'O2']),
       opt('x5', 'X5 leaves the big', 'wrong', rot('X5', 'O2', 'q', 'q+1.6', 1.5, 2.0),
           'X5 stays near the rim.', ghost=['move', 'X5', 'O2'])],
   'explanation': 'Drive, kick and rotation: when a defender rotates up, make the extra pass.'})
S({'scenario_id': 'DR-07-long-closeout', 'mode': 'defense', 'episode': '016', 'play': 'long', 'at': ['pass', 'O2'], 'before': 0.0,
   'situation': 'Long rotation to the far corner', 'difficulty': 2, 'concepts': ['closeouts', 'rotations'],
   'context': 'The low man stopped the baseline drive. The ball goes to the far corner.',
   'prompt': 'Who takes the far-corner shooter?',
   'options': [
       opt('x3', 'X3 runs the long closeout to the corner', 'best', rot('X3', 'O4', 'q', 'q+1.6', 2.0, 2.2),
           'Yes. Over that distance, don\'t slide: turn and run, then arrive under control.'),
       opt('x1', 'X1 sprints from the top', 'wrong', rot('X1', 'O4', 'q', 'q+1.6', 2.0, 2.2),
           'X1 rotates up to the wing.', ghost=['move', 'X1', 'O4']),
       opt('x5', 'X5 crosses the lane', 'wrong', rot('X5', 'O4', 'q', 'q+1.6', 2.0, 2.2),
           'X5 stays with his man on the other side.', ghost=['move', 'X5', 'O4'])],
   'explanation': 'The longest closeout comes after a rotation: turn and run, then chop the feet.'})
S({'scenario_id': 'DR-08-drop-low-man', 'mode': 'defense', 'episode': '004', 'play': 'drop-good', 'at': ['mark', 'screen'], 'before': -0.5,
   'situation': 'Drop coverage: behind the two on two', 'difficulty': 1, 'concepts': ['pnr-coverage', 'help-defense'],
   'context': 'Drop coverage. The roller is diving to the rim.',
   'prompt': 'Who protects the rim and tags the roller?',
   'options': [
       opt('x3', 'X3, the low man', 'best', rot('X3', 'O5', 'q', 'q+1.8', 1.5, 2.2),
           'Yes. Behind them, the low man protects the rim and tags the roller. It is a five-player job.'),
       opt('x4', 'X4 at the top', 'wrong', rot('X4', 'O5', 'q', 'q+1.8', 1.5, 2.2),
           'X4 helps and stays ready to close out.', ghost=['move', 'X4', 'O5']),
       opt('x2', 'X2 from the far corner', 'wrong', rot('X2', 'O5', 'q', 'q+1.8', 1.5, 2.2),
           'X2 stays home and ready to close out.', ghost=['move', 'X2', 'O5'])],
   'explanation': 'In drop, the big contains two on two; behind them the low man protects the rim and tags the roller.'})

# =============================================================== 7. COACH MODE (spot the mistake in a master's mistake play)
COACH_PROMPT = 'Coach Mode. This possession contains a mistake. What is the teaching point?'
S({'scenario_id': 'CM-01-crowded', 'mode': 'coach', 'episode': '007', 'play': 'crowd', 't': 1.97,
   'situation': 'Crowded pick and roll', 'difficulty': 1, 'concepts': ['spacing'], 'context': 'Pick and roll, frozen when the drive gets stuck.',
   'prompt': COACH_PROMPT, 'options': [
       opt('crowd', 'O2 and O3 share one space, so X2 guards both', 'best',
           [['dist_lt', 'O2', 'O3', 'q', 2.2], ['nearest_to', 'O3', 'q', 'X2'], ['nearest_to', 'O2', 'q', 'X2']],
           'Yes. Two players in one space: one defender guards both. Too close to the ball handler.'),
       opt('roller', 'The roller O5 is too close to the ball', 'wrong', [['dist_lt', 'O5', 'O1', 'q', 3.0]],
           'O5 is far from the ball; the problem is the two perimeter players.'),
       opt('weak', 'The weak-side wing O4 drifted into the lane', 'wrong', [['in_paint', 'O4', 'q']],
           'O4 is outside the lane.')],
   'explanation': 'A pick and roll is a five-player action. Two players in one space let one defender guard both.'})
S({'scenario_id': 'CM-02-hammer-short', 'mode': 'coach', 'episode': '021', 'play': 'm-short', 'at': ['mark', 'hammer'], 'before': 0.0,
   'situation': 'Hammer: corner spacing', 'difficulty': 2, 'concepts': ['spacing', 'screens'], 'context': 'Hammer action at the moment of the pass.',
   'prompt': COACH_PROMPT, 'options': [
       opt('short', 'The shooter stops short: X4 is close to both O2 and the screener O4', 'best',
           [['dist_lt', 'X4', 'O2', 'q', 3.0], ['dist_lt', 'X4', 'O4', 'q', 2.5], ['dist_gt', 'O2', 'rim', 'q', 2.5]],
           'Yes. The shooter stops short, and one defender guards two players. Get deep in the corner.'),
       opt('noscreen', 'O4 never gets near X4: no screen', 'wrong', [['dist_gt', 'O4', 'X4', 'q', 2.0]],
           'The screen is there; it is the shooter\'s spot that makes it useless.'),
       opt('nohelp', 'The driver O1 never draws help', 'wrong', [['dist_gt', 'X5', 'O1', 'q', 2.5]],
           'X5 did step in to stop the ball.')],
   'explanation': 'Poor corner spacing: the shooter stops short, and one defender guards two players.'})
S({'scenario_id': 'CM-03-help-stays', 'mode': 'coach', 'episode': '009', 'play': 'm-norecover', 'at': ['mark', 'kick'], 'before': 0.0,
   'situation': 'Help defense: after the kick-out', 'difficulty': 1, 'concepts': ['help-defense', 'closeouts'], 'context': 'Drive, help, kick-out.',
   'prompt': COACH_PROMPT, 'options': [
       opt('stays', 'X1 helps on the drive and stays there: O1 is open', 'best',
           [['dist_lt', 'X1', 'O2', 'q+1.0', 1.8], ['open', 'O1', 'q+1.0', 3.0]],
           'Yes. Helping, and staying there. Help, then recover.'),
       opt('fast', 'X1 recovers too fast and flies past O1', 'wrong', [['approach', 'X1', 'O1', 'q', 'q+1.2', 2.0]],
           'X1 never recovers at all.'),
       opt('rim', 'The low man X4 leaves the rim open', 'wrong', [['dist_gt', 'X4', 'rim', 'q', 3.0]],
           'X4 is at the rim.')],
   'explanation': 'The helper must stop the ball, then recover to his own man on the kick-out.'})
S({'scenario_id': 'CM-04-double-cutter', 'mode': 'coach', 'episode': '024', 'play': 'cut-double', 'at': ['mark', 'p_open'], 'before': 0.0,
   'situation': 'Matchup zone: the cutter exchange', 'difficulty': 2, 'concepts': ['zone-defense', 'communication'], 'context': 'A cutter crosses the matchup zone.',
   'prompt': COACH_PROMPT, 'options': [
       opt('double', 'Two defenders (X4 and X5) end up on the same cutter O5', 'best',
           [['dist_lt', 'X4', 'O5', 'q', 2.2], ['dist_lt', 'X5', 'O5', 'q', 2.2]],
           'Yes. Two defenders follow the same cutter; his teammate is left alone for an easy shot.'),
       opt('alone', 'Nobody picks up the cutter O5', 'wrong', [['open', 'O5', 'q', 2.5]], 'The cutter is covered twice.'),
       opt('ball', 'X1 leaves the ball handler', 'wrong', [['dist_gt', 'X1', 'O1', 'q', 3.0]], 'X1 stays on the ball.')],
   'explanation': 'Matchup rule: pass the cutter on with a call. Two on one man means nobody on the shooter.'})
S({'scenario_id': 'CM-05-chasing', 'mode': 'coach', 'episode': '053', 'play': 'chase', 'at': ['mark', 'p_open'], 'before': 0.0,
   'situation': '2-3 matchup: excessive chasing', 'difficulty': 3, 'concepts': ['zone-defense'], 'context': 'The 2-3 matchup zone after a cut.',
   'prompt': COACH_PROMPT, 'options': [
       opt('chase', 'A defender chased out of his area: O4\'s area is empty', 'best',
           [['open', 'O4', 'q', 3.5]],
           'Yes. Excessive chasing: he follows all the way, and his area is empty.'),
       opt('sag', 'X1 sags off the ball handler', 'wrong', [['dist_gt', 'X1', 'O1', 'q', 2.5]], 'X1 is on the ball.'),
       opt('cutter', 'Nobody picks up the cutter O5', 'wrong', [['open', 'O5', 'q', 2.5]],
           'The cutter is covered; the empty area is the problem.')],
   'explanation': 'In a matchup zone you pass cutters on: chase too far and your own area is empty.'})
S({'scenario_id': 'CM-06-back-screen', 'mode': 'coach', 'episode': '022', 'play': 'back-bad', 'at': ['mark', 'p_cut'], 'before': 0.1,
   'situation': 'Off-ball screens: the back screen', 'difficulty': 2, 'concepts': ['screens', 'communication'], 'context': 'A back screen for the wing.',
   'prompt': COACH_PROMPT, 'options': [
       opt('nocall', 'Nobody calls it: X2 is screened and O2 gets the ball cutting to the rim', 'best',
           [['next_pass', 'O1', 'O2'], ['dist_gt', 'X2', 'O2', 'q+0.8', 1.5]],
           'Yes. Nobody calls the back screen: layup. Call every screen, early and loud.'),
       opt('switch', 'X5 switches onto the cutter but too late', 'wrong', rot('X5', 'O2', 'q', 'q+1.0', 1.0, 1.5),
           'X5 never leaves the screener.'),
       opt('drive', 'O1 drives instead of passing', 'wrong', [['next_layup', 'O1']], 'O1 passes to the cutter.')],
   'explanation': 'Back screens are blind for the defender: the screener\'s defender must call it early so his teammate can react.'})
S({'scenario_id': 'CM-07-short-roll-crowd', 'mode': 'coach', 'episode': '034', 'play': 'crowd', 't': 5.4,
   'situation': 'Short roll: weak-side spacing', 'difficulty': 2, 'concepts': ['short-roll', 'spacing'], 'context': 'Blitz, pass to the short roll.',
   'prompt': COACH_PROMPT, 'options': [
       opt('lane', 'O3 and O4 drift into the lane: no space, the help is already there', 'best',
           [['in_paint', 'O3', 'q'], ['in_paint', 'O4', 'q']],
           'Yes. The wrong way: two players drift into the lane. No space, and the help is already there.'),
       opt('wide', 'The weak side stays wide, but O5 is late', 'wrong', [['not_in_paint', 'O3', 'q']],
           'The weak side did not stay wide.'),
       opt('corner', 'O2 leaves the weak-side corner', 'wrong', [['moves', 'O2', 'q-2.0', 'q', 1.5]], 'O2 stays put.')],
   'explanation': 'Against the blitz the short roller plays four on three only if the other three keep the space.'})
S({'scenario_id': 'CM-08-both-lows', 'mode': 'coach', 'episode': '012', 'play': 'm-double', 'at': ['mark', 'p_dive'], 'before': 0.1,
   'situation': '3-2 zone: the low defenders', 'difficulty': 2, 'concepts': ['zone-defense'], 'context': 'The ball is on the wing of the 3-2.',
   'prompt': COACH_PROMPT, 'options': [
       opt('double', 'Both low defenders go to O5, and O4 dives free', 'best',
           [['dist_lt', 'X4', 'O5', 'q+0.8', 1.8], ['dist_lt', 'X5', 'O5', 'q+0.8', 1.8], ['next_pass', 'O2', 'O4']],
           'Yes. Both lows on one player. One goes, one stays.'),
       opt('ball', 'X3 leaves the ball', 'wrong', [['dist_gt', 'X3', 'O2', 'q', 2.5]], 'X3 is on the ball.'),
       opt('sag', 'The top defender X1 drops to the rim', 'wrong', [['dist_lt', 'X1', 'rim', 'q', 4.0]], 'X1 stays at the top of the zone.')],
   'explanation': 'In the 3-2, when one low defender goes, the other stays home in the middle.'})
S({'scenario_id': 'CM-09-ball-watching', 'mode': 'coach', 'episode': '009', 'play': 'm-ballwatch', 'at': ['mark', 'cutpass'], 'before': 0.0,
   'situation': 'Help defense: see ball and man', 'difficulty': 1, 'concepts': ['help-defense', 'off-ball'], 'context': 'Weak-side cut.',
   'prompt': COACH_PROMPT, 'options': [
       opt('watch', 'X4 watches the ball while O4 cuts behind him', 'best',
           [['static', 'X4', 'q-0.7', 'q+1.0', 0.5], ['approach', 'O4', 'rim', 'q-0.7', 'q+1.0', 1.0]],
           'Yes. Watching only the ball: your man cuts behind you. See both.'),
       opt('pressure', 'X2 gives the passer too much space', 'wrong', [['dist_gt', 'X2', 'O2', 'q', 1.6]], 'X2 is pressuring the ball.'),
       opt('stay', 'O4 stays in the corner and X4 helps off him', 'wrong', [['static', 'O4', 'q-0.7', 'q+1.0', 0.5]], 'O4 cuts.')],
   'explanation': 'Off the ball, keep ball and man in your vision (flat triangle) so a cut behind you never surprises you.'})

# =============================================================== 8. PREDICT THE PLAY (what really happens next)
PRED_PROMPT = 'Pause. What happens next in this possession?'
S({'scenario_id': 'PP-01-baseline-help', 'mode': 'predict', 'episode': '007', 'play': 'bl-along', 'at': ['mark', 'p_corner'], 'before': 0.6,
   'situation': 'Baseline drive, help from the corner', 'difficulty': 1, 'concepts': ['spacing', 'drive-and-kick'],
   'context': 'Baseline drive. Watch the ball-side corner defender.', 'prompt': PRED_PROMPT, 'options': [
       opt('corner', 'The pass along the baseline finds O2 in the corner', 'best', [['next_pass', 'O1', 'O2']], 'Yes. The ball-side corner helped: catch and shoot.', ghost=['pass', 'O1', 'O2']),
       opt('finish', 'O1 finishes at the rim', 'wrong', [['next_layup', 'O1']], 'The help is there; the ball moves.', ghost=['drive', 'O1']),
       opt('top', 'O1 kicks it back out to O3', 'wrong', [['next_pass', 'O1', 'O3']], 'The open man is in the corner the help left.', ghost=['pass', 'O1', 'O3'])],
   'explanation': 'When the ball-side corner defender helps on a baseline drive, the pass along the baseline finds the corner.'})
S({'scenario_id': 'PP-02-baseline-cut', 'mode': 'predict', 'episode': '015', 'play': 'penbl', 'at': ['mark', 'p_cut'], 'before': 0.6,
   'situation': 'Penetration: the weak-side corner reads his man', 'difficulty': 2, 'concepts': ['off-ball', 'drive-and-kick'],
   'context': 'Baseline drive, the weak side moves.', 'prompt': PRED_PROMPT, 'options': [
       opt('cut', 'O5 cuts along the baseline and gets the ball', 'best', [['next_pass', 'O2', 'O5']], 'Yes. His man helps, so the baseline cut is open.', ghost=['pass', 'O2', 'O5']),
       opt('pull', 'O2 pulls up for a jumper', 'wrong', [['next_shot', 'O2']], 'The help is coming; the pass beats it.', ghost=['shot', 'O2']),
       opt('kick', 'O2 kicks it to O3 at the top', 'wrong', [['next_pass', 'O2', 'O3']], 'The cut is the open option.', ghost=['pass', 'O2', 'O3'])],
   'explanation': 'The corner reads his man: he helps, so the baseline cut is open.'})
S({'scenario_id': 'PP-03-curl-under', 'mode': 'predict', 'episode': '022', 'play': 'curl-bad', 'at': ['mark', 'p_curl'], 'before': 0.9,
   'situation': 'Defending the curl: the defender cuts under', 'difficulty': 2, 'concepts': ['screens'],
   'context': 'Down screen. The defender cuts under the screen.', 'prompt': PRED_PROMPT, 'options': [
       opt('curl', 'O2 curls into the lane, gets the ball and scores', 'best',
           [['next_pass', 'O1', 'O2'], ['dist_lt', 'O2', 'rim', 'p_curl_c', 4.5]], 'Yes. The defender lost the shooter: the curl is open, and it ends in a layup.', ghost=['pass', 'O1', 'O2']),
       opt('fade', 'O2 fades to the wing for a jumper', 'wrong', [['dist_gt', 'O2', 'rim', 'p_curl_c', 5.5]], 'He curls tight, toward the rim.'),
       opt('keep', 'O1 keeps it and shoots', 'wrong', [['next_shot', 'O1']], 'O1 passes to the open curl.', ghost=['shot', 'O1'])],
   'explanation': 'Cutting under a curl loses the shooter: the curl is open, and it ends in a layup.'})
S({'scenario_id': 'PP-04-early-switch-slip', 'mode': 'predict', 'episode': '031', 'play': 'slip', 'at': ['mark', 'slip'], 'before': 0.25,
   'situation': 'Attacking a pre-switch', 'difficulty': 2, 'concepts': ['switching', 'pnr-reads'],
   'context': 'The screener\'s defender jumps out early, before the screen.', 'prompt': PRED_PROMPT, 'options': [
       opt('slip', 'O5 slips to the rim and gets the ball', 'best', [['next_pass', 'O1', 'O5'], ['dist_lt', 'O5', 'rim', 'p_slip_c', 3.5]],
           'Yes. He reads the early switch, never sets the screen, and slips into the space.', ghost=['pass', 'O1', 'O5']),
       opt('pop', 'O5 sets the screen and pops to the arc', 'wrong', [['dist_gt', 'O5', 'rim', 'p_slip_c', 5.0]], 'He slips to the rim instead.'),
       opt('drive', 'O1 drives at the switched big', 'wrong', [['next_layup', 'O1']], 'The slip comes first.', ghost=['drive', 'O1'])],
   'explanation': 'Read the switch first, then slip: an early switch leaves the rim open for the screener.'})
S({'scenario_id': 'PP-05-horns-blitz', 'mode': 'predict', 'episode': '050', 'play': 'blitz', 'at': ['mark', 'p_short'], 'before': 0.5,
   'situation': 'Horns pick and roll vs blitz', 'difficulty': 1, 'concepts': ['short-roll', 'horns'],
   'context': 'Two defenders trap the ball handler above the screen.', 'prompt': PRED_PROMPT, 'options': [
       opt('short', 'O5 catches on the short roll and plays four on three', 'best', [['next_pass', 'O1', 'O5']], 'Yes. Against the blitz, the short roll plays four on three.', ghost=['pass', 'O1', 'O5']),
       opt('split', 'O1 splits the trap and scores', 'wrong', [['next_layup', 'O1']], 'Splitting a set trap is what the blitz wants.', ghost=['drive', 'O1']),
       opt('reset', 'O1 throws it back to O2', 'wrong', [['next_pass', 'O1', 'O2']], 'The advantage is behind the trap.', ghost=['pass', 'O1', 'O2'])],
   'explanation': 'Against aggressive coverage, the short roll catches behind the trap and plays four on three.'})
S({'scenario_id': 'PP-06-zone-hilo', 'mode': 'predict', 'episode': '039', 'play': 'hilo', 'at': ['mark', 'p_low'], 'before': 0.5,
   'situation': '2-3 zone: the middle drops', 'difficulty': 2, 'concepts': ['zone-offense', 'high-post'],
   'context': 'Ball in the high post. The middle defender drops to the short corner.', 'prompt': PRED_PROMPT, 'options': [
       opt('hilo', 'High-low pass to O5 in the empty paint', 'best', [['next_pass', 'O3', 'O5']], 'Yes. The middle dropped, the paint is empty: high-low pass.', ghost=['pass', 'O3', 'O5']),
       opt('shot', 'O3 shoots from the high post', 'wrong', [['next_shot', 'O3']], 'The paint is empty: go inside.', ghost=['shot', 'O3']),
       opt('wing', 'O3 kicks it back to O2 on the wing', 'wrong', [['next_pass', 'O3', 'O2']], 'The inside pass is open.', ghost=['pass', 'O3', 'O2'])],
   'explanation': 'If the middle drops to the short corner, the paint is empty: the high-low pass.'})
S({'scenario_id': 'PP-07-reactive-zone', 'mode': 'predict', 'episode': '012', 'play': 'c8-slow', 'at': ['mark', 'p_rev2'], 'before': 0.5,
   'situation': '3-2 zone: a reactive defense on the reversal', 'difficulty': 3, 'concepts': ['zone-defense', 'closeouts'],
   'context': 'The ball is reversed. Watch how the zone moves while the ball is in the air.', 'prompt': PRED_PROMPT, 'options': [
       opt('open', 'O3 catches and has an open shot', 'best', [['next_pass', 'O1', 'O3'], ['open', 'O3', 'shot', 1.5]],
           'Yes. Reactive: the defenders wait for the catch. Open shot.', ghost=['pass', 'O1', 'O3']),
       opt('closed', 'The wing defender is there on the catch', 'wrong', [['covered', 'O3', 'p_rev2_c', 1.2]],
           'He moves after the catch, too late.'),
       opt('drive', 'O1 drives the middle instead', 'wrong', [['next_layup', 'O1']], 'The ball is reversed.', ghost=['drive', 'O1'])],
   'explanation': 'Move while the ball is in the air. A reactive zone waits for the catch and gives up the open shot.'})
S({'scenario_id': 'PP-08-flying-closeout', 'mode': 'predict', 'episode': '044', 'play': 'fly', 'at': ['mark', 'p_skip'], 'before': -0.4,
   'situation': 'Spain PnR defense: the low man\'s closeout', 'difficulty': 3, 'concepts': ['closeouts', 'spain-pnr'],
   'context': 'The low man helped, the ball is skipped to his shooter. He closes out out of control.', 'prompt': PRED_PROMPT, 'options': [
       opt('drive', 'O4 fakes, drives past him and scores', 'best', [['next_shot', 'O4'], ['moves', 'O4', 'p_skip_c', 'shot', 2.0]],
           'Yes. An uncontrolled closeout: one fake, and he drives.', ghost=['drive', 'O4']),
       opt('catchshoot', 'O4 catches and shoots right away', 'wrong', [['static', 'O4', 'p_skip_c', 'shot', 1.0]], 'He drives first.', ghost=['shot', 'O4']),
       opt('swing', 'O4 swings it back to O1', 'wrong', [['next_pass', 'O4', 'O1']], 'The closeout gave him the drive.', ghost=['pass', 'O4', 'O1'])],
   'explanation': 'The right way: the low man leaves early and closes out under control. Out of control, one fake beats him.'})
S({'scenario_id': 'PP-09-denied-backdoor', 'mode': 'predict', 'episode': '017', 'play': 'bd', 'at': ['mark', 'cut'], 'before': 0.2,
   'situation': 'Read and react: the wing is denied', 'difficulty': 1, 'concepts': ['off-ball', 'backdoor'],
   'context': 'The guard wants to pass to the wing, but the wing is denied.', 'prompt': PRED_PROMPT, 'options': [
       opt('bd', 'O2 cuts backdoor and gets the ball near the rim', 'best', [['next_pass', 'O1', 'O2'], ['dist_lt', 'O2', 'rim', 'p_bd_c', 3.5]],
           'Yes. If the wing is denied, he cuts backdoor.', ghost=['pass', 'O1', 'O2']),
       opt('ask', 'O2 keeps asking for the ball on the wing', 'wrong', [['dist_gt', 'O2', 'rim', 'p_bd_c', 5.5]], 'He cuts.'),
       opt('drive', 'O1 drives instead', 'wrong', [['next_layup', 'O1']], 'O1 hits the cutter.', ghost=['drive', 'O1'])],
   'explanation': 'Read and react rule: a denied wing cuts backdoor.'})
S({'scenario_id': 'PP-10-stagger-slip', 'mode': 'predict', 'episode': '030', 'play': 'slip', 'at': ['mark', 'switch'], 'before': 0.0,
   'situation': 'Stagger screen vs a switch', 'difficulty': 3, 'concepts': ['screens', 'switching'],
   'context': 'The defense switches the first screen of the stagger.', 'prompt': PRED_PROMPT, 'options': [
       opt('slip', 'The first screener O4 slips to the rim and scores', 'best', [['next_pass', 'O1', 'O4'], ['dist_lt', 'O4', 'rim', 'p_slip_c', 3.5]],
           'Yes. On the switch the first screener slips.', ghost=['pass', 'O1', 'O4']),
       opt('shooter', 'The shooter O2 comes off open', 'wrong', [['next_pass', 'O1', 'O2']], 'The switch took the shooter away.', ghost=['pass', 'O1', 'O2']),
       opt('shot', 'O1 shoots', 'wrong', [['next_shot', 'O1']], 'O1 hits the slip.', ghost=['shot', 'O1'])],
   'explanation': 'Against a switch on the stagger, the first screener slips to the rim.'})

# =============================================================== 1. WHAT WOULD YOU DO? (V03 additions)
S({'scenario_id': 'WW-01-extra-pass', 'mode': 'wwyd', 'episode': '020', 'play': 'ex5', 'at': ['mark', 'extra'], 'before': 0.35,
   'situation': 'Second rotation: one more pass', 'difficulty': 2, 'concepts': ['closeouts', 'passing'],
   'context': 'The first advantage created a second rotation: another defender rotated up to close out.',
   'prompt': 'You are O1. A defender rotated up to you. Best read?', 'options': [
       opt('extra', 'One more pass to O2', 'best', [['next_pass', 'O1', 'O2']], 'Yes. His own man is open now. One more pass.', ghost=['pass', 'O1', 'O2']),
       opt('shoot', 'Shoot over the closeout', 'wrong', [['next_shot', 'O1']], 'A contested shot with a teammate open.', ghost=['shot', 'O1']),
       opt('drive', 'Drive to the rim', 'wrong', [['next_layup', 'O1']], 'The help is set; the extra pass is faster.', ghost=['drive', 'O1'])],
   'explanation': 'Another defender rotates up to close out. But now his own man is open: one more pass.'})
S({'scenario_id': 'WW-02-dho-kick', 'mode': 'wwyd', 'episode': '047', 'play': 'kick', 'at': ['mark', 'p_kick'], 'before': 0.35,
   'situation': 'Dribble handoff: the weak-side helper comes', 'difficulty': 1, 'concepts': ['dho', 'drive-and-kick'],
   'context': 'O2 turned the corner off the handoff. A weak-side helper comes.', 'prompt': 'You are O2. Where does the ball go?', 'options': [
       opt('kick', 'Kick it out to O3', 'best', [['next_pass', 'O2', 'O3']], 'Yes. If a weak-side helper comes, kick it out to the open shooter.', ghost=['pass', 'O2', 'O3']),
       opt('finish', 'Keep going to the rim', 'wrong', [['next_layup', 'O2']], 'The helper is waiting.', ghost=['drive', 'O2']),
       opt('back', 'Give it back to O5', 'wrong', [['next_pass', 'O2', 'O5']], 'The open man is the shooter the helper left.', ghost=['pass', 'O2', 'O5'])],
   'explanation': 'After the handoff, read the help: if a weak-side helper comes, kick it out.'})
S({'scenario_id': 'WW-03-short-roll-playmaker', 'mode': 'wwyd', 'episode': '034', 'play': 'dk', 'at': ['mark', 'p_kick'], 'before': 0.3,
   'situation': 'Short roller as a playmaker', 'difficulty': 2, 'concepts': ['short-roll', 'drive-and-kick'],
   'context': 'O5 caught the short roll and drove the gap. X2 helps.', 'prompt': 'You are O5. Best read?', 'options': [
       opt('kick', 'Kick it to O2', 'best', [['next_pass', 'O5', 'O2']], 'Yes. The short roller is a second playmaker: drive the gap and kick.', ghost=['pass', 'O5', 'O2']),
       opt('finish', 'Finish at the rim', 'wrong', [['next_layup', 'O5']], 'The help came; the shooter is open.', ghost=['drive', 'O5']),
       opt('back', 'Back to O1', 'wrong', [['next_pass', 'O5', 'O1']], 'That gives the defense time to recover.', ghost=['pass', 'O5', 'O1'])],
   'explanation': 'The short roller can drive the gap and kick when the help comes.'})
S({'scenario_id': 'WW-04-anticipation-backdoor', 'mode': 'wwyd', 'episode': '041', 'play': 'anticip', 'at': ['mark', 'plant'], 'before': 0.1,
   'situation': 'Iverson cut: the defender anticipates', 'difficulty': 2, 'concepts': ['off-ball', 'backdoor'],
   'context': 'O2 runs the Iverson cut. His defender jumps the receiving spot.', 'prompt': 'You are O2. What do you do?', 'options': [
       opt('bd', 'Plant and cut backdoor behind him', 'best', [['next_pass', 'O1', 'O2'], ['dist_lt', 'O2', 'rim', 'p_bd_c', 3.5]],
           'Yes. He anticipates the receiving spot: plant, and cut backdoor behind him.'),
       opt('spot', 'Keep running to the receiving spot', 'wrong', [['dist_gt', 'O2', 'rim', 'p_bd_c', 5.0]], 'He is waiting there: the pass gets stolen.'),
       opt('stop', 'Stop and post him up', 'wrong', [['static', 'O2', 'q', 'q+1.0', 0.8]], 'Standing still lets him recover.')],
   'explanation': 'When the defender anticipates the Iverson cut, plant and go backdoor.'})
S({'scenario_id': 'WW-05-floppy-mismatch', 'mode': 'wwyd', 'episode': '027', 'play': 'switch', 'at': ['mark', 'mismatch'], 'before': -0.3,
   'situation': 'Floppy: the defense switches, a big is on the shooter', 'difficulty': 2, 'concepts': ['switching', 'screens'],
   'context': 'The defense switched the Floppy screen. A big defender now guards the shooter O2.', 'prompt': 'You are O2 with the ball. Best read?', 'options': [
       opt('attack', 'Attack the big off the dribble', 'best', [['next_layup', 'O2']], 'Yes. The play is not over: attack the slower defender off the dribble.', ghost=['drive', 'O2']),
       opt('three', 'Shoot the three over him', 'wrong', [['next_shot', 'O2']], 'The big is closing; the drive is the mismatch.', ghost=['shot', 'O2']),
       opt('back', 'Pass back to O1', 'wrong', [['next_pass', 'O2', 'O1']], 'That throws the mismatch away.', ghost=['pass', 'O2', 'O1'])],
   'explanation': 'When the shot is covered the play is not over: a switch puts a big on the shooter, so attack him.'})

# =============================================================== V03 batch 2 (more episodes)
for sid, ep, pl, t, exp, diff, sit, concepts, ctx, expl in [
    ('FA-14-131-baseline-steps-up', '014', 'e2al14-c7-stepup', 3.44, 'O4', 2, '1-3-1: the baseline defender steps up', ['zone-offense', 'high-post'],
     'O5 caught in the middle of the 1-3-1, pivoted and faced the rim.', 'The baseline defender stepped up to the ball: pass behind him.'),
    ('FA-15-matchup-short-corner', '023', 'hipost', 3.99, 'O4', 2, 'Matchup zone: high post catch', ['zone-offense', 'high-post'],
     'The ball is in the high post of the matchup zone.', 'The low defender slid in to protect the rim. Now the short corner is open: high post to short corner.'),
    ('FA-16-overload-reverse', '039', 'rev', 1.75, 'O1', 2, 'Overload: the zone slides to the ball', ['zone-offense', 'overload'],
     'The whole zone has slid to the overloaded side.', 'If the whole zone slides to the ball, reverse it: one weak-side defender, a long way to go.'),
    ('FA-17-runjump-diagonal', '046', 'sw-diag', 4.55, 'O3', 3, 'Run and jump: the rotating defender', ['press-break', 'passing'],
     'The run and jump comes. Somebody leaves his man to trap.', 'The trap comes and a defender runs to a new man. While he runs, someone is open: the quick diagonal pass forward.'),
    ('FA-18-matchup-no-balance', '053', 'pen-bad', 6.03, 'O4', 2, '2-3 matchup: no recovery after the drive', ['zone-defense', 'rotations'],
     'After a drive into the matchup zone.', 'No recovery: after the drive the balance is gone, and the skip is open.')]:
    S({'scenario_id': sid, 'mode': 'find', 'episode': ep, 'play': pl, 't': t, 'expect': exp, 'situation': sit, 'difficulty': diff,
       'concepts': concepts, 'context': ctx, 'prompt': FIND_PROMPT, 'explanation': expl})

for sid, ep, pl, t, exp, diff, sit, concepts, ctx, cond, expl in [
    ('PV-13-122-kick-short', '043', 'c5-kick', 5.09, 'O1', 2, '1-2-2 zone: the kick-out', ['zone-defense', 'closeouts'],
     'The ball comes out of the high-low area.', 'the other lane is open, but the play swings it to the side the closeout cannot reach in time',
     'High-low pass: the low defender meets it. Kick-out: the nearest wing closes out short.'),
    ('PV-14-box-reverse', '033', 'overload-rev', 4.53, 'O4', 3, 'Box-and-one: the box shifts', ['zone-offense', 'overload'],
     'The overload has been taken away: the box shifted.', 'it is open, but reversing the ball attacks the side the box left',
     "If the box shifts and takes it away, don't force it. Reverse the ball."),
    ('PV-15-press-outlet', '011', 'c5-reverse', 3.31, 'O4', 2, '2-2-1 press: move it before it settles', ['press-break', 'passing'],
     'The ball went to one side and the whole press shifted with it.', 'it is safe, but the backward pass to the outlet sets up the lateral reversal',
     'A backward pass to the outlet, then lateral: the weak side catches and the far lane opens.'),
    ('PV-16-trap-middle', '036', 'c7-attack', 6.86, 'O5', 2, 'Half-court trap: catch in the middle', ['press-break', 'passing'],
     'The ball escaped the trap to the middle.', 'it is open, but the inside pass attacks the rim before the zone recovers',
     'Catch in the middle, turn to the rim. Drive and kick. One more pass if the help arrives.')]:
    S({'scenario_id': sid, 'mode': 'pass', 'episode': ep, 'play': pl, 't': t, 'expect': exp, 'situation': sit, 'difficulty': diff,
       'concepts': concepts, 'context': ctx, 'prompt': PASS_PROMPT, 'acceptable_condition': cond, 'explanation': expl})

S({'scenario_id': 'SP-08-overload-131', 'mode': 'spacing', 'episode': '039', 'play': 'o131', 't': 2.0, 'movers': ['O1', 'O2'],
   'situation': 'Overload alignment vs the zone', 'difficulty': 3, 'concepts': ['zone-offense', 'overload', 'spacing'], 'prompt': SPACE_PROMPT,
   'context': 'The highlighted attackers drifted out of position. Put them where the play has them.',
   'explanation': 'The overload puts more attackers than defenders on one side, while the far wing keeps the weak-side defender honest.'})
S({'scenario_id': 'SP-09-t2-recognition', 'mode': 'spacing', 'episode': '042', 'play': 'recog', 't': 1.0, 'movers': ['O4', 'O5'],
   'situation': 'Spacing against the triangle-and-two', 'difficulty': 2, 'concepts': ['zone-offense', 'spacing'], 'prompt': SPACE_PROMPT,
   'context': 'The highlighted attackers drifted out of position. Put them where the play has them.',
   'explanation': 'Against the triangle-and-two, the other three must create: keep the corners and the baseline filled so three defenders cannot cover everything.'})

S({'scenario_id': 'DR-09-rotate-up', 'mode': 'defense', 'episode': '009', 'play': 'base-rot', 'at': ['mark', 'kick'], 'before': 0.0,
   'situation': 'Baseline drive: the rotation behind the low man', 'difficulty': 2, 'concepts': ['rotations', 'help-defense'],
   'context': 'The low man stopped the baseline drive and the ball is kicked to the far corner.', 'prompt': 'Who rotates up to take the wing O3?',
   'options': [
       opt('x1', 'X1 rotates up from the top', 'best', rot('X1', 'O3', 'q', 'q+2.8', 2.0, 1.8), 'Yes. The others rotate, and talk: X1 rotates up and takes the wing.'),
       opt('x3', 'X3 stays on the wing', 'wrong', rot('X3', 'O3', 'q', 'q+2.8', 0.0, 1.8), 'X3 is the one closing out to the corner.', ghost=['move', 'X3', 'O3']),
       opt('x4', 'X4 leaves the drive to run there', 'wrong', rot('X4', 'O3', 'q', 'q+2.8', 2.0, 1.8), 'X4 is stopping the driver.', ghost=['move', 'X4', 'O3'])],
   'explanation': 'The low man stops the drive. The others rotate, and talk. Five players, one defense.'})
S({'scenario_id': 'DR-10-rescreen-tag', 'mode': 'defense', 'episode': '031', 'play': 'rescreen', 'at': ['mark', 'late'], 'before': 0.0,
   'situation': 'Switching defense: the re-screen', 'difficulty': 3, 'concepts': ['switching', 'help-defense'],
   'context': 'A re-screen from a new angle. The two defenders must talk again, and one of them is late.', 'prompt': 'Who tags the roller?',
   'options': [
       opt('x3', 'X3, the low man', 'best', rot('X3', 'O5', 'q', 'q+2.0', 2.0, 2.0), 'Yes. The low man has to tag the roller, and the corner is free.'),
       opt('x2', 'X2 from the far corner', 'wrong', rot('X2', 'O5', 'q', 'q+2.0', 2.0, 2.0), 'X2 stays home.', ghost=['move', 'X2', 'O5']),
       opt('x4', 'X4 from the wing', 'wrong', rot('X4', 'O5', 'q', 'q+2.0', 2.0, 2.0), 'X4 stays with the shooter at the wing.', ghost=['move', 'X4', 'O5'])],
   'explanation': 'When the switch back is late, the low man tags the roller; that is what frees the corner for the offense.'})
S({'scenario_id': 'DR-11-short-roll-stepup', 'mode': 'defense', 'episode': '034', 'play': 'r2', 'at': ['mark', 'p_short_c'], 'before': 0.0,
   'situation': 'Defending the short roll', 'difficulty': 2, 'concepts': ['short-roll', 'help-defense'],
   'context': 'O5 catches on the short roll behind the blitz: four on three.', 'prompt': 'Who steps up to the short roller?',
   'options': [
       opt('x4', 'X4, the low man', 'best', rot('X4', 'O5', 'q-0.5', 'q+0.9', 1.5, 2.2), 'Yes. The low man steps up, and that opens the dump-off behind him.'),
       opt('x3', 'X3 from the corner', 'wrong', rot('X3', 'O5', 'q-0.5', 'q+0.9', 1.5, 2.2), 'X3 stays home in the corner.', ghost=['move', 'X3', 'O5']),
       opt('x2', 'X2 from the far corner', 'wrong', rot('X2', 'O5', 'q-0.5', 'q+0.9', 1.5, 2.2), 'X2 is too far away.', ghost=['move', 'X2', 'O5'])],
   'explanation': 'Behind a blitz the low man must step up to the short roll; the offense then reads him (dump-off or kick).'})

S({'scenario_id': 'CM-10-overrun', 'mode': 'coach', 'episode': '016', 'play': 'm-overrun', 'at': ['mark', 'arrive'], 'before': 0.0,
   'situation': 'Closeouts: arriving too fast', 'difficulty': 1, 'concepts': ['closeouts'], 'context': 'Skip pass, closeout.', 'prompt': COACH_PROMPT,
   'options': [
       opt('overrun', 'X3 overruns the shooter and O3 drives right past him', 'best',
           [['moves', 'O3', 'catch', 'shot', 3.0], ['dist_gt', 'X3', 'O3', 'shot', 3.0]], 'Yes. Overrunning the shooter: he drives right past you.'),
       opt('late', 'X3 arrives late and O3 shoots right away', 'wrong', [['static', 'O3', 'catch', 'shot', 1.0]], 'O3 does not shoot right away; he drives.'),
       opt('stop', 'X3 stops the drive but fouls', 'wrong', [['dist_lt', 'X3', 'O3', 'shot', 1.5]], 'X3 is nowhere near the drive.')],
   'explanation': 'Arrive too fast and the shooter drives past you; arrive low, under control, with your weight back.'})
S({'scenario_id': 'CM-11-no-rim', 'mode': 'coach', 'episode': '038', 'play': 'm-norim', 'at': ['mark', 'pass'], 'before': 0.1,
   'situation': 'Transition defense: the basket', 'difficulty': 1, 'concepts': ['transition-defense'], 'context': 'The defense is running back.', 'prompt': COACH_PROMPT,
   'options': [
       opt('rim', 'Nobody is protecting the basket when the ball goes ahead to O5', 'best',
           [['next_pass', 'O1', 'O5']] + [['dist_gt', x, 'rim', 'q', 3.0] for x in ('X1', 'X2', 'X3', 'X4', 'X5')],
           'Yes. Nobody protecting the basket. The first one back takes the rim.'),
       opt('double', 'Two defenders stop the ball and leave a runner', 'wrong', [['dist_lt', 'X2', 'O1', 'q', 2.0]], 'Only one defender is near the ball.'),
       opt('drive', 'O1 beats his man off the dribble', 'wrong', [['next_layup', 'O1']], 'O1 passes ahead.')],
   'explanation': 'In transition the first defender back takes the rim; then stop the ball, then match up.'})
S({'scenario_id': 'CM-12-zone-double', 'mode': 'coach', 'episode': '002', 'play': 'm-double', 'at': ['mark', 'p_corner'], 'before': 0.1,
   'situation': '2-3 zone: two on one by accident', 'difficulty': 2, 'concepts': ['zone-defense'], 'context': 'The ball is on the wing of the 2-3.', 'prompt': COACH_PROMPT,
   'options': [
       opt('double', 'X4 joins X2 on the wing, and the corner O4 is left open', 'best',
           [['dist_lt', 'X2', 'O2', 'q', 1.6], ['dist_lt', 'X4', 'O2', 'q', 3.2], ['dist_gt', 'X4', 'O4', 'q', 3.2], ['open', 'O4', 'q', 3.5]],
           'Yes. Two defenders on the same player, by accident. One takes the ball, one holds the area.'),
       opt('top', 'X1 leaves O1 open at the top', 'wrong', [['open', 'O1', 'q', 3.0]], 'X1 is with O1.'),
       opt('rim', 'The low defenders leave the rim', 'wrong', [['dist_gt', 'X3', 'rim', 'q', 3.0]], 'X3 holds the rim.')],
   'explanation': 'Unless it is a called trap, one defender takes the ball and one holds the area.'})

S({'scenario_id': 'PP-11-short-roll-dump', 'mode': 'predict', 'episode': '034', 'play': 'r2', 'at': ['mark', 'p_short_c'], 'before': -0.3,
   'situation': 'Short roll: read the low man', 'difficulty': 2, 'concepts': ['short-roll', 'passing'],
   'context': 'O5 has the ball on the short roll. The low man steps up.', 'prompt': PRED_PROMPT, 'options': [
       opt('dump', 'Dump-off to O4 behind the low man', 'best', [['next_pass', 'O5', 'O4']], 'Yes. The low man steps up: dump-off.', ghost=['pass', 'O5', 'O4']),
       opt('shot', 'O5 shoots the floater', 'wrong', [['next_shot', 'O5']], 'The low man is there; the pass is behind him.', ghost=['shot', 'O5']),
       opt('back', 'O5 passes back to O1', 'wrong', [['next_pass', 'O5', 'O1']], 'That throws away the four on three.', ghost=['pass', 'O5', 'O1'])],
   'explanation': 'The short roller reads the low man: if he steps up, the dump-off is open.'})
S({'scenario_id': 'PP-12-rescreen-corner', 'mode': 'predict', 'episode': '031', 'play': 'rescreen', 'at': ['mark', 'p_skip'], 'before': 0.3,
   'situation': 'After the re-screen tag', 'difficulty': 2, 'concepts': ['switching', 'passing'],
   'context': 'The low man has tagged the roller.', 'prompt': PRED_PROMPT, 'options': [
       opt('corner', 'O1 skips it to O3 in the free corner', 'best', [['next_pass', 'O1', 'O3']], 'Yes. The low man tagged the roller, and the corner is free.', ghost=['pass', 'O1', 'O3']),
       opt('roll', 'O1 forces it to the roller', 'wrong', [['next_pass', 'O1', 'O5']], 'The tag is on the roller.', ghost=['pass', 'O1', 'O5']),
       opt('shot', 'O1 pulls up', 'wrong', [['next_shot', 'O1']], 'He finds the corner.', ghost=['shot', 'O1'])],
   'explanation': 'Every tag leaves someone: when the low man tags the roller, the corner is free.'})
S({'scenario_id': 'PP-13-swing-after-rotation', 'mode': 'predict', 'episode': '009', 'play': 'base-rot', 'at': ['mark', 'swing'], 'before': 0.5,
   'situation': 'After the kick-out: the swing', 'difficulty': 1, 'concepts': ['rotations', 'passing'],
   'context': 'The defense rotated after the kick to the corner.', 'prompt': PRED_PROMPT, 'options': [
       opt('swing', 'O4 swings the ball to O3 on the wing', 'best', [['next_pass', 'O4', 'O3']], 'Yes. The ball keeps moving; the defense must rotate again.', ghost=['pass', 'O4', 'O3']),
       opt('shot', 'O4 shoots over the closeout', 'wrong', [['next_shot', 'O4']], 'He swings it.', ghost=['shot', 'O4']),
       opt('drive', 'O4 drives baseline', 'wrong', [['next_layup', 'O4']], 'He swings it.', ghost=['drive', 'O4'])],
   'explanation': 'After the first rotation the swing pass tests the next one: the defense rotates up and talks.'})
