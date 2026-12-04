# E2A Rebounding IQ — V1 animation diagnosis (arms, SEAL, ATTACK, conclusion pose)

4 Dec 2026. Written for the V2 rebuild brief (owner, 17:05Z). Every cause below was found by reading the engine code
and measuring the SOLVED bones of the V1 play (the exact code path the render uses), not by eye only.

**Engine note.** The brief speaks of Blender rigs. E2A videos are not animated in Blender: the players are glTF meshes
(MakeHuman base, E2A garments) posed every frame by our own TypeScript motion engine (Remotion + three.js,
`template/src/t3d/realism-v3-3/`, "V3.3"). Blender is only used to build the meshes. The equivalents are: rig = the
skeleton in the .glb + `skelclip.bonesFromPose` (two-bone IK for arms and legs), animation = `motion33.ts` (body,
arm modes, ball), choreography = the play JSON (`tactical/specs/_gen-rebound-iq.py`).

Measurement tool (new): `template/scripts/qc-arms-v33.mts` (clavicle elevation, arm elevation, elbow flexion, forearm
stillness, L/R symmetry, timing lag, hand acceleration, palm-to-ball gap). V1 numbers: X7 in `reb-ready`.

## 1. Root causes

| # | Symptom the owner saw | Real cause in the code | Measured on V1 |
|---|---|---|---|
| 1 | Shoulders "bolted on", robotic overhead reach | The clavicle bone is aimed from the MIDPOINT of the two shoulders to each shoulder (`skelclip.framesOf`: `clavicle = shoulder − mean(shoulders)`). When both shoulders rise together the midpoint rises too, so the clavicles can never elevate. Only the jump shot had a (one-sided) shrug. | Clavicle elevation stays at −7.5° ± 1° while the arms go from 50° to 167° of elevation; scapulohumeral slope ≈ 0.00 (human ≈ 0.2–0.3) |
| 2 | Arms perfectly mirrored | Every arm mode builds both arms from one formula with only the side sign flipped (`armRel(b, i, x, y, z)`), and mode changes blend both arms with the same clock (`armsK`). | Hand height L−R 0.0–0.9 cm, hand-rise timing lag 0 ms in the ATTACK window |
| 3 | Fixed / rigid forearms in the SEAL | `boxout` arms: hands 17 cm out, 10 cm forward, 20 cm above the shoulders, palms straight up, wobble ±1.5 cm: the forearms are vertical posts next to the face; the elbow direction (`pole`) is a fixed vector in the chest frame. | Elbow flexion 144° (folded), arms moved only by the chest |
| 4 | Arms do not help the turn | Arm targets are expressed in the chest frame, so during the reverse pivot they rotate rigidly with the chest; no lag, no counter-swing. | — |
| 5 | SEAL looks frozen | The seal lasted 0.42 s of play time (1.66–2.08) and the edit FROZE the play at 1.95 to explain it; nothing moved during the explanation. O9 did not react. | Seal 0.42 s, freeze ≈ 2.5 s |
| 6 | Vertical, symmetric catch reach ("goalpost arms") | The catch point was 0.2 m in front of the head and 0.4 m above it, so both arms went straight up, parallel; the reach started for both hands at the same instant from 'hands'. | Arm elevation 167°, elbows almost straight, both hands identical |
| 7 | Catch reads as "ball sticks" | Same reach shape before and after contact; the elbows kept the same pole while absorbing. | — |
| 8 | Conclusion pose (39–44 s) the same robotic overhead | It is the same `reb-ready` catch (causes 1, 2, 6). | — |
| 9 | Head / ankle pops | X7's facing and look keys changed within 20 ms at the glance, and the look target crossed behind him (neck clamp flipped sides). | qc-realism-v33: head 376 m/s² at 1.06 s |

## 2. Fixes (all opt-in, `play.v33arms2`; existing plays and published videos are unchanged)

1. **Shoulder girdle** (`Pose.girdle`, `skelclip`): clavicles anchored on the sternum; each clavicle elevates with its
   arm (0.2° per degree above 50°, max 22°), protracts up to 12° when the arm reaches forward, retracts slightly when it
   goes back, plus a slow breath (0.8°).
2. **Asymmetry**: the second arm follows the lead arm 70 ms later in every mode change; the catch reach has a lead hand
   60 ms ahead and the trail hand 2.5 cm lower until the last 60 ms.
3. **Live SEAL arms**: upper arms out to the side inside the stance width, elbows ~90°, palms forward-up at head height,
   per-arm drift 1–2 cm at different frequencies.
4. **Arms follow the turn** with a 70 ms lag (secondary motion), fading out when a hand has a target.
5. **Elbow poles adapt to elevation**: overhead arms point the elbows forward-out.
6. **Phased catch** (`reboundOut2`): track → load (arms down/back with the knee dip) → push-off → arm drive (elbows
   bent) → reach up and forward to a catch point 0.34 m in front of the head → palms open 8 cm wider, closing in the
   last 0.12 s → contact at the jump apex on the flight's own end point → give (35 % of the ball speed) → pull past
   the forehead to the chin, elbows out → landing.
7. **Phased SEAL choreography** (`_gen-rebound-iq-v2.py`): locate (glance) → meet + reverse turn → establish → maintain
   0.46 s with weight shifts over planted feet, one short slide and O9 probing both sides → release when the ball is
   off the ring → attack. No freeze is needed to show it.
8. **Glance fix**: facing and look keys spread over 0.26 s and placed when the body is already turning.

## 3. Before / after (same choreography, only the arm system switched: `reb2-proof-v1arms` vs `reb2-proof`)

Measured with `qc-realism-v33 --players X7,O9 --motion v33` (re-measured 4 Dec 18:30Z after the final choreography):
**39 defect rows with the V1 arms → 7 with V2 arms**. X7 max elbow flexion 158° (V1 arms, folded) → 153°; peak wrist
acceleration in the catch window 904 → 463 m/s² (`qc-arms-v33`). Remaining rows: running-arm swing at 1.30 s (exists in V1
too, run mode), arm drive at ~2.83 s (an explosive arm swing), O9 landing ankle. Rebound audit on `reb2-ready`: 20/20.

Shoulder girdle (`qc-arms-v33`, X7): seal window 1.6–2.5 s scapulohumeral slope −0.01/+0.01 (V1) → **0.27/0.21** (V2,
human range 0.2–0.3); mean clavicle elevation −7.5° → +4.4°. Catch window 2.5–3.6 s: mean clavicle −7.5° → +9.8°
(shoulders now visibly lift with the overhead reach), but the slope stays ≈0 there: the clavicle rises early and holds
while the arm travels 60–154°. Known residual, not visible at normal speed; next step is to drive it from the arm
elevation of the reach key instead of the post pass.
