import json
# E2AL-041 The Iverson Cut. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 1 understanding (0)
['tag:calm, confident, clear coaching tone',"One cutter. Two screens. He runs across the top of the floor, and his defender has to fight through both."],
[C,"The Iverson cut: an off-ball action that moves a perimeter player from one side of the floor to the other."],
[C,"The cutter. The first screener. The second screener. The ball handler. And the spacing player in the corner."],
[C,"At game speed."],
[S,"It creates separation, it changes the point of attack, and it starts the next action. It is an entry, not just a shot."],
# 2 initial positioning (5)
[C,"The cutter starts on the wing, his defender close."],
[C,"The screeners stand at the elbows, almost five metres apart. The cutting lane runs just above them."],
[C,"The ball handler stays high, above the arc, so the passing window to the far wing is open."],
[C,"The spacing player fills the corner. Wide on the perimeter, empty in the paint: there is no easy help."],
[D,"An overcrowded alignment: screeners too close together, the corner player drifting up. One defender can now guard two."],
# 3 timing and execution (10)
[C,"One. The cutter prepares his defender with a slow step toward the baseline."],
[C,"Two. The first screener is already set: still, both feet down, before the defender arrives."],
[C,"Three. The cutter changes speed and runs shoulder to shoulder past the screener."],
[C,"Four. The second screen is another obstacle. The defender has to fight twice."],
[C,"Five. The ball arrives only if there is an advantage."],
[C,"Six. The offense moves straight into the next action."],
[E,"Stay close to the screens. Run wide, and the defender slips between you and the screener."],
[S,"Every screen is legal: stationary, inside his own space, and set before the contact."],
# 4 reading the defense (18)
[C,"He trails the cutter. Catch, and attack his momentum: immediate penetration."],
[C,"He goes underneath the screens. The space is above him. Catch and shoot."],
[C,"He anticipates the receiving spot. Plant, and cut backdoor behind him."],
[C,"They switch. A smaller defender is left on the screener. Seal him, and play inside."],
[C,"The seal is taken away? Keep moving. The cutter clears, the ball attacks, the screener dives."],
[S,"The defense chooses. The offense reads, and takes what is open."],
# 5 into pick and roll (24)
[C,"The catch is only the start. The second screener steps out and sets a ball screen."],
[C,"His defender already moved to help on the cut. He is late to the screen."],
[C,"The big drops back. Pull up from the middle."],
[C,"The big shows high. The screener rolls into an open paint."],
[S,"Two actions in two seconds. The defense never gets set."],
# 6 into handoff (29)
[C,"Now a handoff. The ball handler dribbles toward the cutter as he comes off the second screen."],
[C,"Two screens, then the handoff: his defender is behind, again."],
[C,"He turns the corner downhill. The weak-side defender has to help."],
[C,"The corner is filled. One pass, an open three."],
# 7 decoy (33)
[C,"Everyone watches the cutter. That is the point."],
[C,"The first screener's defender steps out to help. The screener slips to the rim."],
[C,"Or the second defender jumps the cut, and his screener dives inside."],
[S,"The cutter never touched the ball. He created the advantage."],
# 8 common mistakes (37)
[D,"A poor screening angle. The defender slides straight through."],
[C,"The right way: square to his path, high enough to meet him."],
[D,"A moving screen. Stepping into the defender is an offensive foul."],
[C,"The right way: set early, then stay still."],
[D,"One constant speed. The defender stays attached."],
[C,"The right way: slow to set up, then explode."],
[D,"Too far from the screens. The defender cuts between."],
[C,"The right way: shoulder to shoulder."],
[D,"A late pass. The advantage is gone."],
[C,"The right way: pass as he comes off the second screen."],
[D,"Poor weak-side spacing. His defender helps for free."],
[C,"The right way: keep the corner filled."],
[D,"Forcing the first option. A contested shot."],
[C,"The right way: read the defender, and cut backdoor."],
# 9 game situations (51)
[C,"Three possessions, five on five. Game speed, then the analysis."],
[C,"Possession one."],
[C,"His defender goes under both screens. The cutter catches above him. Open three."],
[C,"Possession two."],
[C,"The catch, then the ball screen. The big shows, the screener rolls, layup."],
[C,"Possession three."],
[C,"His defender anticipates the catch. Backdoor. The help rotates, and the screener finishes."],
[S,"Legal screens. A change of speed. Stay close to the screens. Read the defense, and turn the cut into the next action."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-041','title':'The Iverson Cut','note':'E2A Learn 041. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L), sum(len(x[1]) for x in L))
