import json
# E2AL-032 The Box-and-One Defense. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 1 understanding the box-and-one (0)
['tag:calm, confident, clear coaching tone',"One player is beating you every night. So four defenders play zone, and the fifth never leaves him."],
[C,"That is the box-and-one. Four defenders in a box. One defender, the chaser, guards the most dangerous player all over the floor."],
[S,"The goal: take the ball out of his hands, and make the other four beat you."],
[C,"Use it when one scorer carries the offense: for a whole game, or a few possessions to change the rhythm."],
# 2 individual responsibilities (4)
[C,"Every defender has one job."],
[C,"The two top defenders guard the top and the wings: stop the drive, contest the shot."],
[C,"The two low defenders guard the blocks, the short corners and the corners: protect the rim, and rebound."],
[C,"The chaser guards the target, wherever he goes. He never joins the zone."],
[S,"Two up, two down, one attached. Every gap belongs to someone."],
# 3 defending the targeted player (9)
[C,"The chaser's first job is to stop the catch."],
[C,"One pass away, he denies: hand in the passing lane, eyes on his man and the ball."],
[C,"When the target cuts, the chaser stays attached, on his hip, all the way."],
[C,"If he does catch it, the chaser is already there. High hands, contest the shot, no easy look."],
[E,"But no gambling. No reaching, no jumping the lane. A foul or a back cut gives him exactly what he wants."],
# 4 zone rotations (14)
[S,"Now the box. One rotation system, every time."],
[C,"Ball at the top: the top defenders split it. The low defenders hold the lane lines."],
[C,"Ball on the wing: the near top defender closes out. The far one sinks to the free-throw line. The near low defender takes the block, the far one protects the rim."],
[C,"Ball in the corner: the near low defender closes out. The other low defender slides across to the block. The near top defender drops to the elbow, and the far one sinks to the middle."],
[C,"Ball into the high post: both top defenders pinch in, and the low defenders hold the rim."],
[C,"Ball to the other side: the same rules, mirrored. Everyone moves while the ball is in the air."],
# 5 when the targeted player receives the ball (20)
[C,"Sometimes the target still gets the ball."],
[C,"On the perimeter, the chaser closes out tight. The nearest zone defender shades toward him, without leaving his area."],
[C,"If he drives, the help comes from the gap, and the low defender steps up at the rim. Then everyone recovers."],
[C,"If he catches in the post, the near low defender digs, and the chaser stays behind him."],
[S,"The rule: help on the ball, but never leave a shooter one pass away."],
# 6 defending screening actions (25)
[C,"The offense will screen to free him."],
[C,"On an off-ball screen, the chaser goes over the top. The zone defender in that area bumps the cutter for one step, then gets back to his spot."],
[C,"On a ball screen, the chaser fights over. The screener's zone defender shows, then recovers."],
[E,"Talk early. Temporary help, not a switch. The chaser never trades his man with a zone defender."],
# 7 defensive vulnerabilities (29)
[C,"Every defense has weak spots."],
[C,"The high post: a catch in the middle of the box, with four defenders around it."],
[C,"Overloads: three attackers on one side, against two zone defenders."],
[C,"Baseline movement: a cutter running behind the low defenders, short corner to short corner."],
[C,"A strong second creator. If he can score, it is four against four."],
[C,"Rebounding: zone defenders have no man, so a crasher finds the gap."],
[D,"And too much attention on the target. Watch him too long, and the cutter behind you is open."],
# 8 defensive rebounding (36)
[C,"When the shot goes up, the box becomes a rebounding unit."],
[C,"Each zone defender finds the nearest attacker in his area, makes contact, and holds him off the glass."],
[C,"The chaser contests the shot, then boxes out the target. He doesn't leak out."],
# 9 when to use the box-and-one (39)
[C,"It works best when one player creates most of the offense: a big scorer, or a guard who runs everything."],
[C,"Against a balanced team, with three or four players who can create, it is risky. The chaser takes away one option, and the box must stop the rest."],
# 10 complete game situations (41)
[S,"Three possessions."],
[C,"One. The target fights for the ball. The chaser denies, the box stays home. He never catches, and the offense settles for a tough shot."],
[C,"Two. A screen to free him. The chaser goes over, the zone defender bumps and recovers. The catch is late, and the shot is contested."],
[C,"Three. The offense finds the weakness. A flash to the high post, a pass to the short corner. The box watched the target, and gave up a layup."],
[S,"Four defenders guard space, one guards a player. Deny the target. Keep the box balanced. Help, and recover. And box out on every shot."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-032','title':'The Box-and-One Defense','note':'E2A Learn 032. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
