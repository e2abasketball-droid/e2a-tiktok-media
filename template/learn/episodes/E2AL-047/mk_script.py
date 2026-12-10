import json
# E2AL-047 The Dribble Handoff. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 0 introduction (0)
['tag:calm, confident, clear coaching tone',"One player hands the ball to a teammate on the move, and his body becomes a screen. That is the dribble handoff."],
[C,"It is everywhere in modern European basketball."],
[S,"How to run it, how to read it, and how to keep it legal."],
# 1 understanding (3)
[C,"The giver dribbles toward his teammate, plants, and hands him the ball."],
[C,"The receiver takes it on the move, shoulder to shoulder."],
[C,"And the giver stays still. His body is now a legal screen on the receiver's defender."],
[C,"Like a pick and roll, two defenders must solve one action."],
[S,"The difference: the ball changes hands, and the defense must also guard the exchange. Watch it at game speed."],
# 2 positioning and timing (8)
[C,"Timing decides everything."],
[C,"The receiver sets up his defender, plants, and comes off with a change of speed."],
[C,"He arrives just as the giver plants."],
[C,"Close enough to take the ball, never on top of each other."],
[C,"The giver protects the ball with his body, away from the defense."],
[C,"The handoff happens just outside the arc, so the receiver can shoot or drive."],
[C,"And the weak side stays wide: corners filled, the lane empty."],
[D,"The wrong way: the receiver arrives early and waits. His defender is already there. No advantage."],
# 3 mechanics (16)
[C,"Now the transfer itself, slowly."],
[C,"The giver stops his dribble and holds the ball in both hands."],
[C,"He offers it at hip height, on the receiver's side."],
[C,"The receiver takes it with both hands, and the giver lets go. Hand to hand, never thrown."],
[C,"The giver's feet stay planted, with a wide, stable base in the defender's path."],
[D,"Illegal: stepping into the defender after the handoff. That is a moving screen, and an offensive foul."],
# 4 trailing defender (22)
[C,"Read one: the defender trails over the top."],
[C,"He is behind the play. Turn the corner and go downhill."],
[C,"If the big drops deep to protect the rim, stop and pull up."],
[C,"If the big steps up to stop the ball, the giver rolls. Hit him."],
[C,"If a weak-side helper comes, kick it out to the open shooter."],
# 5 under (27)
[C,"Read two: the defender goes under the screen."],
[C,"Now there is space behind the handoff. A shooter can rise up right away."],
[C,"Or the giver turns and screens again, and the receiver attacks the other way."],
[C,"Base it on the space, and on who your shooter is."],
# 6 switch (31)
[C,"Read three: the defense switches."],
[C,"The giver can slip to the rim before the switch is set."],
[C,"A small defender on the big? Seal him inside, and feed the post."],
[C,"A big defender on the guard? Attack him right away, before he is set."],
[C,"Or set a second screen, and force another decision."],
# 7 fake (36)
[C,"Good defenses start to anticipate the handoff."],
[C,"When the receiver's defender jumps the exchange, and the big leans toward it, the giver keeps it."],
[C,"He shows the ball, pulls it back, and attacks the rim himself."],
[E,"It only works with real timing. Read the defenders, not the receiver."],
# 8 backdoor (40)
[C,"When the defender denies the handoff route, beat him behind."],
[C,"The receiver plants, and cuts backdoor to the basket."],
[C,"The giver delivers a bounce pass as the cutter passes his defender."],
[C,"Keep the lane empty, so the cutter has room to finish."],
# 9 combinations (44)
[C,"The handoff connects to everything."],
[C,"A pin-down into a handoff: the receiver comes off one screen, and straight into a second."],
[C,"An Iverson cut across the top, into the handoff."],
[C,"One handoff into a second handoff, on the other side."],
[C,"And the same timing flows into a pick and roll, or a stagger."],
[E,"Each action creates a small advantage. The next one makes it bigger."],
# 10 common mistakes (50)
[D,"Poor ball protection. The ball is exposed, and the defender takes it."],
[D,"The right way: ball tight to the body, away from the defense."],
[D,"The wrong receiving angle. He runs flat, and his defender never meets the screen."],
[D,"The right way: come off shoulder to shoulder."],
[D,"A moving screen. The giver steps into the defender. Offensive foul."],
[D,"The right way: plant, and stay still."],
[D,"Predictable timing. Same speed, every time. The defense beats him to the spot."],
[D,"The right way: set it up, and change speed."],
[D,"No weak-side spacing. One helper guards two."],
[D,"The right way: corners filled, lane empty."],
[D,"Forcing the handoff against a denial. Turnover."],
[D,"The right way: go backdoor."],
[D,"A predetermined decision. He drives into the help, with the roller open."],
[D,"The right way: read the big, then decide."],
# 11 game situations (64)
[C,"Four game situations. First, the standard handoff."],
[C,"The defender trails. The receiver turns the corner and finishes at the rim."],
[C,"Second, against a switch."],
[C,"A guard on the big. He seals, and scores inside."],
[C,"Third, the fake handoff."],
[C,"The defender jumps it. The giver keeps it, and attacks the lane."],
[C,"Fourth, the backdoor."],
[C,"Top-side denial. Plant, cut, bounce pass, layup."],
[S,"Arrive on time. Hand to hand. Stay planted. Read the defender, then decide. The handoff is a decision, not a play."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-047','title':'The Dribble Handoff','note':'E2A Learn 047. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
