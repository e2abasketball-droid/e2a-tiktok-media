#!/usr/bin/env python3
"""E2AL-043 script source -> script.json (one Nathaniel take, prompt <= 5,000 characters incl. tags).
The 1-2-2 Half-Court Zone Defense (Defense / Zone Defense). Differs from E2AL-025 (1-2-2 full-court press) and
E2AL-012 (3-2 zone, LOW defender takes the corner): here the WING takes the corner and both lows stay home.
Rules kit: learn/lib/zone122.py."""
import json, os
C = 'calm, clear coaching tone'
E = 'energetic, building intensity, clear'
O = 'calm, confident, authoritative coaching tone'
L = [
 (O, "The one-two-two half-court zone. One on the ball, two at the elbows, two on the blocks."),
 (C, "Chapter one. Understanding the one-two-two."),
 (C, "One top defender above the free-throw line, two wings at the elbows, two lows on the blocks."),
 (C, "The goals: pressure the top, protect the high post, keep two at the rim."),
 (C, "Against a two-three: one defender on top instead of two, and higher wings."),
 (C, "And the three-two? The same shape on paper, and many coaches use both names. In our three-two, the low defender takes the corner. Here, the wing takes the corner and both lows stay home. The rules make the zone, not the name."),
 (C, "Chapter two. Individual responsibilities."),
 (C, "The top defender pressures without chasing, and drops to the high post when the ball reaches a wing."),
 (C, "The wings guard the elbows, close out on the wing, and follow the ball to the corner."),
 (C, "The low defenders own the blocks, the post and the baseline."),
 (C, "One rule for all five: the ball moves, everyone moves."),
 (C, "Chapter three. Defending the top and the wings."),
 (C, "Ball at the top: pressure on the ball, wings in the gaps, lows on the blocks."),
 (C, "Pass to the wing. The ball-side wing closes out, the top defender sinks to the elbow, the weak-side wing drops to the free-throw line. The ball-side low takes the post, the weak-side low the rim."),
 (C, "Ball back to the top, and everyone returns."),
 (C, "Chapter four. Corner coverage."),
 (C, "Wing to corner. The ball-side wing follows the ball down. A controlled closeout: short steps, high hand, take away the baseline."),
 (C, "The ball-side low stays home on the block. The top defender drops to the wing to cut off the pass back. The weak-side wing sinks into the paint, the weak-side low owns the rim."),
 (C, "A wing who flies past opens the baseline: the low must leave the post, dump-off layup."),
 (C, "A late wing: open corner three."),
 (C, "Chapter five. Protecting the high post."),
 (C, "A flash to the middle. The top defender drops onto the high post from behind, the wings pinch, the lows stay home."),
 (C, "If it gets in, the top defender pressures and the lows wall up the rim."),
 (C, "High-low pass: the low defender meets it. Kick-out: the nearest wing closes out short."),
 (C, "Chapter six. Defending ball reversal."),
 (C, "Move while the ball is in the air. Arrive with the catch, not after it."),
 (C, "On a skip pass, the weak-side wing closes out short, and everyone else slides."),
 (C, "Delayed, everyone waits for the catch, and the shot is open."),
 (C, "Chapter seven. Defending offensive overloads."),
 (C, "Three on one side: wing, corner and short corner."),
 (C, "The wing takes the corner. The ball-side low meets the short corner. The weak-side low crosses to the ball-side post, and the top defender covers the wing."),
 (C, "The price: a thin weak side. And if the weak-side low is late, the short corner is a layup."),
 (C, "Chapter eight. Defensive rebounding."),
 (C, "Every shot: find a body, make contact, then go to the ball."),
 (C, "The closeout defender boxes the shooter, the lows box the bigs, the weak-side wing takes the crasher, the top defender the long rebound."),
 (C, "Legal contact, no holding, no pushing. Secure the ball, and outlet."),
 (C, "Chapter nine. When to use the one-two-two."),
 (C, "It needs a long top defender, two quick wings, and two lows who rebound."),
 (C, "Strengths: pressure at the top, a protected high post, two at the rim, and a natural fallback from the one-two-two press."),
 (C, "Weaknesses: corners and short corners stretch the wings, and skip passes tire them."),
 (C, "Against the two-three, it trades baseline coverage for pressure at the top. No zone is better everywhere. Choose it for your players and this opponent."),
 (C, "Chapter ten. Common mistakes."),
 (C, "Too much top pressure. The top defender chases, the high post opens. Pressure, do not chase."),
 (C, "Open central gaps. Wings too wide, a drive up the middle. Stay in the gaps."),
 (C, "Delayed corner coverage. Leave on the pass."),
 (C, "Poor baseline protection. The low defender drifts, the baseline is free. Stay home."),
 (C, "Wrong weak-side rotation. The weak-side wing stays high, the cutter is open. Sink."),
 (C, "No rebounding responsibility. Five watch the ball, second shot. Find a body."),
 (C, "Chapter eleven. Complete game situations."),
 (E, "Possession one. Perimeter ball circulation."),
 (C, "Wing, top, skip. Everyone moves on the pass, controlled closeout, contested three. Box out, rebound, outlet."),
 (E, "Possession two. A corner and baseline attack."),
 (C, "Corner catch, baseline drive. The low defender is home, the drive dies. Kick out, contested, rebound."),
 (E, "Possession three. The overload."),
 (C, "First, the wrong way: the weak-side low is late, the short corner scores."),
 (C, "Corrected: the low crosses on the pass, the ball swings out, contested shot, rebound."),
 (O, "One on the ball. Two at the elbows. Two at home. Move on every pass, and finish with the rebound. E2A Learn. More than a game."),
]
s = {'id': 'E2AL-043', 'title': 'The 1-2-2 Half-Court Zone Defense',
     'note': 'E2A Learn 043. ONE continuous Nathaniel take (eleven_v4, no voice settings, prompt limit 5,000 characters). The edit generator finds each line by its index.',
     'lines': [['tag:' + t, x] for t, x in L]}
D = os.path.dirname(os.path.abspath(__file__))
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1, ensure_ascii=False)
