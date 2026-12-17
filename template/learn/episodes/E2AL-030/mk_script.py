import json
# E2AL-030 The Stagger Screen. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 1 introduction (0)
['tag:calm, confident, clear coaching tone',"Two screens, one after the other. One shooter, and a defender who has to get through both."],
[C,"That is the stagger screen: one of the best ways to free a shooter, and to force the defense into a decision."],
[S,"The screens create the advantage. The read decides the shot."],
# 2 understanding (3)
[C,"A stagger is two off-ball screens in a row, for the same cutter."],
[C,"The first screen slows the defender down. The second one finishes the job."],
[S,"Against two screens, the defender has to choose: chase, cut under, or switch. Every choice leaves something open."],
# 3 spacing (6)
[C,"It starts with spacing. Five players, five jobs."],
[C,"The passer holds the ball at the top, with a clear lane to the wing."],
[C,"The shooter starts low, under the screens. The first screener on the lane line, the second one higher, outside the elbow."],
[C,"The fifth player spaces in the weak-side corner, so his defender cannot help."],
# 4 first screener (10)
[C,"The first screener sets the tone."],
[C,"A legal screen: feet wide, arms in, completely still before the contact."],
[C,"He screens the man, not a spot. Then he opens to the ball, ready to be the next option."],
# 5 second screener (13)
[C,"The second screener reads the first one."],
[C,"He sets his screen at the angle the defender is coming from."],
[E,"And he holds it until the shooter has gone past. Leaving early wastes the whole action."],
# 6 timing and angles (16)
[C,"About four metres between the screens: close enough to keep the defender trapped, far enough that one man cannot guard both."],
[C,"The shooter waits until the first screen is set. A step to the baseline, and go."],
[C,"He runs shoulder to shoulder, tight to each screener."],
[C,"The passer delivers as the shooter comes off the second screen, so the ball meets him at the spot."],
# 7 reading the defender (20)
[S,"Now the most important part: read your defender."],
[C,"He trails on your hip: curl."],
[C,"He gets caught on the screens: straight out, catch and shoot."],
[C,"He cheats under the screens: fade."],
[C,"He locks the top: backdoor."],
[S,"Read it on the first screen. Confirm it on the second."],
# 8 straight cut (26)
[C,"The straight cut. The first screen hits the defender, and he trails a step behind."],
[C,"Off the second screen, straight to the wing."],
[C,"Feet set before the ball arrives, chest to the rim. Catch and shoot."],
# 9 curl cut (29)
[C,"The curl. The defender chases on your hip."],
[C,"After the second screen, wrap tight around the screener, toward the rim. Now the screener is between you and your man."],
[C,"The pass leads you into the paint. Two steps, finish."],
[C,"If he chases from the very first screen, don't wait. Curl the first screen, into the middle of the lane."],
# 10 fade cut (33)
[C,"The fade. Your defender anticipates the route and cuts under the screens, to beat you to the wing."],
[C,"Read it, and fade to the corner. The screener seals his way back."],
[C,"The pass goes over the top. Long closeout, open shot."],
# 11 rejecting (36)
[C,"Rejecting the screens. Sometimes the defender takes the path away before you get there."],
[C,"He locks the top side, between you and the screens. Don't run into him."],
[C,"Plant, and go backdoor. The screeners are high, so the paint is empty. Bounce pass, layup."],
# 12 switching (39)
[C,"Counters against switching."],
[C,"When the first screener's defender jumps out to switch, the screener slips to the rim, before contact."],
[C,"The switch is late, and the slip is open."],
[C,"If they switch cleanly, a smaller defender is now guarding the screener. Seal him on the block, and attack the mismatch."],
# 13 secondary actions (43)
[C,"Secondary actions. The first option is not always there."],
[C,"The shooter catches, the defense recovers. No shot."],
[C,"So the second screener follows the ball, and sets a ball screen. Pick and roll against a moving defense."],
[E,"The help steps up, and the roller is open. The stagger keeps working after the first catch."],
# 14 common mistakes (47)
[D,"Screens too close together. One defender guards both, and two screens become one."],
[C,"The right way: about four metres apart."],
[D,"The wrong angle. The defender slides past with no contact."],
[C,"The right way: screen his path."],
[D,"A moving screen. Offensive foul."],
[C,"The right way: completely still before the contact."],
[D,"Poor timing. The shooter leaves before the screen is set."],
[C,"The right way: wait, set up your man, then go."],
[D,"Running without reading. He cuts under, and the shooter runs into him."],
[C,"The right way: he cuts under, so fade."],
[D,"Predetermining the shot. A contested three, with the screener wide open."],
[C,"The right way: take what the defense gives you."],
# 15 key takeaways (59)
[S,"Space the floor. Four metres between legal screens. Wait, set up your man, and run tight. Read the defender on the first screen. And take what the defense gives you."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-030','title':'The Stagger Screen','note':'E2A Learn 030. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
