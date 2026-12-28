import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-027 The Floppy Action (offence vs man-to-man). 13 chapters, no spoken chapter titles (silent chapter cards in the
# pauses). ONE take < 5,000 characters. O1 point guard, O2 shooter, O3 single screener (left), O4 + O5 double (right).
L=[
['tag:calm, confident, clear coaching tone',"The Floppy Action. One shooter, three screeners, and a decision he makes on the move."],
# ch1 introduction (1-3)
[C,"Great shooters are rarely open by accident. Somebody screens for them, and they know how to use it."],
[C,"The Floppy is a simple set, used from youth basketball to the EuroLeague. The shooter starts under the basket, and he chooses his side."],
[C,"In this lesson: the alignment, both sides, four cuts, the counters, and the mistakes that kill it."],
# ch2 understanding (4-6)
[C,"The idea is simple. The shooter's defender has to follow him through a crowd of bodies."],
[C,"One side has a single screen. The other side has a double screen. The defense does not know where he is going."],
[D,"And the shooter does not decide in advance. He reads his defender, before and during the screen."],
# ch3 alignment (7-10)
[C,"Here is the alignment. The point guard has the ball at the top of the key."],
[C,"The shooter starts under the basket. One screener on the left block."],
[C,"Two screeners side by side on the right: one on the block, one just above it."],
[C,"The wings are empty. That is where the shooter wants to catch."],
# ch4 single side (11-14)
[C,"Example one. The single-screen side."],
[C,"The shooter walks his man toward the double screen. Then he changes direction, and comes back hard off the single."],
[C,"Shoulder to shoulder with the screener. The defender is stuck behind the screen."],
[R,"Feet set before the ball arrives. Catch, and shoot."],
# ch5 double side (15-18)
[C,"Example two. The double-screen side."],
[C,"Two bodies make a wall. The defender has to go all the way around it."],
[C,"The screeners are still, with a wide base. The shooter runs tight to the screen, and pops out to the wing."],
[R,"Chest to the rim on the catch. Open shot."],
# ch6 reading the defender (19-22)
[C,"Now, the most important skill. Reading the defender."],
[C,"Before the screen, the shooter looks at him. Is he on my back, below the screen, or above it?"],
[C,"During the screen, he feels where the defender is. The defender's choice tells him which cut to make."],
[S,"Stuck behind the screen: straight cut. Chasing: curl. Cheating under: fade. Locking the top: backdoor."],
# ch7 straight cut (23-25)
[C,"The straight cut. The defender is late, trapped behind the screen."],
[C,"The shooter comes off the screen in a straight line to the wing, and turns his chest to the rim."],
[D,"Change of pace. Slow into the screen, fast out of it."],
# ch8 curl (26-29)
[C,"The curl. This defender chases, right on the shooter's hip."],
[C,"If the shooter pops to the wing, the defender is still with him. So he curls tight around the screener, toward the basket."],
[C,"The screeners hold. The defender is stuck behind two bodies."],
[R,"Catch on the move, two steps, finish at the rim."],
# ch9 fade (30-33)
[C,"The fade. This time, the defender anticipates the curl, and cuts under the screen."],
[C,"Now the space is behind the screen, not in front of it."],
[C,"The shooter fades away to the corner. The screener turns, and walls off the defender."],
[R,"A long pass. Feet set. Open three."],
# ch10 backdoor (34-37)
[C,"The backdoor counter. The defender locks the top side, between the shooter and the ball."],
[C,"He takes away the wing. But he gives up the basket."],
[C,"The shooter plants his outside foot, and cuts back to the rim."],
[R,"The pass goes over the top. Layup."],
# ch11 secondary options (38-42)
[C,"When the shooter is covered, the play is not over."],
[C,"Here, the defense switches. Now a big defender is guarding the shooter."],
[R,"He catches, and attacks the slower defender off the dribble, all the way to the rim."],
[C,"Here, the screener's defender steps in to stop the curl."],
[C,"So the screener pops out. One pass, open shot. The first option is gone. The second one is open."],
# ch12 common mistakes (43-48)
[D,"Leaving too early. The screen is not set, and the defender is still attached. Wait for the screener, then go."],
[D,"Poor screen angles. The screener faces the wrong way, and the defender slides through. Screen his body, with your back to where the shooter is going."],
[D,"Cutting too far from the screener. The defender goes through the gap. Run shoulder to shoulder."],
[D,"Predetermining the cut. He curls into a defender who already went under. Read him, and fade."],
[D,"Receiving with poor body orientation. He catches drifting, and the closeout arrives. Feet set, chest to the rim, before the catch."],
[D,"Forcing the shot. The defender is there. Do not force it. Make the extra pass to the open screener."],
# ch13 key takeaways (49-51)
[C,"Two sides, four cuts, one shooter who reads."],
[S,"Wait for the screen. Run shoulder to shoulder. Change pace. Read the defender, before and during the screen. Catch ready. And take what the defense gives you."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-027','title':'The Floppy Action','note':'E2A Learn 027. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
