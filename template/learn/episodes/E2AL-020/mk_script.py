import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-020 Attacking Defensive Closeouts (offense; complements E2AL-016 defensive closeouts). 13 chapters, no spoken
# chapter titles (the chapter cards carry them, silent, in the pauses before each chapter). ONE take < 5,000 characters.
L=[
['tag:calm, confident, clear coaching tone',"Attacking defensive closeouts. The defense is recovering. Your job is to make it pay."],
# ch1 introduction (1-3)
[C,"We taught the defender how to close out. Now, the other side of the ball."],
[C,"Every closeout is a defender running to catch up. For a moment, he is out of position."],
[C,"Read him early, decide fast, and a small advantage becomes a good shot, a drive, or the right pass."],
# ch2 the closeout advantage (4-7)
[C,"This is the situation we will use in every example. The point guard drives the gap. The wing defender helps."],
[C,"The kick-out goes to the wing. Now his defender must run three or four meters to recover."],
[C,"While he runs, he cannot take away the shot and the drive at the same time. That is the advantage."],
[D,"It only lasts a moment. Wait one second, and the defense is set again."],
# ch3 reading before receiving (8-11)
[C,"So the decision starts before the catch. While the pass is in the air, look at your defender."],
[C,"How far is he? How fast is he coming? Where are his hands, and where are his feet?"],
[C,"Far and late: shoot. Fast and out of control: drive. Under control: attack the side he gives you."],
[C,"Catch ready. Feet set, knees bent, hands ready, eyes on the defender."],
# ch4 catch-and-shoot (12-15)
[C,"Example one. The defender helped deep, and he is late."],
[R,"The shooter is already set. Catch, rise, shoot, in one motion."],
[S,"Watch it again, slowly. Feet ready before the ball arrives. The ball goes straight from the catch to the shot."],
[D,"No dribble, no hesitation. If you have the shot, take it."],
# ch5 aggressive closeout (16-19)
[C,"Example two. This time the defender flies out to take away the shot."],
[C,"He is running too fast to stop. High hands, weight forward."],
[R,"Catch, and drive past his shoulder, into the space he just left."],
[C,"The help arrives late. Finish at the rim."],
# ch6 momentum (20-22)
[C,"Watch his momentum. He is running toward the sideline, and he cannot change direction."],
[C,"Attack the opposite way, past his hip, before he can plant his feet."],
[D,"Drive close to his body. Not around him, and not into him."],
# ch7 shot fake and drive (23-26)
[C,"When the defender arrives a little early, use a shot fake."],
[C,"Ball up, eyes on the rim. Make it look like a real shot."],
[R,"He reaches for the ball, and his weight goes up. Now, go past him."],
[D,"Only fake when he is coming hard. A defender in balance will not bite."],
# ch8 strong-side help (27-30). V3 (owner 20 Dec): no side step; lines 29-30 = patch-v3 (see _v3_take.py)
[C,"Example three. The defender closes out under control, and takes away the middle."],
[C,"He shows you the baseline, but the help is waiting there."],
[C,"See the helper, and drive anyway. Make him commit to the ball. His man in the corner stays open."],
[D,"Pass to the corner. Open three. The drive created the help, and the pass created the shot."],
# ch9 reading the help (31-33)
[C,"When you beat the first defender, the game changes. Now, read the help."],
[C,"Find the nearest helper. Is he coming to the ball, or staying home?"],
[D,"If nobody comes, finish. If he comes, his man is open."],
# ch10 drive and kick (34-37)
[C,"Example four. The wing beats his defender to the middle."],
[C,"The top defender leaves his man to stop the ball."],
[C,"The driver stops under control, and kicks it out to the open teammate."],
[C,"The shooter moved into the driver's vision, ready to catch and shoot."],
# ch11 extra pass (38-41)
[C,"Example five. The first advantage creates a second rotation."],
[C,"The kick-out goes to the top. Another defender rotates up to close out."],
[R,"But now, his own man is open. One more pass."],
[S,"Good shot to great shot. The extra pass beats every rotation."],
# ch12 common mistakes (42-46)
[D,"Predetermining the decision. He shoots, no matter what the defender does. Read the closeout, then decide."],
[D,"Holding the ball too long. The advantage disappears. Shoot, drive, or pass, in less than a second."],
[D,"Driving into the defender. His feet are set. Attack his hip, not his chest."],
[D,"Attacking without reading the help. The helper is waiting. See him, and pass to his man."],
[D,"Missing the extra pass. A contested shot, with a teammate open. Make one more pass."],
# ch13 key takeaways (47-49)
[C,"Five examples. The same start every time. Only the defense changed, and so did the answer."],
[S,"Read before the catch. Catch ready. A late closeout: shoot. A flying closeout: drive. Read the help, and kick it out. Make the extra pass."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-020','title':'Attacking Defensive Closeouts','note':'E2A Learn 020. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
