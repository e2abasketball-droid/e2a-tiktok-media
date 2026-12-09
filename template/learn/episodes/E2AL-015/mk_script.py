import json
# E2AL-015 The Art of Off-Ball Movement. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 1 introduction (0)
['tag:calm, confident, clear coaching tone',"You don't need the ball to create an advantage. Most of the game, you play without it."],
[C,"In European basketball, moving without the ball is a skill: timing, spacing, and reading your defender."],
[S,"Moving all the time is not the same as moving well. Sometimes the best move is to stay still."],
# 2 reading your defender (3)
[C,"Before you move, read three things: your defender, the pressure, and the ball."],
[C,"He denies, with a hand in the passing lane. Go behind him: backdoor."],
[C,"He plays you straight up. Walk him in, and come back out: a V-cut."],
[C,"He sags off toward the paint. Stay wide. The catch is already there."],
[S,"Same player, same spot, three decisions. Your defender tells you which one."],
# 3 v-cut (8)
[C,"The V-cut. Use it when your defender is close, and the passer needs a target."],
[C,"Walk him toward the basket. Slow, so he follows."],
[C,"Plant the inside foot, and explode back out. Change of speed, change of direction."],
[C,"The pass leaves as you push off, and meets you at the spot."],
[C,"Catch with your feet set and your chest to the rim. Now you are a threat."],
# 4 backdoor (13)
[C,"The backdoor cut. The answer to denial."],
[C,"Your defender jumps into the passing lane. Take a step up, so he commits."],
[C,"Then plant, and cut hard behind him, to the rim."],
[C,"The passer reads the same denial: a bounce pass, away from the defender."],
[E,"It only works if the paint is empty. Spacing keeps the lane open for the cut."],
# 5 L-cut (18)
[C,"The L-cut. You start near the block."],
[C,"Walk up the lane line to the elbow. Your defender follows, on your back."],
[C,"At the elbow, cut sharply out to the wing. The right angle creates the space."],
[C,"If he jumps over the top to deny, plant, and go back to the rim."],
# 6 45-degree (22)
[C,"The forty-five degree cut. From the wing, at an angle to the rim, in front of your defender."],
[C,"Use it when he plays behind you, or relaxes off the ball."],
[C,"Step out, then cut at forty-five degrees. Now you are between him and the ball."],
[C,"Show a target hand. The pass leads you to the rim, and you finish with two steps."],
# 7 baseline cuts (26)
[C,"Baseline cuts. The weak-side corner is the hardest player to guard."],
[C,"When the ball goes middle, his defender turns his head to help."],
[C,"That is the moment. Cut along the baseline, behind his back."],
[D,"Arrive when the driver can see you. Too early, and the help is still there."],
# 8 relocating after a pass (30)
[C,"Relocating after a pass. The pass is not the end of your job."],
[C,"If your defender turns to the ball, cut in front of him. Give and go."],
[C,"If he stays between you and the ball, cut through, and fill the empty corner."],
[S,"Pass, read, move. Never pass and watch."],
# 9 moving during penetration (34)
[C,"Moving during penetration. The drive changes every spot."],
[C,"Baseline drive. The corner lifts to the wing, behind the ball."],
[C,"The top player slides behind the drive, as a safety outlet."],
[C,"The weak-side corner reads his man. He helps, so the baseline cut is open."],
[C,"Middle drive. The wing in front of the driver drifts away, and stays in his vision."],
[E,"Never move into the driving lane. Clear it."],
# 10 combining (40)
[C,"Combining cuts and spacing. A full possession, five against five, at game speed."],
[C,"Pass and cut. The defender stays between, so the cutter keeps going, and the floor refills behind him."],
[C,"The ball swings. The wing is denied, so he goes backdoor."],
[C,"The corner defender helps. The corner stayed deep, and the kick-out is open."],
[C,"Possession two."],
[C,"The drive goes baseline. The corner lifts, the top slides behind, and the weak-side corner cuts behind his helper."],
[S,"Watch the left wing. His defender is not helping, so he holds his spot. That is a decision too."],
# 11 common mistakes (47)
[D,"Cutting without reading the defender. He is already in help, and the cut runs into him."],
[C,"The right way: he sags, so stay wide and catch."],
[D,"Poor timing. The cutter arrives before the passer is ready. The window closes."],
[C,"The right way: cut when the passer can deliver."],
[D,"Cutting into occupied space. Two attackers in one spot, and one defender guards both."],
[C,"The right way: fill the empty space."],
[D,"Standing still after passing. Your defender is free to help."],
[C,"The right way: pass, then cut or relocate."],
[D,"Moving into a teammate's driving lane. You bring your defender with you."],
[C,"The right way: clear the lane, and stay ready for the kick-out."],
# 12 key takeaways (57)
[S,"Read your defender. Time your cut with the pass. Fill empty spaces. Move after every pass. Stay out of the driving lane. And when the advantage is already there, hold your spot."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-015','title':'The Art of Off-Ball Movement','note':'E2A Learn 015. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
