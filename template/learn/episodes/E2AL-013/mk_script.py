#!/usr/bin/env python3
"""E2AL-013 The 1-3-1 Zone Defense: narration script -> script.json (one Nathaniel take, chapter titles on cards only).
Line index = edit anchor (the generator finds each line by its index). Keep the ElevenLabs prompt <= 5,000 chars.
Rules taught = learn/lib/zone131.py (shared with E2AL-014)."""
import json, os
C = 'calm, clear'
S = 'slower, teaching'
R = 'intense'
L = [
 # ch1 intro (0-1)
 ('confident', "The one-three-one zone defense. Pressure the ball, close the passing lanes, and turn the offense over."),
 (C, "The formation, the five roles, the rotations, the traps, and how offenses attack it."),
 # ch2 formation (2-5)
 (C, "One on top. Three across the free-throw line. One on the baseline."),
 (None, "It is built to pressure: push the ball to the sideline, trap it, and take away the easy pass."),
 (None, "The weak spots are the corners, the short corners and the glass. One defender guards both corners."),
 (S, "And it is never static. All five move on every pass, while the ball is in the air."),
 # ch3 roles (6-10)
 (C, "The chaser. Pressures the ball, turns it to one side, and cuts off the pass back to the top."),
 (None, "The wings. On the ball side, contain or trap. On the weak side, sink to the rim and read the skip."),
 (None, "The middle. Owns the high post, and stays between the ball and the middle of the floor."),
 (None, "The baseline defender. Protects the rim, and covers both corners, depending on the ball."),
 (S, "The hardest job in the zone. When the ball goes to a side, he goes with it, before the catch."),
 # ch4 rotations (11-15)
 (C, "Ball at the top. The chaser pressures. The wings at the free-throw line. The middle at the high post. The baseline at the rim."),
 (None, "Pass to the right wing. The wing closes out. The chaser drops to the slot. The middle shades. The baseline slides to the block. The left wing sinks."),
 (None, "Corner. The baseline defender takes it. The wing cuts off the pass back. The middle drops to the post."),
 (None, "Back to the wing, to the top, and over to the left. The whole picture flips."),
 (S, "Ball side or weak side, every defender changes job. Move on the pass, not on the catch."),
 # ch5 corner traps (16-20)
 (R, "The corner is the best place to trap. The sideline and the baseline are two extra defenders."),
 (C, "The baseline defender comes from the inside and takes the baseline. The wing comes down from the top. No gap."),
 (None, "The others take away the escape passes. The chaser denies the wing, the middle fronts the post, the left wing protects the rim."),
 (R, "Hands high, no reaching. The lob hangs in the air, and the chaser picks it off."),
 (S, "Trap on the pass, not after the catch. A late trap gets split."),
 # ch6 wing traps (21-25)
 (C, "On the wing, the chaser and the wing trap together."),
 (None, "The chaser takes away the pass back to the top. The wing takes away the baseline drive."),
 (None, "The middle denies the flash. The baseline defender denies the corner. The left wing becomes the interceptor."),
 (R, "A soft skip. The interceptor reads the passer's eyes, and steals it."),
 (S, "The risk is the weak side. A quick, hard skip beats a slow trap."),
 # ch7 high post (26-29)
 (C, "The high post is the heart of the zone. The middle defender owns it."),
 (None, "Ball on the wing. He stands between the ball and the flash. No easy pass into the middle."),
 (R, "Now he watches the ball. The flash is open, the trap is beaten with one pass, and the defense is chasing."),
 (S, "If the ball gets in: the middle plays it, the chaser digs from behind, the wings pinch, the baseline holds the rim."),
 # ch8 skip passes (30-34)
 (C, "Skip passes are the natural answer to a one-three-one."),
 (None, "Skip to the weak-side wing. The left wing is already inside. He closes out short, under control, and everyone slides."),
 (None, "Skip to the far corner. The baseline defender sprints along the baseline, and arrives with high hands."),
 (R, "Late, and it is an open three. That is the weakness the offense is hunting."),
 (S, "Ball in the air, defenders in the air. Read the passer, and leave early."),
 # ch9 rebounding (35-38)
 (C, "Rebounding is the price of the one-three-one. After a trap, defenders are out of position."),
 (None, "On the shot, the baseline and the middle take the inside. The weak-side wing crashes and boxes out."),
 (None, "The chaser takes the long rebound."),
 ('punchy', "The stop ends with the ball in our hands. Secure it, outlet, run."),
 # ch10 mistakes (39-43)
 (C, "Mistake one. A static zone. The ball moves, the defense waits. Correct: move on the pass."),
 (None, "Mistake two. A soft trap. A gap between the trappers, and the ball splits it. Correct: close the gap."),
 (None, "Mistake three. The middle watches the ball, and the flash catches it. Correct: see ball and cutter."),
 (None, "Mistake four. The baseline defender stays home, and the corner is open. Correct: leave on the pass."),
 (None, "Mistake five. No box-out, and a second shot. Correct: find a body."),
 # ch11 key takeaways (44-45)
 (S, "Pressure the ball. Trap the corners and the wings. Deny the middle. Cover both corners from the baseline. Fly on the skip. Finish with the rebound."),
 ('punchy', "E2A Learn. More than a game."),
]
lines, cur = [], None
for t, s in L:
    cur = t or cur
    lines.append(['tag:' + cur, s])
out = {'id': 'E2AL-013', 'title': 'The 1-3-1 Zone Defense',
       'note': 'E2A Learn 013 (Defense / Zone Defense). ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles on cards only (not spoken). The edit generator finds each line by its index.',
       'lines': lines}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), indent=1)
print(len(lines), 'lines', sum(len(s.split()) for _, s in L), 'words')
