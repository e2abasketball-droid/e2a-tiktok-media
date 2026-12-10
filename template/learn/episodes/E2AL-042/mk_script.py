import json
# E2AL-042 How to Attack a Triangle-and-Two Defense (offense view of E2AL-040). Chapter titles are NOT spoken: the cards carry them.
# Coach frame shared with E2AL-040: targets O1 (point guard) and O2 (scorer); X1 chaser on O1, X2 chaser on O2;
# triangle X5 top, X3 low left, X4 low right. Secondary creators: O3, O4, O5.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# intro (0)
['tag:calm, confident, clear coaching tone',"Two defenders follow your two best players everywhere. The other three play zone."],
[C,"The triangle-and-two. Built to take away two creators, and dare the other three to beat it."],
[S,"So don't beat it with two players. Beat it with five."],
# 1 recognizing (3)
[C,"First, recognize it. Send both of your creators through the lane."],
[C,"If only their two defenders follow them, those are the chasers."],
[C,"The other three hold a triangle: one at the top, two low."],
[C,"Watch what the defense wants: the chaser denies, the triangle helps behind him."],
[S,"Every pass you force to a target is the pass they are waiting for."],
# 2 attacking the zone (8)
[C,"Three defenders cannot guard five spots."],
[C,"Put a passer in the high post, in the middle of the triangle."],
[C,"Fill the corners. The low defenders have to cover the rim and the baseline."],
[C,"A player in the short corner sits behind the low defender."],
[C,"Cut through the gaps, reverse the ball. Every pass stretches the triangle."],
[C,"One high, two low: attack the wings, the elbows and the high post."],
[C,"Two high, one low: attack the baseline and the short corners."],
# 3 decoys (15)
[C,"Your targets don't need the ball to hurt the defense."],
[C,"Send one target to the weak side. His chaser has to go with him."],
[C,"The other one clears to the far corner. Two defenders, out of the action."],
[C,"Now it's three on three, with all the space on the ball side."],
[E,"Purposeful movement beats demanding the ball."],
# 4 screening (20)
[C,"Now use the targets in screens, and make the defense talk."],
[C,"A legal screen: feet set, arms in, still before contact."],
[C,"Screen a chaser. The zone has to help on the target, and the screener is open."],
[C,"A target sets the ball screen. His chaser stays with him, so the ball handler turns the corner."],
[C,"Target screens target: the chasers must switch. Slip it before the switch is called."],
[C,"And if a chaser overplays the denial, go backdoor."],
# 5 high post (26)
[C,"The high post is the heart of the triangle."],
[C,"Catch at the free-throw line, and face the rim."],
[C,"If nobody steps up, shoot it."],
[C,"If a low defender steps up, hit the baseline cutter behind him."],
[C,"If the weak side helps, kick it out."],
[C,"Or put it on the floor, and attack the gap."],
# 6 overloads (32)
[C,"Overload one side: wing, corner and short corner."],
[C,"One low defender cannot guard the corner and the short corner. Someone has to choose."],
[C,"Keep the targets moving on the other side, so their chasers cannot help."],
[S,"If the triangle shifts in time, don't force it. Reverse the ball."],
# 7 secondary playmaking (36)
[C,"The defense is built to stop two players. So the other three must create."],
[C,"A pick and roll between two non-targets. The top defender is alone against two."],
[C,"A wing drives the gap, draws the low defender, and kicks to the corner."],
[E,"The targets are not your only threats. Three more attackers, and the defense runs out of answers."],
# 8 reintroducing the targets (40)
[C,"Now bring the targets back."],
[C,"When the triangle collapses, a target relocates into the open space."],
[C,"A screen for a target, while his chaser is still helping."],
[C,"Confusion: the targets cross, the call is late, and one is open."],
[C,"A backdoor cut, when the chaser turns his head."],
[C,"Or one more pass. The extra pass finds the target in rhythm."],
# 9 common mistakes (46)
[D,"Forcing the pass to a target. The chaser jumps the lane. Turnover."],
[C,"The right way: move the ball, and let the target move without it."],
[D,"Passive secondary creators. They catch, and they look for a target."],
[C,"The right way: catch, attack the gap, make a play."],
[D,"Poor spacing. Two players in the same gap."],
[C,"The right way: one high, one low, the corners filled."],
[D,"A static high post. He never gets the ball."],
[C,"The right way: flash to the open spot, as the ball moves."],
[D,"The same screen, every time. The chasers switch it easily."],
[C,"The right way: slip it, and change the screener."],
[D,"A contested shot after one pass."],
[C,"The right way: reverse the ball, and take the open shot."],
# 10 complete possessions (58)
[S,"Three possessions. Game speed first, then the read."],
[C,"Possession one."],
[C,"The secondary creators attack the triangle. High-post catch, the low defender steps up, the baseline cut scores."],
[C,"Possession two."],
[C,"The targets screen for each other. The switch is late, and the screener slips to the rim."],
[C,"Possession three."],
[C,"Reversal, drive, kick, extra pass. The triangle shifts every time, until a target is open."],
# summary (65)
[S,"Recognize it. Attack the three-player zone. Use the targets to move and screen. Let everyone create. Then bring the targets back."],
[S,"A defense built for two players loses to five who think together."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-042','title':'How to Attack a Triangle-and-Two Defense','note':'E2A Learn 042. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
