# E2AL-059 V3 (20 Dec 2026): owner tactical review (4 items)

Same project, same edit, same cuts (359.5 s, 10,785 frames), same Nathaniel take (V2 AAC stream-copied, 0 credits).

1. **3 v 2 (2:51, ch. 6)**: in V2 the beaten trapper D3 sprinted to (2.6, 4.6) and stood next to the wing receiver O3
   when the bottom defender D5 took the pass. Fix (option "move the other defender away", it keeps the explanation and the
   pass direction): the three beaten trappers are real TRAILERS (`plays.py three_on_two`): D3 / D1 react 0.6 / 0.7 s
   after the middle pass, run back BEHIND the ball line (D3 (1.2, 10.6) at the catch), and only arrive after the pass
   ("trailers arrive"). At the wing catch the bottom defender D5 is the nearest defender to O3 (4.3 m; top D4 4.7 m,
   D3 5.4 m and behind the ball). Numbers band fixed: the three attackers are O2 (ball), O3 and O5 (V2 banded O1, who
   trails). Same play in 06-speed and in chapter 10 possession 3 (live + replay): fixed by the same play.
2. **Baseline cut (3:19)**: the bottom-line defenders (D2 / D4 / D5) fell, sank and twisted on the zone shift (leg audit:
   FALL / SINK / TWIST / KNEE). Engine fix from E2AL-006 V4 (opt-in `v33legs`: braking cadence, reach guarantee,
   defender shuffle footwork, planted-foot clamp; engine diff of 26a74734 + ff5f5396 applied) set on EVERY play of the
   episode (in `_gen`). Leg audit on the shown play time: 325 defect runs -> 224; FALL 4 -> 0, SINK 33 -> 2 (0.21 m, 1
   frame), TWIST 48 -> 0, KNEE 3 -> 0 (residual: short crossover steps and 1-2 frame foot slides, as 006 V4).
3. **Drive and kick (3:30)**: D2 was glued to the weak-side corner shooter. `_v3plays.py` makes 059 copies of the 038
   plays (`e2al59-p3`, `e2al59-m-trailer`; 038 untouched): after the swing D2 is in the gap, after the trailer pass
   (two passes away) in HELP (3.9, 3.3) seeing ball and man; when the big (D4) steps up to stop the drive D2 rotates to
   protect the pass to O5 (2.1, 3.7, around O5 on the ball side, never through him); after the kick-out he holds until D4
   is back and returns to the gap on the swing. Graphics: V2 pinned "THE HELP STOPS IT" on D5 (he guards the driver): now
   on D4; new pins "D2 · HELP POSITION" and "D2 ROTATES · PROTECTS 5". Narration unchanged (it does not contradict).
   Same D2 positions in 07-three and mistake #5 (good + bad clips).
4. **Chapter 10**: possession 3 is the same 3 v 2 play: fixed (item 1). Other repetitions: 06-speed (3 v 2), 07-three /
   09-m5 (p3 / m-trailer): fixed.

Render: master V3 sha f5e62d43...86f02c, 10,785 frames, audio md5 identical to V2 (dd4c49d3...), 0 black frames. Delivered to /mnt/project-files/E2A_LEARN/E2AL-059_PRESS_INTO_HALFCOURT/V3/ (masters repo recreated: no push).

Checks: validate 10/10 + validate_tr 5/5 (3v2), test-play 0 FAIL on the changed plays, ball_contact 0 CONTACT/INTERCEPT
(2 NEAR = the V2 lob over the trap, unchanged), ballgrip 0, X2 min distance to any player 0.95 m (p3).
