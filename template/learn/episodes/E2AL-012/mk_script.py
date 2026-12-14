#!/usr/bin/env python3
"""E2AL-012 The 3-2 Zone Defense: narration script -> script.json (one Nathaniel take, chapter titles on cards only).
Line index = edit anchor (the generator finds each line by its index). Keep the ElevenLabs prompt <= 5,000 chars."""
import json, os
C = 'calm, clear'
S = 'slower, teaching'
R = 'intense'
L = [
 # 0 intro
 ('confident', "The three-two zone defense. Pressure the perimeter, without giving up the basket."),
 # ch1 (1-4)
 (C, "Three up top: a middle and two wings. Two low, one each side of the lane."),
 (None, "The goals. Contest shooters, disrupt passing, control penetration, and protect the paint by rotating."),
 (None, "Compared with a two-three, it meets shooters earlier, but keeps fewer bodies near the rim."),
 (S, "It is not five players guarding areas. It is one structure that moves on every pass."),
 # ch2 (5-8)
 (C, "X1, the middle. Owns the central lanes and drops to the high post."),
 (None, "X2 and X3, the wings. Pressure, contest, protect the drive, and sink when the ball leaves."),
 (None, "X4 and X5, the lows. Protect the rim, the baseline, the post and their corner, and own the glass."),
 (S, "Coaches teach this differently. Our model: the low defender takes the corner. All five share the same rules."),
 # ch3 (9-14)
 (C, "Ball at the top. X1 pressures, the wings sit wide of the elbows, the lows on the blocks."),
 (None, "Right wing. X3 closes out. X1 drops to the elbow. X2 sinks to the free-throw line. X5 takes the post. X4 slides to the rim."),
 (None, "Left wing. The same rules, mirrored."),
 (None, "Corner. X5 closes out. X4 crosses to the post. X3 cuts off the pass back. X1 holds the high post. X2 drops to the rim."),
 (None, "Reversal. Everybody moves while the ball is in the air."),
 (None, "Skip pass. The weak-side wing closes out short, and everyone slides one spot."),
 # ch4 (15-20)
 (R, "The corners are the hardest job. When one low leaves the paint, the other must own it."),
 (C, "X5 closes out, X4 takes the post, X3 sinks into the gap."),
 (None, "Controlled: short steps, high hands, baseline taken away."),
 (R, "Uncontrolled: X5 flies by, and the baseline opens."),
 (None, "Late: X5 waits, and the shooter gets a clean look."),
 (S, "The trade-off: one low in the corner means one fewer body at the rim."),
 # ch5 (21-24)
 (C, "Offenses attack behind the top line. Baseline cuts, short corners, seals, and the gap between the lows."),
 (None, "On a baseline cut, the near low takes it, then passes it on with a call."),
 (None, "Short corner. One low plays the ball, the other fronts the post, the weak-side wing drops to the rim."),
 (S, "Protect the rim, but do not collapse. If all five sink, the shooters are open."),
 # ch6 (25-28)
 (C, "The high post sits behind X1. Discourage the entry: X1 drops, the wings pinch."),
 (None, "If it gets in, X1 pressures, the lows stay home, the wings sink."),
 (None, "Jump shot? Contest. Baseline pass? The low closes out. Drive? Wall up. Reversal? Close out."),
 (S, "Some coaches step a low up instead. Fine, if the rim stays covered."),
 # ch7 (29-32)
 (C, "The overload. Wing, corner and short corner, all on one side. Three threats."),
 (None, "Good: X3 on the wing, X5 in the corner, X4 fronts the short corner, the weak side sinks."),
 (R, "Wrong: X4 stays on the weak side. One pass, and it is a layup."),
 (S, "No zone takes everything. The weak side is thin, so make the skip late."),
 # ch8 (33-36)
 (C, "Quick ball movement is the biggest test."),
 (None, "Reactive: the defenders wait for the catch. Open shot."),
 (R, "Anticipating: they move on the pass, and arrive with the catch."),
 (S, "Balance. One on the ball, one at the rim, the rest in the lanes."),
 # ch9 (37-40)
 (C, "Only two defenders start near the rim, so rebounding takes work."),
 (None, "On the shot, find the closest attacker, make legal contact, box out. The top three take long rebounds."),
 (None, "With a low in the corner, the weak-side wing crashes the glass."),
 ('punchy', "The possession ends when we have the ball. Secure it, outlet, run."),
 # ch10 (41-45)
 (C, "Same offense, two zones. The three-two pressures the perimeter. The two-three protects the paint and the boards."),
 (None, "In both, a low takes the corner. But in the three-two, a wing must drop all the way to the rim."),
 (None, "The three-two covers the high post better, but needs more rotation and gives up the glass."),
 (None, "Use it against shooters, to pressure the wings, with players who rotate hard, or to change the rhythm."),
 (S, "Use the two-three against size, or when rebounding decides the game. Neither is better."),
 # ch11 (46-56)
 (C, "Mistakes. Standing still. Move on the pass."),
 (None, "An empty corner. The low defender takes it."),
 (None, "A free baseline drive. Take the baseline away."),
 (None, "Both lows on one player. One goes, one stays."),
 (None, "Losing the post. See ball and player."),
 (None, "An open high post. X1 drops."),
 (None, "Slow help. Leave on the pass."),
 (None, "Overplaying the perimeter. Keep the rim covered."),
 (None, "Wild closeouts. Short steps."),
 (None, "Silence. Call every rotation."),
 (None, "No box-out. Find a body."),
 # ch12 (57-61)
 (R, "Three possessions. First, quick passing. Controlled closeouts take the shot away."),
 (None, "Second, corner and short corner. The rotation arrives, the shot is contested."),
 (None, "Third, an overload. X4 is late, and the short corner scores. Corrected: X4 crosses on the pass."),
 (S, "Pressure the perimeter. Protect the basket. Communicate. Cover the corners together. Anticipate. Rotate with discipline. Finish with a rebound."),
 ('punchy', "E2A Learn. More than a game."),
]
lines, cur = [], None
for t, s in L:
    cur = t or cur
    lines.append(['tag:' + cur, s])
out = {'id': 'E2AL-012', 'title': 'The 3-2 Zone Defense',
       'note': 'E2A Learn 012 (Defense / Zone Defense). ONE continuous Nathaniel take (eleven_v4, no voice settings). Chapter titles on cards only (not spoken). The edit generator finds each line by its index.',
       'lines': lines}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script.json'), 'w'), indent=1)
print(len(lines), 'lines', sum(len(s.split()) for _, s in L), 'words')
