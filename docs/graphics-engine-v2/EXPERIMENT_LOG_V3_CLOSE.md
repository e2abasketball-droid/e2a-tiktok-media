# Experiment log V3 — bodies in the close shots (reel thread, 24 Dec 2026, 00:25–01:00 UTC)

Question: the kit and the limbs of the finishes (player = 33–41 % of the picture) still read as paint and tubes. Round 3 had tried deeper folds of the
simulated drape (`whiteFolds`) and a muscle relief and left both off, because a stranger did not see them at 360 px. Test here: reel frames 505 (layup of #23),
694 (three of #4), 882 (inside finish of #15), 130, 330 (wide), full size and 360 px, same bodies, same light. All of it is OFF unless a style asks for it:
`body: {"wrinkle": 1, "muscle": 1, "hair": 1, "matte": 1}` (styles.ts); the look `v3` of `pieces/upgrade.py` asks for it. Without the key frame 505 is the same file, byte for byte.

| id | what it tries to improve | parameters | result observed | decision |
|---|---|---|---|---|
| CB-01 | folds that come from the POSE over the whole garment, also above the arm holes where the drape tube does not reach (`wrinkles.ts`) | directions with weights (raised arm, twist, waist, thigh up, hanging) added as double angles; folds = short waves of finite length along the sum; 4 mm deep | hardly visible: white cloth in the key light is close to clipping and hides what the normal does | raise |
| CB-02 | the same, visible | 12 mm, 5.2 cm between folds, valleys shaded 0.46 | cloth at last, but small and busy, and steps of 2 x 2 pixels on diagonals (height through dFdx) | exact slope, larger folds |
| CB-03 | broad folds with a smaller family in between | 7.4–8.0 cm + 4.0–4.2 cm (45 %), exact gradient, 11.5 mm | natural and smooth, too faint | deeper |
| CB-04 | the same, deeper | 22 mm x the sum of the waves (real relief 3–6 mm), valley shade 0.5 cool grey | reads as a jersey pulled by the raised arm; numbers bend and stay readable; also seen at 360 px on the white shorts | **kept, `wrinkle: 1`** |
| CB-05 | even deeper | 1.6 x | satin, the navy side panel shines | discarded |
| CB-06 | do the folds dance? | 12 consecutive frames of the take-off (488–499), shirt followed and enlarged | folds stay glued to the garment and change slowly with the pose, no jumps | – |
| CB-07 | muscle relief of round 3 in the close shots | `RELIEF.k` 6, now per style | calves, hamstrings, shoulder and forearm of #4 and #15 read at full size, on dark and light skin | **kept, `muscle: 1`** |
| CB-08 | black hair is a flat hole; white points on the tips of the twists | soft light from the roof on the upper side (0.034 x up³), highlight of the tips limited to 0.045 | the head has a form again, the points are gone | **kept, `hair: 1`** |
| CB-09 | the same, double | `hair: 2` | grey hair | discarded |
| CB-10 | wide tactical shot with all three | frame 330–331, 1.5 x | folds also show there, white stays white; change from frame to frame 1.551 against 1.544 grey levels: no shimmer added | kept in all shots |
| CB-11 | arms that swing against the legs (`GEV2_ARMSWING=1`, round 3 option) | the three reel plays baked again | every row of `bench_v3` equal, wrist_jerk 61.7 → 64.6; the free arm of the dribbler works instead of hanging. A still cannot show this: judged on strips | **on for the reel V002** |
| CB-12 | copies in the fast turn of the hook | `ULTRA_ADAPT` against `ULTRA`, frames 38 and 42, 1.5 x | stripes in hair and shirt of #11 gone; 9–10.5 s a frame against 5.7 | only shot 1 |
| CB-13 | navy shorts shine like latex (blind jury, 2 of 3 jurors) | `matte: 1` = edge light of the cloth 0.18 → 0.07 and wider (0.5 → 0.9), highlight 0.45 → 0.13; reel frame 520, trial frames 480 and 850 (navy team in front), tactical frames 300 and 790 | the pale streaks in the folds are gone, the folds stay; white kit and gold panel the same; from above the navy players still stand out on the blue paint. Without the key the frame is the same file, byte for byte. No cost | **kept, `matte: 1`** in the look `v3`; V002 from 16.1 s on, the trial version whole |
| CB-14 | skin that looks like wax (jurors, both versions) | drier skin: highlight 0.66 → 0.50 with roughness x 1.3 / 1.12; and 0.45 with less than half the damp patches; reel frame 650 | side by side at full size the three are hard to tell apart, at phone size impossible: the wax does not come from the highlight but from the even colour of the skin | discarded, not in the code; next time start from the painted colour (tone changes on hands, elbows, knees) |
