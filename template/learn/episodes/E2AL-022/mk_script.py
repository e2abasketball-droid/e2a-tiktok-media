import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-022 Defending Off-Ball Screens (defense, individual). 13 chapters, no spoken chapter titles (the silent chapter cards
# carry them). ONE continuous Nathaniel take (< 5,000 prompt characters). The edit finds each line by its index.
L=[
['tag:calm, confident, clear coaching tone',"Defending off-ball screens. The ball is not in danger. The shooter is."],
# ch1 introduction (1-2)
[C,"Two defenders work together: the shooter's defender, and the screener's defender."],
[C,"Talk early, see the ball and your man, and choose the right route."],
# ch2 recognizing off-ball screens (3-7)
[C,"A pindown. The screener comes down, and the shooter comes up to the wing."],
[C,"A horizontal screen, across the floor, here along the baseline."],
[C,"A back screen. It comes from behind, and the cutter goes to the rim."],
[C,"A stagger. Two screens in a row, for the same shooter."],
[D,"The screener's defender sees it first, so he calls it. Screen left!"],
# ch3 positioning before the screen (8-11)
[C,"Before the screen, the shooter's defender is one step off, between his man and the ball."],
[C,"Pistol stance. One hand to the ball, one hand to your man. You see both."],
[C,"The screener's defender stays close, ready to help and to talk."],
[S,"The response depends on three things: who the shooter is, where the screen is, and the team plan."],
# ch4 chasing the shooter (12-16)
[C,"Example one. A pindown for a good shooter."],
[C,"The defender chases. He stays on the shooter's hip, and follows him over the top of the screen."],
[C,"Shoulder to shoulder. Make yourself small."],
[C,"The screener's defender shows for one moment, to slow the shooter, and goes back to his man."],
[D,"The catch is contested. A shooter who is chased never gets a free look."],
# ch5 going under (17-21)
[C,"Going under means passing behind the screener, between the screener and the basket."],
[C,"It is shorter, so you arrive first. Meet him at the catch."],
[C,"Use it against a non-shooter, or when the screen is set far inside the arc."],
[D,"Against a great shooter, it is the wrong decision. Watch."],
[R,"He goes under. The shooter stops behind the screen, and shoots an open three."],
# ch6 switching (22-25)
[C,"Example two. A baseline screen between two players of the same size."],
[C,"The screener's defender calls it early. Switch! He takes the cutter."],
[C,"The cutter's defender takes the screener. No gap, nobody open."],
[S,"Switch similar players, or when the plan says so. A switch is called, never guessed."],
# ch7 top-locking (26-30)
[C,"Example three. Against a dangerous shooter, the defender can top-lock."],
[C,"He moves to the high side, between the shooter and the screen. Now the shooter cannot use it."],
[C,"Top-locking has one danger: the backdoor. So the screener's defender stays home, near the rim."],
[R,"The shooter cuts backdoor. The help is already there, and the passing lane is closed."],
[C,"The top-lock defender turns and recovers."],
# ch8 defending curl cuts (31-34)
[C,"Example four. The shooter reads the chase, and curls toward the paint."],
[C,"Stay on his hip, and follow him tight around the screen. The screener's defender bumps the curl, then recovers."],
[D,"Now the wrong route. The defender cuts under, and loses the shooter."],
[R,"The curl is open, and it ends in a layup."],
# ch9 defending fade cuts (35-38)
[C,"Example five. The defender expects the curl and chases high. So the shooter fades to the corner."],
[C,"Do not follow him the long way. The screen is between you and the shooter."],
[C,"Go through the gap, under the screen. It is the shortest way to the corner."],
[C,"The screener's defender stunts, then recovers. The closeout arrives under control."],
# ch10 defending stagger screens (39-42)
[C,"Example six. A stagger. Two screens for the same shooter."],
[C,"The shooter's defender chases through both screens, on the hip, every step."],
[C,"The low screener's defender stays low to stop the curl. The high screener's defender shows at the exit."],
[D,"Two screens, three defenders, and one call for each screen."],
# ch11 help and recovery (43-46)
[C,"Example seven. A back screen, and the cutter goes to the rim."],
[C,"The screener's defender calls it, opens, and steps into the cut. He stops it first."],
[C,"The cutter's defender fights over the screen, and gets back to his man."],
[S,"Then the helper recovers to the screener, who pops out. Help first, then recover."],
# ch12 common mistakes (47-52)
[D,"Lack of communication. Nobody calls the back screen: layup. Call every screen, early and loud."],
[D,"Losing sight of the shooter. He watches the ball, and the shooter is gone. Stay in the pistol stance, and see both."],
[D,"Taking the wrong route. Under the screen against a shooter is an open three. Chase the shooter."],
[D,"Switching without communication. Both defenders take the cutter, and the screener is free. Call it, and take one man each."],
[D,"Overhelping. The screener's defender stays too long, and his man pops open. Show, then recover."],
[D,"Giving up an easy backdoor. A top-lock with no help behind it is a layup. Keep the help home."],
# ch13 key takeaways (53-55)
[S,"Two defenders, two jobs. The shooter's defender takes the route. The screener's defender calls it, and helps."],
[S,"Talk early. See both. Chase shooters, go under against non-shooters, switch only when it is called. Help, then recover."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-022','title':'Defending Off-Ball Screens','note':'E2A Learn 022. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
