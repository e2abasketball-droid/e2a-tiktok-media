#!/usr/bin/env python3
"""E2AL-039 Zone Overload Offense: narration script -> script.json (one Nathaniel take, chapter titles on cards only).
Line index = edit anchor (the generator finds each line by its index). ElevenLabs prompt <= 5,000 chars.
Zone rules = learn/lib/playkit.py (2-3), zone32.py (3-2), zone131.py (1-3-1), unchanged."""
import json, os
C = 'calm, clear'
S = 'slower, teaching'
R = 'intense'
L = [
 # ch1 understanding overloads (0-4)
 ('confident', "Zone overload offense. More threats on one side than the zone can guard."),
 (C, "A zone guards areas. Put two real threats in one defender's area, and he has to choose."),
 (None, "But more players is not an overload. Three players in one corner is congestion. One defender guards them all."),
 (None, "Wing and corner too close is bad spacing. One closeout covers both."),
 (S, "An overload works only when every player is a separate, credible threat. A shooter, a passer, a finisher."),
 # ch2 simultaneous threats (5-8)
 (C, "One strong-side structure. Ball on the wing. A shooter in the corner. A big in the short corner. Support at the high post. And a shooter on the weak side."),
 (None, "Four threats on one side. Each defender in that area now has two jobs."),
 (None, "The low defender: corner, or short corner. The middle: short corner, or high post."),
 (S, "We do not need to beat him. We need him to choose. Then the pass goes to the job he left."),
 # ch3 2-3 (9-15)
 (C, "Two-three zone. Ball on the right wing. The top defender closes out."),
 (None, "Read the low defender. If he runs out to the corner, the short corner is open behind him."),
 (None, "If he stays home, the corner shot is open."),
 (None, "If the middle drops to the short corner, the paint is empty. The high-low pass."),
 (None, "If the top defender overplays, the wing has a gap. Penetrate, and make the next defender commit."),
 (R, "If the whole zone slides to the ball, reverse it. One weak-side defender, a long way to go."),
 (S, "Five options, one rule. Read who moved, and find the job he left."),
 # ch4 3-2 (16-19)
 (C, "Against a three-two, the weak point is the bottom. Two defenders guard the paint and both corners."),
 (None, "Fill the corner and the short corner on the same side. The ball-side low defender cannot guard both."),
 (None, "He goes to the corner, the other low defender slides across, and our high post dives behind him."),
 (S, "Overload the spot where the rotation is longest, not where the defender already is."),
 # ch5 1-3-1 (20-24)
 (C, "Against a one-three-one, the baseline defender owns both corners. He is the target."),
 (None, "Wing, corner, and short corner on one side. He takes the corner, and the short corner is behind him."),
 (R, "But this zone traps. The wing and the chaser close on the ball, near the sideline."),
 (None, "Do not pick up the dribble. Do not lob it. The safe pass is short: high post, or short corner."),
 (S, "Against a one-three-one, the overload needs a safe outlet before it needs a shot."),
 # ch6 dynamic overloads (25-29)
 (C, "The best overloads are created by movement, after the zone has moved."),
 (None, "A baseline cut. The weak-side player runs under the zone to the ball-side corner. One more threat."),
 (None, "Relocation. The shooter slides into the gap as his defender helps."),
 (None, "A high-post flash. A ball-side exchange. A screen on the low defender, timed as the zone shifts."),
 (S, "The zone sets up for the picture it sees. Change the picture after it settles."),
 # ch7 decoy (30-33)
 (C, "An overload can also be a decoy. Load one side, and the zone loads with you."),
 (None, "Now one defender guards the whole weak side. Skip it over the top."),
 (R, "The closeout is long. Attack it, and drive past it, or cut behind it."),
 (S, "When the zone loads your side, the best shot is often on the other side. Reverse it before the zone recovers."),
 # ch8 reading adjustments (34-39)
 (C, "Good zones adjust. An overload is not automatic."),
 (None, "If the weak-side defender rotates over, the skip is open."),
 (None, "If they match up on the strong side, screen the defender who took the matchup."),
 (None, "If the interior helps low, the high-low is open."),
 (None, "If they trap the wing, the release is the high post, then the weak side."),
 (S, "Every adjustment closes one door, and opens another."),
 # ch9 mistakes (40-46)
 (C, "Mistake one. Two players in the same passing lane. One defender takes both. Correct: different angles to the ball."),
 (None, "Mistake two. Wing and corner too close. One closeout guards both. Correct: keep real distance between them."),
 (None, "Mistake three. A dead weak side. The zone ignores him. Correct: a ready shooter, or a cutter."),
 (None, "Mistake four. A player in the overload who is no threat. His defender leaves him. Correct: only threats."),
 (None, "Mistake five. Forcing the pass inside. The middle is waiting. Correct: if the post is covered, swing."),
 (None, "Mistake six. Standing still after the zone adjusts. Correct: cut, relocate, or flash."),
 (None, "Mistake seven. The reversal is open, and nobody makes it. Correct: move the ball."),
 # ch10 game situations (47-53)
 (C, "Game speed. Possession one: strong-side overload against a two-three."),
 (None, "The low defender runs to the corner. The short corner is behind him. Layup."),
 (C, "Possession two: baseline overload against a three-two."),
 (None, "Corner and short corner pull the bottom line. The high post dives behind the slide."),
 (C, "Possession three: overload and reversal, against a one-three-one."),
 (None, "They trap the wing. Out to the high post, skip to the weak side. Open three."),
 (S, "Create separate threats on one side. Recognize who has to choose. Keep the advantage: move again, and reverse the ball when the zone follows you."),
 ('punchy', "E2A Learn. More than a game."),
]
lines, cur = [], None
for t, s in L:
    cur = t or cur
    lines.append(['tag:' + cur, s])
out = {'id': 'E2AL-039', 'title': 'Zone Overload Offense',
       'note': 'E2A Learn 039 (Offense / Against Zone Defense). ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles on cards only (not spoken). The edit generator finds each line by its index.',
       'lines': lines}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), indent=1)
print(len(lines), 'lines', sum(len(s.split()) for _, s in L), 'words')
