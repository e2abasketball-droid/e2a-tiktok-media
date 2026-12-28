import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tools'))
C='tag:calm, clear coaching tone'; S='tag:slower, confident teaching'; D='tag:clear, decisive'
# no spoken chapter titles: the silent chapter cards carry them (same as E2AL-005/009), ONE take under 5,000 characters
L=[
['tag:calm, confident, clear coaching tone',"Closeouts and defensive footwork. How to close out under control, keep the ball in front of you, and recover after you help."],
# ch1 Introduction (1-3)
[C,"The ball is kicked out. The defender has one second to get there."],
[C,"Arrive too fast, and the shooter drives past you. Arrive too slow, and he shoots an open three."],
[C,"In European basketball, the ball moves until somebody is late. Good footwork lets a defense help, and still recover."],
# ch2 Stance (4-7)
[C,"Everything starts with the stance. Feet wider than your shoulders. Knees bent. Hips low."],
[C,"Your center of gravity sits between your feet, so you can move in any direction."],
[C,"Back straight, head over your waist, weight on the balls of your feet."],
[C,"Active hands. One pressures the ball, one guards the passing lane. Stand up straight, and one step beats you."],
# ch3 Footwork (8-12)
[C,"Against a controlled dribble, slide. Push off the trail foot, step with the lead foot, and never cross your feet."],
[C,"Stay low, keep your head level, and keep your chest in front of the ball."],
[C,"When the dribbler explodes, sliding is too slow."],
[C,"Turn your hips, run to cut him off, then sit back down in your stance."],
[S,"Slide to stay in front. Turn and run to recover. Then slide again."],
# ch4 Controlled closeout (13-17)
[C,"The closeout is how you get from the help back to your man."],
[C,"Sprint the first two thirds. Then chop your feet, with short, quick steps, and lower your hips."],
[C,"Arrive about an arm's length away, balanced, ready to react to a shot or a drive."],
[C,"Come in on an angle, not in a straight line, so one side is already taken away."],
[C,"Hands up, but stay on balance. Control your speed, and you control the attacker."],
# ch5 Shooter (18-21)
[C,"Against an excellent shooter, the shot is the danger."],
[C,"Close out tight, with a high hand at his shooting pocket. Take away his view of the rim."],
[C,"Your weight stays back. If he puts the ball on the floor, you can still slide."],
[C,"No clean shot. The ball has to move on."],
# ch6 Driver (22-26)
[C,"Not every attacker is a shooter. Against a non-shooter, close out short. Give him space, and protect the lane."],
[C,"If he shoots from there, that is the shot you want him to take."],
[C,"Against a quick driver, stop earlier, a step further away, and take away his strong hand."],
[C,"He attacks, you slide, and he has to pick up the ball."],
[C,"Against a triple-threat player, arrive balanced, at an arm's length. Respect the shot and the drive. Don't bite on the jab."],
# ch7 Direction (27-30)
[C,"A good closeout also chooses where the drive goes."],
[C,"Close out from the middle side, and the attacker is pushed toward the baseline, into the help."],
[C,"The low man is waiting. The drive ends there."],
[C,"Some teams force baseline, others force middle. Know your team's rule, and close out to it."],
# ch8 Recover after helping (31-34)
[C,"You help on a drive. Now your own man is open."],
[C,"Help with your feet, and keep your man in your vision."],
[C,"On the kick-out, sprint back, then chop. A short closeout."],
[C,"Help, recover, and the shooter never gets a clean look."],
# ch9 Long rotation (35-38)
[C,"The longest closeout comes after a rotation. The low man stops the baseline drive, and the ball goes to the far corner."],
[C,"Over that distance, don't slide. Turn and run."],
[C,"Start your chop steps earlier, and arrive a little short, with a high hand."],
[C,"Take away the three first. If he drives, the help behind you is ready."],
# ch10 Mistakes (39-43)
[D,"Overrunning the shooter. He drives right past you. Chop your feet, and stop in front of him."],
[D,"Closing out without balance. One move beats you. Arrive low, with your weight back."],
[D,"A straight-line drive. He goes straight to the rim. Close out on an angle, and take a side."],
[D,"An upright stance. Standing tall, you are too slow. Feet wide, hips low."],
[D,"A poor closeout angle. The middle is wide open. Close out from the middle, and push him to the help."],
# ch11 Takeaways (44-46)
[C,"One full possession. Help, recover, close out, and rotate."],
[C,"Every closeout under control. No open shot. No straight drive."],
[S,"A low, balanced stance. Slide to stay in front. Turn and run to recover. Sprint, then chop. Arrive at the right distance, on the right angle. Read the attacker. Help, and recover."],
['tag:calm, warm, confident',"E2A Learn. More than a game."],
]
json.dump({'id':'E2AL-016','title':'Closeouts and Defensive Footwork','note':'E2A Learn 016. ONE continuous Nathaniel take (eleven_v4, no voice settings). The edit generator finds each line by its index.','lines':L},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'script.json'),'w'),indent=1)
import narrator
p=narrator.build_prompt(L)
print(len(L), 'lines', sum(len(x[1].split()) for x in L), 'words', len(p), 'prompt chars')
