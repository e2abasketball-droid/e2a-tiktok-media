import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'
# V6 (owner tactical review 20 Dec 2026): ONE help system for the whole lesson. The low man gives the main help and meets
# the drive before the restricted area; the nearest defender only stunts and recovers (never leaves the closest pass);
# after the help the others rotate: high defender to the corner, beaten defender to the open wing, the helper stays with
# the driver. Variant: rotate up with X1. ONE new continuous Nathaniel take (no V3 splice). Lines carry a KEY (3rd field):
# the edit generator finds every line by its key. No spoken chapter titles (the chapter cards carry them).
L=[
['tag:calm, confident, clear coaching tone',"Help defense and defensive rotations. How five defenders protect the basket, stop penetration, and recover, together.",'intro'],
# ch1 five-player responsibility
[C,"Five defenders who guard only their own man. One drive, and nobody helps.",'iso'],
[C,"Now, a unit. Pressure on the ball. One pass away, in the gaps. The help side protects the rim.",'unit'],
[C,"The low man stops the drive. The others rotate, and talk. Five players, one defense.",'unit2'],
# ch2 ball, you, man
[C,"Off the ball, see three things. Your man. The ball. The basket.",'see'],
[C,"Ball, you, man. Closer to the ball than your man, between him and the basket.",'byu'],
[C,"One hand points at the ball, one at your man. See both, and you can help and still recover. Watch the driving lanes, not only the dribble.",'pistols'],
# ch3 one pass away, two passes away
[C,"Your position depends on the ball. On the ball: pressure.",'onball'],
[C,"One pass away: in the gap, ready to stunt at the drive. Some teams deny instead, with a hand in the lane. That depends on your philosophy, the opponent, and the scouting report.",'gap'],
[C,"Two passes away: help side, between your man and the middle of the floor. In this system, that means one foot in the paint; spacing and shooters can move it. The lowest one is the low man.",'helpside'],
[C,"When the ball moves, all five move, while the pass is in the air.",'move'],
# ch4 stunt and help
[C,"The ball handler beats his defender. Two defenders react: the nearest defender, and the low man.",'beat'],
[C,"The nearest defender stunts: one quick step in, then straight back. The driver hesitates, and his defender recovers.",'stunt'],
[C,"A stunt is not a full help. When the drive keeps coming, the low man gives the full help, and stops the ball before the restricted area.",'help'],
[C,"The stunting defender is already back on the closest pass. The others get ready to rotate.",'help2'],
[D,"Leave the closest pass too early, and the pass beats you. An open three.",'early'],
[D,"Help too late: the low man waits under the basket, and the driver is already at the rim.",'late'],
[C,"Read it early. The low man steps up before the restricted area, the high defender drops behind him, and the rotation is on.",'lateok'],
# ch5 the low man
[C,"The low man: the lowest weak-side defender, the last layer.",'lmwho'],
[C,"On a baseline drive, he meets the ball before the restricted area.",'lmbase'],
[C,"On a middle drive, he steps up early, and meets the ball at the edge of the paint. He never waits under the rim.",'lmmid'],
[C,"In the pick and roll, he tags the roller, so the big can recover.",'lmtag'],
[C,"When he helps, his man is open. The high defender drops to cover him, and the low man calls it, early.",'lmrot'],
# ch6 baseline-drive rotation
[C,"The baseline drive, step by step.",'b0'],
[C,"One. The wing beats his defender to the baseline.",'b1'],
[C,"Two. The low man meets him outside the restricted area.",'b2'],
[C,"Three. The weak side sinks, and the top defender fills the middle.",'b3'],
[C,"Four. The ball is kicked out to the corner.",'b4'],
[C,"Five. The low man stays with the driver. Everyone else rotates one player up, and the beaten defender sprints to the top. The ball-side corner stays attached to his shooter.",'b5'],
# ch7 middle-drive rotation
[C,"A middle drive. The nearest defender is the gap defender, one pass away.",'m1'],
[C,"He only stunts, and recovers. If he helps all the way, the closest pass is open, and that pass gives the defense the least time to recover.",'m2'],
[C,"So the low man steps up, and stops the ball at the edge of the paint. The high defender drops to the low man's man.",'m3'],
[C,"On the kick-out, the high defender closes out to the corner. The beaten defender recovers to the open wing, and the low man stays with the driver.",'m4'],
[S,"Baseline or middle, the same principle. The low man helps. The nearest defender stunts and recovers. The others rotate behind the help.",'msum'],
# ch8 the X-out
[C,"When the low man helps, two weak-side shooters are left, with one defender between them.",'x1'],
[C,"The X-out. The low man stops the drive, and stays with him. The high defender drops to the corner.",'x2'],
[C,"The beaten defender does not stop. He recovers to the open wing. The top defender stays home.",'x3'],
[D,"It needs a call before the pass, and controlled closeouts.",'x4'],
[C,"A three-player variant: the top defender rotates to the wing, and the beaten defender sprints to the top.",'xvar'],
[D,"The wrong rotation. The low man helps, then runs out to the wing as well, while the beaten defender stands and watches. The wing is open.",'xwrong'],
# ch9 closeouts
[C,"Arriving is not enough. Contest the shot, and stop the drive.",'c1'],
[C,"Sprint, then chop your feet. Hand high, weight back, a wide stance.",'c2'],
[C,"A shooter: close out tight, high hand. A driver: give space, take away his strong hand.",'c3'],
[C,"Out of control, he drives past you, and the next pass is open.",'c4'],
[C,"Under control, he takes away the easy shot and the straight-line drive. When he passes, jump to the ball.",'c5'],
# ch10 ten common mistakes
[D,"Helping, and staying there. The nearest defender stunts, then recovers to his man. The full help belongs to the low man.",'e1'],
[D,"Watching only the ball. Your man cuts behind you. See both.",'e2'],
[D,"Losing your man. Keep him in your vision.",'e3'],
[D,"Helping off a dangerous shooter. Stay home.",'e4'],
[D,"Helping too late. The low man stops the ball early.",'e5'],
[D,"Two defenders on the same player. Call it, and split the work.",'e6'],
[D,"An empty rim. There is always a low man.",'e7'],
[D,"Silence. Call the ball, and talk on every rotation.",'e8'],
[D,"Closing out without balance. Chop your feet.",'e9'],
[D,"A static weak side. When the ball moves, you move.",'e10'],
# ch11 three possessions
[C,"Three possessions. Possession one, at game speed.",'p1'],
[C,"Now, slowly. The gap defender stunts, and recovers. The low man stops the drive. The high defender drops to the corner, the beaten defender recovers to the wing, and the low man stays with the driver. No good shot.",'p1slow'],
[C,"If the gap defender helps and stays, the closest pass is open.",'p1wrong'],
[C,"Possession two.",'p2'],
[C,"A baseline drive. The low man meets it, and stays. X-out: the high defender takes the corner, the beaten defender takes the wing. Both shooters covered.",'p2slow'],
[C,"Possession three.",'p3'],
[C,"Pick and roll. The low man tags the roller, and the big recovers. Kick-out. Extra pass. A controlled closeout.",'p3slow'],
[S,"See the ball and your man. Protect the basket. Stunt, then recover. The low man helps. Rotate together. Communicate. Recover under control.",'sum'],
['tag:calm, warm, confident',"E2A Learn. More than a game.",'outro'],
]
assert len({x[2] for x in L}) == len(L)
json.dump({'id':'E2AL-009','title':'Help Defense and Defensive Rotations','version':'V6',
           'note':'E2A Learn 009 V6. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its key.',
           'lines':[[a,b] for a,b,_ in L],'keys':[k for _,_,k in L]},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt([[a,b] for a,b,_ in L])
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
