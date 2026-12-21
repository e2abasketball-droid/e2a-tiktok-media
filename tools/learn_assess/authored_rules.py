"""Rule questions (FIBA Official Basketball Rules 2024; NBA differences noted where relevant).

Written by the V005 assess agent from the rulebook structure (article numbers of the FIBA 2024 Official Basketball Rules).
The rulebook text could NOT be fetched live in this container: every rule item is COACH_REVIEW (a referee or coach checks
the wording against the official text) unless an E2A master says the same thing in its narration, which the build looks up
(`narr`: episode + phrase). NBA notes are general and also need review.

Fields: id, level, difficulty, type, stem, context, options [(text, correct, why)], explanation, rule (FIBA article),
nba (difference or ''), concepts (PROPOSED rules-* ids), lessons (episodes that mention the rule), narr (episode, phrase) or
None, spots (diagram items: [(label, x, y)]) and geom (machine check of a diagram answer).
"""

R = []


def item(**k):
    R.append(k)


# ------------------------------------------------------------------------------------------------ L1 Foundation
item(id='Q-RULE-quarter-length', level='L1', difficulty=1, type='mcq', concepts=['rules-game-court'], lessons=[],
     stem='In a FIBA game, how long is each quarter?', context='Senior FIBA competition (the E2A Learn reference rulebook).',
     options=[('8 minutes', False, 'No. That is not a FIBA period length.'),
              ('10 minutes', True, 'Yes. Four quarters of 10 minutes; each overtime is 5 minutes.'),
              ('12 minutes', False, 'No. 12-minute quarters are the NBA, not FIBA.'),
              ('20 minutes', False, 'No. 20-minute halves are used in some other competitions, not FIBA quarters.')],
     explanation='FIBA: 4 x 10 minutes, overtime 5 minutes.', rule='FIBA 2024 Art. 8 (Playing time, tied score and overtime)',
     nba='NBA: 4 x 12 minutes, overtime 5 minutes.', narr=None)
item(id='Q-RULE-three-point-distance', level='L1', difficulty=1, type='mcq', concepts=['rules-game-court'], lessons=[],
     stem='How far from the centre of the basket is the FIBA three-point line at the top of the arc?', context='',
     options=[('6.25 m', False, 'No. 6.25 m was the old FIBA line (before 2010).'),
              ('6.75 m', True, 'Yes. 6.75 m on the arc; 6.60 m in the corners, where the line runs parallel to the sideline.'),
              ('7.24 m', False, 'No. 7.24 m (23 ft 9 in) is the NBA arc.'),
              ('5.80 m', False, 'No. 5.80 m is the distance from the endline to the free-throw line.')],
     explanation='FIBA three-point line: 6.75 m (6.60 m in the corners).', rule='FIBA 2024 Art. 2 (Court) - three-point field goal area',
     nba='NBA: 7.24 m on the arc, 6.71 m in the corners.', narr=None)
item(id='Q-RULE-shot-value-spots', level='L1', difficulty=2, type='multi', concepts=['rules-game-court'], lessons=[],
     stem='A player releases a jump shot from each marked spot (his feet last touched the floor there). Select EVERY spot where a made shot counts 3 points.',
     context='Spots are drawn to scale on a FIBA half court. None of them is on the line itself.',
     spots=[('A', -7.05, 1.0), ('B', 4.3, 5.4), ('C', 0.0, 9.2), ('D', 1.0, 3.5)],
     geom='three_point',
     options=[('Spot A - left corner, outside the line', True, 'Yes. In the corner the line is 6.60 m from the basket; A is beyond it.'),
              ('Spot B - right wing, inside the arc', False, 'No. B is about 5.8 m from the basket, inside the 6.75 m arc: 2 points.'),
              ('Spot C - top, behind the arc', True, 'Yes. C is about 7.6 m from the basket, behind the arc: 3 points.'),
              ('Spot D - in the paint', False, 'No. D is close to the basket: 2 points.')],
     explanation='The value depends on where the shooter\'s feet last touched the floor before the release, not where he lands.',
     rule='FIBA 2024 Art. 16 (Goal: when made and its value) and Art. 2 (three-point field goal area)', nba='Same principle in the NBA (different line distances).', narr=None)
item(id='Q-RULE-foot-on-line', level='L1', difficulty=1, type='mcq', concepts=['rules-game-court'], lessons=[],
     stem='A shooter\'s toe is touching the three-point line when he jumps and releases the shot. It goes in. How many points?',
     context='',
     options=[('2 points', True, 'Yes. The three-point line belongs to the two-point area.'),
              ('3 points', False, 'No. To score 3 his feet must be completely behind the line.'),
              ('3 points if he lands behind the line', False, 'No. Where he lands does not matter; where he took off does.')],
     explanation='The line is part of the two-point field goal area.', rule='FIBA 2024 Art. 2 and Art. 16', nba='Same in the NBA.', narr=None)
item(id='Q-RULE-five-fouls', level='L1', difficulty=1, type='mcq', concepts=['rules-fouls'], lessons=[],
     stem='How many personal fouls (counting technical and unsportsmanlike fouls) take a player out of a FIBA game?', context='',
     options=[('4', False, 'No. Four fouls is the team-foul limit per quarter before the penalty, not the player limit.'),
              ('5', True, 'Yes. A player with 5 fouls must leave the game.'),
              ('6', False, 'No. Six is the NBA limit.')],
     explanation='FIBA: five fouls and the player is out of the game.', rule='FIBA 2024 Art. 40 (Five fouls by a player)',
     nba='NBA: six personal fouls.', narr=None)
item(id='Q-RULE-pivot-travel', level='L1', difficulty=2, type='decision', concepts=['rules-violations'], lessons=['E2AL-036'],
     stem='A player catches the ball standing still, establishes his left foot as the pivot, lifts the left foot and only then starts his dribble. Call?',
     context='',
     options=[('Legal: the dribble started', False, 'No. Starting a dribble, the ball must leave the hand before the pivot foot is lifted.'),
              ('Travelling', True, 'Yes. Lifting the pivot foot before the ball leaves the hand to start a dribble is travelling.'),
              ('Double dribble', False, 'No. He had not dribbled before, so it cannot be a double dribble.')],
     explanation='Starting a dribble: release the ball before the pivot foot leaves the floor.',
     rule='FIBA 2024 Art. 25 (Travelling)', nba='Same principle in the NBA.', narr=('E2AL-036', 'pivot foot'))
item(id='Q-RULE-double-dribble', level='L1', difficulty=1, type='decision', concepts=['rules-violations'], lessons=[],
     stem='A player dribbles, catches the ball with both hands, fakes a pass and starts dribbling again. Nobody else touched the ball. Call?',
     context='',
     options=[('Legal: he never lost control of the ball', False, 'No. His dribble ended when he caught the ball with both hands.'),
              ('Double dribble (illegal dribble)', True, 'Yes. After a dribble ends he cannot dribble again unless he lost control by a shot, a touch by an opponent, or a pass or fumble touched by another player.'),
              ('Travelling: he moved his feet while holding it', False, 'No. The violation is about the second dribble, not his feet.')],
     explanation='One dribble per possession of the ball: a second dribble after holding it is a violation.',
     rule='FIBA 2024 Art. 24 (Dribbling)', nba='Same in the NBA.', narr=None)
item(id='Q-RULE-backcourt-pass', level='L1', difficulty=2, type='decision', concepts=['rules-violations'], lessons=['E2AL-036', 'E2AL-049'],
     stem='The offense controls the ball in its frontcourt. O1 passes back over the centre line and O2, standing in the backcourt, catches it. Call?',
     context='Nobody else touched the ball.',
     options=[('Legal: O2 is a teammate', False, 'No. His team caused the ball to go back and was the first to touch it in the backcourt.'),
              ('Backcourt violation', True, 'Yes. A team in control in its frontcourt cannot send the ball to the backcourt and be first to touch it there.'),
              ('Legal if it was a bounce pass', False, 'No. The type of pass does not matter.')],
     explanation='Once the team controls the ball in the frontcourt, the centre line works like an extra defender.',
     rule='FIBA 2024 Art. 30 (Ball returned to the backcourt)', nba='Same principle in the NBA.', narr=('E2AL-036', 'you cannot take it back'))
item(id='Q-RULE-centre-line', level='L1', difficulty=2, type='decision', concepts=['rules-violations'], lessons=['E2AL-036'],
     stem='A dribbler has crossed into the frontcourt. Retreating from a trap, he steps on the centre line with the ball. Call?', context='',
     options=[('Legal: the line is neutral', False, 'No. The centre line belongs to the backcourt.'),
              ('Backcourt violation', True, 'Yes. The centre line is part of the backcourt: stepping on it with the ball returns it to the backcourt.'),
              ('Legal while he keeps dribbling', False, 'No. Dribbling does not change where the ball is.')],
     explanation='Retreat-dribble out of a trap, but stay inside the frontcourt lines.', rule='FIBA 2024 Art. 30 and Art. 2 (centre line)',
     nba='Same in the NBA.', narr=('E2AL-036', 'The center line belongs to the backcourt'))
item(id='Q-RULE-eight-seconds', level='L1', difficulty=1, type='mcq', concepts=['rules-violations'], lessons=['E2AL-049', 'E2AL-054'],
     stem='After gaining control in the backcourt, how long does a team have to bring the ball into its frontcourt?', context='',
     options=[('5 seconds', False, 'No. Five seconds is the throw-in limit and the closely-guarded limit.'),
              ('8 seconds', True, 'Yes. Eight seconds to reach the frontcourt.'),
              ('10 seconds', False, 'No. Ten seconds was the old FIBA rule and is still used in some other rulebooks.'),
              ('24 seconds', False, 'No. 24 seconds is the shot clock.')],
     explanation='Eight seconds to cross into the frontcourt.', rule='FIBA 2024 Art. 28 (8 seconds)', nba='NBA: also 8 seconds.',
     narr=('E2AL-049', 'Eight seconds to reach the frontcourt'))
item(id='Q-RULE-throw-in-five', level='L1', difficulty=1, type='mcq', concepts=['rules-violations'], lessons=['E2AL-055'],
     stem='On a throw-in, how long does the thrower have to release the ball once it is at his disposal?', context='',
     options=[('3 seconds', False, 'No. Three seconds is the restricted-area limit.'),
              ('5 seconds', True, 'Yes. Five seconds, or it is a throw-in violation.'),
              ('8 seconds', False, 'No. Eight seconds is the backcourt limit.')],
     explanation='Throw-in: release within 5 seconds.', rule='FIBA 2024 Art. 17 (Throw-in)', nba='NBA: also 5 seconds.', narr=None)
# ------------------------------------------------------------------------------------------------ L2 Intermediate
item(id='Q-RULE-eight-from-touch', level='L2', difficulty=2, type='decision', concepts=['rules-violations'], lessons=['E2AL-006', 'E2AL-011'],
     stem='The inbound pass is in the air for two seconds before a teammate touches it in the backcourt. When does the 8-second count start?',
     context='Throw-in from the endline in the backcourt.',
     options=[('When the thrower has the ball', False, 'No. The count is for team control on the court.'),
              ('When the inbound pass is first touched on the court', True, 'Yes. The count starts when the ball touches (or is legally touched by) a player on the court.'),
              ('When the ball crosses the free-throw line', False, 'No. There is no such trigger.')],
     explanation='The eight seconds start from the touch of the inbound pass.', rule='FIBA 2024 Art. 28 (8 seconds) and Art. 17',
     nba='Similar in the NBA.', narr=('E2AL-006', 'counted from the touch of the inbound pass'))
item(id='Q-RULE-closely-guarded', level='L2', difficulty=2, type='decision', concepts=['rules-violations'], lessons=['E2AL-045'],
     stem='A player is HOLDING the ball (not dribbling) on the court and an opponent guards him actively within 1 m. How long can he hold it?',
     context='',
     options=[('3 seconds', False, 'No. Three seconds is the restricted-area rule.'),
              ('5 seconds, then he must pass, shoot or dribble', True, 'Yes. A closely guarded player holding the ball must pass, shoot or dribble within 5 seconds.'),
              ('No limit while the shot clock runs', False, 'No. The closely-guarded rule applies whatever the shot clock shows.')],
     explanation='Closely guarded = active guarding within 1 m; 5 seconds to get rid of it.', rule='FIBA 2024 Art. 27 (Closely guarded player)',
     nba='The NBA uses different 5-second rules (check the NBA rulebook).', narr=('E2AL-045', 'five for a closely guarded player holding'))
item(id='Q-RULE-three-sec-shot', level='L2', difficulty=3, type='decision', concepts=['rules-violations'], lessons=[],
     stem='O5 has been in the restricted area for 2.5 seconds when O1 releases a jump shot. The ball is in the air and O5 is still in the lane at 3.5 seconds. Call?',
     context='',
     options=[('3-second violation', False, 'No. During a shot that has left the shooter\'s hand his team is no longer in control, so there is no 3-second count.'),
              ('No violation', True, 'Yes. The 3-second rule applies only while his team controls a live ball in the frontcourt; the release of the shot ends that control.'),
              ('Violation only if the shot misses', False, 'No. The result of the shot does not matter.')],
     explanation='No team control while the ball is in the air on a shot: no 3-second count.', rule='FIBA 2024 Art. 26 (3 seconds) and Art. 14 (control of the ball)',
     nba='The NBA also has offensive 3 seconds (plus a defensive 3-second rule that FIBA does not have).', narr=None)
item(id='Q-RULE-timeouts', level='L2', difficulty=2, type='mcq', concepts=['rules-game-court'], lessons=[],
     stem='How many time-outs may a FIBA team take in the second half?', context='Regular second half, no overtime yet.',
     options=[('2, at any moment of the half', False, 'No. Two is the first-half allowance.'),
              ('3, with no more than 2 when the game clock shows 2:00 or less in the fourth quarter', True, 'Yes. Three in the second half, at most two of them in the last two minutes of the fourth quarter.'),
              ('As many as they want while the clock is stopped', False, 'No. Time-outs are limited.'),
              ('5, at any moment of the half', False, 'No. That is not the FIBA allowance.')],
     explanation='FIBA: 2 time-outs in the first half, 3 in the second half (max 2 in the last 2:00 of Q4), 1 per overtime.',
     rule='FIBA 2024 Art. 18 (Time-out)', nba='The NBA has a different time-out system (more time-outs per game).', narr=None)
item(id='Q-RULE-team-fouls', level='L2', difficulty=2, type='decision', concepts=['rules-fouls'], lessons=[],
     stem='It is the 5th team foul of the defense in this quarter: a holding foul away from the ball, not on a shooter. What happens?', context='',
     options=[('Throw-in for the offense', False, 'No. That was the penalty up to the 4th team foul.'),
              ('Two free throws for the fouled player', True, 'Yes. From the 5th team foul in a quarter, personal fouls (not on a shooter) are penalised with 2 free throws.'),
              ('One-and-one', False, 'No. FIBA has no one-and-one.')],
     explanation='After 4 team fouls in a quarter the team is in the penalty situation.', rule='FIBA 2024 Art. 41 (Team fouls: penalty)',
     nba='NBA: also from the 5th team foul in a quarter, plus a special rule in the last 2 minutes.', narr=None)
item(id='Q-RULE-offensive-rebound-14', level='L2', difficulty=3, type='decision', concepts=['rules-shot-clock'], lessons=[],
     stem='A shot hits the ring and the SAME team grabs the offensive rebound. What does the shot clock show?', context='',
     options=[('It continues from where it was', False, 'No. The touch of the ring resets it.'),
              ('14 seconds', True, 'Yes. Ball touched the ring and the team that had control before the shot regains it: 14 seconds.'),
              ('24 seconds', False, 'No. 24 is for the other team gaining control.')],
     explanation='Offensive rebound after the ball touched the ring: 14 seconds.', rule='FIBA 2024 Art. 29 (Shot clock)',
     nba='NBA: also 14 seconds on an offensive rebound.', narr=None)
item(id='Q-RULE-defensive-rebound-24', level='L2', difficulty=2, type='decision', concepts=['rules-shot-clock'], lessons=[],
     stem='A shot hits the ring and the DEFENSE gets the rebound. What does their shot clock show?', context='',
     options=[('14 seconds', False, 'No. 14 is for the shooting team regaining control.'),
              ('24 seconds', True, 'Yes. A new team control: 24 seconds.'),
              ('Whatever was left on the clock', False, 'No. A change of control always gives a new period.')],
     explanation='New team control: new 24 seconds.', rule='FIBA 2024 Art. 29 (Shot clock)', nba='Same in the NBA.', narr=None)
item(id='Q-RULE-goaltending', level='L2', difficulty=2, type='decision', concepts=['rules-contact'], lessons=[],
     stem='A defender blocks a two-point shot while the ball is on its downward flight, completely above the level of the ring. Call?', context='',
     options=[('Good block, play on', False, 'No. Touching the ball on its way down to the basket is goaltending.'),
              ('Goaltending: 2 points awarded', True, 'Yes. Goaltending by the defense: the shot counts.'),
              ('Jump ball', False, 'No. There is no held ball here.')],
     explanation='Downward flight, above the ring: no touch allowed.', rule='FIBA 2024 Art. 31 (Goaltending and interference)',
     nba='Same principle in the NBA (details on touching the ball near the ring differ).', narr=None)
item(id='Q-RULE-charge-ball-handler', level='L2', difficulty=3, type='decision', concepts=['rules-contact'], lessons=['E2AL-016'],
     stem='The defender has both feet on the floor, faces the dribbler and is set in his path before the dribbler\'s torso arrives. The dribbler runs into his chest outside the no-charge semicircle. Call?',
     context='The defender did not move into the dribbler at the moment of contact.',
     options=[('Blocking foul on the defender', False, 'No. He had a legal guarding position before the contact.'),
              ('Charging foul on the dribbler', True, 'Yes. Legal guarding position, contact in the torso: the dribbler is responsible.'),
              ('No call: incidental contact', False, 'No. The dribbler ran through a set defender; that is not incidental.')],
     explanation='Against the ball handler, time and distance do not apply: a legal guarding position taken first is enough.',
     rule='FIBA 2024 Art. 33 (Contact: general principles) - legal guarding position', nba='Similar block/charge principle in the NBA.', narr=None)
item(id='Q-RULE-no-charge-semicircle', level='L2', difficulty=3, type='decision', concepts=['rules-contact'], lessons=['E2AL-009'],
     stem='A driver goes to the rim and runs into a help defender standing with both feet inside the no-charge semicircle under the basket. No illegal use of arms or legs by the driver. Call?',
     context='',
     options=[('Charging foul on the driver', False, 'No. Inside the semicircle a charge cannot be called in this situation.'),
              ('No offensive foul (the charge cannot be called here)', True, 'Yes. The no-charge semicircle protects the driver unless he uses his hands, arms, legs or body illegally.'),
              ('Jump ball', False, 'No.')],
     explanation='Help early, outside the semicircle (the low man meets the ball before the restricted area).',
     rule='FIBA 2024 Art. 33 (no-charge semicircle areas, radius 1.25 m)', nba='NBA: restricted-area arc of 4 ft (1.22 m), same idea.',
     narr=None)
item(id='Q-RULE-alternating', level='L2', difficulty=2, type='mcq', concepts=['rules-game-court'], lessons=[],
     stem='Two opponents hold the ball firmly at the same time in the second quarter (held ball). How is play restarted in FIBA?', context='',
     options=[('Jump ball at the centre circle', False, 'No. The only jump ball is the one that starts the game.'),
              ('Throw-in for the team shown by the alternating-possession arrow', True, 'Yes. All later jump-ball situations use the alternating possession.'),
              ('Throw-in for the defense', False, 'No.')],
     explanation='FIBA uses alternating possession after the opening jump.', rule='FIBA 2024 Art. 12 (Jump ball and alternating possession)',
     nba='NBA: a jump ball between the two players.', narr=None)
item(id='Q-RULE-free-throw-time', level='L2', difficulty=2, type='mcq', concepts=['rules-violations'], lessons=[],
     stem='How long does a free-throw shooter have to release the ball once the referee gives it to him?', context='',
     options=[('5 seconds', True, 'Yes. Five seconds in FIBA.'), ('10 seconds', False, 'No. Ten seconds is the NBA limit.'),
              ('No limit', False, 'No.')],
     explanation='FIBA: 5 seconds for each free throw.', rule='FIBA 2024 Art. 43 (Free throws)', nba='NBA: 10 seconds.', narr=None)
item(id='Q-RULE-endline-run', level='L2', difficulty=2, type='decision', concepts=['rules-violations'], lessons=['E2AL-019'],
     stem='After a made basket, the inbounder runs along the endline and passes to a teammate who is also behind the endline. Legal?', context='',
     options=[('Legal', True, 'Yes. After a made basket the thrower may move along the endline and pass to a teammate behind it.'),
              ('Violation: the thrower cannot move', False, 'No. That restriction is for throw-ins at a designated spot, not after a made basket.'),
              ('Violation: the ball must enter the court first', False, 'No. The pass between two players behind the endline is allowed here.')],
     explanation='After a made field goal (or last free throw) the endline throw-in allows movement and a pass along the line.',
     rule='FIBA 2024 Art. 17 (Throw-in)', nba='Same in the NBA.', narr=None)
item(id='Q-RULE-deflected-backcourt', level='L2', difficulty=3, type='decision', concepts=['rules-violations'], lessons=['E2AL-036'],
     stem='The offense has the ball in its frontcourt. A defender deflects a pass and the ball rolls into the backcourt, where an attacker picks it up. Call?',
     context='',
     options=[('Backcourt violation', False, 'No. The defense, not the offense, caused the ball to go to the backcourt.'),
              ('Legal: play on', True, 'Yes. The violation needs the team in control to be last to touch it in the frontcourt and first to touch it in the backcourt.'),
              ('Throw-in for the defense', False, 'No.')],
     explanation='Last touched by the defense in the frontcourt: no backcourt violation.', rule='FIBA 2024 Art. 30',
     nba='Same principle in the NBA.', narr=None)
# ------------------------------------------------------------------------------------------------ L3 Advanced
item(id='Q-RULE-frontcourt-foul-14', level='L3', difficulty=4, type='multi', concepts=['rules-shot-clock'], lessons=[],
     stem='Defensive foul in the offense\'s FRONTCOURT, no free throws: the offense keeps the ball with a throw-in. Select EVERY correct shot clock outcome.',
     context='The game is stopped for the foul (not because the ball went out of bounds).',
     options=[('18 s left before the foul: it continues from 18 s', True, 'Yes. 14 s or more: the shot clock is not reset.'),
              ('10 s left before the foul: it is reset to 14 s', True, 'Yes. 13 s or less: reset to 14 s.'),
              ('10 s left before the foul: it is reset to 24 s', False, 'No. 24 s is for a foul in the backcourt (or a change of control).'),
              ('18 s left before the foul: it is reset to 24 s', False, 'No. In the frontcourt it never goes back to 24 s for the same team.')],
     explanation='Frontcourt foul or violation by the defense: 14 or more continues, 13 or less goes to 14.',
     rule='FIBA 2024 Art. 29 (Shot clock)', nba='NBA: similar 14-second reset after a defensive foul (details differ).', narr=None)
item(id='Q-RULE-out-of-bounds-clock', level='L3', difficulty=4, type='decision', concepts=['rules-shot-clock'], lessons=[],
     stem='The offense has 9 seconds on the shot clock. A defender deflects the ball out of bounds in the offense\'s frontcourt. Throw-in for the offense. Shot clock?',
     context='No foul, no violation other than the ball going out.',
     options=[('Reset to 14 s', False, 'No. The 14-second rule covers fouls and violations by the defense, explicitly not the ball going out of bounds.'),
              ('Continues from 9 s', True, 'Yes. Ball out of bounds with the same team keeping it: the shot clock is not reset.'),
              ('Reset to 24 s', False, 'No. Same team, no new control.')],
     explanation='A deflection out of bounds keeps the remaining time.', rule='FIBA 2024 Art. 29 (Shot clock)', nba='Similar in the NBA, except kicked-ball rules.', narr=None)
item(id='Q-RULE-last2-frontcourt-throwin', level='L3', difficulty=5, type='decision', concepts=['rules-shot-clock', 'rules-game-court'], lessons=[],
     stem='1:20 left in the fourth quarter. Team A has the ball in its backcourt with 20 s on the shot clock and calls a time-out. The coach chooses the throw-in from the frontcourt throw-in line. Shot clock?',
     context='',
     options=[('20 s', False, 'No. With 14 s or more the clock goes down to 14 s for a frontcourt throw-in.'),
              ('14 s', True, 'Yes. Frontcourt throw-in line in the last 2 minutes: 14 s or more becomes 14 s; 13 s or less continues.'),
              ('24 s', False, 'No. The team keeps the same possession.')],
     explanation='The frontcourt option saves time on the court but costs shot clock time.', rule='FIBA 2024 Art. 17 (Throw-in) and Art. 29 (Shot clock)',
     nba='NBA: a similar advance-the-ball rule after a time-out in the last 2 minutes; shot clock rules differ.', narr=None)
item(id='Q-RULE-unsportsmanlike-transition', level='L3', difficulty=4, type='decision', concepts=['rules-fouls'], lessons=['E2AL-038'],
     stem='Fast break: the attacker is dribbling to the basket with no defender between him and the rim. A trailing defender grabs him from behind to stop the break, with no attempt to play the ball. FIBA call and penalty?',
     context='',
     options=[('Personal foul, throw-in', False, 'No. Contact from behind on a player with no defender between him and the basket is an unsportsmanlike foul.'),
              ('Unsportsmanlike foul: 2 free throws and possession', True, 'Yes. Unsportsmanlike foul: two free throws, then a throw-in for the fouled team.'),
              ('Technical foul: 1 free throw', False, 'No. It is a contact foul, not a technical.')],
     explanation='Stopping a break from behind is unsportsmanlike in FIBA; the transition defense must get back, not grab.',
     rule='FIBA 2024 Art. 37 (Unsportsmanlike foul)', nba='NBA: clear-path and transition "take" foul rules apply, with different penalties.', narr=None)
item(id='Q-RULE-disqualification', level='L3', difficulty=3, type='multi', concepts=['rules-fouls'], lessons=[],
     stem='Select EVERY case in which a FIBA player is disqualified for the rest of the game.', context='',
     options=[('Two unsportsmanlike fouls', True, 'Yes. Two unsportsmanlike fouls disqualify the player.'),
              ('Two technical fouls', True, 'Yes. Two technical fouls disqualify the player.'),
              ('One technical foul and one unsportsmanlike foul', True, 'Yes. One of each also disqualifies.'),
              ('Four personal fouls', False, 'No. Four fouls: he can still play (five is the limit).')],
     explanation='Disqualification: 2 U, 2 T, 1 U + 1 T, a disqualifying foul, or 5 fouls (then he leaves the game).',
     rule='FIBA 2024 Art. 36 (Technical foul), Art. 37 (Unsportsmanlike foul), Art. 38 (Disqualifying foul), Art. 40', nba='NBA: flagrant and technical foul rules differ.', narr=None)
item(id='Q-RULE-three-sec-allowance', level='L3', difficulty=4, type='multi', concepts=['rules-violations'], lessons=[],
     stem='An attacker has been in the restricted area for about 3 seconds. Select EVERY situation in which the referee should NOT call a 3-second violation.',
     context='His team controls a live ball in the frontcourt and the game clock is running.',
     options=[('He is clearly trying to leave the restricted area', True, 'Yes. Allowance is made for a player attempting to leave.'),
              ('A teammate\'s shot has just left the hand', True, 'Yes. Allowance is made when the ball is leaving or has just left a shooter\'s hand.'),
              ('He has been there less than 3 seconds and now dribbles in to shoot', True, 'Yes. Allowance for a player who dribbles in to shoot after less than 3 seconds there.'),
              ('He is setting a screen in the lane and stays for 4 seconds', False, 'No. Screening does not stop the count: that is a violation.')],
     explanation='The 3-second rule has three allowances; screening in the lane is not one of them.', rule='FIBA 2024 Art. 26 (3 seconds)',
     nba='NBA offensive 3 seconds has similar allowances.', narr=None)
item(id='Q-RULE-screen-moving-opponent', level='L3', difficulty=4, type='decision', concepts=['rules-contact'], lessons=['E2AL-037', 'E2AL-047'],
     stem='A screener sets a screen in the path of a defender who is running at speed and can see him. What makes the screen legal?', context='',
     options=[('Being stationary and inside his cylinder, early enough to give the moving defender time and distance to stop or change direction', True,
               'Yes. Legal screen: stationary, inside his cylinder, and against a moving opponent 1 to 2 normal steps of distance depending on his speed.'),
              ('Keeping his arms crossed in front of the chest, even if he steps into the defender', False, 'No. Arms in are good, but stepping into the defender is a moving screen.'),
              ('Arriving at the very last moment so the defender cannot avoid him', False, 'No. That denies time and distance: illegal screen (offensive foul).')],
     explanation='"Arrive, stop, then screen." The Learn masters show the moving screen as an offensive foul.',
     rule='FIBA 2024 Art. 33 (Contact: screening - legal and illegal)', nba='Similar principle in the NBA.',
     narr=('E2AL-037', 'time and distance'))
item(id='Q-RULE-gather-steps', level='L3', difficulty=4, type='decision', concepts=['rules-violations'], lessons=[],
     stem='A player ends his dribble while moving, gathering the ball as his right foot touches the floor. He then steps left, right and shoots a layup. Call?',
     context='FIBA rules. The right foot was on the floor at the moment he gathered the ball.',
     options=[('Legal: gather step plus two steps', True, 'Yes. The foot on the floor when he gathers is not counted (the "zero step"); then two steps are allowed.'),
              ('Travelling: three steps', False, 'No. FIBA counts the first step after gaining control; the foot already touching the floor at the gather is step zero.'),
              ('Travelling: he must stop on two feet', False, 'No. He may finish with steps after a dribble.')],
     explanation='FIBA travelling: after gaining control while progressing, two steps to stop, pass or shoot.',
     rule='FIBA 2024 Art. 25 (Travelling)', nba='NBA uses the same gather-step idea.', narr=None)

RULE_ITEMS = R
