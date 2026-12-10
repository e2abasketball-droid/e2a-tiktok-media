import json
# E2AL-031 Attacking a Switching Defense. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; E='tag:clear, emphatic'; D='tag:clear, decisive'
L=[
# 0 introduction (0)
['tag:calm, confident, clear coaching tone',"A ball screen. The defense switches. The advantage is gone."],
[C,"Or is it? Today: recognize, manipulate and punish the switch."],
[S,"Attacking a switch is much more than isolating a mismatch."],
# 1 understanding switching defense (3)
[C,"Teams switch to take the screen away: the two defenders simply exchange players."],
[C,"The ball handler is contained, the roller is covered, and the screen's advantage disappears."],
[S,"But every switch has a price."],
[C,"Size and speed mismatches. A missed call. A moment of separation. A small defender on the wrong side of the post."],
# 2 recognizing mismatches (7)
[C,"This switch creates two mismatches."],
[C,"Inside, a smaller defender is now guarding the screener."],
[C,"Outside, a slower big is guarding the ball handler."],
[S,"But a mismatch is only an advantage if the floor is spaced to use it."],
[C,"Here, the other four stand and watch. The help is loaded, and the shot is contested."],
[C,"Here, they space the floor. The helper has to stay home, and the big is alone in space."],
# 3 slipping the screen (13)
[C,"Some defenses switch before the screen happens."],
[C,"The screener reads it: his defender jumps out early."],
[C,"So he never sets the screen. He slips to the rim, into the space the switch left."],
[C,"He leaves as the defender commits, not before. The pass goes over the top, early."],
[C,"The weak side stays wide: the low man is too far to help."],
[D,"But slip against a defender who is not switching, and you run into him."],
[C,"No screen, no advantage. Read the switch first, then slip."],
# 4 ghost screens (20)
[C,"The ghost screen: the screener runs in, then pops out before contact."],
[C,"Two defenders, one decision, a moment of hesitation."],
[C,"If both go to the ball, the ghost is open for the shot."],
[C,"If they stay home, the ball handler attacks the space. The help comes: kick out, shot."],
[C,"If they switch cleanly, nothing is lost. Flow into the next action."],
# 5 sealing after a switch (25)
[C,"Now the switch is made, and a small defender is on the roller."],
[C,"Seal him early. Wide base, low hips, legal arms. No pushing."],
[C,"Sit deep, near the rim. One step from a layup."],
[C,"Improve the angle: the corner lifts to the wing, and the entry comes from the side."],
[C,"If he fronts the post, check the weak side. The low man is behind him, so the lob is gone."],
[C,"Swing the ball. Now he is on the wrong side of the seal. High to low, finish."],
# 6 re-screening (31)
[C,"When the defense is comfortable switching, screen again."],
[C,"A re-screen from a new angle. The same two defenders must talk again."],
[C,"One of them is late. The low man has to tag the roller, and the corner is free."],
[C,"Or screen the mismatch itself. A shooter sets a ball screen on the slow big."],
[C,"The big switches onto a shooter, and the closeout is late."],
# 7 punishing defensive help (36)
[C,"Smart defenses send help to a mismatch."],
[C,"A helper digs on the post. The post passes out, early."],
[C,"The shooter has relocated. The closeout is hard, so one more pass: an open corner three."],
[C,"When the big is attacked, the low man helps at the rim: baseline cut behind him."],
[S,"All five players exploit the mismatch: the one with the ball, and the four who make help costly."],
# 8 defensive counters (41)
[C,"Defenses have counters."],
[C,"The scram switch: a helper fronts the post, and the small defender runs out."],
[C,"Beat it with speed: pass to his man before he gets there."],
[C,"Pre-switches and early help remove the mismatch early. Answer with slips, and cutters behind the help."],
[C,"The post double team. Pass out on the catch, before the trap closes."],
# 9 common mistakes (46)
[D,"Isolating every mismatch. The defense loads up and waits."],
[C,"The right way: draw help, then move the ball."],
[D,"Stopping the movement. Four players watch, the helpers sit in the lane, and the entry is stolen."],
[C,"The right way: keep moving, so every helper leaves somebody."],
[D,"Slipping without reading. The defender never switched."],
[C,"The right way: slip when the switch comes early."],
[D,"A poor entry angle. From the top, straight into the defender's hands."],
[C,"The right way: lift to the wing, enter from the side."],
[D,"Letting the defense recover. Too many dribbles, and the scram erases it."],
[C,"The right way: attack the moment the switch happens."],
[D,"Forcing a contested shot into a double team."],
[C,"The right way: kick it out for the open shot."],
# 10 complete game situations (58)
[C,"Three possessions, at game speed."],
[C,"One: the switch comes early, and the screener slips to the rim."],
[C,"Two: a legal seal, a better angle, a deep catch."],
[C,"Three: help on the mismatch. Kick out, swing, open shooter."],
# summary (62)
[S,"Recognize the switch. Use the mismatch, don't just isolate it. Slip and ghost before the switch, seal and re-screen after it. When help comes, move the ball. Five players attack the switch."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-031','title':'Attacking a Switching Defense','note':'E2A Learn 031. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
