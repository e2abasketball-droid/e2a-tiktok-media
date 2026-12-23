import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-023 How to Attack a Matchup Zone (offense vs zone). 13 chapters, chapter titles on silent cards (not spoken).
# ONE variant: a 2-3 match-up that mirrors the offensive set and passes cutters off at the lane line.
L=[
['tag:calm, confident, clear coaching tone',"How to attack a matchup zone. It looks like a zone, but it guards you like man-to-man."],
# ch1 introduction (1-3)
[C,"A matchup zone mixes two defenses. Every defender guards a player, but only inside his own area."],
[C,"When you leave his area, he hands you to a teammate. That handoff is where the defense is weakest."],
[C,"Matchup zones are not all the same. Here we use one version: a two-three matchup that matches your set."],
# ch2 recognizing (4-7)
[C,"First, recognize it. Start in a one-two-two set, and look at the defense."],
[C,"Five defenders, five attackers, one on one. It looks like man-to-man."],
[C,"Now send a cutter through the lane, and watch his defender."],
[D,"He follows the cutter to the lane line. Then he lets him go, and returns to his area. That is a matchup zone."],
# ch3 differences (8-11)
[C,"Compare it with a traditional two-three zone. The zone keeps its shape: two defenders up, three down."],
[C,"Against one guard, the two top defenders split the point, and the wings are open gaps."],
[C,"The matchup changes its shape. One defender on the point, one on each wing. No easy gaps."],
[S,"The zone guards space. Man-to-man guards players. The matchup guards players, inside a space."],
# ch4 responsibilities (12-16)
[C,"To beat it, know its rules. These are the rules of this version."],
[C,"On the ball: pressure, like man-to-man. Off the ball: sink into the gaps, like a zone."],
[C,"A cutter is followed to the lane line, then handed to the back line. The defender returns to his area."],
[C,"So every time a player moves, ask one question. Is his defender following him, or protecting an area?"],
[D,"Follows all the way: man-to-man. Never follows: a zone. Follows, then lets go: a matchup."],
# ch5 spacing (17-19)
[C,"Spacing comes first. One attacker in each area, four to five metres apart."],
[C,"Now one defender cannot guard two players, and every handoff is a long way."],
[D,"Fill the top, both wings, the corner, and keep one player on the block."],
# ch6 cutters (20-23)
[C,"Cutting is your best weapon. Every cut forces the defense to make a decision."],
[C,"The point guard passes to the wing, and cuts through the lane to the weak-side corner."],
[C,"His defender follows to the lane line, and hands him to the back line. The others fill behind the cut."],
[R,"Three defenders exchange players at once. For a moment, nobody is sure who guards whom."],
# ch7 screening responsibilities (24-27)
[C,"Now, screen the defender who has to follow."],
[C,"The corner runs the baseline. His defender follows him across the lane."],
[C,"The post screens the follower. The next defender must leave the post, or give up the corner."],
[R,"He stays home. The pass goes to the corner. Open shot. Screen the responsibility, not the nearest man."],
# ch8 attacking exchanges (28-31)
[C,"An exchange is a moment, not a position. Attack it while it happens."],
[C,"The cut has pulled the defense into an exchange. The ball moves fast: to the top, then to the wing."],
[R,"The wing defender is still coming back from the lane. Catch, and shoot."],
[C,"If he recovers in time, drive the closeout. The back line must help, and the corner is open."],
# ch9 overload (32-35)
[C,"Overload one side. Four attackers on the ball side, one on the weak side."],
[C,"The matchup slides with the overload. One defender is left on the weak side, in the lane."],
[C,"Move the ball to the corner, back to the wing, and skip it to the weak side."],
[R,"One defender cannot guard the rim and the shooter. Long closeout, open shot."],
# ch10 high post and short corner (36-39)
[C,"The high post is the soft spot between the top and the back line."],
[C,"The post flashes to the free-throw line, and catches facing the rim."],
[C,"The middle defender steps up. The low defender slides in to protect the rim."],
[R,"Now the short corner is open. High post to short corner, and an easy finish."],
# ch11 practical game situations (40-42)
[C,"Let's put it together, at game speed."],
[C,"Pass, cut, and fill. The defense exchanges. Quick reversal, a drive, and the help comes."],
[R,"Kick it to the corner. Open shot."],
# ch12 common mistakes (43-47)
[D,"Treating it like a static zone. The ball goes around, nobody moves, every pass is guarded. Cut, and make them exchange."],
[D,"Standing still after passing. The passer watches, and his defender relaxes. Pass, then cut, and make him decide."],
[D,"Cutting without purpose. The cutter runs into a crowded area. Cut into empty space, and fill behind him."],
[D,"Poor spacing. Two attackers in one area, and one defender guards both. Keep four to five metres apart."],
[D,"Ignoring defensive exchanges. The exchange is over before the ball moves. Move the ball while they are still exchanging."],
# ch13 key takeaways (48-50)
[C,"Recognize it first. Watch the cutter's defender: follows, then lets go. That is a matchup."],
[S,"Space the floor. Cut with purpose, and fill behind every cut. Screen the responsibility. Attack the exchange. Overload, and skip. Use the high post."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-023','title':'How to Attack a Matchup Zone','note':'E2A Learn 023. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
