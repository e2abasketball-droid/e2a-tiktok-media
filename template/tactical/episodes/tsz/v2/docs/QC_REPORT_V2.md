# QC report: Triple Screen Zone Overload V2 master (8 Dec 2026)

## Technical
- `qc-render-tech`: PASS on every check.
  - Format 1080x1920, h264, 30 fps, 35.15 s, AAC 48 kHz.
  - No black frames and no missing textures.
  - Still stretches are only the planned comparison, close and logo holds.
- Audio:
  - Master −14.0 LUFS integrated, true peak −1.5 dBTP, LRA 1.5 LU.
  - `audio-gap-audit`: A1 B18 C1 D0 E0 F0. No digital silence and no cut inside a word.
- `qc-floor-flicker`:
  - Comparison freeze 29.37–31.91: 0 blinks. The 2 luma dips are the planned focus changes SHOOT→KICK→CUT.
  - 88 "dark" frames from 32.2 s: these are the planned navy close scrim (3 SCREENS / 2 VS 1 / 3 OPTIONS, then the logo).
- Text density: peak at 16.2 s (screens recall + counter). No 2 VS 1 duplication: subtitles are hidden from "two-on-one" to read 1.

## Hook QC (0–3.2 s)
- The voice starts at 0.08 s. There is no music intro.
- The title CAN'T BREAK A / 2-3 ZONE? is visible from frame 1.
- The 5 defenders are the protagonists (red rings + zone links) in the staggered 2-1-2 look of the reference.
- 1.24 s: overload preview (O3 ball right, O2 corner, X3 between, green area). There is no counter and no reads.
- 1.86 s: tactical REWIND to the start + RUN THIS. No white flash, no glitch.

## 2 VS 1 QC (all 7 points identifiable within 2 s of "two-on-one", checked on frames 16.4 / 17.2 / 18.0 / 19.0)
1. Ball handler O3: green ring.
2. Corner O2: green ring.
3. X3: red ring.
4. Dilemma: dashed red lines from X3 to O3 and to O2.
5. Advantage area: green, floor-anchored.
6. Counter: 2 VS 1 + NUMERICAL ADVANTAGE, inside the safe zone.
7. Helpers: X2/X5 recovering, thin white rings, rim and paint in frame.

Known limit: in the 2 vs 1 camera, screen pin "1" (O1 on X1) sits outside the frame. Pins 2 and 3 are visible, and the narration plus the THREE SCREENS chip carry the recall.

## Silent test (no audio)
Each point is readable from graphics alone:
1. The problem: a 2-3 zone.
2. The promise: RUN THIS.
3. Setup: 1 → 3, 2 & 4 exchange.
4. Screens 1 and 2 with their defenders.
5. Screen 3 (blind), at the same time.
6. 2 VS 1.
7. The reads, each named on screen: HE STAYS→SHOOT, HE STEPS UP→DRIVE & KICK, BASELINE CUT.
8. Summary + question + 3 SCREENS / 2 VS 1 / 3 OPTIONS.

## No regression
- Plays, specs, the V1 generator and the V1 tsz scripts are unchanged (`git diff b33e1a6` is empty).
- The V1 master in the delivery folder is untouched (13:03Z).
- Engine changes are additive only: a new overlay type and a new screen item. No defaults changed.
- V1 animation residuals are unchanged because the same plays are used: X2 body twist 9 frames, max 68°.

## Pending
- Perceptual listening by a person. Automated checks cannot judge naturalness.
