#!/usr/bin/env python3
"""E2AL-029 Screening Against Zone Defense: narration script -> script.json (one Nathaniel take, chapter titles on
cards only). Line index = edit anchor (the generator finds each line by its index). ElevenLabs prompt <= 5,000 chars.
Zone rules = learn/lib/playkit.py (2-3), zone32.py (3-2), zone131.py (1-3-1), unchanged."""
import json, os
C = 'calm, clear'
S = 'slower, teaching'
R = 'intense'
L = [
 # ch1 intro (0-2)
 ('confident', "Screening against a zone. Most teams only screen against man-to-man. That is a mistake."),
 (C, "A good screen bends a zone. It holds a defender in his area, and forces a teammate to do two jobs."),
 (None, "Ball screens, off-ball screens, baseline screens, and how to combine them with overloads and skip passes."),
 # ch2 why screening works (3-6)
 (C, "In man-to-man, a defender follows a player. Screen him, and he chases his man around it."),
 (None, "In a zone, a defender guards an area. He moves on every pass, to the same spots, at the same time."),
 (None, "That makes him predictable. We know where he is going, before he goes."),
 (S, "So we do not screen the man. We screen his path to his next area."),
 # ch3 screening areas (7-10)
 (C, "Ball at the top. The pass goes to the right wing, and the top defender has to close out."),
 (None, "Our big steps into his path before the pass, and holds his ground. Legal, still, feet set."),
 (None, "Now the low defender has to come up to the wing. One defender, two areas: the wing and the corner."),
 (R, "Swing it to the corner. Nobody is there."),
 # ch4 ball screens (11-15)
 (C, "A ball screen against a two-three. The screen hits the top defender on the ball side."),
 (None, "The handler attacks the gap. The other guard has to take him, and the middle steps up."),
 (None, "Two defenders on the ball. The screener rolls, and the low man sinks to him."),
 (R, "The wing is open. His defender is still behind the screen."),
 (S, "Against a zone, the ball screen is not for the shot. It is for the pass after the drive."),
 # ch5 top line (16-18)
 (C, "Against a three-two, the top line is three defenders. When the ball goes to the wing, the point defender sinks."),
 (None, "Pass back to the top. He has to come up. Our big screens his recovery, from the high post."),
 (R, "He is late, and the other wing is too far. Open shot."),
 # ch6 bottom line (19-21)
 (C, "The bottom line protects the paint, and it also guards the corners."),
 (None, "In a two-three, the low defender takes the corner pass. Our big sets a screen inside him, before the pass."),
 (R, "He cannot get out. The middle has to cover the corner, from the paint. Too far."),
 # ch7 baseline screening (22-24)
 (C, "The one-three-one has one baseline defender for two corners. On every skip, he runs the baseline."),
 (None, "Screen the baseline. The big sets up in his lane, and the skip goes over the top."),
 (R, "He has to go around the screen. The corner three is open."),
 # ch8 corner shooters (25-27)
 (C, "Corner shooters love zone screens. The shooter waits, set, feet ready, facing the rim."),
 (None, "The pass arrives with the contact, not after it. Catch, and shoot."),
 (R, "And if the middle runs to the corner, the screener rolls into the space he left. Layup."),
 # ch9 screening rotations (28-30)
 (C, "Every zone rotates. The rotations are predictable, so they can be screened too."),
 (None, "Three-two. Ball to the corner. The weak-side low defender slides across to the ball-side post."),
 (R, "The passer cuts to the rim. Our big screens the rotation. One second late, and the layup is open."),
 # ch10 overload (31-33)
 (C, "Overload one side. Four players against the strong side of the zone."),
 (None, "The zone shifts with the ball. The weak side has one defender left, and a long way to go."),
 (R, "The skip goes up. The big screens the closeout. Open three."),
 # ch11 game situations (34-37)
 (C, "In a game, all of this happens in two seconds."),
 (None, "Late clock: a ball screen, a drive into the gap, a kick-out."),
 (None, "After a timeout: overload, screen, skip."),
 (S, "Every possession: screen the next area, and read who leaves his own."),
 # ch12 mistakes (38-43)
 (C, "Mistake one. A screen without a purpose. That defender was not going anywhere. Correct: screen his path to the next area."),
 (None, "Mistake two. A moving screen. The screener steps into him. Offensive foul. Correct: get set first, feet still."),
 (None, "Mistake three. Poor timing. The screen comes after the pass, and the closeout is already there. Correct: screen first, pass on the contact."),
 (None, "Mistake four. The wrong defender. He screens the middle, and the low man closes out. Correct: screen the defender who covers the pass."),
 (None, "Mistake five. He screens next to the shooter, and brings a defender with him. Correct: screen away from the receiver's spot."),
 (None, "Mistake six. He screens, and stands. The defense recovers. Correct: after the screen, roll or seal into the open space."),
 # ch13 key takeaways (44-45)
 (S, "Screen areas, not players. Screen the path, before the pass. Make one defender do two jobs. Stay legal. And after every screen, the screener is the next option."),
 ('punchy', "E2A Learn. More than a game."),
]
lines, cur = [], None
for t, s in L:
    cur = t or cur
    lines.append(['tag:' + cur, s])
out = {'id': 'E2AL-029', 'title': 'Screening Against Zone Defense',
       'note': 'E2A Learn 029 (Offense / Against Zone Defense). ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles on cards only (not spoken). The edit generator finds each line by its index.',
       'lines': lines}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), indent=1)
print(len(lines), 'lines', sum(len(s.split()) for _, s in L), 'words')
