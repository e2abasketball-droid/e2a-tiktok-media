#!/usr/bin/env python3
"""E2AL-008 How to Attack a 3-2 Zone Defense: narration script -> script.json (ONE Nathaniel take, <= 5,000 chars)."""
import json, os
T0 = 'tag:calm, confident, clear coaching tone'
T = 'tag:calm, clear coaching tone'
S = 'tag:slower, confident teaching'
E = 'tag:energetic, clear'
L = [
 (T0, "How to attack a three-two zone. Not one set play, but how to read it, stretch it, and punish its rotations."),
 # ch1
 (T, "Three defenders up high: one at the top, two on the wings. Two defenders low, protecting the paint and the baseline."),
 (T, "The top three pressure the ball and guard the perimeter. The low two protect the rim, the post and both corners."),
 (T, "Against a two-three, you attack the middle. Against a three-two, two defenders must guard the whole baseline."),
 (T, "Every pass moves all five. Here is the rotation we use in every example."),
 (T, "Ball to the wing: the wing defender closes out, the top defender sinks to the ball-side elbow, the weak-side wing drops to the free-throw line, the ball-side low defender takes the block, and the other low defender protects the rim."),
 (T, "Ball to the corner: the low defender closes out, the other low defender slides across to front the post, and the weak-side wing drops to the rim."),
 (T, "The goal: keep the ball outside, deny the post, and contest every shot."),
 # ch2
 (T, "The deep corners. The short corners. The baseline. The gaps behind the three high defenders. And the space inside, when a low defender steps out."),
 (S, "None of these spaces is automatically open. They open only when the defense has to rotate, and only for a moment."),
 # ch3
 (T, "Here, four players stand on the perimeter, right in front of the defenders, and one stands still in the middle. Nobody makes the low two work."),
 (T, "Two guards sit in the gaps at the top. One player fills the corner, one works the short corner, and one sits in the middle, behind the top line."),
 (T, "Now the two low defenders must cover a corner, a short corner and the middle. Two defenders, three threats."),
 # ch4
 (T, "The corner catch forces a decision. Three answers."),
 (T, "One: the low defender closes out. The post is now alone with one defender. Shoot if the closeout is late, drive the baseline if it is too hard, or hit the inside player."),
 (T, "Two: the wing defender rotates down instead. The low line stays home, so the wing is open for the extra pass, and the ball reverses."),
 (T, "Three: nobody arrives in time. The corner is open, only for a moment. Catch ready and shoot."),
 (T, "On every corner catch, the others move: the passer spaces, the post seals, the weak side fills behind the defense."),
 # ch5
 (T, "The low defenders watch the ball, so the baseline is the space they cannot see."),
 (T, "A weak-side baseline cut, timed with the pass, lands in the short corner. Now one low defender must choose: the short corner, or the post."),
 (T, "The post seals his defender, shows a target, and catches between the two low defenders."),
 (S, "Cut when the ball is moving and the defender's head turns. And keep one player on the baseline at a time, or the space disappears."),
 # ch6
 (T, "Wing, corner and short corner, all on one side. Three threats, and only two defenders close enough to guard them."),
 (T, "If the low defender takes the corner, the short corner is open. If the wing defender helps down, the wing is open."),
 (T, "And when the defense adjusts well, the overload has still done its job: the weak side is empty. Reverse the ball."),
 # ch7
 (T, "A flash behind the top three catches the ball between the lines. Catch, turn, and face the rim."),
 (T, "Now read the low defenders. If one steps up, hit the baseline behind him. If the weak side sinks, find the shooter. If nobody comes, attack the space."),
 (T, "But watch the top defender. If he drops into the high post, the flash is gone, and the perimeter is open instead."),
 # ch8
 (T, "Overload the strong side, let the zone shift, then move the ball fast. A reversal or a skip makes the weak-side wing close out a long way. Attack that closeout: shoot, drive, or move it again."),
 (S, "But a skip pass is only good when the lane is clear and the receiver is ready. A late skip is a turnover."),
 # ch9
 (T, "Passing only around the outside. Get the ball inside, or behind the zone."),
 (T, "Empty corners. Fill them, so the low defenders must stretch."),
 (T, "Standing still inside. Seal, flash, and duck in."),
 (T, "Two players on the same baseline spot. One at a time."),
 (T, "Forcing passes through closed lanes. Move the ball, and the lane opens."),
 (T, "Moving without a threat. Every cut must make a defender decide."),
 (T, "Ignoring the weak side. Look there after every shift."),
 (T, "Taking the first contested shot. Make one more pass."),
 # ch10
 (T, "Possession one. The corner catch pulls the low defender out, and the ball goes inside for the layup."),
 (T, "Possession two. The overload shifts the zone, and the reversal finds the open shooter on the weak side."),
 (T, "Possession three. A baseline cut and a high-post flash. The low defender steps up, and the cutter scores behind him."),
 (S, "Stretch the low defenders. Occupy the corners and the baseline. Create more than one threat. Move behind the defense. Read every rotation, and attack the advantage it gives you."),
 (S, "That is how you attack a three-two zone."),
]
d = {'id': 'E2AL-008', 'title': 'How to Attack a 3-2 Zone Defense',
     'note': 'E2A Learn 008. ONE continuous Nathaniel take (eleven_v4, no voice settings). Lines indexed by position.',
     'lines': [list(x) for x in L]}
json.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), indent=1)
print(len(L), 'lines', sum(len(t.split()) for _, t in L), 'words')
