import json
# E2AL-034 The Short Roll. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 0 introduction (0)
['tag:calm, confident, clear coaching tone',"Two defenders jump the ball. The best teams punish it with one simple action: the short roll."],
[C,"The screener stops in the space behind the pressure, catches, and plays four on three."],
[S,"When to use it, and how to read the defense after the catch."],
# 1 understanding (3)
[C,"After a ball screen, the screener has three choices."],
[C,"The full roll: all the way to the rim."],
[C,"The pick and pop: out to the three-point line."],
[C,"And the short roll: he stops in the open space between the screen and the basket."],
[S,"Why stop there? Against heavy pressure, that space is empty."],
# 2 when to use it (8)
[C,"Use it when the defense puts two players on the ball."],
[C,"Against a blitz, both defenders trap the ball handler, high above the screen."],
[C,"Against an aggressive hedge, the big jumps out to stop the ball, and is late getting back."],
[C,"And against high coverages, where the big plays at the level of the screen."],
[S,"Two defenders on the ball means four against three behind it. The short roller is the bridge."],
# 3 ball handler (13)
[C,"It starts with the ball handler."],
[C,"Under pressure, stay balanced, and keep your dribble alive."],
[C,"Retreat a dribble to stretch the trap, and find the roller."],
[C,"Create a passing angle. A pocket pass, low and quick, past the trap."],
[C,"Or, when the hands are low, pass over the top."],
[E,"Timing is everything. One second late, and the defense has recovered."],
# 4 receiving (19)
[C,"Now the short roller."],
[C,"Find the open space, usually around the free-throw line, away from the help."],
[C,"Show your hands as a target, with a low, balanced base."],
[C,"Scan before the ball arrives, and catch with your body open to the basket."],
[C,"If the help is high, receive lower. If it sinks, stop higher."],
[S,"Catch, face, decide. Quickly, and under control."],
# 5 four on three (25)
[C,"Here is the advantage. Two defenders are on the ball."],
[C,"The pass beats the trap. Behind it: four attackers, three defenders."],
[C,"Now watch the recovery. The trappers sprint back, and the helpers rotate."],
[E,"The advantage lasts about two seconds. See it on the catch, or it is gone."],
# 6 reads (29)
[S,"Four defensive reactions. Four reads."],
[C,"Read one: the defense stays deep. Nobody steps up. Take the short, open shot."],
[C,"Read two: the low man steps up to stop the roller. The rim is empty. Pass inside to the dunker spot."],
[C,"Read three: the weak side collapses into the paint. Kick it to the open shooter."],
[C,"Read four: the defense closes the first options. Don't force it. Pivot, and move the ball on."],
[S,"Watch the low man first, then the weak-side helper. They give you the answer."],
# 7 spacing (35)
[C,"The other three players make the short roll work."],
[C,"Shooters in the corners keep the helpers wide."],
[C,"A player in the dunker spot punishes the low man for stepping up."],
[C,"The weak side relocates into view, and cuts when his defender turns his head."],
[C,"And the ball handler, once out of the trap, becomes an outlet."],
[D,"The wrong way: two players drift into the lane. No space, and the help is already there."],
# 8 playmaking (41)
[C,"The short roller is a second playmaker."],
[C,"He can drive the gap and kick."],
[C,"Find the big inside with a dump-off pass."],
[C,"Make the extra pass."],
[C,"Hand the ball off to a cutting guard."],
[C,"Or attack a flying closeout."],
# 9 common mistakes (47)
[D,"Rolling too deep. He runs into the help, and the space is wasted."],
[C,"The right way: stop in the open space."],
[D,"Catching with his back to the basket. He cannot see the defense."],
[C,"The right way: catch open to the rim."],
[D,"Predetermining the pass. Straight into the rotation."],
[C,"The right way: read the low man first."],
[D,"Poor weak-side spacing. One helper can guard two players."],
[C,"The right way: corner and dunker spot, wide and deep."],
[D,"Holding the ball too long. The four on three is gone."],
[C,"The right way: catch, face, decide."],
[D,"Forcing a pass into a closed lane. Turnover."],
[C,"The right way: if it is closed, move it on."],
# 10 game situations (59)
[C,"Three game situations. First, against the blitz."],
[C,"Two on the ball. Pocket pass. The low man steps up, and the dump-off finds the big for the finish."],
[C,"Second, against a hedge."],
[C,"The hedge stays too long. The weak side collapses, and the kick-out finds the shooter."],
[C,"Third, the secondary drive."],
[C,"The defense recovers. So he drives the gap, the help comes, and the extra pass finds the corner."],
[S,"Stop in the space behind the pressure. Catch open to the rim. Read the low man, then the weak side. Decide fast: the advantage is temporary."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-034','title':'The Short Roll','note':'E2A Learn 034. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
