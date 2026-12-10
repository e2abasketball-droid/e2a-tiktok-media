import json
# E2AL-040 The Triangle-and-Two Defense. Chapter titles are NOT spoken: the chapter cards carry them.
# Defence numbering on screen: X1 chaser on target O1, X2 chaser on target O2; triangle X5 top, X3 low left, X4 low right.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 1 understanding (0)
['tag:calm, confident, clear coaching tone',"Two players are beating you. So three defenders play zone, and two never leave their man."],
[C,"The triangle-and-two. Three defenders in a triangle. Two chasers, each glued to one scorer."],
[S,"Take the ball from both creators, protect the rim, and make the other three beat you."],
[C,"The box-and-one takes away one player. The triangle takes away two, with only three left in the zone."],
# 2 variations (4)
[C,"The triangle can point up, or down."],
[C,"One high, two low: strong at the rim, but the wings and corners are far away."],
[C,"Two high, one low: better on the perimeter, but the baseline is open."],
[S,"We use one high, two low. One set of rules, every time."],
# 3 individual defenders (8)
[C,"The chasers keep the ball out of their man's hands."],
[C,"One pass away, deny. Hand in the lane."],
[C,"Two passes away, sag, close enough to deny the next pass."],
[C,"Off-ball screen: the chaser goes over. The zone defender bumps the cutter, then gets back."],
[C,"If he catches, contest every shot."],
[E,"And talk, to each other and to the zone."],
# 4 zone defenders (14)
[C,"The top defender plays the ball and closes the high post."],
[C,"The low defenders protect the rim and the baseline. One is always at the rim."],
[C,"They help from the gap, and talk on every pass."],
[S,"Three defenders cannot cover everything. Make the open shot the worst one."],
# 5 rotations (18)
[C,"Ball at the top: the top defender plays it. The low defenders hold the lane."],
[C,"Wing: the top defender closes out. Near low on the block, far low at the rim."],
[C,"Corner: the near low defender closes out. The far one slides to the block, the top drops to the elbow."],
[C,"High post: the top defender plays him. The lows hold the rim."],
[C,"Weak side: everyone moves on the flight of the ball. The chasers never leave their men."],
# 6 target receives (23)
[C,"Sometimes a target catches it."],
[C,"The chaser closes out under control. High hands, no reach."],
[C,"The nearest zone defender shades the gap, one step."],
[C,"On the drive, one stunt, the low man at the rim, then everyone recovers."],
[D,"No double team. Help too much, and the pass goes exactly where you left."],
# 7 two-player actions (28)
[C,"Now the targets play together."],
[C,"Ball screen between them: the chasers switch. The zone stays home."],
[C,"Off-ball screen between them: switch, call it early."],
[C,"Handoff, or screening exchange: same rule. Each target always has a chaser."],
[E,"The chasers switch with each other. Never with a zone defender."],
# 8 vulnerabilities (33)
[C,"The weak spots."],
[C,"The high post. A catch in the middle, and the low defenders must choose."],
[C,"Corner spacing and quick reversal. One top defender cannot cover both wings."],
[C,"Interior overload. Two attackers against one low defender."],
[C,"A secondary creator. If a third player can attack, it's three on three."],
[C,"And offensive rebounding."],
[S,"Against a balanced team, this defense breaks."],
# 9 rebounding (40)
[C,"When the shot goes up, find a body."],
[C,"Each zone defender takes the nearest attacker in his area. Legal contact, forearm and hips."],
[C,"The chasers box out their own men. Two hands on the ball."],
[C,"If the structure breaks: rim first, then the triangle, then the targets."],
# 10 when to use (44)
[C,"Use it when two players create most of the offense, and the other three don't."],
[C,"Or to change the rhythm, when your defense cannot stop those two."],
[S,"Compared with the box-and-one: one more creator taken away, but more open space."],
# 11 common mistakes (47)
[D,"Losing balance. Two go to the ball, the rim is empty."],
[D,"The right way: one on the ball, one at the rim."],
[D,"A chaser gambling for the steal. Back cut, layup."],
[D,"The right way: deny, but stay between him and the rim."],
[D,"Too much help on a target. The double team leaves a shooter."],
[D,"The right way: one step, then back."],
[D,"Poor interior protection. The post seals behind him."],
[D,"The right way: rim first."],
[D,"A weak-side shooter left open."],
[D,"The right way: close out on the flight."],
[D,"Unclear screen rules. A zone defender switches onto a target."],
[D,"The right way: chaser over, zone bump and recover."],
[D,"No communication. Both chasers follow the ball."],
[D,"The right way: call the switch early."],
[D,"No box out. The crasher scores."],
[D,"The right way: find a body, secure the ball."],
# 12 complete game situations (63)
[S,"Three possessions. Game speed first."],
[C,"One. Both targets denied. The offense settles for a contested shot."],
[C,"Two. Screens to free them. The chasers switch, the zone bumps and recovers."],
[C,"Three. A flash to the high post, a pass to the baseline. Not enough defenders for the space."],
[S,"One creator: box-and-one. Two creators: triangle-and-two. A balanced team: neither."],
[S,"Deny both targets. Keep the triangle balanced. Switch only between chasers. Box out every shot."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-040','title':'The Triangle-and-Two Defense','note':'E2A Learn 040. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
