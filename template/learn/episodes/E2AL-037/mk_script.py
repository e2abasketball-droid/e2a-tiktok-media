import json
# E2AL-037 The Elevator Screen. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 1 understanding (0)
['tag:calm, confident, clear coaching tone',"Two screeners. One gap. The shooter runs through it, and the doors close behind him."],
[C,"The elevator screen: an off-ball action that frees a shooter on the perimeter."],
[C,"The shooter. Two screeners, side by side. The passer. And one player spacing the weak side."],
[C,"At game speed."],
[S,"The doors close legally: one short step, then completely still, before the defender arrives. He has to go all the way around."],
# 2 initial positioning (5)
[C,"The shooter starts along the baseline, his defender close."],
[C,"The screeners stand side by side inside the arc, about one metre apart."],
[C,"The passer at the opposite slot: a clear angle to the exit."],
[C,"The fifth player in the weak-side corner, so his defender cannot help."],
[D,"Screeners too far apart, or a crowded slot, and the action is predictable."],
# 3 timing and legality (10)
[C,"The screeners set first. The shooter waits."],
[C,"He sells the other side, plants, and runs through the gap."],
[C,"Once his hips are through, both screeners take one short step together."],
[S,"Still before the defender arrives, at least two normal steps away. That is the FIBA time and distance rule for a moving opponent."],
[E,"Never step into his path at the last moment. That is a moving screen."],
# 4 shooter (15)
[C,"Change speed: slow to set up the defender, then explode."],
[C,"Sell the other side, then take a tight angle through the middle of the gap."],
[C,"Hands ready before the ball. Feet under you, chest to the rim, balanced."],
[E,"If the defender jumps the exit, don't force it."],
# 5 reading the defense (19)
[C,"He trails. The doors close on him. Catch and shoot."],
[C,"He anticipates the exit and runs around the outside. Plant, and cut backdoor."],
[C,"They switch. A smaller defender is left on the screener. Seal him, and score inside."],
[C,"Aggressive help: a defender leaves his screener to jump at the shooter. That screener slips to the rim."],
# 6 secondary options (23)
[C,"The slip, when his defender helps."],
[C,"The backdoor, when the defender cheats."],
[C,"The passer's defender sinks: the extra pass, open three."],
[C,"A switch: the mismatch is inside."],
[C,"No shot? The screener follows the ball. Pick and roll."],
[S,"The elevator does not have to finish with the shooter. It has to finish with the best shot."],
# 7 variations (29)
[C,"A decoy cut along the baseline, then back up through the doors."],
[C,"From horns: the ball moves to the slot, the screeners slide into the doors."],
[S,"Disguise it, but keep the gap, the exit and the weak-side corner open."],
# 8 common mistakes (32)
[D,"Closing the doors into the defender. Offensive foul."],
[C,"The right way: close early, then stay still."],
[D,"Screeners too far apart. The defender follows him straight through."],
[C,"The right way: shoulder to shoulder."],
[D,"Leaving before the screen is set."],
[C,"The right way: wait, then go."],
[D,"One predictable speed. No room to close the doors."],
[C,"The right way: slow, then explode."],
[D,"A late pass."],
[C,"The right way: pass as he comes through."],
[D,"Congestion around the exit."],
[C,"The right way: hold your spacing."],
[D,"A contested shot against anticipation."],
[C,"The right way: go backdoor."],
# 9 game situations (46)
[C,"Three possessions, five on five. Game speed, then the analysis."],
[C,"Possession one."],
[C,"The decoy moves his defender. The doors close legally, two steps ahead of him. Open three."],
[C,"Possession two."],
[C,"He anticipates and runs over the top. The shooter plants, cuts backdoor, and finishes."],
[C,"Possession three."],
[C,"The switch leaves a smaller defender on the screener. He seals, and scores inside."],
[S,"Timing first. Legal screens, still before the contact. And read the defense: take what it gives you."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-037','title':'The Elevator Screen','note':'E2A Learn 037. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L), sum(len(x[1]) for x in L))
