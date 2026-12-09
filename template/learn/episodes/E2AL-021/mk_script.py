import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'; R='tag:rising energy'
# E2AL-021 The Hammer Action (offense vs individual defense). 11 chapters, no spoken chapter titles (silent chapter cards
# in the pauses before each chapter). ONE take < 5,000 characters.
L=[
['tag:calm, confident, intriguing',"The Hammer Action. One drive, one screen, one pass. And the open shot appears in the corner nobody is watching."],
# ch1 introduction (1-3)
[C,"It is one of the most effective actions in modern basketball, and it starts with a simple baseline drive."],
[C,"While the defense collapses on the ball, a screen on the weak side hides the shooter."],
[D,"By the time the defense sees him, the ball is already in the air."],
# ch2 understanding the hammer action (4-7)
[C,"Here is the whole action. The ball handler drives the baseline, hard, toward the rim."],
[C,"The help comes. On the weak side, the shooter's defender sinks into the paint."],
[C,"The screener sets a back screen on that helper, and the shooter fades to the corner."],
[R,"The driver throws the Hammer pass over the defense. Catch, shoot, open three."],
# ch3 initial spacing (8-12)
[C,"Everything starts with spacing. Five players, five jobs."],
[C,"One, the driver, on the right wing. His job: attack the baseline and draw help."],
[C,"Two, the shooter, on the weak-side wing. He waits, then fades to the corner."],
[C,"Four, the screener, near the weak-side block. He screens the helper at the right moment."],
[C,"Five holds the high post, and three is the safety at the top. They keep their defenders busy, and give the driver an outlet."],
# ch4 baseline penetration (13-16)
[C,"The Hammer only works if the drive creates help."],
[R,"Attack the baseline with speed. Get to the front of the rim."],
[C,"Now the defense must decide. The big defender steps in to stop the ball, and the weak side sinks to protect the rim."],
[D,"Eyes on the rim. Make them believe you are going to score."],
# ch5 the weak-side back screen (17-20)
[C,"This is the key to the action: the timing of the screen."],
[C,"The screener waits until the helper sinks into the paint. Then he sets the screen on his back, between him and the corner."],
[C,"Set, and still. A legal screen, feet wide, arms in."],
[D,"Too early, and the defender sees it and avoids it. On time, and he cannot get back."],
# ch6 shooter relocation (21-24)
[C,"The shooter's timing is just as important."],
[C,"He waits on the wing while his defender helps. When the screen is set, he fades behind it to the corner."],
[C,"Deep in the corner, feet behind the line, shoulders square to the rim."],
[D,"He arrives before the ball, ready to catch and shoot."],
# ch7 executing the hammer pass (25-28)
[C,"Now the pass. The driver picks up the ball, and throws it over the help."],
[C,"High enough to clear every defender, and fast enough to beat the recovery."],
[R,"Right on target, into the shooter's pocket. Catch, rise, shoot."],
[S,"Watch it again at game speed. Drive, screen, fade, pass. One rhythm."],
# ch8 reading defensive reactions (29-35)
[C,"The Hammer is not a set play. It is a read. The defense decides the answer."],
[C,"Against deep help, the defender sinks all the way to the rim. The deeper he helps, the further he has to recover."],
[R,"The screen buries him. The corner is wide open."],
[D,"If the help never comes, do not pass. The rim is open. Finish."],
[C,"If the defense switches the screen, the screener's defender jumps out to the corner."],
[C,"Now the screener has the other defender on his back. He seals, and the driver hits him at the rim."],
[S,"Same action, three answers. Read who helps."],
# ch9 alternative offensive solutions (36-41)
[C,"The Hammer can start from many actions. Here, from a pick and roll."],
[C,"The screener pops, and the ball handler turns the corner to attack the baseline."],
[C,"The big defender drops to stop him, and the weak side reacts the same way. Screen, fade, Hammer pass."],
[C,"And when the defender anticipates the corner pass?"],
[C,"He jumps out early, ready to steal it. Do not force it."],
[D,"The big at the high post is open, because his defender stepped in to help. Hit him in the middle."],
# ch10 common mistakes (42-47)
[D,"Screening too early. The defender sees the screen and goes around it. Wait for the help, then screen."],
[D,"Poor corner spacing. The shooter stops short, and one defender guards two players. Get deep in the corner."],
[D,"Driving without creating help. The drive stops short, nobody helps, and the shooter stays covered. Attack the rim, and make the defense react."],
[D,"Telegraphing the pass. The driver stares at the corner, and the defender jumps it. Eyes on the rim, then pass."],
[D,"Incorrect shooter timing. He runs to the corner too early, and his defender simply follows. Wait for the screen, then fade."],
[D,"Forcing the Hammer pass. The corner is covered, and the pass is stolen. Read the defense, and take the open option."],
# ch11 key takeaways (48-50)
[C,"The Hammer Action: a baseline drive, a back screen on the helper, a fade to the corner, and a pass over the top."],
[S,"Drive to create help. Screen on time. Fade behind the screen. Eyes on the rim. And read the defense: shoot, finish, or find the open man."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-021','title':'The Hammer Action','note':'E2A Learn 021. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
