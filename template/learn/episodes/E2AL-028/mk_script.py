import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-028 Post Defense and Double Teams (defense, individual). 13 chapters, no spoken chapter titles (silent chapter
# cards in the pauses before each chapter). Eight numbered examples. ONE take < 5,000 characters.
L=[
['tag:calm, confident, clear coaching tone',"Post defense and double teams. Stop the scorer closest to the rim, without giving up open shots."],
# ch1 introduction (1-3)
[C,"The post player is closest to the basket. One catch, one turn, two points."],
[C,"Good post defense starts before the catch. Position, anticipation, and help."],
[C,"You can also send a second defender. But every double team leaves someone open."],
# ch2 preventing deep post position (4-7)
[C,"He wants to seal you as close to the rim as possible."],
[C,"Meet him early. Low hips, strong legs. Hold your ground, and move him higher, away from the block."],
[D,"Use your body, not your hands. A light touch to feel him is legal. A push is a foul."],
[C,"Every metre you take away from him makes his shot harder."],
# ch3 defending behind (8-11)
[C,"Example one. Defending behind. The post is high, outside the block."],
[C,"The defender stays behind him. Chest close, one hand up to bother the catch."],
[C,"The advantage: no lob, and the help stays home. The risk: he catches the ball."],
[D,"So stay tight. Take away his turn, and keep his back to the rim."],
# ch4 three-quarter denial (12-15)
[C,"Example two. Three-quarter denial. Ball on the wing: the defender plays the high side."],
[C,"One arm and one leg in the passing lane. The easy pass to his chest is gone."],
[C,"When the ball goes toward the corner, step over the top, in front of him. Never go behind."],
[D,"The advantage: you deny the easy entry. The risk: lose contact, and he seals you."],
# ch5 full-front denial (16-19)
[C,"Example three. Full-front denial. He already has deep position, so the defender fronts him."],
[C,"The direct pass is gone. The only pass left is the lob."],
[R,"That is why the weak-side defender must be in the paint. Here he comes, and takes the lob away."],
[D,"The advantage: no catch at all. The risk: without help, the lob is a layup."],
# ch6 defending the entry pass (20-23)
[C,"Defending the entry pass is a team job."],
[C,"The defender on the passer pressures the ball. Active hands, no easy angle."],
[R,"The post defender reads the pass, and beats him to the ball."],
[D,"A slow entry pass becomes a turnover."],
# ch7 baseline and middle moves (24-27)
[C,"If he catches it, make the shot difficult. Do not reach for the ball."],
[C,"The baseline move. He drops toward the baseline. Slide, keep your chest in front, and cut him off."],
[C,"The middle move. He turns into the lane. Stay down on his fakes."],
[D,"Contest with your arms straight up, inside your own cylinder. Vertical is legal. Jumping into him is a foul."],
# ch8 digging and recovering (28-31)
[C,"Example four. A short help from a perimeter defender: the dig."],
[C,"The post dribbles to the middle. The guard at the top steps in, with his hand at the ball."],
[C,"He digs from one pass away, never from a shooter in the corner."],
[R,"The ball comes out, and he is already back, under control."],
# ch9 double-teaming from the baseline (32-35)
[C,"Example five. The double team from the baseline, after the first dribble."],
[C,"He puts the ball on the floor, toward the baseline. That dribble is the trigger."],
[C,"The low man comes across, from his blind side. High hands, no fouls."],
[D,"Behind the trap, the weak side sinks. Someone always protects the rim."],
# ch10 double-teaming from the perimeter (36-39)
[C,"Example six. The double from the perimeter, right on the catch."],
[C,"The passer's defender drops on the catch, from the high side. The post has no time to turn."],
[C,"The advantage: he cannot read it. The risk: the passer is open."],
[D,"So the rest of the defense is already moving."],
# ch11 defensive rotations after the double team (40-44)
[C,"Every double team leaves one attacker open. The rotation decides what kind of shot he gets."],
[C,"Example seven. The pass goes back out. The nearest defender closes out, and everyone rotates."],
[R,"The trapper does not stand and watch. He sprints to the open man."],
[C,"Example eight. The skip pass. The defender who sank closes out under control. High hand, no fly-by."],
[S,"Protect the rim first, then the open shot. Talk on every rotation."],
# ch12 common mistakes (45-50)
[D,"Allowing deep catches. He catches on the block, one turn, two points. Fight early, and move him higher."],
[D,"Losing contact before the entry pass. He watches the ball, and gets sealed. Keep contact, and see the ball."],
[D,"Fronting without weak-side help. The lob is a layup. Front only when the help is in the paint."],
[D,"Double-teaming too early. The post sees it coming. Wait for the catch, or the first dribble."],
[D,"Poor rotation behind the trap. Nobody protects the rim. Rotate to the rim, every time."],
[D,"Giving up an open perimeter shot. The helper stays too long. Help, then recover."],
# ch13 key takeaways (51-53)
[C,"Eight examples. One idea: protect the rim, and recover to the shooters."],
[S,"Fight for position. Behind, three-quarter, or front with help. Make every entry hard. Dig and recover. Double on the trigger, and rotate behind it."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-028','title':'Post Defense and Double Teams','note':'E2A Learn 028. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
