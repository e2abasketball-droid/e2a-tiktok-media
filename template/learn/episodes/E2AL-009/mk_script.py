import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'
# no spoken chapter titles: the chapter cards carry them (same as E2AL-005), to keep ONE take under 5,000 characters
L=[
['tag:calm, confident, clear coaching tone',"Help defense and defensive rotations. How five defenders protect the basket, stop penetration, and recover, together."],
# ch1 (1-3)
[C,"Five defenders who guard only their own man. One drive, and nobody helps."],
[C,"Now, a unit. Pressure on the ball. One pass away, in the gaps. The help side protects the rim."],
[C,"The low man stops the drive. The others rotate, and talk. Five players, one defense."],
# ch2 (4-6)
[C,"Off the ball, see three things. Your man. The ball. The basket."],
[C,"Ball, you, man. Closer to the ball than your man, between him and the basket."],
[C,"One hand points at the ball, one at your man. See both, and you can help and still recover. Watch the driving lanes, not only the dribble."],
# ch3 (7-10)
[C,"Your position depends on the ball. On the ball: pressure."],
[C,"One pass away: in the gap, ready to stop the drive. Some teams deny instead, with a hand in the lane. That depends on your philosophy, the opponent, and the scouting report."],
[C,"Two passes away: help side, one foot in the paint. The lowest one is the low man."],
[C,"When the ball moves, all five move, while the pass is in the air."],
# ch4 (11-15)
[C,"The ball handler beats his defender. The nearest helper sees it first."],
[C,"A stunt: one step in, then back. The driver hesitates, his defender recovers, and the helper returns to his man."],
[C,"When the drive is free, the helper commits. He stops the ball, and on the kick-out, closes out to his own man."],
[D,"Help too early, and the pass beats you. An open three."],
[D,"Help too late, and the driver is already in the lane."],
# ch5 (16-20)
[C,"The low man: the lowest weak-side defender, the last layer."],
[C,"On a baseline drive, he meets the ball before the restricted area."],
[C,"On a middle drive, he holds the rim, and meets the ball at the edge of the paint."],
[C,"In the pick and roll, he tags the roller, so the big can recover."],
[C,"When he helps, his man is open. Another defender rotates down, and the low man calls it, early."],
# ch6 (21-26)
[C,"The baseline drive, step by step."],
[C,"One. The wing beats his defender to the baseline."],
[C,"Two. The low man meets him outside the restricted area."],
[C,"Three. The weak side sinks, and the top defender fills the middle."],
[C,"Four. The ball is kicked out to the corner."],
[C,"Five. Everyone rotates one player up. The beaten defender sprints to the top. The ball-side corner never leaves his shooter."],
# ch7 (27-30)
[C,"A middle drive is different. The help is already in the gap."],
[C,"The gap defender steps in. The low man holds the rim. The weak side sinks."],
[C,"On the kick-out, the helper recovers with a short closeout. Nobody else rotates."],
[S,"Baseline drives need the low man, and a rotation. Middle drives need gap help, and a recovery."],
# ch8 (31-35)
[C,"Sometimes two weak-side players are exposed, and one defender is between them."],
[C,"The X-out. The high defender closes out to the corner. The low man runs out to the wing. Their paths cross."],
[C,"The top defender stays home, and the beaten defender takes the driver."],
[D,"It needs a call before the pass, and controlled closeouts."],
[D,"The wrong rotation. Both defenders take the corner, and the wing is open."],
# ch9 (36-40)
[C,"Arriving is not enough. Contest the shot, and stop the drive."],
[C,"Sprint, then chop your feet. Hand high, weight back, a wide stance."],
[C,"A shooter: close out tight, high hand. A driver: give space, take away his strong hand."],
[C,"Out of control, he drives past you, and the next pass is open."],
[C,"Under control, he cannot shoot or drive. When he passes, jump to the ball."],
# ch10 (41-50)
[D,"Watching only the ball. Your man cuts behind you. See both."],
[D,"Losing your man. Keep him in your vision."],
[D,"Helping off a dangerous shooter. Stay home."],
[D,"Helping too late. Stop the ball early."],
[D,"Two defenders on the same player. Call it, and split the work."],
[D,"An empty rim. There is always a low man."],
[D,"Silence. Talk on every rotation."],
[D,"Closing out without balance. Chop your feet."],
[D,"A static weak side. When the ball moves, you move."],
[D,"Helping, and staying there. Help, then recover."],
# ch11 (51-57)
[C,"Three possessions. Possession one, at game speed."],
[C,"Now, slowly. The gap defender stops the drive, and recovers on the kick-out. A controlled closeout. No good shot."],
[C,"If the helper stays in the paint, the shooter is open."],
[C,"Possession two."],
[C,"A baseline drive. The low man meets it, and the defense X-outs. Both shooters covered."],
[C,"Possession three."],
[C,"Pick and roll. The low man tags the roller, and the big recovers. Kick-out. Extra pass. A controlled closeout."],
[S,"See the ball and your man. Protect the basket. Help with purpose. Rotate together. Communicate. Recover under control. Finish the possession."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-009','title':'Help Defense and Defensive Rotations','note':'E2A Learn 009. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
