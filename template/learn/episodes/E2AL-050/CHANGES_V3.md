# E2AL-050 The Horns Offense: V3 (20 Dec 2026)

Owner review of the V2 master (sha 3c16400a…), two items. Same narration take, same cuts, same duration (407.772 s): the V2 audio is reused bit-identical (0 ElevenLabs credits).

| Item | V2 | V3 |
|---|---|---|
| 3:52 DROP | X5 dropped to (1.35, 6.75) and then stepped UP to O1 at the arc (1.8, 6.5): O5 rolled alone into the lane (nearest defender 3.5 m), O1 only 1.7 m | opt-in `ball_screen(..., drop_low=...)` in horns.py: X5 drops lower (free-throw line, 1.4, 6.1) and stays between the ball and the roller down to (1.0, 4.6). O5 covered (≤ 1.5 m, X5 in the passing lane), O1's pull-up is the window (2.0 m). Pins "PROTECTS THE ROLL" (X5) → "PULL-UP" (O1). |
| 4:18 BALL SCREEN → HANDOFF | line 62 showed only the first 2.7 s of `bsdho`: X5 high, O5 open on the roll, the handoff never on screen | new play `e2al50-bsdho2` (covered=True): same drop-low coverage, O5 covered the whole roll; O1 reverses to O4, O4 dribbles into the handoff with O3 (the 5:28 action). Lines 61-62 are now ONE continuous possession at game speed (1.08) with the handoff landing on the word "handoff". Pass dash O1→O4, O4 dribble route, pin "ROLL COVERED", ring O3; card sub "roll covered: reverse it, hand it off". |

Unchanged: every other shot (props diff = 09-drop, 10-in → 10-bsdho, one card sub), the 5:28 fix (`bsdho`, byte-identical play), all other plays byte-identical.

QC on the changed plays: validate_man 30/30, validate_dho 35/35, test-play 32/32, ball_contact 0, ballgrip 0, pass apex max 1.83 m.

Render: only the 3 chunks 6750-8099 (225-270 s) were re-rendered; the rest of the V2 video is stream-copied (V2 keyframes at 225.0 and 270.0 s), audio = V2 AAC stream copy.
