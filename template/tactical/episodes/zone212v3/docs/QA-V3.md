# How to beat a 2-1-2 zone V3: QA report

Owner brief 2026-11-30 18:32Z. Master: `e2a-how-to-beat-212-zone-v3-master.mp4`, 40.57 s, 1080×1920, 30 fps, 1,217 frames.
V3 is built on V2 and keeps V2's reads. The V1 and V2 masters and all of their source files are unchanged.
Engine: Remotion + three.js (Tactical3DV2, v33). No Blender is used. Nothing is published or scheduled.

## 1. What changed from V2

- **Opening:** the first frame shows the set 2-1-2 on a close, elevated view (camera 10.75 m, pitch 62°), with the
  title "HOW TO BEAT A 2-1-2 ZONE" already on screen.
  - The opening is one shot in real time (0.94x), with no rewind, no reset and no pass in progress.
  - The plays are V2's, with 5.0 s more of the set before O1's first step (`PRE` 0.6 → 5.6 s). During that time
    O1 dribbles in place at the top and the five defenders hold their zone stance. Every later knot is unchanged.
- **Narration:** a new Nathaniel take (eleven_v4, 1 generation, 776 credits). It opens with "Here's how to beat a
  2-1-2 zone." / "Two up, one in the middle, two down low." / "Get it to the wing, and make the defense choose." Then
  it goes straight into READ 1. "One wing catch. Four reads." is now in the recap.
- **Recap:** all four reads use the same structure (four gold lanes in one style). The tabs light in turn with the
  words, then all four light up with "ONE WING CATCH. FOUR READS.", so the recap never ends on one selected read.
- **Close:** a moving replay of the kick-out three under the follow line and the logo (3.0 s, nothing static).
- **V2 known flaw fixed:** the RESET and READ 4 stamps now end before the first cause chip appears, so they no longer overlap.

## 2. Timeline (video seconds)

| Time | Section | Content |
|---|---|---|
| 0.00–2.99 | Intro | The set 2-1-2 and the title. The zone floor areas light on "2-1-2" (1.4 s). |
| 3.09–6.06 | Formation | TWO UP (X1, X2) → ONE IN THE MIDDLE (X3) → TWO DOWN LOW (X4, X5): areas and rings lit with the words. O1 takes his first step at 5.94 s. |
| 6.16–9.27 | Wing entry | GET IT TO THE WING. The camera eases toward O1, and the pass leaves O1 on "wing" (6.89 s). The four read tabs appear on "choose". |
| 9.27–15.00 | READ 1 SHOOT | Catch 9.39 s; HE STAYS on X5; X2 closes out late; release 13.18 s; make 14.28 s |
| 15.00–20.74 | READ 2 DUMP | RESET; HE CLOSES → BASELINE OPEN → DUMP; pass 18.29 s; layup 19.82 s; make 20.34 s |
| 20.74–26.59 | READ 3 MIDDLE | RESET; MIDDLE DROPS → HIGH POST → MIDDLE; pass 24.37 s; jumper 25.48 s; make 26.49 s |
| 26.59–32.91 | READ 4 KICK | READ 4 · IF THE TOP HELPS; TOP HELPS → SHOOTER ALONE → KICK OUT; kick 30.44 s; three 31.57 s; make 32.70 s |
| 32.91–37.59 | Recap | Slow replay of the wing catch: SHOOT / DUMP / MIDDLE / KICK, then all four with ONE WING CATCH. FOUR READS. |
| 37.59–40.57 | Close | FOLLOW FOR MORE EUROPEAN BASKETBALL. and the E2A logo over a replay of the three going in |

## 3. Checks on the real render

| Check | Result |
|---|---|
| `tools/zone212v3_validate.py` (the V2 checks, OPENING gate, STATE audit, new FORMATION gate) | **PASS**: 167 passed, 5 warnings, 0 failures. The warnings are the same accelerations and X1 sprint as in V2. |
| FORMATION gate | The five defenders move at most 0.00 m and 0.1 m/s during the set. The first frame reads X1/X2 → X3 → X4/X5. O1 holds the ball. |
| X2 holds until O1_PASS_RELEASE | He holds for the whole 5.6 s set and until the pass leaves O1's hands (OPENING gate, 4/4 branches). The edit asserts that the `x2_hold` truth window lasts until the release frame. |
| Opening gates | `shape_212` is true from frame 0. The edit fails if the first frame is not the set 2-1-2. |
| `scripts/qc-video.py` | PASS: −14.7 LUFS, −1.9 dBTP, no warnings |
| Format | 1080×1920, 30 fps, 1,217 frames, constant frame rate (no missing frames) |
| Teleports | None. The only time jumps are the intended rewinds into READs 2–4 and the recap (0.28 s rewind effect). |
| Audio | Nathaniel narration, cine-10 bed (drop at 7.5 s, payoff at the kick three), no ball-bounce SFX |
| Subtitles | One sentence at a time, at y 1500. "two-one-two" is written 2-1-2 on screen and in the `.srt` (25 cues). |

## 4. Silent-viewer test of the opening (no sound, contact sheet)

| Question | Answer without sound |
|---|---|
| What is this about? | The title HOW TO BEAT A 2-1-2 ZONE is on the first frame. |
| What does the zone look like? | Five defenders set 2-1-2, with the lines lit one at a time and named on screen (TWO UP / ONE IN THE MIDDLE / TWO DOWN LOW). |
| What happens first? | GET IT TO THE WING and a gold pass lane from O1 to the wing. X2 has not moved. |
| What comes next? | The four read tabs appear, then tab 1 SHOOT lights up. |

Verdict: **passes**.

## 5. Known limits (kept)

- **Slow motion in READ 1:** from the catch to the shot (9.4–13.2 s), READ 1 plays at about 0.12x, so the
  narration can explain the decision. The catch-to-shot window in the play is only 0.45 s, and changing it would mean
  rebuilding the read.
- **Recap camera:** the recap is still a wide view (22 m: the four lanes need the full court width), so the players
  are small and there is dark floor below. fit-search found no closer framing that keeps O3 and O5 in the frame.
- **Weak side during the pass:** the camera follows the ball side from 6.2 s, so X1 and X4 leave the frame during
  the wing entry. They are back in view at each reset.
