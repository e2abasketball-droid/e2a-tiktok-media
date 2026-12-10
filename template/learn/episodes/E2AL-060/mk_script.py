import json
# E2AL-060 The Scram Switch and Mismatch Defense. Chapter titles are NOT spoken: the chapter cards carry them.
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'
L=[
# 0 introduction (0)
['tag:calm, confident, clear coaching tone',"A switch. Now a small guard is stuck on a big man in the post."],
[C,"The entry is coming, unless the defense moves first."],
[S,"Today: the scram switch, and mismatch defense."],
# 1 understanding defensive mismatches (3)
[C,"Mismatches come from many places."],
[C,"A pick and roll switch puts a small defender on the roller."],
[C,"An off-ball screen does the same away from the ball."],
[C,"In transition, the matchups cross."],
[C,"Rotations and broken plays leave the wrong defender on the wrong man."],
[C,"But a small defender on a big man far from the rim can be managed."],
[D,"Sealed one step from the rim, he cannot."],
# 2 recognizing the threat (10)
[C,"So read the threat first."],
[C,"Is he a real post scorer?"],
[C,"Is he deep on the block, or out at the elbow?"],
[C,"Is there an entry angle? From the wing, yes. From the top, harder."],
[C,"Where is the help? How is the floor spaced?"],
[C,"And the shot clock: with four seconds left, there is no time to feed the post."],
[C,"Not every mismatch needs an answer right away."],
# 3 understanding the scram switch (17)
[C,"The scram switch is an off-ball exchange of assignments."],
[C,"The small guard is stuck on the big man inside."],
[C,"A bigger teammate leaves his man and takes the post."],
[C,"The small defender sprints out to the open player."],
[C,"The mismatch is gone before the offense can use it."],
# 4 timing the scram switch (22)
[C,"Timing is everything."],
[C,"Scram before the entry pass, never during it."],
[C,"Go while the ball moves away from the mismatch."],
[C,"Use an offensive relocation, when both defenders can talk."],
[D,"Too late, and the exchange becomes the advantage."],
[C,"The ball reaches the wing, the post is alone, easy entry."],
# 5 assignment responsibilities (28)
[C,"Five defenders, five jobs."],
[C,"The small defender waits for the call, then leaves."],
[C,"The initiator calls it, and takes the post first."],
[C,"Two attackers: the post and the initiator's man. Neither is left open."],
[C,"The other three pressure the ball and guard the lanes."],
[C,"The exchange always protects the immediate pass."],
# 6 protecting the post before the switch (34)
[C,"Until then, the small defender must survive."],
[C,"Front legally, with weak side help behind."],
[C,"The risk: the lob. Without help, a layup."],
[C,"Three quarter: high side, step over as the ball moves."],
[C,"Controlled denial: body in the lane. The risk: a seal."],
[C,"Ball pressure kills the entry angle. The risk: a drive."],
[C,"Each one buys time. None is free."],
# 7 pre-switching (41)
[C,"Pre-switching happens before the screen."],
[C,"The offense wants the small guard switched onto the big."],
[C,"So before the screen, a forward exchanges with the guard."],
[C,"Now the switch is big for big. No mismatch."],
[S,"Pre-switch: prevent it before the screen. Scram: remove it after the switch."],
# 8 defending without switching back (46)
[C,"Sometimes the best answer is to stay."],
[C,"A big on a guard, far from the basket."],
[C,"He gives a cushion, the help sits in the gap."],
[C,"The drive meets a wall: a contested jump shot."],
[C,"A manageable mismatch: do not create a new problem."],
# 9 defensive help and double teams (51)
[C,"No scram available? The team helps."],
[C,"Controlled post help: a step to the ball, then back."],
[C,"The dig: the passer's defender digs, then recovers."],
[C,"A selective double on the first dribble."],
[C,"The weak side rotates to the nearest threat."],
[C,"Everyone recovers to the shooters."],
[D,"Commit too much, and the extra pass finds the open three."],
# 10 offensive counters (58)
[C,"Good offenses attack the exchange."],
[C,"The quick entry, before the exchange is finished."],
[C,"The seal: pin the new defender as he arrives."],
[C,"The backdoor: he runs out too hard. Cut behind him."],
[C,"Relocation and the extra pass: a late closeout, an open three."],
[C,"The re-screen puts the small defender back on the big."],
[S,"Answer with early talk and a ready low man. Sometimes the offense still wins."],
# 11 common mistakes (65)
[D,"No communication. Both defenders take the post."],
[D,"Call it early, and loud."],
[D,"Switching with an immediate threat."],
[D,"Protect the post first, exchange when the ball moves away."],
[D,"Leaving both open. He runs out too early."],
[D,"Stay until the initiator arrives."],
[D,"Overreacting: a double team far from the rim."],
[D,"Contain, help in the gap."],
[D,"Abandoning a shooter."],
[D,"Help from the passer, not the corner."],
[D,"Illegal contact: two hands in the back."],
[D,"A legal position, moving feet."],
[D,"The wrong rotation: two defenders on one shooter."],
[D,"The nearest defender rotates, the next one sinks."],
[D,"Missing the counter: he overplays, the backdoor is open."],
[D,"Run out under control, low man ready."],
# 12 complete game situations (81)
[C,"Four possessions, at game speed."],
[C,"One: a pick and roll switch, then a clean scram switch."],
[C,"Two: a pre-switch, and the mismatch never happens."],
[C,"Three: no exchange. Coordinated help manages the mismatch."],
[C,"Four: a late scram, and the post scores. Then the correction."],
# summary (86)
[S,"Recognize the real threat. Communicate early. Exchange at the right moment. Protect the immediate pass. Stay balanced. And adapt to the offense."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-060','title':'The Scram Switch and Mismatch Defense','note':'E2A Learn 060. ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles are on the cards, not spoken. The edit generator finds each line by its index.','lines':L},open('script.json','w'),indent=1)
print(len(L), sum(len(x[1].split()) for x in L))
