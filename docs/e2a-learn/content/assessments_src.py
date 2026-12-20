"""E2A Learn assessments (source). `from_lessons` copies quiz items from the lessons (by index, 0-4); `new` items are
written for the assessment and grounded in the cited master (`source`). content_build.py balances the position of the
correct option (it reorders options only) and refuses any situation used twice across all assessments."""

N = lambda source, situation, options, answer, why: dict(source=source, situation=situation, options=options,
                                                         answer=answer, why=why)

ASSESSMENTS = [
    dict(id='A-SPACING-1', title='Spacing and drive-kick', level='Foundation', pass_mark=0.7,
         concepts=['spacing-drive-kick', 'attack-closeouts'],
         from_lessons=[('E2AL-007', [0, 1, 2, 3, 4]), ('E2AL-020', [0, 1])],
         new=[N('E2AL-007', 'Four-out, one-in. Your big stands in the middle of the lane while the guard drives.',
                ['Fine: he is close to the rim for a dump-off', 'Wrong: he moves to the dunker spot and keeps the '
                 'driving lane open', 'Wrong: he should step out to the three-point line'], 1,
                'In four-out, one-in the big at the dunker spot occupies the rim protector without blocking the '
                'driving lane; in the middle he blocks his own driver.')]),
    dict(id='A-CLOSEOUTS-1', title='Closeouts: defending and attacking them', level='Beginner', pass_mark=0.7,
         concepts=['closeouts', 'attack-closeouts'],
         from_lessons=[('E2AL-016', [0, 1, 2, 3, 4]), ('E2AL-020', [2, 3])],
         new=[N('E2AL-038', 'In transition the help stops the drive and the ball is kicked to the corner. You are the '
                'next defender.', ['Sprint and jump at the shooter to block the shot', 'Sprint, then short steps with '
                'a high hand, under control', 'Stay in the paint: the drive is still the bigger threat'], 1,
                'The master: the help stops the drive, the next defender closes out with short steps, a high hand, '
                'under control, so there is no easy three and no blow-by.')]),
    dict(id='A-HELP-1', title='Help defense and rotations', level='Intermediate', pass_mark=0.7,
         concepts=['help-rotation', 'low-man'],
         from_lessons=[('E2AL-009', [0, 1, 2, 3, 4]), ('E2AL-028', [0])],
         new=[N('E2AL-009', 'A middle drive beats the gap help and gets deep into the paint. You are the low man.',
                ['Stay home with your man in the corner', 'Step up and protect the rim while the weak side rotates '
                 'down behind you', 'Foul the driver before he reaches the paint'], 1,
                'When the drive beats the gap help and gets deep, the low man protects the rim and the weak side '
                'rotates down behind him; the kick-out then goes to the weak side.'),
              N('E2AL-009', 'Off the ball you hear the call "ball, you, man". Where should you be?',
                ['Between the ball and your man, closer to the ball and between him and the basket, seeing both',
                 'Face-guarding your man with your back to the ball', 'Right next to your man so he cannot catch'], 0,
                'Ball-you-man: closer to the ball than your man, between him and the basket, one hand to the ball and '
                'one to your man, so you can help and still recover.')]),
    dict(id='A-TRANSITION-1', title='Transition defense', level='Intermediate', pass_mark=0.7,
         concepts=['transition-defense'],
         from_lessons=[('E2AL-038', [0, 1, 2, 3, 4])],
         new=[N('E2AL-038', 'Three on two. The ball reaches the free-throw line. You are the top defender of the tandem.',
                ['Stop the ball at the free-throw line', 'Run back to the rim next to your partner', 'Trap the ball '
                 'with the bottom defender'], 0,
                'In the tandem one defender is on top and one at the basket: the top defender stops the ball at the '
                'free-throw line, the bottom one protects the rim.'),
              N('E2AL-038', 'Three on two: the top defender stopped the ball and it is passed to the wing. You are the '
                'bottom defender.', ['Stay under the basket', 'Take the ball on the wing while the top defender drops '
                 'to the basket', 'Chase the passer back to the top'], 1,
                'On the pass to the wing the bottom defender takes the ball and the top defender drops to the basket; '
                'they talk on every pass and delay until the trailers arrive.'),
              N('E2AL-038', 'After a turnover you are a trailing defender. How do you run back?',
                ['Straight lanes to the paint, looking over your shoulder for the open attacker nearest the basket',
                 'Across the court to find your own man', 'Toward the ball to help trap it'], 0,
                'Trailing defenders sprint in straight lanes to the paint, not to the ball, find who has no defender '
                'and is closest to the basket, and match up; running across to find your man leaves someone open.')]),
    dict(id='A-OFFBALL-1', title='Off-ball movement and the Iverson cut', level='Beginner', pass_mark=0.7,
         concepts=['off-ball-cuts', 'iverson-cut'],
         from_lessons=[('E2AL-015', [0, 1, 2, 3, 4]), ('E2AL-041', [0, 1, 2])], new=[]),
    dict(id='A-SCREENS-OFF-1', title='Using off-ball screens: stagger and elevator', level='Intermediate',
         pass_mark=0.7, concepts=['off-ball-screens-offense', 'stagger-screen', 'elevator-screen'],
         from_lessons=[('E2AL-030', [0, 1, 2, 3]), ('E2AL-037', [0, 1, 2, 3])], new=[]),
    dict(id='A-SCREEN-DEF-1', title='Defending off-ball screens, denial and top lock', level='Intermediate',
         pass_mark=0.7, concepts=['off-ball-screen-defense', 'denial-top-lock'],
         from_lessons=[('E2AL-022', [0, 1, 2, 3, 4]), ('E2AL-048', [0, 1, 2])], new=[]),
    dict(id='A-PNR-OFF-1', title='Pick and roll offense: Spain and short roll', level='Advanced', pass_mark=0.7,
         concepts=['spain-pnr', 'short-roll', 'pnr-offense-reads'],
         from_lessons=[('E2AL-003', [0, 1, 2, 3]), ('E2AL-034', [0, 1, 2, 3])], new=[]),
    dict(id='A-PNR-DEF-1', title='Pick and roll defense', level='Advanced', pass_mark=0.7,
         concepts=['pnr-coverages', 'low-man'],
         from_lessons=[('E2AL-004', [0, 1, 2, 3, 4]), ('E2AL-044', [0, 1, 2])], new=[]),
    dict(id='A-DHO-1', title='The dribble handoff: offense and defense', level='Intermediate', pass_mark=0.7,
         concepts=['dho', 'pnr-coverages'],
         from_lessons=[('E2AL-047', [0, 1, 2, 3]), ('E2AL-056', [0, 1, 2, 3])], new=[]),
    dict(id='A-HORNS-HAMMER-1', title='Horns and the Hammer action', level='Intermediate', pass_mark=0.7,
         concepts=['horns', 'hammer-action'],
         from_lessons=[('E2AL-050', [0, 1, 2, 3]), ('E2AL-021', [0, 1, 2, 3])], new=[]),
    dict(id='A-POST-DEF-1', title='Post defense, scram and mismatches', level='Intermediate', pass_mark=0.7,
         concepts=['post-defense', 'scram-switch'],
         from_lessons=[('E2AL-028', [1, 2, 3, 4]), ('E2AL-060', [0, 1, 2, 3])], new=[]),
    dict(id='A-ZONE-23-1', title='The 2-3 zone: defending and attacking it', level='Intermediate', pass_mark=0.7,
         concepts=['zone-2-3', 'zone-defense-principles', 'zone-attack-principles'],
         from_lessons=[('E2AL-001', [0, 1, 2, 3]), ('E2AL-002', [0, 1, 2, 3])], new=[]),
    dict(id='A-ZONE-32-122-1', title='Attacking the 3-2 and 1-2-2 zones', level='Intermediate', pass_mark=0.7,
         concepts=['zone-3-2', 'zone-1-2-2', 'zone-attack-principles'],
         from_lessons=[('E2AL-008', [0, 1, 2, 3]), ('E2AL-051', [0, 1, 2, 3])], new=[]),
    dict(id='A-ZONE-131-1', title='The 1-3-1 zone: defending and attacking it', level='Intermediate', pass_mark=0.7,
         concepts=['zone-1-3-1'],
         from_lessons=[('E2AL-013', [0, 1, 2, 3]), ('E2AL-014', [0, 1, 2, 3])], new=[]),
    dict(id='A-ZONE-ADV-1', title='Matchup zones and screening against zones', level='Advanced', pass_mark=0.7,
         concepts=['matchup-zone', 'screening-vs-zone', 'zone-attack-principles'],
         from_lessons=[('E2AL-023', [0, 1, 2, 3]), ('E2AL-029', [0, 1, 2, 3])], new=[]),
    dict(id='A-PRESS-DEF-1', title='The diamond press', level='Advanced', pass_mark=0.7,
         concepts=['press-diamond', 'press-traps-rotations'],
         from_lessons=[('E2AL-005', [0, 1, 2, 3, 4])],
         new=[N('E2AL-005', 'Diamond press. You are D4, the middle interceptor, and you see a chance to jump a pass on '
                'the sideline.', ['Gamble for the steal', 'Protect the middle first: read the passer, never leave the '
                'middle to gamble', 'Leave the middle and join the trap'], 1,
                'The master: D4 protects the middle first, reads the passer and never leaves the middle to gamble; an '
                'empty middle breaks the press.'),
              N('E2AL-005', 'The offense has crossed half court and controls the ball in its frontcourt near the line. '
                'Why is this a good trapping area?', ['The half-court line acts like an extra defender: they cannot '
                'send the ball back and touch it first', 'The shot clock resets after crossing', 'Referees allow more '
                'contact near half court'], 0,
                'Under the backcourt rule cited in the master (FIBA Art. 30), once the offense controls the ball in '
                'its frontcourt it cannot send it back and be first to touch it, so the line becomes a defender.'),
              N('E2AL-005', 'The ball is passed up the sideline after the first trap. D4 has no angle for a second trap.',
                ['Trap anyway, the ball is on the sideline', 'D4 contains and the press drops back', 'D4 runs to the '
                 'middle and leaves the ball alone'], 1,
                'A second trap near half court needs D4\'s angle and D1 covering the middle; without the angle D4 '
                'contains and the press drops back.')]),
    dict(id='A-PRESS-BREAK-1', title='Breaking zone presses', level='Intermediate', pass_mark=0.7,
         concepts=['press-break-principles', 'trap-escape'],
         from_lessons=[('E2AL-006', [0, 1, 2, 3]), ('E2AL-011', [0, 1, 2, 3])], new=[]),
    dict(id='A-PRESSURE-1', title='Beating man pressure and half-court traps', level='Foundation', pass_mark=0.7,
         concepts=['ball-protection', 'trap-escape'],
         from_lessons=[('E2AL-019', [0, 1, 2, 3]), ('E2AL-036', [0, 1, 2, 3])], new=[]),
    dict(id='A-ADVANCED-COACH-1', title='Coaching decisions: choosing the defense', level='Advanced', pass_mark=0.7,
         concepts=['pnr-coverages', 'spain-pnr', 'press-diamond', 'zone-1-3-1', 'matchup-zone', 'scram-switch'],
         from_lessons=[],
         new=[N('E2AL-004', 'The opponent has one dominant creator surrounded by weaker decision-makers. Which '
                'pick and roll coverage is the master\'s starting point?', ['Drop, and keep the paint full', 'Blitz '
                'him, and be ready for four against three', 'Ice every ball screen'], 1,
                'Chapter eight of the master: one dominant creator with weaker decision-makers, blitz him and be '
                'ready for four against three behind the trap.'),
              N('E2AL-004', 'Your lineup is versatile, with similar sizes. Which coverage does the master suggest, and '
                'with what care?', ['Switch, and protect the weakest defender', 'Blitz, and leave the corner open',
                'Drop, and keep the big deep'], 0,
                'A versatile lineup can switch to keep constant pressure; the master adds: protect the weakest '
                'defender, because the price of the switch is mismatches.'),
              N('E2AL-004', 'You play deep drop coverage against a screener who pops and shoots well. What goes wrong?',
                ['The big is too deep to close out on the popper', 'The roller is free at the rim', 'The ball '
                 'handler can no longer drive'], 0,
                'Drop gives up space: if the screener pops, the big is too deep to close out. Against a shooter the '
                'big must play higher.'),
              N('E2AL-005', 'When does the master recommend using the diamond press?', ['On every possession, whatever '
                'the score', 'After made baskets and dead balls, against weak ball handlers or poor spacing, or to '
                'change the tempo', 'Only after missed shots, in transition'], 1,
                'The master: use it after made baskets and dead balls, against weak ball handlers or poor spacing, to '
                'raise the tempo, break a rhythm or come back. It is a tool, not an answer to every game.'),
              N('E2AL-013', 'You are considering the 1-3-1 zone. Which price does the master name?',
                ['Defensive rebounding: after a trap, defenders are out of position', 'It cannot pressure the ball',
                 'It leaves the high post without a defender'], 0,
                'Chapter nine: rebounding is the price of the 1-3-1, because after a trap the defenders are out of '
                'position; find the most dangerous rebounder and make contact first.'),
              N('E2AL-023', 'Against a one-guard front a traditional 2-3 leaves open gaps on the wings. How does the '
                'matchup zone answer?', ['It keeps two up and three down', 'It changes shape: one defender on the '
                'point and one on each wing', 'It switches to full-court man-to-man'], 1,
                'The matchup changes its shape to match the set: one defender on the point and one on each wing, so '
                'there are no easy gaps.'),
              N('E2AL-044', 'Defending the Spain pick and roll, the sizes of the players involved are similar. Which '
                'option does the master point to?', ['Switch the back screen', 'Leave the back screener open to protect '
                'the rim', 'Drop with the smallest player as the deepest defender'], 0,
                'Chapter ten: switch the back screen when sizes are similar; drop needs a rim protector against a '
                'weak pull-up shooter, and hedge or blitz needs sharp rotations.'),
              N('E2AL-060', 'After a switch your big is on a guard far from the basket, and the help sits in the gap. '
                'What does the master suggest?', ['Scram during the drive', 'Stay: give a cushion, help in the gap, the '
                'drive meets a wall', 'Double-team the guard at half court'], 1,
                'Sometimes the best answer is to stay: a manageable mismatch far from the basket is defended with a '
                'cushion and gap help, giving a contested jump shot instead of a new problem.')]),
]
