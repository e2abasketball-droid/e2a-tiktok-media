# How to beat a 2-1-2 zone V1: QA report

Owner brief 2026-11-30 15:27Z. Master: `e2a-how-to-beat-212-zone-v1-master.mp4`, 38.07 s, 1080×1920, 30 fps.
Engine: Remotion + three.js (Tactical3DV2, Motion Engine V4 / v33). No Blender is used in this pipeline.
Reference video (Pick & Read style, 40.2 s): studied for structure only. None of its footage, logos, music, graphics or CTA is used.

## 1. What was measured (automatic checks)

| Check | Result |
|---|---|
| `tools/zone212_validate.py` (2-1-2 shape, wing gap, the four branch truths, pass envelopes, speeds and accelerations, causes for every defensive move, nested branch identical to READ 3) | **PASS**: 125 passed, 5 warnings, 0 failures (`validation/zone212-validation.md`) |
| `scripts/test-play.mts` (generic engine checks) | shoot 15/15, dump 17/17, middle 16/16, kick 21/21 |
| `tools/motion/motion_validate.py` (skeleton) | shoot 4, dump 13, middle 7, kick 12 short defects (1–8 frames: elbow limit in the pre-roll, leg overreach, one pelvis pop on X5's first closeout step, one O4 palm gap). This is the same level as the delivered 3-2 V6 (15). They were not fixed in V1. |
| Master loudness | −14.4 LUFS integrated, −1.4 dBFS peak (target −14 ±1, TP ≤ −1) |
| Frame fit (`scripts/frame-fit.mts`) | Every player who is involved in a read stays in frame. Weak-side players leave the frame in the close shots, which is intended. |

Warnings that were kept: accelerations of 13.4–13.7 m/s² (X2 closeout, X3 drop), below the 14 limit. X1's closeout sprint peaks at 6.9 m/s, below the 7.5 limit.

## 2. Tactical validity (gate A)

- **The 2-1-2 shape:** X1 and X2 on top, X3 at the free-throw line, X4 and X5 low. It is checked at 0.0 s and at the wing pass.
- **The branch point:** the wing pass is in the air (0.80 s). All four branches are identical up to 0.82 s; the validator compares them.
- **READ 1 SHOOT:** X5 stays home because O5 is behind him. X2 is late because he had stepped up to stop O1's drive. That makes O2's three a closeout from the top that arrives late. The top coverage is not ignored.
- **READ 2 DUMP:** X5 bumps out because X2 is late. X3 is held at the high post by O4. The bounce pass goes behind X5 and the finish is a layup (no dunk). X4 rotates across, late.
- **READ 3 MIDDLE:** the measured order is X3 DROPS (1.48 s) → HIGH POST OPENS (1.81 s) → O4 RECEIVES (2.10 s). The edit asserts this order.
- **READ 4 KICK:** it is nested in READ 3 (identical until O4's catch). X1 and X2 both collapse on O4, which is the overhelp, and the skip pass goes to O3 with X1 closing out late. The narration says "Punish the help", so it is presented as a punishment for overhelping, not as a hole in every 2-1-2.

## 3. Timestamped review of the first render, and the correction pass

| Time | Problem | Fix |
|---|---|---|
| 2.8–6.1 s | The formation overhead put the court in the top half, so "TWO TOP / ONE MIDDLE / TWO LOW" sat over the basket and the bottom of the frame was empty. | Camera B/I retargeted (y 6.8 → 7.7). |
| 30.0–34.6 s | The recap read tabs were at y 400 and covered "FOUR READS." | Tabs moved to the standard position (y 1250). |
| 16.2, 19.9, 22.6, 27.2 s | The outcome chips (SHOOT. / DUMP. / MIDDLE. / KICK.) were at y 380, over the dark stands, and read weakly. | Moved to y 470, over the court. KICK. now ends before PUNISH THE HELP. |
| First version of the edit (caught before the render) | The intro played the play backwards in the overhead. | Remaps rebuilt: a slow-motion drive, then a short rewind to the set. |

## 4. Silent-viewer test (no sound, judged on the contact sheet of the final render)

| Question | Answer without sound |
|---|---|
| Where is the ball going? | Gold pass lanes and "SWING IT." at the wing entry. Each read has its own lane: gold to O4 and O3, blue to O5. |
| Which defender reacts? | The red ring and LOW tag on X5 at the freeze. Then STAYS / JUMPS OUT on X5, SINKS on X3, HELP on X1 and X2. |
| Why does the decision change? | Each branch opens with RESET · SAME PASS (READ 4 opens with READ 3 → IF THE TOP HELPS), and the active tab is lit (1 SHOOT / 2 DUMP / 3 MIDDLE / 4 KICK). |
| Who is open? | The gold space on the wing (READ 1), behind X5 (READ 2), at the nail (READ 3) and on the left wing (READ 4). |
| How does the ball reach him? | The pass is shown in full every time, with no cut inside a pass. |
| What is the scoring chance? | A rim glow plus the outcome chip. |

Verdict: **passes**. Two weak points remain. The difference between READ 2 and READ 3 relies on the SINKS tag and the X3 ghost, both small on a phone. The reads tabs are 40 px, about 14 pt on a phone: readable, but they could be bigger.

## 5. Scorecard (editorial judgement, 1–10, not an audience metric)

| Category | Score | Note / where it could improve |
|---|---|---|
| Basketball tactical correctness | 8 | Validated branches and causes. Simplification: X4 on the weak side is fairly passive in READ 1. |
| Read 1 clarity | 7 | 13.7–17.0 s: X2's late closeout is visible, but the space on the wing is small in frame. |
| Read 2 clarity | 8 | 17.0–20.5 s: clear (Space Reveal, bounce pass, layup). |
| Read 3 clarity | 7 | 20.5–24.6 s: the X3 drop is read through its tag. A tighter camera on X3 would help. |
| Read 4 clarity | 8 | 24.6–30.0 s: the double collapse, the skip pass and the late closeout are all visible. |
| Defensive movement realism | 6 | Validated speeds, but some 1–2 frame overreach and pelvis pops (§1). |
| Offensive movement realism | 6 | Same engine. O5's finish is credible; the catches are correct. |
| Ball physics | 7 | Continuous ball (no teleport after the dump fix), physical bounce pass. |
| Shooting mechanics | 6 | The engine jump shot is correct but generic. |
| Camera composition | 7 | Basket at the top in every shot, no orbits. The overheads are far away (players small at 2.8–6.1 s and 30–34.6 s). |
| Motion graphics | 7 | New read tabs plus Defender Choice. The 2-1-2 coverage wedges in the hook (0–2.7 s) are busy. |
| Narration | 8 | Nathaniel, one take, energy rises toward READ 4. |
| Music | 7 | Licensed E2A bed (cine-10), ducked under the voice, no bounce sounds. |
| Editing rhythm | 7 | 38 s. The intro (0–11 s) is slow motion over a near-static setup, so it is the slowest stretch. |
| Mobile readability | 7 | Large titles and subtitles; small read tabs (40 px). |
| Opening hook | 6 | Hook A is a clear promise but has little action in the first 2.7 s. Hook B was rendered for comparison. |
| Educational value | 8 | The whole decision tree from one catch. |
| Overall production quality | 7 | |

## 6. Gates A–F

- **A Tactical:** PASS (validator 125/5/0, measured order of READ 3, kick nested and explained as overhelp).
- **B Animation:** PASS WITH NOTES. No teleports, a continuous ball, accelerations within limits; short skeleton defects as listed in §1.
- **C Visual clarity:** PASS. The active read is lit, the defender is ringed or tagged, and every pass is visible.
- **D Editing:** PASS WITH NOTES. The setup before the first read (11 s) is long for a 38 s video.
- **E Audio:** PASS. Official narrator, −14.4 LUFS, no clipping (peak −1.4 dBFS), no bounce SFX. The music is ducked under the voice.
- **F Delivery:** PASS. Master 1080×1920, 30 fps, 1139 frames (38.07 s), −14.4 LUFS / −1.4 dBFS, `scripts/qc-video.py` PASS with no warnings. Hook B 38.37 s, −14.5 LUFS. The final render was reviewed frame by frame on a 1 fps contact sheet (13_PREVIEWS). The editable files are kept in the repo and in 12_REMOTION.

Nothing has been published or scheduled.
