# E2A Rebounding IQ V2: Improvement Report

Date: 4 Dec 2026. Branch `claude/project-thread-0n7b61` (media repo). Status: **delivered for review, NOT published or scheduled**.
Engine: Remotion 4 + three.js Tactical3D, V3.3 renderer (not Blender: the brief's Blender terms are mapped to their
equivalents here). Every change is opt-in (`play.v33arms2`, `play.faceDecal`, action `relax`); legacy plays render
byte-identical (motion dumps of `reb-ready` and `fbcv-v4-a-roll` compared before/after).

## 1. Root causes of the V1 animation problems
See `E2A_Rebounding_V1_Animation_Diagnosis.md`. Main one: the clavicle was aimed from the mean of both shoulders, so a
symmetric shrug was mathematically impossible (scapulohumeral slope 0.00 while arms reached 167°). Others: symmetric
"goalpost" catch, both arms on one clock, a static box-out pose, glance pops from neck clamping.

## 2. Arms and shoulder girdle
New `Pose.girdle` (real clavicle anchor) + `arms2Post`: clavicle elevation 0.2°/° above 50° (max 22°), protraction up
to 12°, breathing 0.8° at 0.3 Hz, elbow pole adapts to elevation, 70 ms turn lag that balances turns, trail arm 70 ms
late, athletic idle drift. Seal-window slope −0.01 → 0.27/0.21 (human 0.2–0.3). Realism QA X7+O9: 39 → 7 rows.

## 3. SEAL in phases (A locate, B plant/turn, C establish, D maintain, E release)
Glance at the release, meet and reverse turn on two planted steps, wide base, elbows out and forearms up (legal: no
push, no hold, no hook), 0.46 s maintain with weight shifts, one short slide while O9 probes both sides, release when the
ball is off the ring. Shown live (no freeze) from a three-quarter medium camera, plus a second angle.

## 4. ATTACK (continuous, no cut at the catch)
Track → load → push-off → arm drive → reach up and forward (catch point 0.34 m in front of the head, asymmetric hands,
palms 8 cm wide closing in the last 0.12 s) → two-hand contact at the apex on the ball's own path → give (35 %) → chin
with elbows out → landing absorption. Feet: 0 slides over 2 cm. `rebound_audit` reb2-ready 20/20, reb2-late 17/17.

## 5. Conclusion pose
Held, fixed composition on the "Height helps" line; no freeze trick on the action.

## 6. Rig and blend fixes (tested in isolation first)
AnimLab proofs: arms test (fixed camera, no graphics, no audio), box-out proof, catch proof (normal + slow), V1-vs-V2 arms
side by side. Fixes: hand acceleration spike at the catch, lag switching off with the palm, ball lerp between arms,
seal arms bleeding into the jump, head pop at the glance.

## 7. Jersey re-test
Checked on contact sheets of the catch (arms fully raised) and the slow seal (twist): armholes stay closed, no torso
skin through the jersey, no stretching of the number. Garment unchanged from the V1 straps.

## 8. Dennis Rodman face (method A, 2.5D cutout anchored to the head)
`play.faceDecal`: curved shell parented to the head joint (follows yaw, pitch and the jump), orthographic photo UV,
skin tint, drawn on top of the model face. Only on blue #7, only in the Rodman scene, with 6'7" / 7'0" labels. Reads as
a face from the front up to ~40° of head turn; beyond ~50° it reads as a mask, so the scene keeps the turn to ~26° and
the camera frontal. In close-up three-quarter views the model's own dark scalp shows behind the cutout's hairline
(visible in the V2 face proof): the honest limit of method A; a full textured head (method B) would remove it. Proofs: `E2A_Rebounding_RodmanFace_Proof.mp4`, `E2A_RodmanFace_V2_Proof.mp4`.

## 9. Face source and licence
The PNG was supplied by the owner in the brief (4 Dec 17:05Z). Its origin is unknown; it looks like an image generated
from or based on Dennis Rodman's real likeness. **Rights are unconfirmed.** It is kept out of git (gitignored
`template/public/rebound-iq-v2/private/`), and only stored in the private project folder. On screen it is labelled
"Illustration. Not archival footage." Before publishing: confirm the image's rights, and note that using a real
person's likeness in promotional content may need permission (right of publicity), even with the label.

## 10. New opening (two rebounders)
Same missed shot: X7 (gold ring, READY EARLY) has already turned to his man; X4 (red ring, WAITING) watches the ball.
"STOP" lands on a hit-freeze + punch + flash. Labels pinned under each player so they never overlap.

## 11. Hooks A / B / C
A "STOP waiting for the miss." (V1 take). B "How did Dennis Rodman beat players taller than him?" and C "The rebound
isn't won when you jump. It starts earlier." (one new Nathaniel take, 150 cr, never regenerate). Each rendered as
`E2A_Rebounding_V2_Hook_A/B/C.mp4`. Choice from the renders: see ENTREGA-V2.md.

## 12. Labels and READ
Shorter labels (READ THE FLIGHT, FIND YOUR MAN, WIN THE SPACE, ATTACK THE BALL, TWO HANDS, SECURE IT). READ shows
three separate things: the shot path (white), the possible area (soft zone), the actual rebound direction (gold, only
after the ring).

## 13. Comparison callback and cameras
33–39 s reuses the opening pair (REACTS LATE / WINS THE SPACE FIRST). SEAL three-quarter medium, ATTACK one continuous
camera through the catch, Rodman shot frontal with a restrained push-in. One ball authority (flight solver owns the ball).

## 14. Audio
Nathaniel only, cine-09 bed, no dribble or bounce SFX. Voice-dynamics `--preserve --mix-lufs -14`, −2 dBFS guard before
AAC. Masters: see QA report for measured LUFS / true peak.

## 15. Known residuals
Clavicle does not track the arm during the overhead reach (it rises early and holds); running-arm swing peak at 1.3 s
(also in V1); face decal reads as a mask past ~50° of head turn (avoided in the edit, visible in the proof's
three-quarter pass by design). No blur, cut, glow, shake, crop or freeze used to hide any of them.
