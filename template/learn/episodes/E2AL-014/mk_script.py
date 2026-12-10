#!/usr/bin/env python3
"""E2AL-014 How to Attack a 1-3-1 Zone: narration script -> script.json (ONE Nathaniel take, <= 5,000 chars).
Complements E2AL-013 (The 1-3-1 Zone Defense): defenders follow 013's rules (learn/lib/zone131.py).
Chapter titles are on the cards, not spoken. CH = index of the first line of each chapter."""
import json, os
T0 = 'tag:calm, confident, clear coaching tone'
T = 'tag:calm, clear coaching tone'
S = 'tag:slower, confident teaching'
L = [
 # 1 introduction
 (T0, "How to attack a one-three-one zone. Not one memorized play, but the reads that beat it, every time the defense moves."),
 (T, "In lesson thirteen, we built the one-three-one. Now we break it."),
 # 2 weaknesses
 (T, "One defender up top: the chaser. Three across the middle: two wings and the middle defender. And one baseline defender behind them all."),
 (T, "It is built to trap, and its long arms fill the passing lanes. But it has clear weak spots."),
 (T, "One defender must cover the whole baseline and both corners. The short corners sit behind the wings. The gaps beside the chaser are wide. And every skip pass forces a long rotation."),
 (S, "Every weakness is a distance. Make the defense run, and the distance becomes an open shot."),
 # 3 offensive positioning
 (T, "Do not line up in front of the defenders. Line up in the gaps, and between the lines."),
 (T, "Two guards beside the chaser. One player in the high post, behind the middle line. And two players on the baseline, in the corners or the short corners."),
 (T, "Now every defender has two threats to watch, and the baseline defender has two corners."),
 # 4 two-guard front
 (T, "One chaser cannot guard two guards. Whichever guard he takes, the other one is free."),
 (T, "So a wing defender must step up to help. That opens the gap behind him, and the pass to the wing or the high post."),
 (S, "Do not dribble at the chaser. Move the ball between the guards, and make the zone choose."),
 # 5 corners
 (T, "The corner is the hardest pass for this zone to guard. Only the baseline defender can reach it."),
 (T, "When he runs out, the rim is empty behind him. The middle defender must drop, and the high post opens."),
 (T, "If the wing defender takes the corner instead, the wing and the short corner are free."),
 # 6 baseline + short corner
 (T, "The baseline defender watches the ball. So the baseline is where you move."),
 (T, "A runner travels from corner to corner, under the defense, and arrives on the ball side before he does."),
 (T, "The short corner is behind the wing and beside the baseline defender. Catch there, face the rim, and read: the layup, the dump-off, or the kick to the corner."),
 # 7 high post
 (T, "The high post is the middle of the zone. One catch there, and the defense must collapse."),
 (T, "Catch, pivot, face the rim. If the baseline defender steps up, pass behind him. If a wing pinches, hit the open shooter. If nobody comes, shoot or attack."),
 (S, "The middle defender will deny it. So flash when his head turns, and catch with two hands, ready to turn."),
 # 8 skip + reversal
 (T, "A reversal must be fast: two quick passes, before the zone can shift."),
 (T, "The skip pass goes over the top, from one side straight to the other. Lob it only when a defender blocks the lane, and only to a receiver who is ready."),
 (T, "Now the baseline defender has the longest run in the zone, corner to corner. The shooter catches with feet set, eyes on the rim."),
 # 9 traps
 (T, "This zone traps at the wing and in the corner. A trap only works if you panic."),
 (T, "Do not dribble away backwards. Stop, keep the ball high, pivot away from the pressure, and find the outlet."),
 (T, "Every trap leaves someone free: the guard behind it, the high post, or the short corner. Have all three outlets in place before the trap arrives."),
 # 10 numerical advantages
 (T, "If two defenders trap the ball, only three defenders are left for four attackers."),
 (T, "The pass out of the trap creates the advantage. The next pass, made fast, turns it into a shot."),
 (T, "Then attack the long closeout. If he flies at you, shot fake and drive past him. If he stops short, shoot it. If help comes, make one more pass."),
 # 11 common mistakes (wrong version, then the fix)
 (T, "Dribbling into traps. Pass before the trap arrives."),
 (T, "Poor spacing. Too close together, one defender guards two. Spread out and fill the gaps."),
 (T, "Slow ball movement. Holding the ball lets the zone recover. Catch, look, pass."),
 (T, "Ignoring the baseline. Nobody behind the defense means no pressure on it. Fill the corner and the short corner."),
 (T, "Forcing passes through defenders. That lane is closed. Move the ball, or go over the top."),
 # 12 key takeaways
 (S, "Two guards up top. Fill both corners. Move along the baseline. Use the high post. Reverse and skip fast. Escape traps with your eyes up. And attack every long closeout."),
 (S, "That is how you attack a one-three-one zone."),
]
CH = [0, 2, 6, 9, 12, 15, 18, 21, 24, 27, 30, 35]
TITLES = ['Introduction', 'Weaknesses of the 1-3-1', 'Offensive positioning', 'The two-guard front', 'Attacking the corners',
          'Baseline movement & short corner', 'Using the high post', 'Skip passes & ball reversal', 'Escaping traps',
          'Attacking numerical advantages', 'Common mistakes', 'Key takeaways']
d = {'id': 'E2AL-014', 'title': 'How to Attack a 1-3-1 Zone',
     'note': 'E2A Learn 014. ONE continuous Nathaniel take (eleven_v4, no voice settings). Lines indexed by position.',
     'chapters': [{'n': i + 1, 'title': t, 'line': c} for i, (t, c) in enumerate(zip(TITLES, CH))],
     'lines': [list(x) for x in L]}
json.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), indent=1)
print(len(L), 'lines', sum(len(t.split()) for _, t in L), 'words')
