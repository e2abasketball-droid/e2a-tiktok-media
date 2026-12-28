import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-048 Defensive Denial and Top Lock (defense, individual). 10 chapters, no spoken chapter titles (the silent chapter
# cards carry them). ONE continuous Nathaniel take (< 5,000 prompt characters). The edit finds each line by its index.
L=[
['tag:calm, confident, clear coaching tone',"Defensive denial and top lock. Take away the catch, and you take away the scorer."],
# ch1 understanding denial (1-5)
[C,"Denial defense has one goal. The scorer never catches the ball comfortably."],
[C,"Standard position. One step off, between your man and the ball. You see both, and you can help."],
[C,"Gap defense. Further off, in the gap. The pass is allowed. The drive is not."],
[C,"Aggressive denial. One hand and one foot in the passing lane. The catch becomes hard, or impossible."],
[S,"Which one you choose depends on the opponent, and on the philosophy of your team."],
# ch2 body positioning (6-11)
[C,"Body position first. See the ball and your man at the same time."],
[C,"Your lead hand is in the passing lane, thumb down, palm to the ball."],
[C,"Stay legal. Your hands never hold, and your body never pushes him off his path."],
[C,"About one arm away. Close enough to touch the pass, far enough to react to the cut."],
[C,"Short, quick steps. Never cross your feet. React to his first step, not to his fake."],
[D,"The risk: stare at the passing lane, and you lose your man. One hard cut, and he is behind you."],
# ch3 understanding top lock (12-15)
[C,"Top lock is different. You do not stand in the passing lane. You stand above your man, on the high side."],
[C,"Between him and the screen. Between him and the three-point line."],
[C,"His route to the perimeter is gone. He cannot use the screen, because you are already there."],
[S,"Denial takes away a pass. Top lock takes away a route."],
# ch4 top lock against pin-downs (16-20)
[C,"Example one. A pin-down for a dangerous shooter."],
[C,"The defender reads the screen, and jumps to the top side before it arrives."],
[C,"The shooter cannot come up. His only answer is the backdoor."],
[D,"The screener's defender stays home, near the rim, and calls it. Backdoor!"],
[C,"The lane is closed, the cutter has nothing, and the top lock defender turns and recovers."],
# ch5 top lock against staggers (21-26)
[C,"Example two. A stagger. Two screens for the same shooter."],
[D,"The defender locks the top side of the first screen, and he talks. Top! Top!"],
[C,"The low screener's defender stays low for the curl. The high one is ready to show."],
[C,"The weak side sinks toward the paint."],
[C,"The counters are the curl, the backdoor, or the slip. Each one runs into a helper."],
[S,"Here he curls into the paint. The low defender is waiting, and the offense resets far from the basket."],
# ch6 protecting against backdoor cuts (27-32)
[D,"Every denial has one weakness: the backdoor cut."],
[C,"Recognize it early. When his hips turn to the rim, he is going."],
[C,"Help comes from the weak side and the big at the rim. Call it. Backdoor!"],
[C,"Watch the passer. The lob and the bounce pass are the two windows to close."],
[C,"The beaten defender never stops. He turns, sprints, and recovers to his man."],
[D,"Top lock without team defense is just a layup."],
# ch7 combining denial with help defense (33-36)
[C,"When one defender denies, the other four adjust."],
[C,"The weak side sinks into the gaps and the paint. The big protects the rim."],
[C,"The scorer sees one defender in front of him. Everyone else sees a crowd behind it."],
[S,"Basket protection first. Then the dangerous scorer."],
# ch8 when to use aggressive denial (37-41)
[C,"So when do you deny? Against an elite perimeter shooter."],
[C,"Against a dangerous scorer who needs to touch the ball."],
[C,"Against a predictable entry, and late in the clock, when one catch is the whole play."],
[C,"Against a less dangerous player, play the gap. Help, and stay solid."],
[S,"Deny everybody, and the rim is open."],
# ch9 common mistakes (42-48)
[D,"Losing the ball. He stares at his man, and the drive goes right past him. See both."],
[D,"Overplaying the lane. Too far up the line, and one backdoor cut beats him. Stay one arm away."],
[D,"Illegal contact. He grabs the cutter and pushes him. Foul. Move your feet, not your hands."],
[D,"An uncontested backdoor. Nobody rotates, and it is an easy layup. Keep the help home."],
[D,"No communication. Nobody calls the screen, and the lock comes too late. Open three. Talk early."],
[D,"Denying the wrong player. He denies a weak shooter, and the gap is empty for the drive. Play the gap."],
[D,"Poor interior help. The big follows his man out, and the rim is empty. Protect the basket first."],
# ch10 complete game situations (49-55)
[C,"Possession one. The wing denies the entry. No easy catch."],
[C,"The ball goes somewhere else, far from the basket, and the clock keeps running."],
[C,"Possession two. Top lock against the stagger."],
[C,"The shooter cannot use the screens. The action is dead, and the late shot is contested."],
[C,"Possession three. The offense attacks the top lock with a backdoor cut."],
[D,"First, the wrong way. The help is late, and it is a layup."],
[R,"Now the right way. The big steps in, the pass is deflected, and everyone recovers."],
# close (56-57)
[S,"Deny the catch. Lock the route. Protect the backdoor, together."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-048','title':'Defensive Denial and Top Lock','note':'E2A Learn 048. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
json.dump(narrator.params(L), open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'params.json'),'w'), indent=1)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
