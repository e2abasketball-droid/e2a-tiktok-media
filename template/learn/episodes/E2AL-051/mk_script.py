#!/usr/bin/env python3
"""E2AL-051 script source -> script.json. How to Attack a 1-2-2 Zone (Offense / Against Zone Defense).
Offense view of E2AL-043: the defenders follow the E2AL-043 rules (learn/lib/zone122.py: the ball-side WING takes the
corner, both lows stay home, the top defender drops to the high post / the wing). Differs from E2AL-008 (attacking the
E2A 3-2, where the LOW defender takes the corner) and from E2AL-026 (breaking the 1-2-2 full-court press).
AUDIO SYSTEM V2 (2026-12-10): ONE continuous paragraph, one short tag, no pauses inserted afterwards; the lines exist
only so the edit can anchor to them (the prompt joins them with single spaces)."""
import json, os, sys
TAG = 'tag:clear, confident coaching tone, natural energy'
L = [
 "How to attack a one-two-two half-court zone. Not the three-two, and not the full-court press: one defender on top, and the gaps it must protect.",
 "Chapter one. Recognizing the one-two-two.",
 "One on top, two at the elbows, two on the blocks.",
 "The top defender pressures the ball and drops to the high post. The two intermediate defenders guard the elbows and wings, and follow the ball to the corner. The two lows stay home: blocks, post and baseline.",
 "In the three-two we attacked before, a low defender ran out to the corner. Here, the wing takes the corner and both lows stay home. So the spaces move up: the slots beside the top defender, the seam between top and wing, and the high post when the top defender drops.",
 "None of these gaps is permanently open. They open when the zone moves, and only for a moment.",
 "Chapter two. Offensive alignment.",
 "Against one defender on top, start with two guards in the slots. Now the top defender cannot guard both.",
 "Put one player at the high post, behind the top defender. Fill one corner, and let the fifth player run the baseline.",
 "Compare that: four players bunched on one side, empty corners. One wing guards two of them.",
 "Chapter three. Manipulating the top defender.",
 "Ball in one slot. The top defender must step up, or give a free look.",
 "Pass to the other slot. He has to slide across, and the middle behind him gets thinner.",
 "Change the angle: dribble into the gap, draw two defenders, then pass behind them, into the high post.",
 "Chapter four. Attacking the intermediate gaps.",
 "Reverse the ball, and the far slot becomes a gap: the top defender is far away, and the weak wing has sunk to the elbow.",
 "Arrive as the pass leaves, catch on the move, and face the rim with your feet ready.",
 "Then read the defender who comes. If nobody comes, shoot.",
 "If the wing steps up, the corner behind him is open.",
 "If the low defender steps up, drop the ball off to the block.",
 "Chapter five. Corner and baseline occupation.",
 "Ball to the corner. The wing has to run all the way down, and the top defender has to fill the wing. A long trip for two players.",
 "The lows stay home, so give each of them two problems. The baseline runner arrives in the short corner, and the post seals at the block.",
 "If the low stays with the post, the short corner catches and scores.",
 "And with the top defender out on the wing, the high post is empty. Flash, catch, and look for the high-low pass to the weak-side block.",
 "Chapter six. High-post decisions.",
 "Catch at the high post, turn, and face. Now read the defense.",
 "If the top defender stays behind you, take the open shot at the free-throw line.",
 "If a low defender steps up, the bounce pass goes to the block behind him.",
 "If the wing pinches in, kick it out to the corner.",
 "And if the weak side sinks, reverse the ball to the far slot.",
 "Chapter seven. Manipulating defensive rotations.",
 "Overload one side: slot, wing, corner and short corner. The whole zone shifts toward the ball.",
 "The weak-side wing sinks into the paint. That is the rotation you attack.",
 "Swing the ball back, then skip it over the top. Now that wing has a long closeout, and the shooter is set.",
 "Attack the space the rotation leaves, not the defender. Passing around the outside only lets the zone recover.",
 "Chapter eight. Common mistakes.",
 "Mistake one: standing still. The zone simply waits. Instead, move on every pass, and the defense has to react.",
 "Mistake two: empty corners. One wing guards two players. Fill the corner, and the wing has to run.",
 "Mistake three: passing around the outside. The zone arrives every time. Get the ball into a gap instead.",
 "Mistake four: forcing the high-post entry. Three defenders collapse. Swing the ball first, and the lane opens.",
 "Mistake five: two players on the same baseline spot. One defender guards both. One in the short corner, one at the post.",
 "Mistake six: ignoring the weak side. The ball stays where the defense is. Look opposite after every shift.",
 "Mistake seven: the first contested shot. A hand in the face. Make one more pass, and the shot is open.",
 "Chapter nine. Complete game situations.",
 "Possession one, at game speed. Two guards, a reversal, and a catch in the gap between the top and the wing.",
 "The analysis. The top defender slides across too late. The guard attacks the gap, the low defender steps up, and the drop-off goes to the block.",
 "Possession two, at game speed. Ball to the corner, the runner fills the short corner, and the post seals.",
 "The analysis. The wing runs all the way down, the low defender stays with the post, and the short corner scores.",
 "Possession three, at game speed. Four players load one side, the zone follows them, and now, watch the weak side.",
 "The analysis. The weak wing sinks into the paint, the skip pass travels, and the closeout is too long.",
 "Two guards against one top defender. Fill the corner and the baseline. Catch in the gaps. Read the high post. Attack the rotation, not the defender.",
 "That is how you attack a one-two-two zone. E2A Learn. More than a game.",
]
lines = [[TAG, t] for t in L]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'tools'))
from narrator import build_prompt  # noqa: E402
prompt = build_prompt(lines)
json.dump({'id': 'E2AL-051', 'title': 'How to Attack a 1-2-2 Zone',
           'note': 'E2A Learn 051. ONE continuous Nathaniel take (AUDIO SYSTEM V2: one paragraph, one tag, no inserted pauses). The edit generator finds each line by its index.',
           'flow': 'continuous', 'lines': lines}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), indent=1)
print(len(L), 'lines', sum(len(t.split()) for t in L), 'words', len(prompt), 'chars')
