# Graphics Engine V3.0 · rubric of the owner (section 31), V2.1 first, then V3.0

Scored by the integrator of the night (a Claude session that also directed the work: **not a blind jury**; no person has watched V3 in motion yet).
Every mark is SUBJECTIVE unless the evidence column holds a measurement; the measurement then decides the direction, the size of the step is judgement.
Rule kept: a part that did not show at phone size gets no points, even if it is in the code (round 3 options are OFF by default).

| criterion (max) | V2.1 | V3.0 | evidence |
|---|---|---|---|
| Biomechanics and natural movement (20) | 11 | 13 | bench_v3 (bench + reel): worst planted-foot drift 2.52 → 0.40 cm, hops 13 → 4, overlapping bodies 21 → 2 frames, skims 0 → 0, whips 2 → 2; swing leg folds (O1 knee 170° → 136° at reel 7.77 s); layups in stride keep 2.4 m/s instead of stopping in the air (reel thread, flight.py). NOT better: defence behaviour (closeouts, beaten man, idle men, screeners) unchanged; O1's long first reach round the screen; feet very close 5 → 24 frames on the new inside play; arm swing exists only as an option |
| Hand–ball interaction (15) | 9 | 11 | catch hand jump cut 6.84 → 3.98, lob 8.41 → 2.88 m/s per frame; thumb/fingertip > 1 cm inside the ball 118–138 → 0–1 frames; dunk wrist 52.8° → 22.1°; layup free hand 68–74° → 20–21°. NOT better: palm slide on a held ball; the layup is still the baked finger roll |
| Anatomical realism (10) | 5 | 5 | no mesh change tonight (shoulder/knee correctives need the bpy rebuild); muscle relief works at 1080 px but is off (invisible at 360 px) |
| Material realism (10) | 6 | 6.5 | beards in shade median L* +7–8, light skins sat +0.06 without darkening deep tones, less oil on dark skin, teeth and lips in close-ups. Cloth folds option invisible at 360 px |
| Lighting (10) | 7 | 7 | lighting A–F exist as styles; F (hybridV3) lost to the V2.1 lights on the white-attack reel; tacticalV3 (opt-in) raises phone contrast in wide shots 24.8 → 28.1 dE. Default light unchanged |
| Uniforms (5) | 3 | 3.5 | elbow skin no longer through the sleeve (reel thread); navyBrand kit option (+1 to +4 dE on dark paint) |
| Court and arena (5) | 3.5 | 4 | new floor panels and roof banks in the varnish, pro basket stand (reel thread); court, board and ring measured against FIBA rules on the picture, 17 measures under 1 cm (qc/scale.py) |
| Camera quality (5) | 3.5 | 3.5 | no camera system change in the engine tonight |
| Tactical clarity (10) | 7 | 7 | same plays read the same; tacticalV3 option for wide views |
| Temporal stability (5) | 4 | 4 | floor flicker 0.33 % blinking pixels in both (PASS); ULTRA_ADAPT removes copies on fast camera turns (option, +40 % to +170 % cost) |
| Performance and reuse (5) | 3.5 | 4 | same cost per frame (PRODUCTION 1.5–2.0 s at 1080x1920); new reusable judges (bench_v3, skims/whips, flight, gaze, lab phases, scale), one switch per change back to V2.1, comparison/showcase/stills tools |
| **total (100)** | **62.5** | **68.5** | |

Verdict (section 31): V3.0 shows real, measured gains in feet, legs, finishes and hands, without new critical errors in the judges and with no
loss of tactical clarity. But it has not been watched in motion by a person, the visible change at phone size is small outside close shots, and
one figure got worse (feet very close on the new inside play). **V3.0 is delivered as an experimental candidate; V2.1 stays the stable version**
until the owner has seen the comparison film.

**Fault found and corrected tonight (24 Dec, 03:15–03:35 UTC):** with the muscle relief on (`body.muscle 1`, look v3), close portraits showed the
front of the shoulder broken into lit facets (showcase 3.7 s and 6.0 s, comparison face scene, character sheet). It was a V3 fault, it was not in V2.1.
Corrected in the delivered films and stills by drawing the face shots with `muscle 0`. The reel thread corrected it in the engine with ARMPIT in skin.ts
(commit 2e059c6 on its branch), which makes `muscle 1` smooth there. No mark above changes for it.

**Second opinion (reel thread):** its draft rubric gives V2.1 65 and V3 74. In its blind test (3 reviewers, 10 shuffled pairs of reel frames,
no labels), V3 won 27 of 30. The report shows both opinions block by block, with their mean (about 64 → 71).
