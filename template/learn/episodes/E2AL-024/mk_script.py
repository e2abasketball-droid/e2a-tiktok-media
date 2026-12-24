import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-024 The Matchup Zone Defense (defence; complements E2AL-023 attacking the matchup zone, SAME variant: the E2A
# 2-3 matchup zone, learn/lib/matchup.py). 13 chapters, no spoken chapter titles (silent chapter cards in the pauses).
L=[
['tag:calm, confident, clear coaching tone',"The matchup zone. It looks like a zone. It plays like man-to-man. And that is what makes it so hard to read."],
# ch1 introduction (1-3)
[C,"In lesson twenty-three, we attacked it. Now, we build it, one rule at a time."],
[C,"There are many kinds of matchup zones. We will teach one: the E2A two-three matchup."],
[C,"Every defender has a man and an area, and the five of them share the same rules."],
# ch2 what is a matchup zone (4-7)
[C,"In a normal zone, you guard space. The ball moves, and you move with it."],
[C,"In man-to-man, you guard one player, wherever he goes."],
[C,"The matchup zone does both. You guard the player in your area, like man-to-man. When he leaves your area, you pass him on, and you guard the next one."],
[D,"Man on the ball. Zone behind it."],
# ch3 initial formation (8-10)
[C,"We start in a two-three. X1 and X2 up top. X3, X4 and X5 across the back line."],
[C,"Every defender owns an area. The guards own the top. The back line owns the sides, the paint and the baseline."],
[C,"From here, we look at the offense, before the first pass."],
# ch4 matching (11-14)
[C,"Against two guards, nothing changes. X1 and X2 take the guards, and the back line stays a two-three."],
[C,"Against one guard, we copy the offense. X1 takes the point. X2 takes the right wing. X3, the left forward, steps up to the left wing."],
[C,"X4 and X5 stay on the back line. X4 takes the left corner, and X5 takes the post."],
[D,"Five attackers, five defenders, and no one left over. We count, and we talk."],
# ch5 individual and zonal (15-18)
[C,"Now, every pass is a man-to-man read. The defender on the ball pressures, and keeps him in front."],
[C,"One pass away, you sit on the line, ready to help, ready to close out."],
[C,"Two passes away, you sink into the paint. That is the zone part. The weak side protects the rim."],
[R,"A drive comes. The nearest area steps in, stops the ball, and recovers to his own man."],
# ch6 cuts (19-22)
[C,"Cutters are the real test. The wing passes, and cuts to the basket."],
[C,"His defender goes with him. Body between the cutter and the ball. No free cut through the middle."],
[C,"The cutter keeps going, to the other side of the floor."],
[D,"So when do we stop following? That is the next rule."],
# ch7 passing players (23-26)
[C,"Follow him to the edge of your area: the lane line. Then, hand him to the back line."],
[S,"Call it: Yours! The back-line defender answers: Got him! Only then do you let him go."],
[C,"Now, go back to your area, and pick up the player who fills it. That is the exchange."],
[R,"Here is the wrong exchange. Nobody calls it. Both defenders let him go, and the cutter is open."],
# ch8 screens (27-30)
[C,"Now a screen away from the ball. The shooter runs off it, to the corner."],
[C,"We do not chase him through the screen. He is running into another area, so that defender takes him."],
[C,"The screened defender stays home, on the screener. A switch by area, called early, before the screen arrives."],
[C,"On a ball screen, the guard fights over the top. The screener's defender shows, then recovers to his man."],
# ch9 high post (31-33)
[C,"The high post is the heart of every zone. In ours, it belongs to the post defender, X5."],
[C,"When the post flashes to the middle, X5 goes with him, on the ball side, with a hand in the passing lane."],
[D,"Behind him, X4 steps into the paint to protect the rim. The high post is never empty, and neither is the rim."],
# ch10 reversals (34-36)
[C,"Now, the ball is reversed to the other side."],
[C,"Move on the pass, not on the catch. The new defender on the ball closes out under control."],
[C,"The old ball side drops into the paint. One pass, and the whole picture changes. The matchups stay the same."],
# ch11 rebounding (37-39)
[C,"The shot goes up. In a zone, you look for a body. In the matchup, you already have one."],
[C,"Every defender boxes out his own man. The back line seals the paint, and the guards take the long rebounds."],
[D,"Hit, hold, and then go get the ball."],
# ch12 mistakes (40-45)
[D,"Two defenders follow the same cutter. His teammate is left alone, for an easy shot."],
[D,"Leaving the high post empty. One pass to the middle, and the whole zone collapses."],
[D,"No communication. Silence means a late exchange, and a lost cutter."],
[D,"An exchange at the wrong moment. He lets go in the middle of the paint, and the cutter gets a layup."],
[D,"Losing the weak side. Watching the ball, while the back door opens."],
[D,"No box out. Five defenders, and the offense still gets the second shot."],
# ch13 takeaways (46-48)
[C,"One system. A man and an area for every defender."],
[S,"Copy the set. Pressure the ball, sink on the weak side. Follow to the line, call it, pass it on, go back. Never leave the high post. Box out your man."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-024','title':'The Matchup Zone Defense','note':'E2A Learn 024. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
