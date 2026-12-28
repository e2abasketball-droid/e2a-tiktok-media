# How to beat a 2-1-2 zone V2: QA report

Owner brief 2026-11-30 17:19Z. Master: `e2a-how-to-beat-212-zone-v2-master.mp4`, 34.88 s, 1080×1920, 30 fps.
V1 (`e2a-how-to-beat-212-zone-v1-master.mp4`) and all of its source files are unchanged.
Engine: Remotion + three.js (Tactical3DV2, Motion Engine V4 / v33). No Blender is used. Nothing is published or scheduled.

## 1. Priority 1: X2 holds until O1_PASS_RELEASE

- **The cause of the V1 problem:** in V1, O1 drove into X2's gap and X2 was written to step up to the ball at 0.0–0.55 s.
- **The V2 opening:**
  - O1 dribbles at the top OUTSIDE the arc (closest point 7.91 m from the hoop) and never attacks X2 (closest 1.55 m).
  - X2 starts at his top-right spot (0.95, 8.05) on the ball's inside shoulder, so the wing pass goes around him.
- **The event:** `O1_PASS_RELEASE` is derived from the ball timeline (`_e2a_states.events_from_ball`), not from a frame
  number. The validator checks that it is the frame where the ball leaves O1's hands (0.908 s vs the 0.900 s event).
- **What X2 does:**
  - He stays within 0.042 m of his spot (limit 0.25 m), with a top speed of 0.14 m/s, until the release + 0.10 s.
  - His first step comes at +1.11 s (the release is at 0.90 s). He then makes lateral steps and a controlled closeout
    (READ 1), or slides to the slot when X5 takes the wing (READs 2–4).
  - He never runs into O1 and never turns into a man-to-man defender.
- **The other defenders:** none of them travels more than 0.21 m before the pass (X3, a weight shift with the ball).
- **Where to see it:**
  - Diagnostic A (`e2a-212v2-diagA-opening.mp4`): real time on one wide camera with all ten players, then x0.5 on a
    closer 3/4 view, with the pins "X2 HOLDS", "BALL LEAVES O1" and "REACTS".
  - In the master at 5.17–6.57 s (SWING): the pass leaves O1 at 6.34 s and X2 is still in his spot.
  - The hook (0.76 s) shows the same moment.

## 2. Automatic checks

| Check | Result |
|---|---|
| `tools/zone212v2_validate.py` (V1 checks + OPENING gate + STATE audit) | **PASS**: 155 passed, 5 warnings, 0 failures |
| OPENING gate (×4 branches) | 20/20 PASS |
| STATE audit: hold states keep their spot, every defender onset falls in a moving state | 8/8 PASS (37–49 states per branch) |
| `scripts/test-play.mts` | shoot 15/15, dump 17/17, middle 16/16, kick 21/21 |
| `tools/motion/motion_validate.py` | shoot 2, dump 12, middle 7, kick 11 short defects (1–2 frames: leg overreach on first steps, pelvis pops on X4's rotation). V1 had 4 / 13 / 7 / 12. |
| `scripts/qc-video.py` on the final MP4 | PASS: −14.6 LUFS, −1.7 dBTP, no warnings |
| `scripts/frame-fit.mts` per shot (the relevant players) | hook, shoot: 0 flags. Short flags: swing (O1 leaves at the end, after his pass), dump (X4 enters late), formation and recap (O3 at the left edge). |

The 5 warnings are accelerations of 11–13.9 m/s² (limit 14) and X1's 6.9 m/s recovery sprint (limit 7.5).

On the motion: two engine-level fixes were tried and not kept. A tighter leg cap (`motionTune.capLeg` 0.88–0.90) gave
11–13 defects instead of 12. A smoothed time warp gave 41 defects instead of 32. The remaining defects are 1–2 frame
skeleton events of the engine (the same class as V1), not tactical motion.

## 3. Tactical validity

- **READ 1 SHOOT:**
  - X5 stays inside because O5 is behind him (at most 3.3 m up the floor).
  - X2 started 4.7 m from the wing and only moved after the pass, so he is 1.6–2.8 m away at the release. That is a
    late contest, not a block.
  - The shot is open (1.8 m or more). It is a catch-and-shoot three that goes in.
- **READ 2 DUMP (longer):**
  - O2 holds the ball for 0.35 s while X5 commits (he is still closing at the release).
  - X3 is held by O4 at the high post. O5 slides into the window behind X5, then makes a bounce pass catch and a
    right-hand layup off the glass.
  - X4 rotates late, and X5 turns and recovers.
- **READ 3 MIDDLE:**
  - The measured order is X3 drops (cause-and-effect MOVES at 1.78 s engine) → the high post opens (2.13 s) → the
    pass (2.45 s) → the catch (3.05 s).
  - X1 stays home on O3 and nobody steps up, so O4's jumper is open and goes in.
- **READ 4 KICK (one help only):**
  - It is nested in MIDDLE (identical until O4's catch).
  - Only X1 helps on O4: 1.4 m or less from O4 at the kick. X2 stays home with O1: 2.4 m or more from O4 and
    2.6 m or less from O1.
  - X1 was O3's nearest defender and leaves him, so O3 is 3.0 m or more from every defender at the catch.
  - X1 closes out late (1.2–3.0 m at the release). The narration was changed to "One top defender helps on the catch."

## 4. Timestamped review of the first V2 render, and the fix

| Time | Problem | Fix |
|---|---|---|
| Whole file | True peak −0.3 dBTP after the AAC encode (the limit is −1) | Mux limiter oversampled ×4: −1.7 dBTP, −14.6 LUFS |
| 11.9, 17.1, 22.6 s | "RESET · SAME PASS" and "READ 4 · IF THE TOP HELPS" (y 110) sat on top of the read tabs (y 175) | Stamps moved to y 262, under the tabs. Re-rendered. |
| 12.0–12.2 s, 17.3 s (final render) | "RESET · SAME PASS" (until 0.8 s into the shot) overlaps the first cause chip (HE CLOSES / MIDDLE DROPS) for about 0.2–0.3 s | Kept: known flaw, readable. The fix is one line (stamp to 0.55 s) and a re-render, about 15 minutes. |
| 2.4–5.2 s, 28.7–31.2 s | Formation and recap: the court width forces a far camera (20.75 m from fit-search), so the players are small and there is dark floor below half court | Kept. It is a short shot (2.8 s), and every read uses close cameras (9.6–13.3 m, compared with 13.6–15 m in V1). |
| 6.6–11.6 s | The first make lands at 11.6 s. The brief's target was 5–10 s for SHOOT. | Kept. The decision is shown in slow motion from the ball in the air (6.57 s) to the release (10.55 s). |

## 5. Master timeline (34.88 s)

| Time | Section | Content |
|---|---|---|
| 0.00–2.41 | Hook | The wing pass (0.76 s) and catch (1.52 s); ONE WING CATCH. FOUR READS.; the four tabs |
| 2.41–5.17 | Formation | TWO UP. / ONE MIDDLE. / TWO LOW. lit in turn; O1 dribbles, X2 holds |
| 5.17–6.57 | Swing | The pass leaves O1 at 6.34 s; X2 reacts only after it; SWING IT |
| 6.57–11.89 | READ 1 SHOOT | HE STAYS on X5, the gold space on the wing, X2's late closeout (distance label), release 10.55 s, make 11.57 s |
| 11.89–17.14 | READ 2 DUMP | RESET; HE CLOSES → BASELINE OPEN → DUMP; pass 15.02 s, catch 15.59 s, layup 16.34 s, make 16.80 s |
| 17.14–22.58 | READ 3 MIDDLE | RESET; MIDDLE DROPS → HIGH POST → MIDDLE; pass 20.61 s, catch 21.15 s, jumper 21.59 s, make 22.49 s |
| 22.58–28.72 | READ 4 KICK | READ 4 · IF THE TOP HELPS; TOP HELPS → SHOOTER ALONE → KICK OUT; kick 26.51 s, catch 27.14 s, three 27.52 s, make 28.53 s |
| 28.72–31.18 | Recap | Slow replay of the catch (no freeze), the four lanes and tabs lit with the words |
| 31.18–34.88 | Close | Slow replay of the kick-out three (make 34.19 s), FOLLOW FOR MORE EUROPEAN BASKETBALL., logo |

## 6. Silent-viewer test (no sound, on the 1 fps contact sheet)

| Question | Answer without sound |
|---|---|
| Where is the ball going? | Gold lanes in each read, plus SWING IT at the entry |
| Which defender reacts? | The red ring and trail, and a red ghost at the spot he left: X5 (DUMP), X3 (MIDDLE), X1 (KICK); HE STAYS on X5 (SHOOT) |
| Why does the decision change? | One phrase per step: HE CLOSES → BASELINE OPEN → DUMP, and so on; the lit tab matches the stamp |
| Who is open? | The gold space at the catch spot |
| How does the ball get there? | Every pass is shown in full, with no cut inside a pass |
| What is the scoring chance? | The make with a rim glow; a catch-and-shoot for the threes, a layup for the DUMP |

Verdict: **passes**.

## 7. Scorecard V2 (editorial, 1–10; V1 in brackets)

| Category | V2 | Why it moved |
|---|---|---|
| Tactical correctness | 9 (8) | X2 holds, one help only, the STATE audit |
| Read 1 / 2 / 3 / 4 clarity | 8 / 8 / 8 / 8 (7 / 8 / 7 / 8) | Close cameras, cause-and-effect |
| Defensive movement realism | 7 (6) | No chase at the start, event-tied reactions |
| Offensive movement realism | 6 (6) | Same engine |
| Ball physics / shooting | 7 / 6 (7 / 6) | Same engine |
| Camera composition | 8 (7) | Close cameras for the decisions; the formation is still far |
| Motion graphics | 8 (7) | One phrase at a time, an effect driven by the simulation |
| Narration / music | 8 / 7 (8 / 7) | New take, same identity |
| Editing rhythm | 8 (7) | Action from frame 0; first read at 6.6 s (V1: 11 s) |
| Mobile readability | 8 (7) | 56 px tabs (V1: 40), one sentence of subtitles at a time |
| Opening hook | 8 (6) | The wing pass and catch in the first 1.5 s |
| Overall | 8 (7) | |
