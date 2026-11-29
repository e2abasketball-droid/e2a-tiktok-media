# The Hidden Layup V3: storyboard and script (V3 brief steps 10 to 13)

Total 29.34 s, 1080x1920, 30 fps. Video times in seconds; simulation (sim) times in owner seconds of
`tactical/plays/hidden-layup-v3.json` (engine = owner + 0.6). Speed is playback speed relative to real time
(1.0 = real, 0 = freeze). Every claim graphic is gated by the validator truth windows (see 02).

One question drives every shot: **HOW DID NUMBER 4 GET OPEN?** The defender is there, the screen changes his path,
the cutter gets away, the pass is open.

| # | Shot | Video | Sim | Speed | Camera | Subjects | Purpose | Overlay | Narration | Transition |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | Hook | 0.00 to 2.76 | 3.10 to 3.98, then freeze | 0.48, freeze from 1.89 | Elevated 3/4 follow on O4, X4, O5 | O4 escaping, X4 trailing | The question, with the payoff in the same frame | HOW DID #4 GET OPEN?, gold ring O4, red ring X4, separation line | "Watch how number four gets wide open." | cut |
| 02 | Box | 2.76 to 3.94 | -0.60 to 0.40 | 0.85 | Tight overhead, basket at top | all ten, O3 out of bounds | Formation in one second | BOX SET, INBOUNDER, 4 | "Box set." | camera move |
| 03 | First screen | 3.94 to 9.15 | 0.40 to 3.70 | 0.81 to 0.56 | High 3/4 on O4/O1/X1, slides to the corner | O4, O1, X1 | Setup only: X1 follows O1; X4 stays home | FIRST SCREEN (gated), screen tag 1, O1 route, red ring X1 | "Four sets the first screen. One cuts to the corner, and his defender follows." | rewind |
| 04 | The turn | 9.15 to 11.66 | rewind to 1.40, 1.40 to 2.40, freeze | 0.53, freeze 0.33 s | Approach camera A | O4, O5, X4 | Re-focus on the screener; name the roles | NOW WATCH FOUR, 4 CUTTER, 5 SCREENER, DEFENDER | "But the real target is the screener." | camera move |
| 05 | Second screen | 11.66 to 13.81 | 2.40 to 3.45 | 0.49 | A (approach) to B (screen angle) | O5 set, O4 sells, X4 on O4 | The screen, clearly, before contact | SECOND SCREEN (gated), screen tag 2, gold O4 route | "Now five screens for four." | cut (re-angle, 0.65 s overlap) |
| 06 | The delay | 13.81 to 18.66 | 2.80 to 3.80, freeze, 3.80 to 4.25 | 0.50, freeze 2.0 s, 0.54 | B (high 3/4 on the screen) to C1 (trailing) | X4 runs into O5; O4 gone | The proof: X4's real long route vs O4's short path | ripple at contact, DEFENDER DELAYED (gated), desaturated freeze, red dashed X4 route (from the sim), gold O4 route, separation line, OPEN AT THE RIM (gated) | "His defender runs into five... and has to take the long way around!" | cut (re-angle) |
| 07 | Pass and finish | 18.66 to 23.42 | 2.99 to 6.00, freeze 1.0 s | 0.80 continuous | C (passing window: O3, corridor, O4, X4 behind, X5) to finish camera | O3, O4, X4, X5, rim | The race, the window, the pass, the catch and the layup in one continuous action | INBOUNDER, pass lane after the release only, ball path, focus on O4, rim glow on the make | "Four is already at the rim. One pass. Easy finish." | rewind |
| 08 | Replay | 23.42 to 26.24 | rewind to 2.50, 2.50 to 4.95 | 0.95 | Overhead | O5, X4, O4 | Concise replay of the decisive part only | SCREEN / SEPARATION / FINISH, screen tag 2, red dashed X4 route, gold O4 route | "That's screen the screener." | rewind |
| 09 | Takeaway | 26.24 to 29.34 | back to 3.98, freeze | freeze | Pushes into the hook frame (loop) | O4, X4 | Lesson and loop | THE HIDDEN LAYUP, E2A SPORTS | "The first screen sets up the second." | end |

Slow motion: only around the second screen (0.48 to 0.54 in shots 04 to 06). The pass and finish run as one
continuous 0.8x action (no cut between catch, gather and release). The 2.0 s freeze in shot 06 is the advantage proof
(graphics drawn on a held frame), not slow motion.

## Hooks (three written, one chosen)

* A "Watch how number four gets wide open." (chosen: names who to watch and promises the payoff in the same frame)
* B "Two screens. One defender. No way back."
* C "His defender was right there... and then he wasn't."

Rationale and source in `script.json`. No performance data exists to rank them; the choice is editorial.

## Narration

One new take of the official E2A narrator (Nathaniel, eleven_v4, one generation, no voice settings, inline tags per
line), 561 credits, 24.24 s raw. Edited only by inserting silences (`_voice-hidden-layup-v3.py`); no word regenerated.
Music: cine-03 bed, ducked under the voice, hits aligned to the screen contact (14.8 s) and the catch (20.5 s); mix
-16 LUFS. No ball-bounce sound.
