"""Lesson-quiz items re-authored for the certification bank (V005, assess agent).

Source items: docs/e2a-learn/pilot-resources/out/lessons.json quizzes ("E2AL-NNN#k") and the new items of
docs/e2a-learn/content/assessments.json ("A-XXX#k"). The stem/options/answer come from the source; here we add one reason per
option (in the ORIGINAL option order), a level, a difficulty (1-5) and, where the source was ambiguous, a context line that
makes one answer best. Everything tactical here is COACH_REVIEW unless the build finds the answer in the master narration.
"""

# key: (level, difficulty, [why per option in source order], extra context or '')
LESSON_ITEMS = {
    # ---------------------------------------------------------------- E2AL-007 spacing (Foundation)
    'E2AL-007#0': ('L1', 2, [
        'No. Up and behind the drive is a dead angle: the driver cannot see you and the pass goes backwards.',
        'Yes. Dropping to the 45 keeps a clear passing line in the driver\'s vision.',
        'No. A cut to the rim brings your defender into the driving lane and blocks the drive.'], ''),
    'E2AL-007#1': ('L1', 2, [
        'No. If the corner cuts, the spot the help left is empty again and the kick-out has no target.',
        'Yes. The corner defender helped, so the pass along the baseline finds the open corner.',
        'No. The help is already there; forcing the layup ignores the open teammate.'], ''),
    'E2AL-007#2': ('L1', 2, [
        'No. Moving is fine, but nobody filled the spot, so the outlet is gone.',
        'Yes. With the corner empty one defender guards two players and the drive has no outlet.',
        'No. Spacing got worse: the empty corner frees a helper.'], ''),
    'E2AL-007#3': ('L1', 1, [
        'No. Moving toward the ball brings you into his vision and into the help.',
        'Yes. When he turns his head, his blind side is open: relocate there.',
        'No. Standing still lets him help and recover at no cost.'], ''),
    'E2AL-007#4': ('L1', 2, [
        'No. Movement without a purpose brings your defender back.',
        'Yes. The window is already open: stay and be ready to catch.',
        'No. Cutting to the paint closes your own window and crowds the drive.'], ''),
    'A-SPACING-1#7': ('L1', 2, [
        'No. In the middle of the lane he blocks his own driver and brings his defender to the rim.',
        'Yes. At the dunker spot he keeps the rim protector busy without blocking the driving lane.',
        'No. Stepping out to the arc removes the inside threat that four-out, one-in is built on.'], ''),
    # ---------------------------------------------------------------- E2AL-015 off-ball (Foundation)
    'E2AL-015#0': ('L1', 1, [
        'No. A V-cut back out runs into the hand that is already denying the lane.',
        'Yes. He overplays the lane, so the space is behind him: plant and cut backdoor.',
        'No. Standing still lets him keep the denial for free.'], ''),
    'E2AL-015#1': ('L1', 2, [
        'No. Cutting to the rim takes you into the help he is already giving.',
        'Yes. He sagged off, so the catch is already there on the wing.',
        'No. Running to the ball shortens the pass for the defense and crowds the passer.'], ''),
    'E2AL-015#2': ('L1', 2, [
        'No. A give-and-go in front of him only works when he turns to the ball; here he stays between you and the ball.',
        'Yes. He stays between you and the ball, so cut through and fill the empty corner.',
        'No. Pass and watch is the mistake the lesson names: never pass and stand.'], ''),
    'E2AL-015#3': ('L1', 2, [
        'Yes. His head is turned: cut along the baseline behind him and arrive when the driver can see you.',
        'No. Lifting to the wing takes you away from the space his help just opened.',
        'No. Running into the lane brings you into the driver\'s path and the help.'], ''),
    'E2AL-015#4': ('L1', 2, [
        'No. Moving toward him brings your defender into the drive.',
        'Yes. Drift away and stay in his vision: the kick-out lane stays open.',
        'No. Cutting into the driving lane blocks your own teammate.'], ''),
    # ---------------------------------------------------------------- E2AL-016 closeouts (Foundation)
    'E2AL-016#0': ('L1', 2, [
        'No. A slide is slower than his run: he is gone.',
        'Yes. Turn the hips and run to cut him off, then sit back into the stance.',
        'No. Reaching from behind is a foul or a free lane.'], ''),
    'E2AL-016#1': ('L1', 2, [
        'No. A short closeout gives an excellent shooter the shot he wants.',
        'Yes. Against an excellent shooter the shot is the danger: tight, high hand, weight back.',
        'No. Staying in the help leaves the best shooter open.'], ''),
    'E2AL-016#2': ('L1', 2, [
        'Yes. Give space to the non-shooter and protect the drive; his shot is the one you accept.',
        'No. Jumping at a non-shooter invites the drive past you.',
        'No. Leaving him completely gives an uncontested catch and drive.'], ''),
    'E2AL-016#3': ('L1', 3, [
        'Yes. Arriving from the middle side takes away the middle and pushes the drive baseline, toward the help.',
        'No. Closing out from the middle side makes the middle the hard way to go.',
        'No. The angle of the closeout decides which side is open.'], 'Your team forces baseline, where the low man waits.'),
    'E2AL-016#4': ('L2', 3, [
        'No. Over a long distance sliding is too slow; the shooter gets his shot.',
        'Yes. Turn and run, chop early, arrive a little short with a high hand: three taken away, drive still covered.',
        'No. Full speed into him gives up the blow-by or a foul on the shot.'], ''),
    'A-CLOSEOUTS-1#7': ('L1', 2, [
        'No. Flying at him to block the shot gives up the blow-by.',
        'No. The drive was already stopped; the open corner shooter is now the threat.',
        'Yes. Sprint, then short steps with a high hand: no easy three and no blow-by.'], ''),
    # ---------------------------------------------------------------- E2AL-019 pressure / ball protection (Foundation)
    'E2AL-019#0': ('L1', 2, [
        'No. Dribbling into a full-court denial invites the trap.',
        'Yes. Nobody is deep: one good long pass beats every defender.',
        'No. A timeout wastes the advantage the defense is giving you.'], ''),
    'E2AL-019#1': ('L1', 2, [
        'No. Fighting toward the ball against a defender who jumped the V-cut gives him the steal.',
        'Yes. He jumped the cut, so go behind him: backdoor and a long pass.',
        'No. The corner is where the press wants to trap you.'], ''),
    'E2AL-019#2': ('L1', 1, [
        'Yes. Hand away from him, body between him and the ball, off arm as a shield.',
        'No. Crossing over in front of him puts the ball in his reach.',
        'No. Picking up the ball ends your dribble and invites the trap.'], ''),
    'E2AL-019#3': ('L1', 2, [
        'No. Stopping in front of him lets the help become a trap.',
        'Yes. He left his man: pass to that man before the help arrives.',
        'No. Going through him is a charge or a turnover.'], ''),
    'E2AL-019#4': ('L1', 2, [
        'No. Down the sideline the line becomes an extra defender.',
        'Yes. Two dribbles back regain space and the angle to the middle.',
        'No. Jumping to pass with no target is a turnover.'], ''),
    # ---------------------------------------------------------------- E2AL-038 transition defense
    'E2AL-038#0': ('L1', 2, [
        'No. With everybody crashing nobody stops the fast break.',
        'Yes. One or two above the ball balance the floor while the others rebound.',
        'No. All five back gives up every offensive rebound.'], ''),
    'E2AL-038#1': ('L1', 1, [
        'No. Chasing the ball leaves the basket open.',
        'Yes. The first defender back runs to the paint: the basket comes first.',
        'No. Matching up comes after the basket is protected.'], ''),
    'E2AL-038#2': ('L2', 3, [
        'No. Commit early and one pass makes it a layup.',
        'Yes. Start in the paint, fake at the ball, drop: protect the basket and buy time.',
        'No. Staying with the non-ball player lets the ball walk in.'], ''),
    'E2AL-038#3': ('L2', 3, [
        'No. Running across the floor to find your own man leaves the rim open while the attack is fast.',
        'Yes. Keep the cross-match until the ball stops, then call the switch.',
        'No. Leaving the center gives an easy basket.'], ''),
    'A-TRANSITION-1#5': ('L2', 2, [
        'No. Two at the rim lets the ball walk to a free-throw jumper.',
        'No. Trapping with the bottom defender leaves the rim and two attackers open.',
        'Yes. In the tandem the top defender stops the ball at the free-throw line; the bottom one protects the rim.'], ''),
    'A-TRANSITION-1#6': ('L2', 3, [
        'Yes. On the pass to the wing the bottom defender takes the ball and the top defender drops to the basket.',
        'No. Staying under the basket gives the wing a free shot or drive.',
        'No. Chasing the passer leaves both the wing and the rim open.'], ''),
    # ---------------------------------------------------------------- E2AL-009 help / rotation
    'E2AL-009#0': ('L1', 2, [
        'No. Touching your man two passes away gives up all help.',
        'Yes. Two passes away is help side, between your man and the middle.',
        'No. At the three-point line you cannot help on a drive.'], 'Team rule of the lesson: two passes away = help side.'),
    'E2AL-009#1': ('L2', 2, [
        'No. Staying in the lane after the stunt leaves your man open for the kick-out.',
        'Yes. The stunt did its job: return to your man.',
        'No. Doubling the ball when the driver is already contained gives a free pass.'], ''),
    'E2AL-009#2': ('L2', 3, [
        'No. Waiting at the rim invites the layup or a foul in the restricted area.',
        'Yes. The low man meets the ball before the restricted area; then the weak side rotates.',
        'No. Staying in the corner gives the driver the rim.'], ''),
    'E2AL-009#4': ('L1', 2, [
        'No. Staying in the paint leaves the shooter wide open.',
        'Yes. Recover with a short, controlled closeout.',
        'No. An out-of-control closeout gets driven by.'], ''),
    'A-HELP-1#7': ('L1', 2, [
        'Yes. Ball-you-man: closer to the ball, between him and the basket, seeing both.',
        'No. Back to the ball you cannot help and cannot see a cut.',
        'No. Glued to your man you are no help on the drive.'], ''),
    # ---------------------------------------------------------------- E2AL-020 attacking closeouts
    'E2AL-020#0': ('L1', 2, [
        'No. Watching only the ball means you decide too late.',
        'Yes. Distance, speed, hands and feet of your defender decide shoot, drive or pass.',
        'No. The rim does not move; your defender does.'], ''),
    'E2AL-020#1': ('L1', 1, [
        'No. Driving when you are open and set wastes the shot.',
        'Yes. Far and late: catch, rise and shoot in one motion.',
        'No. Swinging it gives up a good shot.'], ''),
    'E2AL-020#2': ('L2', 2, [
        'No. Shooting over a hard closeout is a contested shot.',
        'Yes. His weight is going up: shot fake, then go past him.',
        'No. Passing back wastes the advantage of his momentum.'], ''),
    'E2AL-020#4': ('L2', 3, [
        'No. Shooting the contested shot throws away the advantage.',
        'Yes. The second rotation left a man open: one more pass.',
        'No. Driving into two defenders is a low-percentage play.'], ''),
    # ---------------------------------------------------------------- E2AL-022 / 048 screen defense, denial
    'E2AL-022#0': ('L2', 2, [
        'No. Under against a great shooter gives an open three behind the screen.',
        'Yes. Chase on his hip over the top, shoulder to shoulder.',
        'No. A switch without a call leaves two players confused.'], 'He is the best shooter on the floor.'),
    'E2AL-022#1': ('L2', 3, [
        'Yes. Under is the shorter way when the shooter is not a threat.',
        'No. Top-locking a non-shooter spends effort where there is no danger.',
        'No. Chasing over the top is the long way; you arrive late.'], ''),
    'E2AL-048#1': ('L2', 2, [
        'No. They take away different things.',
        'Yes. Denial takes away a pass; top lock takes away a route.',
        'No. Top lock is used on shooters coming off screens, not only on post players.'], ''),
    'E2AL-048#3': ('L2', 2, [
        'Yes. Hips to the rim = he is going backdoor: call it.',
        'No. Ignoring the hips lets the backdoor happen.',
        'No. Stepping further up opens the backdoor even more.'], ''),
    # ---------------------------------------------------------------- E2AL-028 post defense
    'E2AL-028#0': ('L2', 2, [
        'No. Fronting a high post invites the lob over the top with no help behind.',
        'Yes. High post: defend behind, chest close, one hand up.',
        'No. Three-quarter from the low side opens the high-side pass.'], ''),
    'E2AL-028#2': ('L2', 3, [
        'No. On the arc he cannot take away the lob.',
        'Yes. Fronting needs help in the paint to take away the lob.',
        'No. Doubling the passer leaves the lob and a shooter open.'], ''),
    # ---------------------------------------------------------------- E2AL-004 coverage selection (Advanced)
    'E2AL-004#0': ('L3', 4, [
        'Yes. Drop protects the rim and gives up the pull-up this player does not like.',
        'No. Hedging asks a slow big to cover a lot of ground and recover.',
        'No. A switch puts the slow big on the driver in space.'], ''),
    'E2AL-004#2': ('L3', 4, [
        'No. Behind a blitz the defense plays four against three.',
        'Yes. Four against three: the low man takes the roller, rotations follow.',
        'No. The ball handler wants to pass out of the trap, not shoot.'], ''),
    'E2AL-004#3': ('L3', 3, [
        'No. A switch does not keep the ball out of the middle.',
        'Yes. Ice sends the ball baseline, away from the middle.',
        'No. A hedge pushes the ball back, not to the sideline.'], ''),
    'A-ADVANCED-COACH-1#2': ('L3', 4, [
        'Yes. The big is too deep to close out on a popping shooter.',
        'No. Drop protects the roll; the problem is the pop.',
        'No. Drop does not stop the drive; it concedes the pull-up.'], ''),
    # ---------------------------------------------------------------- zones / press (Advanced)
    'E2AL-013#1': ('L3', 3, [
        'No. Moving after the catch gives the receiver an open shot.',
        'Yes. All five move while the ball is in the air.',
        'No. Waiting for a call makes the zone static.'], ''),
    'E2AL-013#2': ('L3', 3, [
        'No. Watching only the ball, one pass beats the trap.',
        'Yes. Between the ball and the flash, seeing both.',
        'No. Trapping the wing leaves the high post open.'], ''),
    'E2AL-005#4': ('L3', 4, [
        'No. A safety too high gives up the pass over the top.',
        'Yes. The safety stays deeper than the deepest attacker.',
        'No. The rule applies wherever the trap is.'], ''),
    'E2AL-023#0': ('L3', 4, [
        'No. In man-to-man he would follow you all the way.',
        'No. In a traditional zone he would not follow at all.',
        'Yes. Follows, then lets go: a matchup zone.'], ''),
    'E2AL-023#2': ('L3', 4, [
        'No. Your own defender is not the one guarding the cutter\'s route.',
        'Yes. Screen the follower: the next defender must leave the post or give up the corner.',
        'No. Sealing does not stop the exchange.'], ''),
    'E2AL-029#0': ('L3', 3, [
        'No. Following his man everywhere is man-to-man.',
        'Yes. His path is predictable, so you can screen it.',
        'No. Zones rotate on every pass.'], ''),
    'E2AL-029#2': ('L3', 4, [
        'Yes. The pass arrives with the contact.',
        'No. After he goes around, the closeout is already there.',
        'No. Before you are set the screen is illegal or useless.'], ''),
    'E2AL-044#0': ('L3', 3, [
        'No. A regular pick and roll has no back screener.',
        'Yes. The lift from the weak-side block is the back screen coming: Spain pick and roll.',
        'No. Nobody is posting up.'], ''),
    'E2AL-044#4': ('L3', 4, [
        'No. After the catch the roller is already at the rim.',
        'Yes. Leave as he turns, meet him outside the restricted area.',
        'No. Never leaving gives up the layup.'], ''),
    'E2AL-060#1': ('L3', 4, [
        'No. During the entry the post catches with both defenders moving.',
        'Yes. Before the entry, while the ball moves away from the mismatch.',
        'No. After the catch the post has the advantage.'], ''),
    'E2AL-060#3': ('L3', 3, [
        'No. They happen at different moments.',
        'Yes. Pre-switch prevents the mismatch before the screen; scram removes it after the switch.',
        'No. Both are man-to-man tools.'], ''),
    'E2AL-037#0': ('L3', 4, [
        'No. Closing before the cut starts lets the defender go around early.',
        'Yes. When his hips are through: one short step together, then still.',
        'No. Closing as the defender arrives is a moving screen.'], ''),
    'E2AL-034#0': ('L3', 3, [
        'No. A full roll goes into the help behind the trap.',
        'Yes. Stop in the open space behind the trap: the short roll.',
        'No. Popping to the corner leaves the middle empty.'], ''),
    'E2AL-034#2': ('L3', 3, [
        'Yes. The low man stepped up: the dunker spot is open.',
        'No. Shooting over him when the rim is open is the lesser shot.',
        'No. Holding lets the defense recover.'], ''),
    'E2AL-047#0': ('L2', 3, [
        'No. Stepping into the defender after the handoff is illegal.',
        'Yes. Moving screen: offensive foul.',
        'No. Timing does not make a moving screen legal.'], ''),
    'E2AL-051#1': ('L2', 2, [
        'No. One guard straight in front of him lets one defender guard him.',
        'Yes. Two guards in the slots: one top defender cannot guard both.',
        'No. Both guards in the corners leave nobody to attack the top.'], 'The zone has ONE defender at the top (1-2-2).'),
    'E2AL-051#3': ('L3', 3, [
        'Yes. The low defender left the block: bounce pass behind him.',
        'No. The corner is the read when a wing pinches, not when a low steps up.',
        'No. Reversing gives up the advantage the high-post catch created.'], ''),
    'E2AL-050#0': ('L2', 2, [
        'Yes. Top, both elbows, both corners.',
        'No. Two up and three down is a different set.',
        'No. Horns has two players at the elbows.'], ''),
}


# option texts rewritten to remove length cues (the correct option was much longer than every distractor)
OPTION_TEXT = {
    'E2AL-016#0': ['Keep sliding sideways and stay low', None, 'Reach in for the ball as he goes by'],
    'E2AL-020#0': ['The ball, all the way into your hands', None, 'The rim, to line up the shot'],
    'E2AL-020#1': ['Catch and drive past him', None, 'Catch and swing it to the next man'],
    'E2AL-016#4': ['Slide all the way in your stance', None, 'Sprint at full speed right into him'],
    'E2AL-060#1': ['During the entry pass, as the ball travels', None, 'After the post catches, from behind'],
    'E2AL-060#3': ['There is no difference: both swap two defenders after the screen', None,
                   'A pre-switch is a zone rule; a scram is a man-to-man rule'],
}
